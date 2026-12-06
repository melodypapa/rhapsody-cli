# Rhapsody API Validation: IRPTransition

## Summary
- Java package: `com.telelogic.rhapsody.core`
- Target wrapper: `IRPTransition` (`src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_transition.py`)
- Members: Python `20`, Java `23`, pywin32 `20`
- Deviation items: `0` (actionable `0`, expected binding differences `0`, wrapper backlog `0`)
- Resolved stubs (not counted as deviations): `0` (JavaDoc member implemented as a NotImplementedError stub; `UNAVAILABLE_DOCUMENTED` or `JAVA_API_NOT_IMPLEMENTED`)
- Status legend: `MATCH` verified binding · `UNAVAILABLE_DOCUMENTED` pywin32 lacks the member (NotImplementedError stub) · `JAVA_API_NOT_IMPLEMENTED` Java API reports 'Not implemented' (NotImplementedError stub) · `ALIAS_DOCUMENTED` documented alias · actionable rows are named by code in `Comparison details`

## Comparison details

| Python model wrapper | Java API | pywin32 | Comparison status | Recommended change |
| --- | --- | --- | --- | --- |

## Expected Binding Differences

| Python model wrapper | Java API | pywin32 | Status | Recommended change |
| --- | --- | --- | --- | --- |
| override_inheritance() (no static COM member) | overrideInheritance (method) | overrideInheritance (method) | JAVA_API_NOT_IMPLEMENTED | Java API reports 'Not implemented'; NotImplementedError stub. |
| unoverride_inheritance() (no static COM member) | unoverrideInheritance (method) | unoverrideInheritance (method) | JAVA_API_NOT_IMPLEMENTED | Java API reports 'Not implemented'; NotImplementedError stub. |

## Resolved Stubs (not deviations)

| Python model wrapper | Java API | pywin32 | Status | Recommended change |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

## Wrapper Backlog

| Python model wrapper | Java API | pywin32 | Status | Recommended change |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

<details>
<summary>Correct items (14) — bindings verified against pywin32</summary>


## Correct Items

| Python model wrapper | Java API | pywin32 | Status | Recommended change |
| --- | --- | --- | --- | --- |
| get_inherits_from() -> getInheritsFrom | getInheritsFrom (method) | getInheritsFrom (method) | MATCH | — |
| get_its_action() -> getItsAction; set_its_action() -> setItsAction | getItsAction (method); setItsAction (method) | getItsAction (method); setItsAction (method) | MATCH | — |
| get_its_guard() -> getItsGuard; set_its_guard() -> setItsGuard | getItsGuard (method); setItsGuard (method) | getItsGuard (method); setItsGuard (method) | MATCH | — |
| get_its_trigger() -> getItsTrigger; set_its_trigger() -> setItsTrigger | getItsTrigger (method); setItsTrigger (method) | getItsTrigger (method); setItsTrigger (method) | MATCH | — |
| get_of_state() -> getOfState | getOfState (method) | getOfState (method) | MATCH | — |
| is_default_transition() -> isDefaultTransition | isDefaultTransition (method) | isDefaultTransition (method) | MATCH | — |
| is_overridden (property) -> isOverridden | getIsOverridden (method) | isOverridden (property) | MATCH | — |
| is_static_reaction() -> isStaticReaction | isStaticReaction (method) | isStaticReaction (method) | MATCH | — |
| its_compound_source() -> itsCompoundSource | itsCompoundSource (method) | itsCompoundSource (method) | MATCH | — |
| its_label (property) -> itsLabel; set_its_label() -> setItsLabel | getItsLabel (method); setItsLabel (method) | itsLabel (property); setItsLabel (method) | MATCH | — |
| its_source (property) -> itsSource | getItsSource (method); setItsSource (method) | itsSource (property) | MATCH | — |
| its_statechart (property) -> itsStatechart | getItsStatechart (method); setItsStatechart (method) | itsStatechart (property) | MATCH | — |
| its_target (property) -> itsTarget | getItsTarget (method); setItsTarget (method) | itsTarget (property) | MATCH | — |
| reset_label_inheritance() -> resetLabelInheritance | resetLabelInheritance (method) | resetLabelInheritance (method) | MATCH | — |

</details>

## AI Fix Guidance
The two `JAVA_API_NOT_IMPLEMENTED` rows are expected binding differences: the
Java API probe reports `RhapsodyRuntimeException: Not implemented` for
`overrideInheritance` and `unoverrideInheritance`, so the wrapper raises
`NotImplementedError` without COM dispatch.
