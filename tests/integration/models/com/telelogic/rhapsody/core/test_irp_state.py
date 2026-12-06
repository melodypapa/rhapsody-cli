"""Live integration tests for the JavaDoc-owned IRPState API."""

import uuid
from typing import Tuple, cast

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action import IRPAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector import IRPConnector
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flowchart import IRPFlowchart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_send_action import IRPSendAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition


@pytest.mark.integration
class TestIRPStateIntegration:
    """Exercise state-owned behavior with objects from a live project."""

    @staticmethod
    def _unique(prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex}"

    def _create_statechart(self, project: IRPProject, prefix: str) -> Tuple[IRPPackage, IRPClass, IRPStatechart, IRPState]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        classifier = package.add_class(self._unique(f"{prefix}Class"))
        statechart = classifier.add_statechart()
        assert statechart is not None
        root_state = statechart.root_state
        assert root_state is not None
        return package, classifier, statechart, root_state

    def _create_inherited_root_state(self, project: IRPProject, prefix: str) -> Tuple[IRPPackage, IRPState, IRPState]:
        """Build a derived root state that genuinely inherits from a base statechart.

        Inheritance is established by generalizing the classes and marking the
        base statechart as the main behavior. A same-named state added to the
        derived statechart is a separate state with no inheritance relationship.
        """
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        base_class = package.add_class(self._unique(f"{prefix}Base"))
        derived_class = package.add_class(self._unique(f"{prefix}Derived"))
        derived_class.add_generalization(base_class)
        base_statechart = base_class.add_statechart()
        assert base_statechart is not None
        base_statechart.create_graphics()
        base_statechart.set_as_main_behavior()
        base_root = base_statechart.root_state
        assert base_root is not None
        derived_statechart = derived_class.statechart
        assert derived_statechart is not None
        derived_root = derived_statechart.root_state
        assert derived_root is not None
        return package, base_root, derived_root

    def _create_activity(self, project: IRPProject, prefix: str) -> Tuple[IRPPackage, IRPClass, IRPFlowchart, IRPState]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        classifier = package.add_class(self._unique(f"{prefix}Class"))
        flowchart = classifier.add_activity_diagram()
        assert isinstance(flowchart, IRPFlowchart)
        root_state = flowchart.root_state
        assert root_state is not None
        return package, classifier, flowchart, root_state

    def test_add_activity_final(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "ActivityFinal")
        try:
            created = root_state.add_activity_final()

            assert isinstance(created, IRPState)
            assert created in list(root_state.sub_state_vertices)
        finally:
            package.delete_from_project()

    def test_add_connector(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "AddConnector")
        try:
            connector = root_state.add_connector("Fork")

            assert isinstance(connector, IRPConnector)
            assert connector in list(root_state.sub_state_vertices)
        finally:
            package.delete_from_project()

    def test_add_internal_transition(self, test_project: IRPProject) -> None:
        package, classifier, _, root_state = self._create_statechart(test_project, "AddInternal")
        try:
            event_reception = classifier.add_event_reception(self._unique("TriggerReception"))

            transition = root_state.add_internal_transition(cast(IRPInterfaceItem, event_reception))

            assert isinstance(transition, IRPTransition)
            assert transition in list(root_state.get_internal_transitions())
        finally:
            package.delete_from_project()

    def test_add_state(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "AddState")
        try:
            created = root_state.add_state(self._unique("ChildState"))

            assert isinstance(created, IRPState)
            assert created in list(root_state.get_sub_states())
        finally:
            package.delete_from_project()

    def test_add_static_reaction(self, test_project: IRPProject) -> None:
        package, classifier, _, root_state = self._create_statechart(test_project, "AddStatic")
        try:
            event_reception = classifier.add_event_reception(self._unique("StaticReception"))

            transition = root_state.add_static_reaction(cast(IRPInterfaceItem, event_reception))

            assert isinstance(transition, IRPTransition)
            assert transition in list(root_state.get_static_reactions())
        finally:
            package.delete_from_project()

    def test_add_termination_state(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "AddTermination")
        try:
            created = root_state.add_termination_state()

            assert isinstance(created, IRPState)
            assert created in list(root_state.sub_state_vertices)
        finally:
            package.delete_from_project()

    def test_create_default_transition(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "DefaultTransition")
        try:
            target = root_state.add_state(self._unique("DefaultTarget"))

            transition = target.create_default_transition(root_state)

            assert isinstance(transition, IRPTransition)
            # JavaDoc: createDefaultTransition(from) creates the transition FROM
            # the argument TO this state; live COM exposes defaultTransition on
            # the source state, not the target.
            assert root_state.default_transition == transition
        finally:
            package.delete_from_project()

    def test_create_nested_statechart_is_deprecated_stub(self, test_project: IRPProject) -> None:
        """Deprecated Java member raises before any COM dispatch."""
        package, _, _, root_state = self._create_statechart(test_project, "NestedStatechart")
        try:
            state = root_state.add_state(self._unique("NestedOwner"))

            with pytest.raises(RhapsodyDeprecatedException, match="createSubStatechart"):
                state.create_nested_statechart()
        finally:
            package.delete_from_project()

    def test_create_sub_statechart_is_documented_unavailable(self, test_project: IRPProject) -> None:
        """JavaDoc declares createSubStatechart(), but the registered IRPState typelib and authority catalog expose no such member; the wrapper raises before COM dispatch."""
        package, _, _, root_state = self._create_statechart(test_project, "SubStatechart")
        try:
            state = root_state.add_state(self._unique("SubStatechartOwner"))

            with pytest.raises(NotImplementedError):
                state.create_sub_statechart()
        finally:
            package.delete_from_project()

    def test_delete_connector(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "DeleteConnector")
        try:
            connector = root_state.add_connector("Junction")
            assert connector in list(root_state.sub_state_vertices)

            root_state.delete_connector(connector)

            assert connector not in list(root_state.sub_state_vertices)
        finally:
            package.delete_from_project()

    def test_delete_internal_transition(self, test_project: IRPProject) -> None:
        package, classifier, _, root_state = self._create_statechart(test_project, "DeleteInternal")
        try:
            event_reception = classifier.add_event_reception(self._unique("DeleteReception"))
            transition = root_state.add_internal_transition(cast(IRPInterfaceItem, event_reception))
            assert transition in list(root_state.get_internal_transitions())

            root_state.delete_internal_transition(transition)

            assert transition not in list(root_state.get_internal_transitions())
        finally:
            package.delete_from_project()

    def test_delete_static_reaction(self, test_project: IRPProject) -> None:
        package, classifier, _, root_state = self._create_statechart(test_project, "DeleteStatic")
        try:
            event_reception = classifier.add_event_reception(self._unique("DeleteStaticReception"))
            transition = root_state.add_static_reaction(cast(IRPInterfaceItem, event_reception))

            root_state.delete_static_reaction(transition)

            assert transition not in list(root_state.get_static_reactions())
        finally:
            package.delete_from_project()

    def test_get_full_name_in_statechart(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "FullName")
        try:
            state_name = self._unique("NamedState")
            state = root_state.add_state(state_name)

            assert state.get_full_name_in_statechart().endswith(state_name)
        finally:
            package.delete_from_project()

    def test_get_inherits_from_returns_base_state(self, test_project: IRPProject) -> None:
        package, base_root, derived_root = self._create_inherited_root_state(test_project, "InheritedState")
        try:
            assert derived_root.get_inherits_from() == base_root
        finally:
            package.delete_from_project()

    def test_get_logical_states_contains_grandchild(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "LogicalStates")
        try:
            child = root_state.add_state(self._unique("LogicalChild"))
            grandchild = child.add_state(self._unique("LogicalGrandchild"))

            assert grandchild in list(child.get_logical_states())
        finally:
            package.delete_from_project()

    def test_get_send_action(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "SendAction")
        try:
            state = root_state.add_state(self._unique("SendActionState"))
            state.state_type = "EventState"

            send_action = state.get_send_action()

            assert isinstance(send_action, IRPSendAction)
            assert state.is_send_action_state() == 1
        finally:
            package.delete_from_project()

    def test_get_static_reactions(self, test_project: IRPProject) -> None:
        package, classifier, _, root_state = self._create_statechart(test_project, "StaticReactions")
        try:
            event_reception = classifier.add_event_reception(self._unique("StaticReactionReception"))
            transition = root_state.add_static_reaction(cast(IRPInterfaceItem, event_reception))

            assert transition in list(root_state.get_static_reactions())
        finally:
            package.delete_from_project()

    def test_get_sub_states(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "SubStates")
        try:
            created = root_state.add_state(self._unique("SubState"))

            assert created in list(root_state.get_sub_states())
        finally:
            package.delete_from_project()

    def test_get_the_entry_action(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "EntryActionElement")
        try:
            root_state.entry_action = "entry_action();"

            action = root_state.get_the_entry_action()

            assert isinstance(action, IRPAction)
        finally:
            package.delete_from_project()

    def test_get_the_exit_action(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "ExitActionElement")
        try:
            root_state.exit_action = "exit_action();"

            action = root_state.get_the_exit_action()

            assert isinstance(action, IRPAction)
        finally:
            package.delete_from_project()

    def test_boolean_state_queries(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "StatePredicates")
        try:
            leaf = root_state.add_state(self._unique("LeafState"))

            assert root_state.is_root() == 1
            assert leaf.is_leaf() == 1
            assert leaf.is_compound() == 0
            assert leaf.is_and() == 0
            assert leaf.is_send_action_state() == 0
        finally:
            package.delete_from_project()

    def test_default_transition(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "DefaultTransitionProperty")
        try:
            target = root_state.add_state(self._unique("DefaultPropTarget"))
            transition = target.create_default_transition(root_state)

            # defaultTransition is exposed on the source state (see
            # test_create_default_transition).
            assert root_state.default_transition == transition
        finally:
            package.delete_from_project()

    def test_entry_action(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "EntryActionProperty")
        try:
            root_state.entry_action = "entry();"

            assert root_state.entry_action == "entry();"
        finally:
            package.delete_from_project()

    def test_exit_action(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "ExitActionProperty")
        try:
            root_state.exit_action = "exit();"

            assert root_state.exit_action == "exit();"
        finally:
            package.delete_from_project()

    def test_is_overridden(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "IsOverridden")
        try:
            state = root_state.add_state(self._unique("FreshState"))

            # Observed 2026-11-30 in both pywin32 COM and the Java API: a state
            # with no base-class statechart reports 1 (inheritance overridden).
            assert state.is_overridden == 1
        finally:
            package.delete_from_project()

    def test_is_reference_activity(self, test_project: IRPProject) -> None:
        package, classifier, flowchart, _ = self._create_activity(test_project, "ReferenceActivityFlag")
        try:
            referenced = classifier.add_activity_diagram()
            state = flowchart.add_reference_activity(referenced)

            assert state.is_reference_activity == 1
        finally:
            package.delete_from_project()

    def test_its_statechart(self, test_project: IRPProject) -> None:
        package, _, statechart, root_state = self._create_statechart(test_project, "ItsStatechart")
        try:
            assert root_state.its_statechart == statechart
        finally:
            package.delete_from_project()

    def test_its_swimlane(self, test_project: IRPProject) -> None:
        package, classifier, _, _ = self._create_statechart(test_project, "ItsSwimlane")
        try:
            flowchart = classifier.add_activity_diagram()
            assert isinstance(flowchart, IRPFlowchart)
            activity_root = flowchart.root_state
            assert activity_root is not None
            swimlane = flowchart.add_swimlane(self._unique("Lane"))
            state = activity_root.add_state(self._unique("LaneState"))

            state.its_swimlane = swimlane

            assert state.its_swimlane == swimlane
        finally:
            package.delete_from_project()

    def test_nested_statechart(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "NestedProperty")
        try:
            state = root_state.add_state(self._unique("NestedPropOwner"))
            # The wrapper hard-rejects create_nested_statechart as deprecated;
            # build the fixture through its still-working COM binding instead.
            nested = IRPStatechart(state._com.createNestedStatechart())

            assert state.nested_statechart == nested
        finally:
            package.delete_from_project()

    def test_reference_to_activity(self, test_project: IRPProject) -> None:
        package, classifier, flowchart, _ = self._create_activity(test_project, "ReferenceToActivity")
        try:
            referenced = classifier.add_activity_diagram()
            state = flowchart.add_reference_activity(referenced)

            assert state.reference_to_activity == referenced
        finally:
            package.delete_from_project()

    def test_reference_to_activity_setter(self, test_project: IRPProject) -> None:
        package, classifier, flowchart, _ = self._create_activity(test_project, "SetReferenceToActivity")
        try:
            first = classifier.add_activity_diagram()
            second = classifier.add_activity_diagram()
            state = flowchart.add_reference_activity(first)

            state.reference_to_activity = second

            assert state.reference_to_activity == second
        finally:
            package.delete_from_project()

    def test_state_type(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "StateType")
        try:
            state = root_state.add_state(self._unique("TypedState"))

            state.state_type = "Or"

            assert state.state_type == "Or"
        finally:
            package.delete_from_project()

    def test_sub_state_vertices(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "SubStateVertices")
        try:
            state = root_state.add_state(self._unique("VertexContainer"))
            child = state.add_state(self._unique("VertexChild"))

            assert child in list(state.sub_state_vertices)
        finally:
            package.delete_from_project()

    def test_override_and_unoverride_inheritance(self, test_project: IRPProject) -> None:
        package, _, derived_root = self._create_inherited_root_state(test_project, "OverrideState")
        try:
            assert derived_root.is_overridden == 0
            # Both members are java-api-not-implemented on Rhapsody 10.03 (COM
            # E_NOTIMPL + Java "Not implemented"), confirmed by a live probe.
            with pytest.raises(NotImplementedError, match="overrideInheritance: Java API reports 'Not implemented'"):
                derived_root.override_inheritance()
            with pytest.raises(NotImplementedError, match="unoverrideInheritance: Java API reports 'Not implemented'"):
                derived_root.unoverride_inheritance()
        finally:
            package.delete_from_project()

    def test_reset_entry_and_exit_action_inheritance(self, test_project: IRPProject) -> None:
        package, _, derived_root = self._create_inherited_root_state(test_project, "ResetInheritance")
        try:
            assert derived_root.reset_entry_action_inheritance() == derived_root
            assert derived_root.reset_exit_action_inheritance() == derived_root
        finally:
            package.delete_from_project()

    def test_set_internal_transition(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "SetInternal")
        try:
            root_state.set_internal_transition("ev", "[g]", "act")

            assert root_state.get_internal_transitions().count > 0
        finally:
            package.delete_from_project()

    def test_set_static_reaction(self, test_project: IRPProject) -> None:
        package, _, _, root_state = self._create_statechart(test_project, "SetStatic")
        try:
            root_state.set_static_reaction("ev", "[g]", "act")

            assert root_state.get_static_reactions().count > 0
        finally:
            package.delete_from_project()
