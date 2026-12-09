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
rhapsody-cli import --file <path|-> [--path <pkg>] --mode {apply,merge}
```

| Mode | Behavior |
| --- | --- |
| `merge` (**default**) | Union semantics: live-only kept untouched, YAML-only created, both-sides elements gap-filled per §3, diagrams merged additively per §4. |
| `apply` | Today's behavior, unchanged: find-or-create, wiring overwrites fields with YAML values, existing diagrams deleted and recreated. |

**Breaking change:** the default flips from today's overwrite semantics to `merge`. Scripts that depend on overwrite/replace behavior must pass `--mode apply`. This gets a **Breaking** entry in the README release notes and a caveat in `--help`.

All existing flags compose unchanged in both modes: `--dry-run`, `--yes`, `--no-save`, `--strict`, `--file -`, `--file-format`, and the global `--format`.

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

## 4. Diagram merge (merge mode only)

For a diagram whose (type, name) matches an existing live diagram:

1. **Never delete** the live diagram.
2. Collect the model elements that already have nodes in the live diagram (`graphical_elements` → `model_object` full-path reference set).
3. For each YAML graphic entry: skip `IRPGraphEdge` entries (as today — edges are relations between restored nodes); if the graphic's `model_element` is **not** in the live-node set, add it with `add_new_node_for_element` using the YAML geometry (defaults `20, 20, 80, 50` when absent/invalid); if it **is** in the set, skip — live geometry wins.
4. Resolved `elements` that have neither a live node nor a YAML graphic entry are filled via `populate_diagram` restricted to the missing elements' collection (no re-layout of existing nodes). **Windows-live verification required** — see §8.
5. `populate_diagram` is never called on an existing diagram with the full element set.

A diagram present only in the YAML is created and populated exactly as today (full populate, then graphics applied).

## 5. Progress logging & readable result

All progress goes through the existing `logging` configuration (`CliLoggingConfigurator`): `StreamHandler` → **stderr** plus the log file. Stdout purity is preserved for piping and `export --file -`.

### Import

- After validation: `Importing <total> elements into '<target>' (mode: <mode>)` — `<total>` is the validated element count across all depths (`validate_document` counts).
- One line per **top-level** spec during creation: `Processing <i>/<n> top-level (<e>/<total> elements): <Type> <name>` — `<e>` accumulates created+found across nested depths, `<n>` is the top-level spec count.
- Completion: `Imported <file>: created <c>, found <f>, filled <filled>, skipped <s>` (log line in addition to the result payload).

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

`--format json` and `--format csv` output is unchanged (payloads are additive-only, see §6).

## 6. Result payload & error handling

- Payload additions (additive; script-safe): `"mode": "apply" | "merge"` and `"filled": <int>` (gap-fill writes performed on already-existing elements). `kept` is derivable (`found - filled`) and is rendered in the readable table, not added to the payload.
- `created` / `found` / `skipped` / `warnings` / `unresolved` / `saved` keep their shapes.
- Error policy unchanged: warn-and-skip per field, unresolved references collected, `--strict` fails after the run with the unresolved list, `--dry-run` reports the validated per-type counts plus the projected `created`/`filled` split where determinable.
- Merge **never deletes anything**. Pruning live-only elements is out of scope (a future `--prune` could revisit this).

## 7. Architecture

- `RhapsodyImporter` gains an `import_mode: str` (`"apply"` | `"merge"`, default `"merge"`), set by `ImportAction` from `args.mode` (`--mode`, `choices=["apply", "merge"]`, `default="merge"`).
- `_wire_element` routes every optional write through a `_fill_field` helper (a method on `RhapsodyImporter`, per the class-based architecture rule) that:
  1. reads the current live value through the same wrapper property,
  2. decides per §3 (empty → write; set → skip; bool upgrade-only),
  3. returns whether it filled, incrementing the `filled` counter,
  4. keeps the existing guard policy (warn-and-skip on COM rejection) in both modes.
- `apply` mode keeps the existing write paths byte-for-byte.
- `_flush_diagrams` gains the mode-aware branch described in §4.
- The readable-result rendering lives in the output/formatting layer (action side), reusing `_print_formatted_output`; the grouped rendering is a rendering concern, not a stats concern.
- Progress counters live on the importer/exporter (already stats-aware via `exchange_stats`); the actions print the start/completion lines.

## 8. Testing & live verification

Unit tests (fakes, no COM):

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

## 9. Non-goals

- `--prune` / deletion of live-only elements.
- A standalone `merge` root command or an offline merge-to-file mode (rejected in brainstorming; `--dry-run` plus the log trail covers inspection needs).
- Interactive per-conflict resolution or a conflict report.
- Schema v3 changes — the document format is frozen; merge operates on the same documents.
