# Wrapper Type-Annotation Verification Implementation Plan

**Goal:** Extend the rhapsody-sync Step 8 gate (`verify_sync.py`) with machine verification of wrapper **type annotations** — method parameter types, return types, and property types — checked against both evidence sources: the JavaDoc signatures (`docs/java_api/**/<INTERFACE>.html` `<PRE>` blocks) and the pywin32 authority catalog (`docs/reports/pywin32_authority.json` `signatures` section, the "pywin32 COM type"). Fix every finding in the existing tree in the same change; the skill documents the rule (SKILL.md 0.4.0 → 0.5.0).

**Architecture:** New `verify_wrapper_annotations(root, interface, wrapper_source)` in `.agents/skills/rhapsody-sync/scripts/sync_tools.py`, wired into `verify_sync_artifacts` beside `verify_wrapper_bindings`. AST-based, py3.8-safe (no `ast.unparse`). Skill edit tested machine-gate-style in-session (no subagents, per standing preference).

**Tech Stack:** stdlib `ast`/`re`/`html`/`json`, pytest (skill test suite `.agents/skills/rhapsody-sync/tests/test_sync_tools.py`), JavaDoc HTML parsing, pywin32 catalog JSON.

## Global Constraints

- Follows the existing sync law: JavaDoc is authoritative for the Python-facing contract; pywin32/COM is authoritative for the COM call shape; the catalog arbitrates conflicts.
- No `Any` annotations; ruff/black/mypy/unit gates must stay green; `scripts/ci-local.sh` before any push.
- Branch: `feature/annotation-type-verification` (created).
- Findings on already-synced wrappers are **fixed in this change** (user decision: "fix everything now").

## Checker rules (machine-enforced, all fail Step 8)

1. `MISSING_ANNOTATION` — every own public member (method, `@property` getter/setter) carries a return annotation and fully annotated parameters. Presence is absolute; not waivable.
2. `RETURN_TYPE_MISMATCH` / `PARAMETER_TYPE_MISMATCH` — annotations must conform to the JavaDoc signature via the Java→Python mapping (`String`→`str`, `int`/`long`→`int`, `boolean`→`bool`, `double`/`float`→`float`, `void`→`None`, `IRP*`→same-named wrapper, `Enumeration`→`IRPCollection`; unknown Java types → no opinion; `Optional[X]`/`X | None` conforms to JavaDoc `X`). Overloads accumulate — an annotation conforming to **any** declared overload conforms.
3. `PARAMETER_COUNT_MISMATCH` — stub or JavaDoc-only member arity must match JavaDoc; for catalog-bound members the pywin32 signature stays authoritative (count not re-judged).
4. `COM_PARAMETER_TYPE_MISMATCH` — parameter annotations must agree with the catalog's recorded COM parameter types; numeric/bool variants mutually convertible (validator precedent `_NUMERIC_VARIANTS`).
5. Property evidence: getter → JavaDoc `getX()` or bare-name accessor; setter → `setX()` only (bare name would resolve to the getter's signature).
6. `NotImplementedError` stubs are checked like any member via their docstring `Reference:` line — machine-enforces "stub must preserve the Java method signature".

### Conformance allowances (principled, not waivers)

- **Body-conversion contracts**: a member whose body converts the COM result (`return bool(self.get_com_property(...))` etc.) defines the Python-facing type; the annotation must match the conversion. Param-side `1 if x else 0` / `int(x)` conversions likewise define what callers pass (actor setter pattern, AGENTS.md-documented).
- **Covariant returns**: a wrapper annotation naming a registered project subclass of the JavaDoc type conforms (`RhapsodyApplication` ⊂ `IRPApplication`), via the `src/rhapsody_cli` class base index.
- **COM-authoritative params**: when the catalog records a primitive (`str`/`int`/`bool`/`float`) where JavaDoc declares an object type (e.g. `setActiveConfiguration(java.lang.String)` in pywin32 vs `IRPConfiguration` in JavaDoc), COM wins. A catalog slot recorded as `object` (VT_BYREF, e.g. `IRPCollection.setString`) is outside the JavaDoc type system entirely — no JavaDoc judgment.

### Waiver ledger

`docs/reports/sync-todo/annotation-waivers.md` — one `## <INTERFACE>` section per wrapper, rows `| Member | Code | Evidence |`; a waiver suppresses exactly that (member, code) finding. Missing ledger = no waivers. Reviewed, evidence-required deviations only.

## Sweep dispositions (93 raw findings → 31 after checker upgrades → 0; +5 on `IRPUnit` found by the 2026-12-06 review)

**Fixed in wrappers (annotations tightened / bodies corrected):**

- `IRPPackage`: `add_panel_diagram`→`IRPPanelDiagram`, `add_event`/`find_event`/`delete_event`→`IRPEvent`, `add_node`/`find_node`→`IRPNode`, `add_module`→`IRPModule`, `add_type`/`find_type`/`delete_type`→`IRPType`, `delete_class`→`IRPClass`, `delete_actor`→`IRPActor`, `delete_use_case`→`IRPUseCase`, `delete_global_function`→`IRPOperation`, `find_global_object`/`delete_global_object`→`IRPRelation` (JavaDoc authority; stale `IRPGlobalObject` Reference lines corrected), `add_global_variable`/`find_global_variable`/`delete_global_variable`→`IRPAttribute`, `re_calculate_events_base_id` now returns `int`.
- `IRPClass`: `add_link`/`add_link_to_part_via_port` params→`IRPInstance`/`IRPRelation`/`IRPPort`; `is_abstract` setter `bool`→`int` (JavaDoc `setIsAbstract(int)`).
- `IRPPort`: `port_contract` setter + 4 provided/required-interface params→`IRPClass`.
- `IRPProject`: `delete_component`→`IRPComponent`, `add_profile`→`IRPProfile`, `highlight_from_code` now returns the wrapped `IRPModelElement`, custom-view params→`IRPPackage`, `apply_roundtrip_diff_merge`→`IRPProject`, `get_roundtrip_shadow_model`→`IRPProject | None`, `remove` now returns `int`, `set_object_explicit`/`set_object_implicit`→`IRPInstance`.
- `IRPApplication`: `compare_sequence_diagram` params→`IRPSequenceDiagram`, `create_domain_from_profile`→`IRPProfile`, `open_diagram_view` param→`IRPDiagram`, `get_the_code_generator_interface`→`IRPCodeGenerator`, `get_the_external_code_generator_invoker`→`IRPExternalCodeGeneratorInvoker`, `get_the_integrator_interface`→`IRPIntegrator`, `get_the_java_plugins_interface`→`IRPJavaPlugins`, `get_the_roundtrip_interface`→`IRPRoundTrip` — the five `get_the_*` members previously leaked raw COM dispatches; now wrapped + cast per §5's return-conversion rule.
- `IRPRhapsodyServer.initialize_application` / `IRPInternalOEMPlugin.rhp_plugin_set_application`: param widened to `IRPApplication` (bodies only use `._com`; JavaDoc-conformant).
- `IRPUnit` (skipped by the first sweep's hand-written enumeration; found in the 2026-12-06 review): `copy_to_another_project` / `move_to_another_project_leave_a_reference` / `reference_to_another_project` → `IRPUnit`; `load` → `IRPUnit | None` (JavaDoc declares `IRPUnit`, and live COM has returned `None` for an already-loaded unit — the old non-optional `IRPModelElement` was already untrue). `set_read_only(read_only: bool)` is unchanged: its `1 if read_only else 0` sits inside the `call_com` lambda, which the checker now honours.

**Waived (documented deliberate deviations, ledger rows with evidence):**

- `IRPApplication.create_new_project` → `IRPProject | None` vs JavaDoc `void` — documented Python improvement (returns the created project).
- `IRPProject.import_package_from_rose` → `IRPPackage` vs JavaDoc `void` — documented Python improvement.
- `IRPAssociationRole.role_type` → `IRPClassifier` vs JavaDoc `String` — COM property returns an element; body wraps it.
- `IRPHyperLink.get_display_option` / `set_display_option` count vs JavaDoc 2-param accessor — COM exposes `displayOption` property-shaped; the shape gate mandates `@property`.
- `IRPApplication.open_active_x_view` / `open_diagram_view` / `get_plug_in_window` → `object` vs `IRPAXViewCtrl`/`IRPPlugInWindow` — no Python wrapper exists for those types yet; wrapper creation is its own future sync run.

## Tasks

- [x] RED baseline: defect fixture (`/tmp/annot-baseline/repo`) passes the current gate — documented (exit 0 with wrong return, missing param annotation, wrong COM param type).
- [x] RED: 13 failing tests for the annotation check in `test_sync_tools.py`.
- [x] GREEN: `verify_wrapper_annotations` implemented + wired into `verify_sync_artifacts`; defect fixture now fails with the three seeded codes.
- [x] Checker upgrades (TDD): body-conversion contracts, covariant returns, COM-authoritative params, VT_BYREF `object` slots, overload-aware JavaDoc parsing, waiver ledger — 110 skill tests green.
- [x] Sweep fixes: IRPPackage, IRPClass, IRPPort, IRPProject, IRPApplication (5 `get_the_*` wraps), IRPRhapsodyServer, IRPInternalOEMPlugin.
- [x] Write `docs/reports/sync-todo/annotation-waivers.md` with the eight waiver rows + evidence (all eight verified live in the review: each suppresses exactly one finding).
- [x] Update SKILL.md §3/§8 for the new semantics (conversion contracts, covariance, COM-authoritative params/overloads, waiver ledger) + red-flags row; keep skill-text test green.
- [x] Unit-test call-site updates for tightened params (mypy full-tree gate): cast fakes at call sites that now pass `IRPModelElement` where specific types are declared.
- [x] Full verification: sweep reports 0 findings, skill suite green, unit suite green, `ruff`/`black` clean on touched files, `scripts/ci-local.sh` before push.
- [x] Review pass (2026-12-06): fix the `IRPUnit` findings the first sweep skipped and the checker defects it exposed (R1–R7 below).

## Review pass (2026-12-06)

The committed state (`b90f1de9`) claimed a 0-finding sweep, but the sweep had been an uncommitted `/tmp` script whose enumeration skipped `IRPUnit`: `verify_sync.py IRPUnit` failed with 5 findings where `main` passed. Review findings and their fixes:

| # | Finding | Severity | Fix |
| - | --- | --- | --- |
| R1 | `IRPUnit` carried 5 annotation findings (4 too-wide returns, 1 false positive); Step 8 regressed from exit 0 on `main` to exit 1. | High | Annotations fixed (see Sweep dispositions); unit tests assert `IRPUnit`; integration `load()` assertion tightened to `IRPUnit`. |
| R2 | `_param_conversions` only inspected the direct arguments of `set_com_property`, so a `1 if x else 0` inside `call_com(lambda: ...)` was invisible — the allowance the plan describes did not hold for method-shaped bindings. | High | Checker now reads the arguments of the inner `self._com.<Name>(...)` call; 2 tests added. |
| R3 | The whole-tree sweep was a throwaway script — not reproducible, which is how R1 slipped through. | Medium | `verify_sync.py --sweep-annotations` (report-driven: all 127 wrappers have a report) + `sweep_wrapper_annotations()`; fails on a missing JavaDoc page instead of passing vacuously. 5 tests. |
| R4 | Waiver rows were honored with an empty or missing Evidence cell, although plan/SKILL/docstring say "evidence-required". | Medium | Empty evidence fails Step 8. 1 test. |
| R5 | Stale waivers were never detected (unlike the getter-matrix and stub ledgers). | Medium | A waiver that suppresses no finding is stale and fails; not judged when the JavaDoc page is absent (no such finding can fire). 2 tests. |
| R6 | Unknown or unwaivable codes in the ledger were accepted silently (e.g. a `MISSING_ANNOTATION` waiver). | Low | Only the four waivable codes are accepted. 1 test. |
| R7 | `MISSING_ANNOTATION` had blind spots: keyword-only args, the first arg of a `@staticmethod`, `*args`/`**kwargs`; positional-only args were miscounted (false `PARAMETER_COUNT_MISMATCH`). No wrapper uses these today. | Low | `_mapped_parameters` / `_missing_annotations` enumerate every kind. 2 tests. |

Not changed (reported for a decision):

- A body conversion still overrides an `IRP*`-typed JavaDoc return without complaint (`return int(...)` where JavaDoc declares `IRPX`). Documented allowance; no wrapper does it.
- `IRPClass.is_abstract` is a getter-`bool` / setter-`int` stub property (plan decision: stub must preserve `setIsAbstract(int)`); `bool` is an `int` subclass so callers still type-check.
- `verify_sync.py IRPPackage` fails on `main` already for two unrelated reasons: `add_instance_specification` binds the `classifier` property of the *instance* element (the binding gate looks it up under `IRPPackage`), and a stale `NotImplementedError` ledger row for `add_instance_specification`. This contradicts the ledger's "every one of the 127 reports passes" line and needs its own fix.

### Windows-gated live rows (unverifiable from macOS)

First live Windows run must watch: the `IRPUnit` returns (a non-`None` `load()` result must be an `IRPUnit` subclass instance), plus the rows already carried by this branch — `highlight_from_code` wrapping, `re_calculate_events_base_id` → `int`, `IRPClass.is_abstract` setter taking `int`, `remove` → `int`, and the five `IRPApplication.get_the_*` members returning wrapped dispatches.

## Verification

```bash
python3 .agents/skills/rhapsody-sync/scripts/verify_sync.py --sweep-annotations   # → "Annotation sweep verified for 127 interface report(s)." (needs docs/java_api)
python -m pytest -o addopts= .agents/skills/rhapsody-sync/tests -q                  # 123 passed
PYTHONPATH=src python -m pytest tests/unit -q -o addopts=
ruff check src/ tests/ && black --check src/ tests/
scripts/ci-local.sh                                   # before push (full CI gate incl. py3.9 mypy)
```
