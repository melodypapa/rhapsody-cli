# Import Merge Mode Design

**Date:** 2026-12-10
**Status:** Approved design (brainstorming session 2026-12-10)
**Scope:** Root `import` command — non-destructive merge mode, progress logging, readable result output

## 1. Problem

Importing a local exchange document into a live Rhapsody package loses data:

- **Diagrams are destroyed and recreated.** `_flush_diagrams` deletes any existing diagram with a matching name, so live-only graphics, layout work, and diagram-side changes vanish; only the YAML's graphics come back.
- **The import is all-or-nothing per field.** In the wiring phase, YAML field values are written onto found elements unconditionally — a stale local export can overwrite newer live values.

The user wants a merge: combine the live package and the local export so neither side loses data. Chosen semantics (from the brainstorming session):

> **Live wins, YAML fills gaps.** Live-only elements are kept untouched; YAML-only elements are created; for elements present on both sides, live values stay and the YAML only fills fields that are empty/unset on the live element.

Additionally, both `export` and `import` should report **progress during the run** (so the end user knows what is happening), and the **final result should be readable** in the default text output.

## 2. Command surface

```
rhapsody-cli import --file <path>... [--path <pkg>] --mode {apply,merge}
```

- `--file` accepts **multiple documents**: `--file a.yaml --file b.json` (repeated) and `--file a.yaml b.yaml` (multi-value) are both accepted (`nargs="+"` with the `extend` action). Each file's format is inferred from its own extension (`yaml`/`json`). `-` (stdin) may appear at most once among the files.
- With several files, they are first **unioned into one in-memory document** (§4), validated as a whole, then imported in a single pass — one combined summary, one progress run.

| Mode | Behavior |
| --- | --- |
| `merge` (**default**) | Union semantics: live-only kept untouched, YAML-only created, both-sides elements gap-filled per §3, diagrams merged additively per §5. |
| `apply` | Today's behavior, unchanged: find-or-create, wiring overwrites fields with YAML values, existing diagrams deleted and recreated. |

**Breaking change:** the default flips from today's overwrite semantics to `merge`. Scripts that depend on overwrite/replace behavior must pass `--mode apply`. This gets a **Breaking** entry in the README release notes and a caveat in `--help`.

All existing flags compose unchanged in both modes: `--dry-run`, `--yes`, `--no-save`, `--strict`, `--file -`, `--file-format`, and the global `--format`. `--file-format` overrides inference for **all** files at once (the `yaml`/`json` choice applies uniformly; per-file inference remains the default when it is omitted).

## 3. Merge rules for both-sides elements

One uniform rule: **before each optional field write, read the live value; apply the YAML value only when the live value is empty/unset.** The live element is never visited for writes when the YAML has nothing to fill.

| Field family | Merge behavior |
| --- | --- |
| `description` | Write only when the live description is empty. |
| `stereotypes` | Already additive (skips already-applied) — unchanged in both modes. |
| `tags` | Tags defined on the live element keep their live value unless that value is empty (then filled — same uniform rule); tags not defined on the live element cannot be set anyway (`getTag` returns null → today's skip). |
| `Type.kind` | Fill when the live kind is empty. This also closes the known gap that `kind` was only applied at creation time. |
| Scalar fields (`return_type`, `visibility`, `multiplicity`, `relation_type`, `relation_role_name`, `requirement_id`, `url`, `tag_meta_class`, `include_descendants`) | Fill when the live value is `None` or `""`. |
| Bool fields (`is_static`, `is_virtual`, `is_behavioral`, `is_reversed`, `is_navigable`) | Fill only when the YAML value is `True` and the live value is `False` — creation defaults are `False`, so `False` is treated as "unset". Never downgrade `True` → `False`. |
| References (`classifier`/`of_class`, `depends_on`, `base_class`/`other_class` targets, `port_contract`, provided/required interfaces, `base_event`/`super_event`, reception `event`, hyperlink `target`, diagram `elements`) | Fill when the live element holds no reference. |
| Children | Recursed with the same rules (a child present on both sides is gap-filled; present only in YAML is created; present only live is untouched). |

Creation-time-only concerns (e.g. `kind` passed to `find_or_create_type`) are unaffected on the create path — YAML-only elements receive their full YAML values.

## 4. Multi-file input (document union)

When more than one `--file` is given, the files are combined into a single in-memory document before import:

1. **Read and validate each file first** — structural validation runs per file with file-attributed error paths (`sensors.yaml: rhapsody-model[3]: 'name' must be a string`). A malformed file aborts before any COM work.
2. **Union** the validated documents into one document, recursing through `children` by container: two elements at the same container position with the same (type, name) are **merged**:
   - A field set by only one file is taken from that file (later files naturally fill gaps).
   - A field set by several files with the **same** value is kept once.
   - A field set by several files with **different** values is a **conflict**: nothing is given precedence and nothing is dropped. All conflicts across the union are collected, then reported and the command **aborts** (`validation` category, exit 2) before any element is created — e.g. `Conflicting definitions for Class 'X' field 'multiplicity': sensors.yaml='1' vs topology.json='0..*'`. `--dry-run` runs the same union and reports conflicts without COM.
   - List-valued fields merge entry-wise by identity — `arguments` and `literals` by `name`, interfaces by value, diagram `elements` by value, diagram `graphics` by `model_element` — with the same conflict rule for differing entries (e.g. two files carrying different geometry for the same diagram element).
3. The unioned document is validated as a whole (guaranteed by construction if the parts passed) and imported in a **single pass** — merge/apply mode applies to the union exactly as to a single file.

Union semantics are file-order independent for correctness: identical inputs in any order either produce the same union or report the same conflicts. First-wins tie-breaking is never used, because a conflict aborts instead.

The union is a pure document function in the exchange package (no COM, exhaustively unit-testable). Conflicts never reach the importer.

## 5. Diagram merge (merge mode only)

For a diagram whose (type, name) matches an existing live diagram:

1. **Never delete** the live diagram.
2. Collect the model elements that already have nodes in the live diagram (`graphical_elements` → `model_object` full-path reference set).
3. For each YAML graphic entry: skip `IRPGraphEdge` entries (as today — edges are relations between restored nodes); if the graphic's `model_element` is **not** in the live-node set, add it with `add_new_node_for_element` using the YAML geometry (defaults `20, 20, 80, 50` when absent/invalid); if it **is** in the set, skip — live geometry wins.
4. Resolved `elements` that have neither a live node nor a YAML graphic entry are filled via `populate_diagram` restricted to the missing elements' collection (no re-layout of existing nodes). **Windows-live verification required** — see §9.
5. `populate_diagram` is never called on an existing diagram with the full element set.

A diagram present only in the YAML is created and populated exactly as today (full populate, then graphics applied).

## 6. Progress logging & readable result

All progress goes through the existing `logging` configuration (`CliLoggingConfigurator`): `StreamHandler` → **stderr** plus the log file. Stdout purity is preserved for piping and `export --file -`.

### Import

- Per file, before the union: `Reading sensors.yaml (45 elements)` — stdin shows as `<stdin>`.
- After the union (multi-file): `Merged 3 documents: 50 elements (3 overlaps merged, 0 conflicts)`; conflicts abort here with the full report instead.
- After validation: `Importing <total> elements into '<target>' (mode: <mode>)` — `<total>` is the validated element count across all depths (`validate_document` counts).
- One line per **top-level** spec during creation: `Processing <i>/<n> top-level (<e>/<total> elements): <Type> <name>` — `<e>` accumulates created+found across nested depths, `<n>` is the top-level spec count.
- Completion: `Imported <file|N files>: created <c>, found <f>, filled <filled>, skipped <s>` (log line in addition to the result payload).

### Export

- Start: `Exporting package '<path>'`.
- One line per top-level child: `Exporting <i>/<n>: <Type> <name>` (`<n>` = top-level child count, known before the walk).
- Skipped elements keep the existing warn-with-reason lines.
- Completion: `Exported <n> elements to <file> (<s> skipped)` (or `to stdout`).

### Readable final result (default text format only)

The stats payload renders as grouped sections instead of a flat key/value dump:

1. A compact counts table (`created / found / filled / kept / skipped` for import; `elements / skipped` for export) — `kept` is `found − filled`, rendered only, never added to the payload.
2. A `Warnings:` block — only when non-empty.
3. An `Unresolved:` block — only when non-empty.

`--format json` and `--format csv` output is unchanged (payloads are additive-only, see §7).

## 7. Result payload & error handling

- Payload additions (additive; script-safe): `"mode": "apply" | "merge"` and `"filled": <int>` (gap-fill writes performed on already-existing elements). `kept` is derivable (`found - filled`) and is rendered in the readable table, not added to the payload.
- Multi-file payload: with one file the payload keeps `"file"`; with several files it carries `"files"` (the source list) instead of `"file"`. Both shapes are documented and mutually exclusive by invocation.
- `created` / `found` / `skipped` / `warnings` / `unresolved` / `saved` keep their shapes.
- Error policy unchanged: warn-and-skip per field, unresolved references collected, `--strict` fails after the run with the unresolved list, `--dry-run` reports the validated per-type counts plus the projected `created`/`filled` split where determinable. Union conflicts abort before any COM work in every mode, `--dry-run` included.
- Merge **never deletes anything**. Pruning live-only elements is out of scope (a future `--prune` could revisit this).

## 8. Architecture

- `RhapsodyImporter` gains an `import_mode: str` (`"apply"` | `"merge"`, default `"merge"`), set by `ImportAction` from `args.mode` (`--mode`, `choices=["apply", "merge"]`, `default="merge"`).
- The document union (§4) is a pure component in the exchange package — a dedicated class (class-based per AGENTS.md), taking the parsed per-file documents and returning the union plus a conflict list; `ImportAction` reads the files, validates each, unions, aborts on conflicts, then hands the single document to `import_template`. No importer changes are needed for multi-file support.
- `_wire_element` routes every optional write through a `_fill_field` helper (a method on `RhapsodyImporter`, per the class-based architecture rule) that:
  1. reads the current live value through the same wrapper property,
  2. decides per §3 (empty → write; set → skip; bool upgrade-only),
  3. returns whether it filled, incrementing the `filled` counter,
  4. keeps the existing guard policy (warn-and-skip on COM rejection) in both modes.
- `apply` mode keeps the existing write paths byte-for-byte.
- `_flush_diagrams` gains the mode-aware branch described in §5.
- The readable-result rendering lives in the output/formatting layer (action side), reusing `_print_formatted_output`; the grouped rendering is a rendering concern, not a stats concern.
- Progress counters live on the importer/exporter (already stats-aware via `exchange_stats`); the actions print the start/completion lines.

## 9. Testing & live verification

Unit tests (fakes, no COM):

- Document union: gap-fill from later files; identical values kept once; conflicts collected across all files and reported with file attribution before any import; list-valued field identity rules (`arguments`/`literals` by name, graphics by `model_element`); union order-independence (same inputs in any order → same union or same conflicts); stdin appearing at most once.
- Field rules per family: set → skip; empty → fill; bool upgrade-only (`False`→`True` fills, `True`→`False` skipped); live-only untouched; YAML-only created with full values.
- Diagram merge: no delete on name match; additive nodes for missing elements; YAML geometry used only for new nodes; edges skipped; populate restricted to missing elements on existing diagrams.
- Mode default: `import` without `--mode` runs merge; `--mode apply` reproduces the legacy suites.
- Existing import suites updated to pin `--mode apply` explicitly so legacy behavior stays guarded.
- Progress: assertion-friendly (counters on the stats objects); readable rendering tests for the grouped sections and the non-empty-only rule.
- Logging: progress lines emit at INFO; stdout captured output stays free of log lines (stderr separation).

Windows-live verification (same pattern as other COM-behavior points):

1. `populate_diagram` with a missing-elements-only collection on an **existing** diagram adds only the missing nodes without re-layout.
2. Bool `False`-as-unset assumption for `is_virtual` / `is_navigable` / `is_behavioral` / `is_reversed` on live elements created outside the CLI.
3. `add_new_node_for_element` on an existing diagram for an element that has no node (rejection/duplicate behavior).

## 10. Non-goals

- `--prune` / deletion of live-only elements.
- A standalone `merge` root command or an offline merge-to-file mode (rejected in brainstorming; `--dry-run` plus the log trail covers inspection needs).
- Interactive per-conflict resolution or a conflict report.
- Schema v3 changes — the document format is frozen; merge operates on the same documents.
