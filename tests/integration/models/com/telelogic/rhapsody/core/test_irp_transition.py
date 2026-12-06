"""Integration tests for IRPTransition with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.exceptions.core import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition


@pytest.mark.integration
class TestIRPTransitionIntegration:
    """Integration tests for IRPTransition with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _statechart(self, project: IRPProject, prefix: str = "Transition") -> tuple[IRPPackage, IRPStatechart]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        classifier = package.add_class(self._unique(f"{prefix}Class"))
        statechart = classifier.add_statechart()
        assert statechart is not None
        statechart.create_graphics()
        return package, statechart

    def _transition(self, statechart: IRPStatechart) -> tuple[IRPTransition, IRPStateVertex, IRPStateVertex]:
        root_state = statechart.root_state
        assert root_state is not None
        source_state = root_state.add_state(self._unique("SourceState"))
        target_state = root_state.add_state(self._unique("TargetState"))
        transition = source_state.add_transition(target_state)
        assert isinstance(transition, IRPTransition)
        return transition, source_state, target_state

    def test_is_overridden(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            # Live contract (2026-11-30): a freshly created transition is born
            # overridden (JavaDoc documents no initial value).
            assert transition.is_overridden == 1
        finally:
            package.delete_from_project()

    def test_its_label(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            transition.set_its_label("evt", "guard", "action")

            assert "evt" in transition.its_label
        finally:
            package.delete_from_project()

    def test_its_source(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, source, _ = self._transition(statechart)

            assert transition.its_source is not None
            assert transition.its_source.name == source.name
        finally:
            package.delete_from_project()

    def test_its_statechart(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            assert transition.its_statechart is not None
            assert transition.its_statechart.name == statechart.name
        finally:
            package.delete_from_project()

    def test_its_target(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, target = self._transition(statechart)

            assert transition.its_target is not None
            assert transition.its_target.name == target.name
        finally:
            package.delete_from_project()

    def test_get_inherits_from(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            assert transition.get_inherits_from() is None
        finally:
            package.delete_from_project()

    def test_get_its_action(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)
            created = transition.set_its_action("doIt()")
            current = transition.get_its_action()

            assert current is not None
            assert current.body == created.body
        finally:
            package.delete_from_project()

    def test_get_its_guard(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)
            created = transition.set_its_guard("x > 0")
            current = transition.get_its_guard()

            assert current is not None
            assert current.body == created.body
        finally:
            package.delete_from_project()

    def test_get_its_trigger(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)
            created = transition.set_its_trigger("evt")
            current = transition.get_its_trigger()

            assert current is not None
            assert current.body == created.body
        finally:
            package.delete_from_project()

    def test_get_of_state(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            # JavaDoc: getOfState returns the origin state "for default
            # transitions" only — a source-to-target transition correctly
            # resolves to None on live Rhapsody (2026-11-30).
            assert transition.get_of_state() is None
        finally:
            package.delete_from_project()

    def test_is_default_transition(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            assert transition.is_default_transition() == 0
        finally:
            package.delete_from_project()

    def test_is_static_reaction(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            assert transition.is_static_reaction() == 0
        finally:
            package.delete_from_project()

    def test_its_compound_source(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            assert isinstance(transition.its_compound_source(), IRPCollection)
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: overrideInheritance faults with COM E_UNEXPECTED "
            "on a real transition; COM and Java API probes agree, GUI-attached session "
            "reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_override_inheritance(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            with pytest.raises(NotImplementedError, match="overrideInheritance: Java API reports 'Not implemented'"):
                transition.override_inheritance()
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: unoverrideInheritance faults with COM E_UNEXPECTED "
            "on a real transition; COM and Java API probes agree, GUI-attached session "
            "reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_unoverride_inheritance(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            with pytest.raises(NotImplementedError, match="unoverrideInheritance: Java API reports 'Not implemented'"):
                transition.unoverride_inheritance()
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: resetLabelInheritance faults with COM E_UNEXPECTED "
            "on a real transition; COM and Java API probes agree, GUI-attached session "
            "reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_reset_label_inheritance(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            # Java probe: "Can't modify the transition label. There is no
            # inheritance." The fixture has no base statechart to inherit from.
            with pytest.raises(RhapsodyRuntimeException):
                transition.reset_label_inheritance()
        finally:
            package.delete_from_project()

    def test_set_its_action(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            created = transition.set_its_action("doIt()")

            assert "doIt" in created.body
        finally:
            package.delete_from_project()

    def test_set_its_guard(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            created = transition.set_its_guard("x > 0")

            assert created.body == "x > 0"
        finally:
            package.delete_from_project()

    def test_set_its_label(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            transition.set_its_label("evt", "guard", "action")

            assert "guard" in transition.its_label
        finally:
            package.delete_from_project()

    def test_set_its_trigger(self, test_project: IRPProject) -> None:
        package, statechart = self._statechart(test_project)
        try:
            transition, _, _ = self._transition(statechart)

            created = transition.set_its_trigger("evt")

            assert created.body == "evt"
        finally:
            package.delete_from_project()
