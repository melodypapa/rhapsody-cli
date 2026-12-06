# Sync todo index — `docs/reports` interface sync (pywin32-direct bindings)

Execution ledger for the 127 committed interface reports under `docs/reports/<java.package.path>/` (`*_api_report.md`; the authority catalog lives at `docs/reports/pywin32_authority.json`) and their wrappers. One row = one report = one rhapsody-sync run, enumerating the steps of [`.agents/skills/rhapsody-sync/SKILL.md`](../../.agents/skills/rhapsody-sync/SKILL.md) (§1–§8).

## At a glance

| Metric | Value |
| --- | --- |
| Interfaces with a committed API report | 127 |
| Group files | 16 |
| Rows tracked | 144 |
| Rows archived | 92 |
| Rows complete with deviation | 24 |
| Rows open | 19 |
| Rows blocked | 2 |
| Rows superseded/evidence-only (retained for audit) | 7 |
| Step checks ticked | 1076 / 1152 |
| NotImplementedError evidence rows | 85 |
| P0 blocker rows | 90 (57 interfaces) |
| `verify_sync.py` sweep | 127 / 127 interfaces pass (2026-11-30) |
## Contents

1. [Layout and group files](#layout-and-group-files)
2. [Resume rule](#resume-rule)
3. [Standing decisions](#standing-decisions)
4. [History](#history)
5. [NotImplementedError stubs](#notimplementederror-stubs) — machine-read by `verify_sync.py`
6. [P0 integration-test blockers](#p0-integration-test-blockers-2026-11-24) — machine-read by `verify_sync.py`
7. [Evidence notes](#evidence-notes)
## Layout and group files

Group files are organized **by category**, where the category is the legacy module subpackage in
each row's path (`elements/<subpackage>/`, `models/support/`, `models/core.py`, `application.py`).
The former `-1`, `-2`, `-3` splits have been merged, so each category has a single file. Classes
whose rows point at canonical post-sync paths (or carry only a remediation label) were mapped to
their legacy category by class name. All 144 tracked rows are preserved.

| Group file | Category | Classes | Status |
| --- | --- | --- | --- |
| [Group-activity.md](Group-activity.md) | `activity` | 12 | ✅ 9 archived · ⚠️ 1 complete with deviation · ⚠️ 2 blocked |
| [Group-application.md](Group-application.md) | `application` | 1 | ✅ all archived |
| [Group-classifiers.md](Group-classifiers.md) | `classifiers` | 14 | ✅ 11 archived · ⚠️ 3 complete with deviation |
| [Group-common.md](Group-common.md) | `common` | 7 | ✅ 6 archived · ⚠️ 1 complete with deviation |
| [Group-containment.md](Group-containment.md) | `containment` | 11 | ✅ 8 archived · ✅ 1 evidenced · ✅ 2 superseded |
| [Group-core.md](Group-core.md) | `core` | 7 | ✅ all archived |
| [Group-diagrams.md](Group-diagrams.md) | `diagrams` | 12 | ✅ all archived |
| [Group-graphics.md](Group-graphics.md) | `graphics` | 14 | ✅ 8 archived · ⚠️ 6 complete with deviation |
| [Group-interactions.md](Group-interactions.md) | `interactions` | 11 | ✅ 8 archived · ⚠️ 3 complete with deviation |
| [Group-relations.md](Group-relations.md) | `relations` | 8 | ✅ 2 archived · ⚠️ 6 complete with deviation |
| [Group-requirements.md](Group-requirements.md) | `requirements` | 2 | ✅ 1 archived · ⚠️ 1 complete with deviation |
| [Group-statemachine.md](Group-statemachine.md) | `statemachine` | 2 | ⚠️ 2 complete with deviation |
| [Group-support.md](Group-support.md) | `support` | 27 | ✅ 8 archived · ⬜ 19 open (API synced; §5 blocked) |
| [Group-templates.md](Group-templates.md) | `templates` | 3 | ✅ 2 archived · ⚠️ 1 complete with deviation |
| [Group-values.md](Group-values.md) | `values` | 5 | ✅ all archived |
| [Group-variables.md](Group-variables.md) | `variables` | 8 | ✅ 4 archived · 4 superseded duplicate rows |

### Progress

- Progress (2026-11-30): **92 archived / 144 rows**, 24 complete with deviation, 19 open, 2 blocked, and 7 superseded/evidence-only rows retained for audit.
- All 19 open rows are blocked on §5 live fixtures in `support`; `IRPConstraint` is archived after populated getter verification. The 2 `activity` rows carry recorded `⚠️ blocker` status.
- Every one of the 127 committed interface reports passes `verify_sync.py` (sweep 2026-11-30); no API-level work remains queued.
- The statemachine, requirements, classifiers, support, templates, variables, diagrams, graphics, interactions, and relations batches landed through the merged feature branches recorded in the history below.
## Resume rule

1. API-level sync is complete for every committed interface report; only §5 live execution remains open.
2. The 19 open rows are the `support` rows (no live fixture); `IRPConstraint` is archived. The 2 `activity` blocker rows need the recorded live fixture before they can be re-run.
3. Re-run `validate_interface.py <interface> --source authority` and `verify_sync.py <interface> --strict-getters` before changing any row.
4. Execute SKILL.md §1–§8 for a row only when new evidence lands, and tick a step in the same response as that evidence.
5. Mark the row archived only after its commit exists, all eight steps are ticked, and the live run passed.
6. Do not re-derive scope or decisions already recorded in the row's Notes.
## Standing decisions

- **Binding rule (SKILL §3):** every wrapper member calls exactly one pywin32-exposed COM
  member from `pywin32_authority.json` — method-shaped via
  `call_com(lambda: self._com.Name(...))`, property-shaped via `get_com_property` /
  `set_com_property`. No runtime name probing or Java-name fallback; COM names are string
  arguments only. A call site whose member is absent from the catalog for that interface is a
  blocker: leave the site unchanged, record it, never migrate blind.
- **Machine split (2026-11-21):** `docs/java_api/` is gitignored and absent on macOS. There,
  Steps 1–7 are executable (Steps 3/8 use the committed report + catalog as COM evidence, with
  an offline proof substituting for regeneration checks); Step 8's Windows closeout —
  `validate_interface.py <IFACE> --source authority`, `verify_sync.py <IFACE>`, live
  integration run — stays open with the blocker recorded on the row.
- **Canonical package (SKILL §4):** all 15 synced wrappers now live in
  `src/rhapsody_cli/models/com/telelogic/rhapsody/core/` (the application layer stays at
  `src/rhapsody_cli/application.py`); completed rows performed the
  package move (wrapper, imports/exports/registration, unit + integration tests to the
  mirrored `tests/{unit,integration}/models/com/telelogic/rhapsody/core/` paths, snake_case
  test module names, `__init__.py` at every level, no compatibility shim). The canonical
  `__init__.py` uses lazy `__getattr__` exports to keep package import acyclic.
- **Python-only members are removed (SKILL §3/§4, added 2026-11-21):** a wrapper member with
  no static COM member (`PYTHON_ONLY_MEMBER` — facade helpers, unbacked conveniences) is
  deleted from the class during its sync: method, unit tests, integration references,
  checklist row, RST row. Sole exception: documented-unavailable `NotImplementedError` stubs
  for Java members the COM cannot serve (they stay, listed in `documented_unavailable`).
  In-repo callers must be migrated (or the removal blocked) before deletion. Classes synced
  before this rule (IRPClass, IRPModelElement) still carry python-only rows; their removal
  folds into the Step 8 closeout pass before those rows archive.
- **Per-class documents (SKILL §6/§7):** requirement and RST artifacts live at the class's
  package path — `docs/requirements/<java.package.path>/<snake_case>.md` and
  `docs/api/<java.package.path>/<snake_case>.rst` — not in the legacy monoliths
  (`swr_elem_requirements.md`, `elements.rst`). Each run moves its class's entries out of the
  monoliths into the per-class files (no duplicates); `elements.rst` lists per-class pages in
  its toctree. `verify_sync.py` checks the per-class paths strictly (no legacy fallback).
- **COM helper split (merged 2026-11-23):** `models/core.py` now defines the `ComHelper` mixin; `IRPModelElement` inherits it and the canonical wrappers inherit the direct COM helpers from that base. `IRPModelElement.get_rmm_url` remains a documented-unavailable `NotImplementedError` stub (its `getRmmUrl` member is absent from the catalog), not a probe site.
- **Deviation semantics (2026-11-22, review fix):** deviations count **items**, not kinds, and
  Wrapper Backlog rows are deviations. API reports now report
  `- Deviation items: N (actionable a, expected binding differences b, wrapper backlog c)` in
  one line, and `verify_sync.py` includes Wrapper Backlog members in the deviation-member
  coverage it demands from the RST page — an unwrapped-but-COM-supported member is a deviation
  from Java-API parity whose RST row records the "intentionally unsupported" disposition.
  Consequence at closeout: `irp_application.rst` enumerates all 139 IRPApplication backlog
  members (report regenerated offline in authority mode; verify_sync 13/13).
- **Per-class SWR IDs (2026-11-22, review fix):** the 12 per-class requirement documents carry
  unique IDs — the six entries moved out of `swr_elem_requirements.md` kept their original IDs
  (`SWR_ELEM_00001/2/3/6/7/12` → project/package/classifier/operation/attribute/use_case); the
  six new documents took the next free IDs (`SWR_ELEM_00016..00020` → argument/association_class/
  interface_item/port/type, `SWR_CORE_00011` → application, which stays a non-element wrapper in
  the CORE series like `irp_unit`). `traceability_matrix.md` implementation rows point at the
  real current paths; rows mapping `SWR_ELEM_00016..00020` / `SWR_CORE_00011` into the UTS/ITS
  inventory are still to be added when those suites are documented.
- **Category-based groups (2026-11-24):** files are `Group-<category>-N.md`; a category
  larger than 10 classes is split into `-1`, `-2`, … files. Category = legacy module subpackage. None has a committed API report or a catalog entry yet, so
  every row's Step 1/3 starts with regenerating the catalog and report on Windows with Rhapsody;
  JavaDoc HTML for all 10 exists under `docs/java_api/com/telelogic/rhapsody/core/` locally.
- **Full queue coverage (2026-11-22):** every wrapper class in `src/rhapsody_cli/models/` and the
  application layer now has a row in a Group file. Rows are distributed across category
  files, in descending importance within each category. Support-layer wrappers (codegen, files, IDE) are queued
  too; §2 must confirm whether their canonical home is the core package or their current
  `models/support/` location before any move.
- **Termination (pending):** IRPApplication Step 8 and the `core` remediation rows are archived; the remaining remediation rows in other category files are still open. After all of them archive, remove the deprecated `_get_method_or_property` / `_set_method_or_property` definitions from `ComHelper` in `src/rhapsody_cli/models/core.py`, drop legacy notes from `AGENTS.md`, `docs/CODE_GUIDELINES.md`, and the sync skill, and confirm `grep -rn "_method_or_property" src/ --include='*.py'` finds no definitions or call sites.
## History

### 2026-11-30 — IRPConstraint populated-getter evidence

- Resolved the `constraints_by_me` populated-fixture blocker: JavaDoc documents `IRPConstraint` as an `IRPAnnotation`, and inherited `addAnchor(target)` supplies the relationship. A real class anchored to a real constraint is returned by the getter; the resolved P0 row was removed.
- Aligned the Python wrapper MRO with JavaDoc (`IRPConstraint` now extends `IRPAnnotation`) and moved the COM interface cast to the declarative `_PYWIN_INTERFACE` constructor path; the getter uses the exact catalog property without accessor-level casting.
- Evidence: focused fake-COM tests 4 passed; unit coverage 100% (10 statements, 0 branches); full unit suite 2727 passed; focused live integration 2 passed / 0 failed / 0 skipped; validator, `verify_sync.py --strict-getters`, Sphinx target build, Ruff, Black, and mypy pass. Archived. The full integration suite remains not-green due to unrelated `IRPImageMap` failures and the separately investigated JPype/COM worker-thread crash; no overall suite-green claim is made.
- The full integration baseline still has seven unrelated `IRPImageMap` failures and the separately investigated JPype/COM worker-thread crash.

### 2026-11-24 — Bulk Java-package move

All 113 legacy `RP*` wrapper classes in `models/elements/<domain>/` and `models/support/` were
moved to the canonical Java package path `src/rhapsody_cli/models/com/telelogic/rhapsody/core/` as
`irp_<x>.py` modules, renamed to their Java interface names (`RPState` → `IRPState`), with unit and
integration tests mirrored under `tests/{unit,integration}/models/com/telelogic/rhapsody/core/`,
all imports rewritten, canonical lazy exports rebuilt, and no compatibility shim left behind.
§2 (package move) is therefore ticked on the migrated rows below. §3–§8 remain open where no
committed API report / catalog entry exists (the Windows regeneration blocker); 2157 unit tests
pass, ruff and black are clean, and all 479 integration tests collect.

### 2026-11-24 — Integration-test compliance pass

All mirrored model-wrapper integration tests under `tests/integration/models/**` were audited
against SKILL §5/§8: no non-`NotImplementedError` exception assertions, no `except` handlers or
skip/xfail markers in test bodies, no `assert True`, no literal dummy inputs, and no empty
`finally` cleanup. Fixes: `test_delete_type` now asserts the deleted type is absent instead of
`assert True`; six `IRPType` setter cases now assert real round-trips with authentic values
(`"Enumeration"`, `"int x"`, `"0..1"`, flag `1`); literal `"x"` lookups in `IRPUseCase`/`IRPInterfaceItem`
cases use per-run unique keys; `IRPProject` file-based cases use real on-disk paths (`__file__`,
`tmp_path`) instead of fabricated `"arg"` strings; the project-switch case calls `save_all()`
before `open_project()` and deletes its created package. `verify_sync.py` passes for all 16
interfaces; 472 integration tests collect (live Rhapsody unavailable on macOS). Open blockers:
`cg_simplified_model_package` has no live populated fixture, and Gateway export / ReporterPLUS
generation require external tools — recorded on the respective rows.

### 2026-11-22 — Report/status refresh and review-fix pass

Figures below are as of that date and are kept for the decision record.

Report/status refresh (2026-11-22, after the second review-fix pass on top of the Windows
closeout): unit suite **1947 passed**, integration + system suites **504 collected** (live
re-run pending on Windows), skill self-tests **22 passed**; ruff/black/mypy clean; an AST
cross-check proves zero catalog-absent COM members and zero legacy probe call sites across the
16 canonical wrappers, and `verify_sync.py` passes for **all 13 interfaces**. All 15
synced wrappers reach 100% statement/branch coverage independently at both unit and integration
layers, with zero skip/xfail markers.

`close_all_projects()` and `get_rhapsody_dir()` were removed from `RhapsodyApplication` in the
review-fix pass: both were `PYTHON_ONLY_MEMBER` conveniences whose COM members do not exist
(the Windows-authored integration tests had pinned their `AttributeError` as the live outcome,
and the teardown call only "succeeded" because it swallowed that error with a printed warning).
The integration teardown now closes each open project through the catalog-exposed
`IRPProject.close()` member; `connect`/`disconnect` remain as documented python-only facade
helpers (live callers throughout the codebase, so their removal stays blocked per the standing
decision).

### 2026-11-25 — Getter-assertion checker tightening

`verify_sync.py` now groups `test_<property>`, `test_get_<property>`, and their `_empty`/`_empty_state`
variants under the same property and fails Step 8 unless at least one test in the group asserts
identity/value (a weak empty-state test is accepted only beside a populated sibling). This makes the
previously unscanned `test_get_*` tests visible. `IRPType`'s four getters and `IRPModelElement`'s
`association_classes`, `references`, `guid`, and `binary_id` were fixed with JavaDoc-backed populated
fixtures. IRPClassifier's populated fixtures for `source_artifacts`, `sequence_diagrams`, and `links`
were verified live on 2026-11-26 via the documented inherited `add_new_aggr` factory, closing its three
getter blockers. `IRPModelElement.user_defined_meta_class` remains an open getter blocker until a
Windows + Rhapsody run settles its fixture.

The same pass replaced 21 `assert pkg.add_* (...) is not None` factory checks in `test_irp_package.py`
and the `add_package`/`add_component`/`add_profile` checks in `test_irp_project.py` with name-identity
assertions, and removed the remaining literal `"arg"` fixture prefixes from the integration tests.

Step 8 now also validates the machine-readable Getter fixture matrix at
`docs/reports/sync-todo/getter-matrix.md`: every interface section must exist, hold one row per owned
wrapper property, use a known assertion/status pair, and reference an integration test that still
exists. Regenerate a section with `verify_sync.py <INTERFACE> --write-getter-matrix`. The seed run
records 58 `OK`, 4 `WEAK`, and 99 `MISSING` rows; `MISSING` marks getters whose test is not
discoverable by the `test_<property>`/`test_get_<property>` convention (for example `ports` is covered
by `test_add_port_and_get_ports`) and must be pointed at the real test by hand.

### 2026-11-26 — Getter matrix and stub evidence completed

- Added the Getter fixture matrix sections for `IRPActor` (1 row, OK), `IRPStatechart` (5 rows, OK), and `IRPStereotype` (2 OK, `icon` MISSING) with `verify_sync.py <INTERFACE> --write-getter-matrix`.
- Added four `not-exposed` stub evidence rows (`IRPActor.addEventReceptionWithEvent`, `updateContainedDiagramsOnServer`; `IRPStatechart.addNewAcceptEventAction`, `addNewAcceptTimeEvent`) after confirming each member is absent from the catalog, listed in `documented_unavailable`, and asserted in both mirrored test layers.
- Recorded `IRPStereotype.icon` as a P0 blocker: no documented API attaches or edits a stereotype icon.
- Result: all 19 interfaces pass the default sweep, and `IRPActor`, `IRPStatechart`, `IRPStereotype` also pass `--strict-getters`.

### 2026-11-30 — Statemachine and requirements batch

- Synced `IRPStateVertex` and `IRPState` out of `irp_statemachine.py` into canonical `irp_state_vertex.py` and `irp_state.py` (legacy aggregate deleted), and `IRPAnnotation` out of `irp_requirements.py` into `irp_annotation.py`.
- All three rows are `⚠️ complete with deviation`: API sync complete and all getter rows `OK`, but the macOS run makes §5 collection-only (940 and 947 tests across the runs) rather than live-green.
- `IRPState` keeps the deprecated but catalog-exposed `createNestedStatechart` binding and records `createSubStatechart` as a `not-exposed` stub (catalog absent, listed in `documented_unavailable`).
- Result: `verify_sync.py --strict-getters` passes for all three interfaces; unit suite 2688 passed; skill harness 90 passed; ruff/black/mypy clean.

### 2026-11-30 — Support batch

- Synced `IRPInternalOEMPlugin` out of `irp_ide.py` into canonical `irp_internal_oem_plugin.py`; thirteen lowercase bindings migrated to the catalogued capital COM members, report now 0 actionable, unit coverage 100%.
- Row stays open at 7/8: no COM/Java accessor obtains a plugin instance, so §5 has no live fixture (P0 blocker unchanged).
- The other 18 open rows in `Group-support.md` already pass `verify_sync.py`; their only remaining step is §5, blocked on the same no-live-fixture constraints.

- Removed Python-only `IRPException` and `IRPExtensionPoint` wrappers (no JavaDoc page, no pywin32 catalog member); dropped their two tracked classifier rows.
- Audit after cleanup: all 126 canonical `IRP*` wrappers match both a JavaDoc interface and a pywin32 catalog entry.

## NotImplementedError stubs

Added 2026-11-25. `verify_sync.py` reads this table for every interface wrapper and fails Step 8 unless every
`NotImplementedError` stub has one row whose basis matches the committed COM evidence:

- `not-exposed` — the Java member is absent from `docs/reports/pywin32_authority.json` and listed
  in `documented_unavailable`; the stub raises before any COM dispatch (SKILL §4).
- `java-doc-unimplemented` — JavaDoc itself declares the member "Not implemented"; the catalog may
  expose a property, but the Java API forbids its use.
- `runtime-stub` — pywin32 exposes the member, the documented call is proven ineffective, and the
  user approved the deviation on the recorded date; the wrapper and test docstrings cite the
  JavaDoc member, the catalog entry, and the live evidence (SKILL §4/§5).

Each stub must also be asserted as `pytest.raises(NotImplementedError)` in both mirrored test
layers. A row whose member no longer raises is stale and fails Step 8.

| Interface | Python member | COM member | Basis | Evidence | Approved |
| --- | --- | --- | --- | --- | --- |
| IRPActor | `add_event_reception_with_event` | `addEventReceptionWithEvent` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `allow_rmm_remote_oslc_links_load` | `allowRmmRemoteOslcLinksLoad` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `apply_window_layout` | `applyWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `create_embedded_web_view_window` | `createEmbeddedWebViewWindow` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `create_progress_bar` | `createProgressBar` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `delete_window_layout` | `deleteWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `export_window_layout` | `exportWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `get_helper_status` | `getHelperStatus` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `set_helper_status` | `setHelperStatus` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `import_window_layout` | `importWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `is_valid_web_view` | `isValidWebView` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `get_progress_bar` | `getProgressBar` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `remove_progress_bar` | `removeProgressBar` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `rename_window_layout` | `renameWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `reset_window_layout` | `resetWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `save_check_model_result` | `saveCheckModelResult` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `save_window_layout` | `saveWindowLayout` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `get_web_view_url` | `getWebViewURL` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `set_web_view_url` | `setWebViewURL` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPApplication | `get_window_layout_list` | `getWindowLayoutList` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPActor | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPComponent | `get_path` | `getPath` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPComponent | `set_path` | `setPath` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPComponent | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPConfiguration | `get_path` | `getPath` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPConfiguration | `set_path` | `setPath` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPClass | `is_abstract` | `isAbstract` | not-exposed | The setter's `setIsAbstract` is absent from the catalog and listed in `documented_unavailable`; the `isAbstract` property accepts the write but never persists it (observed live). | — |
| IRPClass | `add_event_reception_with_event` | `addEventReceptionWithEvent` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPClass | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPCollection | `to_list` | `toList` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPActivityDiagram | `decompose_swimlane` | `decomposeSwimlane` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `create_diagram_view` | `createDiagramView` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `get_custom_views` | `getCustomViews` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `get_diagram_view_of` | `getDiagramViewOf` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `get_diagram_views` | `getDiagramViews` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `is_diagram_view` | `isDiagramView` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `rearrange_ports` | `rearrangePorts` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `set_custom_views` | `setCustomViews` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDiagram | `update_view_on_server` | `updateViewOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPModelElement | `constraints_by_him` | `constraintsByHim` | runtime-stub | Java API documents it as internal-only; the user's explicit decision on 2026-11-24 keeps the stub before COM dispatch. | 2026-11-24 |
| IRPModelElement | `hyper_links` | `hyperLinks` | runtime-stub | Live retrieval could not be established through the documented APIs; the user's explicit decision on 2026-11-24 keeps the stub before COM dispatch. | 2026-11-24 |
| IRPModelElement | `get_rmm_url` | `getRmmUrl` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPModelElement | `set_description_html` | `descriptionHTML` | java-doc-unimplemented | JavaDoc: "Not implemented - should not be used." | — |
| IRPOperation | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `add_instance_specification` | `addInstanceSpecification` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `get_root_instance_specifications` | `getRootInstanceSpecifications` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `login_to_remote_artifact_server` | `loginToRemoteArtifactServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `update_contained_matrices_on_server` | `updateContainedMatricesOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPackage | `update_contained_tables_on_server` | `updateContainedTablesOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPort | `get_contract` | `getContract` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPPort | `set_contract` | `setContract` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPProject | `enable_rhapsody_model_manager` | `enableRhapsodyModelManager` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPProject | `migrate_design_manager_links` | `migrateDesignManagerLinks` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPProject | `is_resolve_on_demand` | `isResolveOnDemand` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPProject | `set_global_configuration` | `setGlobalConfiguration` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPProject | `set_resolve_on_demand` | `setResolveOnDemand` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPState | `create_sub_statechart` | `createSubStatechart` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPState | `override_inheritance` | `overrideInheritance` | java-api-not-implemented | Live probe (2026-12-01): COM E_NOTIMPL on an inherited state and Java `RhapsodyRuntimeException: Not implemented` agree; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPState | `unoverride_inheritance` | `unoverrideInheritance` | java-api-not-implemented | Live probe (2026-12-01): COM E_NOTIMPL on an inherited state and Java `RhapsodyRuntimeException: Not implemented` agree; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPStatechart | `add_new_accept_event_action` | `addNewAcceptEventAction` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPStatechart | `add_new_accept_time_event` | `addNewAcceptTimeEvent` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPStatechart | `open_diagram_view` | `OpenDiagramView` | runtime-stub | The pywin32 catalog exposes `OpenDiagramView`, but the documented call is scoped to the Rhapsody-Eclipse host and is ineffective in standalone automation; the wrapper raises before COM dispatch (group row decision recorded 2026-11-29). | 2026-11-29 |
| IRPStatechart | `override_inheritance` | `overrideInheritance` | java-api-not-implemented | Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `overrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPStatechart | `unoverride_inheritance` | `unoverrideInheritance` | java-api-not-implemented | Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `unoverrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPTableView | `get_cell_elements` | `getCellElements` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `get_cell_string` | `getCellString` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `get_column_count` | `getColumnCount` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `get_row_count` | `getRowCount` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `get_use_owner_scope` | `getUseOwnerScope` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `set_use_owner_scope` | `setUseOwnerScope` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTableView | `update_view_on_server` | `updateViewOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPTransition | `override_inheritance` | `overrideInheritance` | java-api-not-implemented | Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `overrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPTransition | `unoverride_inheritance` | `unoverrideInheritance` | java-api-not-implemented | Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `unoverrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers. | — |
| IRPUnit | `get_unit_path` | `getUnitPath` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPUseCase | `add_event_reception_with_event` | `addEventReceptionWithEvent` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPUseCase | `set_is_behavior_overriden` | `isBehaviorOverriden` | runtime-stub | `setIsBehaviorOverriden` is absent from the catalog; the `isBehaviorOverriden` property is readable, but writes do not work for use cases (the IRPActor/IRPClass setters do); observed live; user approved on 2026-11-25. | 2026-11-25 |
| IRPUseCase | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPInstance | `get_all_nested_elements` | `getAllNestedElements` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPInstance | `update_contained_diagrams_on_server` | `updateContainedDiagramsOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPInstanceSpecification | `add_instance_slot` | `addInstanceSlot` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. Live probe: no pywin32 binding on package/object COM elements. | — |
| IRPInstanceSpecification | `is_root_instance_specification` | `isRootInstanceSpecification` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. Live probe: no pywin32 binding on object COM elements. | — |
| IRPDependency | `is_need_to_migrate` | `isNeedToMigrate` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPDependency | `set_link_type` | `setLinkType` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPMatrixView | `get_cell_elements` | `getCellElements` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPMatrixView | `get_cell_string` | `getCellString` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPMatrixView | `get_column_count` | `getColumnCount` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPMatrixView | `get_row_count` | `getRowCount` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |
| IRPMatrixView | `update_view_on_server` | `updateViewOnServer` | not-exposed | Absent from the catalog; listed in `documented_unavailable`. | — |

`IRPCollection.add_graphical_item` had a `not-exposed` row here until 2026-11-25, when a live
probe proved the pywin32 `addGraphicalElementItem` alias works with a real `IRPGraphElement`
(SWR_ELEM_00036). The wrapper now forwards to that member, so the stub row was removed; a row
for a member that no longer raises `NotImplementedError` fails Step 8 as stale.
## RhapsodyDeprecatedException stubs

Added 2026-12-04. For catalog-exposed members the Rhapsody Java API hard-rejects with
`RhapsodyRuntimeException: Rhapsody deprecated API` (feature removed from Rhapsody — Design
Manager, release 8.4), the wrapper raises `RhapsodyDeprecatedException` before any COM dispatch.
`verify_sync.py` reads this table for every interface wrapper and fails Step 8 unless every such
stub has one row with basis `java-api-deprecated`, a probe date, and `pytest.raises(RhapsodyDeprecatedException)`
assertions in both mirrored test layers.

| Interface | Python member | COM member | Basis | Evidence | Approved |
| --- | --- | --- | --- | --- | --- |
| IRPApplication | `connect_to_imported_model` | `connectToImportedModel` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `create_domain_from_profile` | `createDomainFromProfile` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `get_dm_bool_property` | `getDMBoolProperty` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `set_dm_bool_property` | `setDMBoolProperty` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `get_dm_model_workspace_folder` | `getDMModelWorkspaceFolder` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `get_dm_property` | `getDMProperty` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `d_m_refresh_recursive` | `dMRefreshRecursive` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `d_m_sync_and_refresh` | `dMSyncAndRefresh` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `insert_project_from_design_manager` | `insertProjectFromDesignManager` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `new_project_on_design_manager` | `newProjectOnDesignManager` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `open_project_from_design_manager` | `openProjectFromDesignManager` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPApplication | `open_project_from_design_manager_after_login` | `openProjectFromDesignManagerAfterLogin` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPProject | `move_to_design_manager` | `moveToDesignManager` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |
| IRPProject | `move_to_design_manager_after_login` | `moveToDesignManagerAfterLogin` | java-api-deprecated | Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4. | 2026-12-04 |

## Deprecated members (2026-12-03)

JavaDoc deprecation is checked from `docs/java_api/deprecated-list.html` and each
interface's own `Deprecated` tag. The disposition is evidence-based, not automatic:

| Situation | Disposition |
| --- | --- |
| Deprecated, pywin32 member callable | Raise `RhapsodyDeprecatedException` before dispatch (user decision 2026-12-04); never emit `DeprecationWarning`. The message names the JavaDoc replacement. |
| Deprecated, absent from pywin32, documented replacement exists | Remove the Python method and record the removal here (user decision 2026-12-03). |
| Deprecated, Java API reports `Not implemented` | `NotImplementedError` stub with catalog/report/ledger evidence. |
| Deprecated feature, catalog exposes the member, Java API returns exact `Rhapsody deprecated API` | Raise `RhapsodyDeprecatedException` before dispatch under `java-api-deprecated`, with a dated probe ledger row and unit/integration assertions. |

Live-confirmed callable deprecated members that now raise `RhapsodyDeprecatedException` and have passing integration tests: `IRPHyperLink.get_display_option` (generic `addNewAggr` HyperLink fixture) and `IRPState.create_nested_statechart` (real state in a class-owned statechart).

Fifteen Design Manager methods raise `RhapsodyDeprecatedException` before any COM dispatch since 2026-12-04 (see the dedicated stub table above): `IRPApplication` — `connect_to_imported_model`, `create_domain_from_profile`, `get_dm_bool_property`, `set_dm_bool_property`, `get_dm_model_workspace_folder`, `get_dm_property`, `set_dm_property`, `d_m_refresh_recursive`, `d_m_sync_and_refresh`, `insert_project_from_design_manager`, `new_project_on_design_manager`, `open_project_from_design_manager`, `open_project_from_design_manager_after_login`; `IRPProject` — `move_to_design_manager`, `move_to_design_manager_after_login`. A method-by-method Java probe on a disposable Rhapsody 10.0.3 project returned the exact `RhapsodyRuntimeException: Rhapsody deprecated API` message for fourteen of them. `set_dm_property` joined them on 2026-12-04 by user decision: all deprecated members must raise `RhapsodyDeprecatedException` rather than warn. Its own probe returned `RhapsodyRuntimeException: Unspecified error`, so the promotion is a consistency decision, not a live-confirmed rejection. The `login_to_design_manager_*` trio carries no JavaDoc `Deprecated` tag and likewise keeps its binding; `update_rmm_data_to_new_version` is COM-only and absent from the Java facade.

### Removed deprecated members

| Interface | Java member | Removed Python member | Replacement | Reason |
| --- | --- | --- | --- | --- |
| IRPModelElement | `getStereotype` | `get_stereotype` | `get_stereotypes` | Deprecated in JavaDoc ("multiple stereotypes"), absent from pywin32; user-approved removal 2026-12-03. |
| IRPModelElement | `setStereotype` | `set_stereotype` | `add_stereotype` / `add_specific_stereotype` / `remove_stereotype` | Same evidence as above; user-approved removal 2026-12-03. |

## P0 integration-test blockers (2026-11-24)

These rows track unresolved live behavior, not a claim that the wrapper binding is incorrect. Under
SKILL §5, a class may be marked **complete with deviation** only when every non-skipped target
integration test passes and each remaining skip has exact user approval, live evidence, a reason,
and a row here. That status does not verify skipped behavior or close its tracking issue. Unapproved
skips, unskipped failures, or failed quality gates keep the class open; the P0 row and issue remain
open until the live behavior is resolved.

| Interface | Member(s) | Blocker |
| --- | --- | --- |
| IRPProject | `find_element_by_file_name`, `locate_in_ide`, `apply_roundtrip_diff_merge`, `get_roundtrip_shadow_model`, `clean_unresolved_elements` | Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup). |
| IRPProject | `close_csv_file`, `reload_csv_file`, `find_elements_with_oslc_link`, `add_spell_checker_result`, `get_requirements_by_id`, `get_new_progress_bar` | Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result. |
| IRPProject | `import_package_from_rose`, `import_project_from_rose` | External Rose fixture required; JavaDoc marks both unsupported since Rhapsody 8.1.4. |
| IRPPackage | `get_remote_requirements_populate_mode` | A local live probe set the documented mode to `"None"` but the getter returned `""`; a valid populated value requires a Design Manager/remote requirements server. |
| IRPClass | `add_link`, `add_link_to_part_via_port` | Needs a real `IRPInstance` part and structure-diagram endpoints; class-as-part fixtures only produced exceptions. |
| IRPFlow | `end1_port`, `end1_sys_ml_port`, `end2_port`, `end2_sys_ml_port`; `set_end1_via_port`, `set_end1_via_sys_ml_port`, `set_end2_via_port`, `set_end2_via_sys_ml_port` | User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interface`), and adding a provided interface still leaves the object/port pair incompatible. Getters remain `None`; tracked in issue #202. |
| IRPFlowchart | `add_activity_parameter` | User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): `addActivityParameter(name)` returns `None` also through the Java API, and the flowchart diagram's element count stays at 0 after two calls — no pin is created despite an operation argument, `setItsOwner`, and an open diagram. Tracked in issue #202. |
| IRPStatechart | `add_new_edge_by_type` | User-approved live skip (2026-11-29): `AddNewEdgeByType` returns COM `-2147221498` for a real-node `anchor` test; probes found the same for all four JavaDoc metaTypes. Binding matches the catalog; tracked in issue #202. `open_diagram_view` is not a live blocker: JavaDoc scopes it to internal Rhapsody-Eclipse use and the standalone wrapper raises `NotImplementedError` before COM dispatch. |
| IRPTableLayout | `column_implementation_cell_type`, `column_implementation_allow_new`, `column_implementation_allow_select`, `column_implementation_display_property`, `column_implementation_getter_code`, `column_implementation_setter_code`, `column_implementation_imports`, `column_implementation_picker_code` | User-approved live skips (2026-11-30): `SetColumnImplementationCellType` faults with COM `E_FAIL` for the JavaDoc-documented value `"Model element"`; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. All eight implementation members share this precondition. Exact catalog bindings retained; tracked in issue #202. |
| IRPGraphElement | `remove_property` | User-approved live skip, re-probed 2026-12-04 with COM + Java: `addProperty`/`setPropertyValue`/`getPropertyValue` succeed when the key follows the JavaDoc `MetaClass.Subject.Name` format, so those three tests are now live-verified and unskipped. `removeProperty` itself succeeds, but the following `getPropertyValue` faults with COM `0x80040003` (Java: `Property ... does not exist for this object`), so the post-remove assertion cannot be expressed under SKILL §5's ban on `pytest.raises`. Exact catalog binding retained; tracked in issue #202. |
| IRPLink | `end1_name`, `end1_multiplicity`, `end2_name`, `end2_multiplicity` | User-approved live skips (2026-11-30): all four setter properties fault with COM `E_FAIL` on authentic link fixtures; the Java API probe reproduces. Exact catalog bindings retained; tracked in issue #202. |
| IRPMatrixView | `get_from_scope`, `set_from_scope`, `get_to_scope`, `set_to_scope` | User-approved live skips (2026-11-30): all four scope members fault with COM `E_FAIL` even after a `MatrixLayout` is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202. |
| IRPGraphEdge | `embed_flow` | User-approved live skip (2026-11-30): `embedFlow` faults with COM `E_FAIL` for a pre-built `IRPFlow` while `embedNewFlow` works; the Java API probe reproduces. Exact catalog binding retained; tracked in issue #202. |
| IRPGraphicalProperty | `interface_name` | User-approved live skip (2026-11-30): the live `IRPGraphicalProperty` dispatch exposes no `interfaceName` attribute (COM `AttributeError`), and `addProperty` rejects every property type (COM + Java probes agree), so no custom property supplies this member. `key` and `value` are live-verified through a built-in property. Exact catalog binding retained; tracked in issue #202. |
| IRPMessage | `condition`, `duration_constraint`, `duration_observation`, `formal_type`, `invariant`, `time_constraint`, `time_observation`, `timer_value`, `set_formal_interface_item` | User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202. |
| IRPTransition | `override_inheritance`, `unoverride_inheritance`, `reset_label_inheritance` | User-approved live skips (2026-11-30): all three inheritance methods fault with COM `E_UNEXPECTED` on a real transition; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202. |
| IRPInteractionOperand | `contained_messages`, `interaction_constraint` | User-approved live skips (2026-11-30): a fresh interaction operator has zero operands and no documented COM or Java API creates one programmatically (COM + Java probes agree), so no operand fixture exists for these two cases. Exact catalog bindings retained; tracked in issue #202. |
| IRPSearchQuery | `search_scope_object` | 2026-11-30 live probe: the deprecated scope-object property rejects an `IRPModelElement` with `TypeError` and both int/str with COM `Type mismatch`; no value type is accepted. The exact catalog property binding is retained; no populated live fixture exists, so the getter matrix row stays MISSING. |
| IRPFile | `files` | 2026-11-30 live probe: a fresh component file exposes an empty `files` collection and no documented API nests a file inside another file (`IRPComponent.addFile` attaches files to a component, not to `IRPFile`). The exact catalog property binding is retained; the getter matrix row stays MISSING. |
| IRPInternalOEMPlugin | all 14 methods | 2026-11-30: no COM or Java API obtains an `IRPInternalOEMPlugin` instance (no accessor on `IRPApplication`, no factory), so no live fixture exists for any of its methods. Class left open pending a plugin fixture; no integration coverage claimed. |
| IRPDiagSynthAPI | `interface_name`, `add_instance`, `add_synth_sd_to_model2`, `create_sd2`, `receive_message`, `remove_synth_sd_to_model2`, `s_d_add_condition_mark`, `send_message` | 2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed. |
| IRPPlugInWindow | `set_docking`, `set_pos_string` | 2026-11-30 live: both setters execute without error but the getters keep their server-managed values (`-1` and `DM-1;X..;Y..;W..;H..;`). Exact catalog bindings retained; live tests assert the observed contracts. |
| IRPowPaneMgr | `interface_name`, `add_tab_notify`, `close_tab_notify`, `get_ow_list_listener`, `get_ow_text_listener` | 2026-11-30: `IRPApplication.getOWPaneMgr(clientID)` is documented "For internal use only" and faults with COM `E_FAIL` for every probed client ID. No live fixture exists; no integration coverage claimed. |
| IRPowTextListener | `interface_name`, `dbl_click_notify`, `set_obj_id` | 2026-11-30: the only accessor is `IRPowPaneMgr.getOWTextListener()`, and `IRPApplication.getOWPaneMgr()` faults for every probed client ID. No live fixture exists; no integration coverage claimed. |
| IRPowListListener | `interface_name`, `dbl_click_notify`, `set_obj_id` | 2026-11-30: the only accessor is `IRPowPaneMgr.getOWListListener()`, and `IRPApplication.getOWPaneMgr()` faults for every probed client ID. No live fixture exists; no integration coverage claimed. |
| IRPExternalIDERegistry | `interface_name`, `progress_task_asynch_callback`, `progress_task_asynch_eliminate`, `send_ide_text_message` | 2026-11-30: `IRPApplication.getExternalIDERegistry(clientID)` returns a wrapper with a null COM object for every probed client ID. No live fixture exists; no integration coverage claimed. |
| IRPSearchResult | `interface_name`, `matched_field`, `matched_fields`, `matched_object`, `name` | 2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed. |
| IRPRhapsodyServer | `interface_name`, `get_application`, `get_hidden_application`, `get_uninitialized_application`, `initialize_application` | 2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed. |
| IRPBaseExternalCodeGeneratorTool | all 3 methods | 2026-11-30: abstract base only reachable through external code-generator tools not registered on this build. No live fixture exists; no integration coverage claimed. |
| IRPControlledFile | `full_path_file_name`, `open`, `set_target` | 2026-11-30: no COM or Java API obtains a controlled-file instance. No live fixture exists; no integration coverage claimed. |
| IRPExternalRoundtripInvoker | `interface_name` | 2026-11-30: no COM or Java API obtains an invoker instance. No live fixture exists; no integration coverage claimed. |
| IRPASCIIFile | `interface_name`, `close`, `open`, `write` | 2026-11-30: no COM or Java API obtains an ASCII-file instance. No live fixture exists; no integration coverage claimed. |
| IRPCodeGenerator | `interface_name`, `get_code_annotations`, `get_generated_file_names` | 2026-11-30: no COM or Java API obtains a code-generator instance. No live fixture exists; no integration coverage claimed. |
| IRPAXViewCtrl | `interface_name`, `do_command`, `execute_command` | 2026-11-30: no COM or Java API obtains an AX view controller. No live fixture exists; no integration coverage claimed. |
| IRPRoundTrip | `interface_name`, `roundtrip_file` | 2026-11-30: no COM or Java API obtains a round-trip instance. No live fixture exists; no integration coverage claimed. |
| IRPExternalCodeGeneratorInvoker | `interface_name`, `notify_generation_done` | 2026-11-30: abstract invoker is not registered on this build. No live fixture exists; no integration coverage claimed. |
| IRPJavaPlugins | `interface_name` | 2026-11-30: no COM or Java API obtains a Java-plugins instance. No live fixture exists; no integration coverage claimed. |
| IRPIntegrator | `interface_name` | 2026-11-30: no COM or Java API obtains an integrator instance. No live fixture exists; no integration coverage claimed. |
| IRPProgressBar | `interface_name`, `reset`, `tick` | 2026-11-30: `IRPProject.getNewProgressBar()` faults with COM `E_FAIL` on this build, so no live progress bar can be created. No integration coverage claimed. |
| IRPInstance | `add_relation_to_the_whole`, `instantiated_by` | Previously user-approved live skips, re-probed 2026-11-29: `addRelationToTheWhole(name)` returns `None` even for a part object linked through a Composition association to a whole object (the part's incoming link is verified). Setting `instantiatedBy` to a same-class `void()` constructor succeeds without exception but getter readback remains `None`. Both remain unresolved and tracked in issue #202. |
| IRPRelation | `object_as_object_type` | No documented fixture creates a relation whose end is an object type: `IRPClassifier.addRelationTo` requires `IRPClassifier` endpoints, and a live class-to-class association returns `None` from `ObjectAsObjectType`. The exact catalog property binding is retained; the populated getter remains unresolved. |
| IRPSendAction | `invoked_operation` | User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): with a real `EventState` send action, event, object target, and class-owned operation, the Java `setInvokedOperation` call succeeds but `getInvokedOperation` still returns `None`. The exact property binding is retained; tracked in issue #202. |
| IRPSwimlane | `contents` | User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): the Java `setItsSwimlane` / `getItsSwimlane` round-trip succeeds on a real root-state connector, but `lane.getContents().getCount()` remains 0. The populated getter remains unresolved and tracked in issue #202. |
| IRPModelElement | `user_defined_meta_class` (`getUserDefinedMetaClass`) | JavaDoc defines the result as the New Term name, but the COM surface exposes no API to define a New Term, so only the default value's type is observable; evidence: `tests/integration/models/com/telelogic/rhapsody/core/test_irp_model_element.py::test_get_user_defined_meta_class`. |
| IRPModelElement | `constraints_by_him`, `hyper_links` | User-approved runtime stubs (2026-11-24, `runtime-stub` rows in the NotImplementedError evidence ledger); retrieval fixtures could not be built live. |
| IRPUnit | `copy_to_another_project`, `move_to_another_project_leave_a_reference`, `reference_to_another_project`, `set_unit_path` | Requires a second saved project/unit file and mutates the shared project. |
| IRPUseCase | `entry_points` | No documented add API in the COM surface; only an empty-state result is observable. |
| IRPStereotype | `icon` | No documented API attaches or edits a stereotype icon; the getter returns the image path declared by the stereotype definition file, so no populated live fixture exists. |
| IRPProject | `get_code_generated_files` | Requires a real code-generation run; no safe fixture in the shared project. |
| IRPProject | `get_remote_resource_packages`, `is_actively_managed` | Require a remote resource/management server. |
| IRPProject | `active_component`, `active_configuration`, `set_active_component`, `set_active_configuration` | The wrapper now follows pywin32's string setter signatures. This Rhapsody build still faults on getter/setter calls (HRESULT `0x80040005`/`0x80040006`) even with valid names; no successful live value or safe round-trip is available. |
| IRPProject | `cg_simplified_model_package` | The live project returns `None`; JavaDoc and COM expose no setter/factory to establish a populated simplified-model package. Keep the empty-state case weak and the getter row open. |
| IRPApplication | `add_profile_to_model` | Needs a real installed profile name on Windows; `"0"` is an unverified profile index and the model-level addition has no cleanup API. Evidence: `tests/integration/models/com/telelogic/rhapsody/core/test_irp_application.py::test_add_profile_to_model`. |
| IRPProject | `is_modified_recursive` | Needs a controlled modify/save transition on the session-shared project. |
| IRPApplication | `set_dm_property` | Now raises `RhapsodyDeprecatedException` before dispatch (user decision 2026-12-04): all deprecated members must fail consistently. The Java API probe returned `RhapsodyRuntimeException: Unspecified error`, not the exact `Rhapsody deprecated API` message, so the promotion is a consistency decision rather than a live-confirmed rejection; the catalogued `setDMProperty` binding is retained in the Java/COM report only. Integration stub test added. |
| IRPClass | `is_abstract`, `is_active`, `is_behavior_overriden` | Documented pywin32 aliases; getters are readable but no populated live fixture exists (setters are read-only or JavaDoc-unimplemented). |
| IRPGeneralization | `extension_point` | JavaDoc and COM both type the member as `String`; a fresh generalization reads `""`, and Rhapsody 10.03 rejects every string write with COM error `-2147221494`. The exact catalog property binding is retained; no populated value is obtainable, so the getter matrix row stays MISSING. |
| IRPAssociationRole | `role_type`, `get_classifier_roles`, `get_formal_relations` | User-approved live skips (2026-11-29): no COM or JavaDoc API creates an authentic `AssociationRole` element — `changeTo("AssociationRole")` fails with `-2147221494` for both Class and Object elements, and explicitly wrapping a real association faults with `-2147352573` (Member not found) for all three members. JavaDoc marks `getRoleType` "For internal use only". Exact catalog bindings are retained; tracked in issue #202. |
| IRPHyperLink | `url`, `target`, `set_display_option` | User-approved live skips (2026-11-29): no documented live API creates a `HyperLink` element — `setDescriptionAndHyperlinks` rejects the available collection/RTF combinations with `-2147024809`, `setDescriptionHTML` is a JavaDoc "Not implemented" stub, and the COM catalog exposes no hyperlink factory. Exact catalog bindings are retained; tracked in issue #202. `get_display_option` now raises `RhapsodyDeprecatedException` before dispatch and has an integration stub test. |
| IRPPort | `provided_interfaces`, `required_interfaces`, `add_provided_interface`, `remove_provided_interface`, `add_required_interface`, `remove_required_interface` | The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fixture populates the collections; tracked in requirement SWR_ELEM_00027 and issue #202. |
| IRPComponent | `panel_diagrams` | No documented API attaches a panel diagram to a component; only the empty collection is observable. |
| IRPGraphNode | `panel_widget_instance_path` | No documented API creates a panel-widget graph node, so the instance path cannot be populated; only the empty path on a regular class node is observable. |
| IRPPin | `is_parameter`, `pin_direction`, `pin_type` | No documented API creates a `Pin`: the documented `IRPFlowchart.addActivityParameter` factory returns `None` (same root cause as the existing IRPFlowchart blocker), so no live pin exists to read or write; the exact catalog property bindings are retained. |
| IRPComponent | `variation_points` | No documented API creates a variation point on a component; only the empty collection is observable. |
| IRPComponent | `add_scope_element_without_aggregates` | 2026-11-30 live probe: the catalog call returns void but does not change `getScopeElements()` (COM 0 -> 0, Java API 0 -> 0), while `addScopeElement` populates it. Server-side no-op, not a binding defect; exact catalog binding retained and tracked in issue #202. |
| IRPCollaboration | `activation_condition` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `activation_mode` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `associations` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `classifier` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `execution_occurrences` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `message_points` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPCollaboration | `mode` | No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable. |
| IRPConfiguration | `additional_sources` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `build_set` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `compiler_switches` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `generate_code_for_actors` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `include_path` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `initialization_code` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `instrumentation_type` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `libraries` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `link_switches` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `scope_type` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `standard_headers` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `statechart_implementation` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `time_model` | No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable. |
| IRPConfiguration | `add_to_instrumentation_scope` | 2026-11-30 live probe: the catalog call returns void but does not change `getInstrumentationScope()` (COM 0 -> 0, Java API 0 -> 0), while `addPackageToInstrumentationScope` populates it. Server-side no-op, not a binding defect; exact catalog binding retained and tracked in issue #202. |
| IRPProject | `nodes` | `nodes` is inherited from `IRPPackage`; the project root rejects both `addNode(name)` and `addNewAggr("Node", name)`, and a nested-package node is not returned by `project.nodes`. No populated project-root fixture is available. |
| IRPUseCase | `is_behavior_overriden` | Runtime stub (user approved 2026-11-25): setter faults live; see the NotImplementedError evidence ledger. |
| IRPClassifierRole | `referenced_sequence_diagram` | JavaDoc exposes the getter/setter pair, but a real sequence diagram cannot be attached to a classifier role in the live project; only the documented empty state (`None`) is observable. The test `test_referenced_sequence_diagram_unset_returns_none` asserts that empty state; the exact COM binding is retained and the populated getter remains unresolved, tracked in issue #202. |
| IRPTemplateParameter | `parameter_kind` setter | User-approved live skip (2026-11-30): the exact pywin32 `parameterKind` property setter accepts a value but leaves the getter unchanged on this build (probed class/type/value/instance/Class/Type/Value/model); the getter is live-verified via `setClassType()` and the setter is unit-covered. Exact catalog binding retained; tracked in issue #202. |
## Evidence notes

**Fresh live evidence (2026-11-25, hidden-UI Rhapsody):** three of the original four WEAK getter
rows were closed by attaching children with the documented generic factory
`IRPModelElement.add_new_aggr` directly on the classifier — `add_new_aggr("File")`,
`add_new_aggr("SequenceDiagram")` and `add_new_aggr("Link")` each produce a child that the
corresponding `source_artifacts` / `sequence_diagrams` / `links` getter returns by identity
(`test_source_artifacts`,
`test_sequence_diagrams`,
`test_links`). Earlier probes of the specialized factories
(`addLink`, `add_sequence_diagram`) failed, but the generic factory is sufficient. The remaining
`IRPModelElement.userDefinedMetaClass` row stays a blocker: it returns the default `"Class"` and the
surface has no New Term factory (`getNewTermStereotype` only reads a stereotype); its empty-state
test is an additional case, not completion evidence.

**D2 signature cases (2026-11-25, approved case-by-case):** `IRPProject.find_element_by_binary_id`
now takes `bytes` (live COM requires a VT_UI1 SAFEARRAY and finds the real element);
`default_directory_scheme` now reads/writes `str` (live values `"Flat"`/`"Nested"`);
`check_events_base_ids_solve_collisions` now calls the exact catalog spelling
`checkEventsBaseIdsSolveCollisions` and returns `None` (the earlier probe used the wrong
capitalisation, `IDs` instead of `Ids`). All three have fake-COM unit tests and live identity/value
assertions, so their blocker rows are closed. `IRPUseCase.find_entry_point` /
`find_extension_point` already take `IRPGeneralization` (the old note was stale); no live factory
returns a generalization, so the rows stay blockers with corrected evidence. `IRPOperation.flowchart`
already has an `IRPFlowchart` setter and writing a real flowchart object succeeds live, so that
blocker row is closed.
