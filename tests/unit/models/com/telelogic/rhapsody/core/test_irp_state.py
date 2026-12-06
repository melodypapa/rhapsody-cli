"""Fake-COM tests for the JavaDoc-owned IRPState API."""

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPState
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector import IRPConnector
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition
from tests.unit.models.fakes import make_fake_collection, make_fake_element


def test_state_is_a_registered_state_vertex() -> None:
    fake = make_fake_element("State", properties={"name": "S1"})
    state = IRPState(fake)

    assert isinstance(state, IRPStateVertex)
    assert state.name == "S1"
    assert isinstance(IRPModelElement.wrap(fake), IRPState)


def test_add_activity_final_wraps_state() -> None:
    fake = make_fake_element("State")
    result = make_fake_element("State")
    fake.addActivityFinal.return_value = result

    created = IRPState(fake).add_activity_final()

    fake.addActivityFinal.assert_called_once_with()
    assert isinstance(created, IRPState)
    assert created._com is result


def test_add_connector_wraps_connector() -> None:
    fake = make_fake_element("State")
    result = make_fake_element("Connector")
    fake.addConnector.return_value = result

    created = IRPState(fake).add_connector("Fork")

    fake.addConnector.assert_called_once_with("Fork")
    assert isinstance(created, IRPConnector)
    assert created._com is result


def test_add_internal_transition_unwraps_trigger() -> None:
    fake = make_fake_element("State")
    trigger = make_fake_element("EventReception")
    result = make_fake_element("Transition")
    fake.addInternalTransition.return_value = result

    created = IRPState(fake).add_internal_transition(IRPInterfaceItem(trigger))

    fake.addInternalTransition.assert_called_once_with(trigger)
    assert isinstance(created, IRPTransition)
    assert created._com is result


def test_add_state_wraps_state() -> None:
    fake = make_fake_element("State")
    result = make_fake_element("State")
    fake.addState.return_value = result

    created = IRPState(fake).add_state("Sub")

    fake.addState.assert_called_once_with("Sub")
    assert isinstance(created, IRPState)
    assert created._com is result


def test_add_static_reaction_unwraps_trigger() -> None:
    fake = make_fake_element("State")
    trigger = make_fake_element("EventReception")
    result = make_fake_element("Transition")
    fake.addStaticReaction.return_value = result

    created = IRPState(fake).add_static_reaction(IRPInterfaceItem(trigger))

    fake.addStaticReaction.assert_called_once_with(trigger)
    assert isinstance(created, IRPTransition)
    assert created._com is result


def test_add_termination_state_wraps_state() -> None:
    fake = make_fake_element("State")
    result = make_fake_element("State")
    fake.addTerminationState.return_value = result

    created = IRPState(fake).add_termination_state()

    fake.addTerminationState.assert_called_once_with()
    assert isinstance(created, IRPState)
    assert created._com is result


def test_create_default_transition_unwraps_source() -> None:
    fake = make_fake_element("State")
    source = make_fake_element("State")
    result = make_fake_element("Transition")
    fake.createDefaultTransition.return_value = result

    created = IRPState(fake).create_default_transition(IRPState(source))

    fake.createDefaultTransition.assert_called_once_with(source)
    assert isinstance(created, IRPTransition)
    assert created._com is result


def test_create_nested_statechart_is_deprecated_stub() -> None:
    fake = make_fake_element("State")
    result = make_fake_element("Statechart")
    fake.createNestedStatechart.return_value = result

    with pytest.raises(RhapsodyDeprecatedException, match="createSubStatechart"):
        IRPState(fake).create_nested_statechart()

    fake.createNestedStatechart.assert_not_called()


def test_create_sub_statechart_is_documented_unavailable() -> None:
    fake = make_fake_element("State")

    with pytest.raises(NotImplementedError, match="createSubStatechart"):
        IRPState(fake).create_sub_statechart()

    fake.createSubStatechart.assert_not_called()


def test_delete_connector_unwraps_connector() -> None:
    fake = make_fake_element("State")
    connector = make_fake_element("Connector")

    IRPState(fake).delete_connector(IRPConnector(connector))

    fake.deleteConnector.assert_called_once_with(connector)


def test_delete_internal_transition_unwraps_transition() -> None:
    fake = make_fake_element("State")
    transition = make_fake_element("Transition")

    IRPState(fake).delete_internal_transition(IRPTransition(transition))

    fake.deleteInternalTransition.assert_called_once_with(transition)


def test_delete_static_reaction_unwraps_transition() -> None:
    fake = make_fake_element("State")
    transition = make_fake_element("Transition")

    IRPState(fake).delete_static_reaction(IRPTransition(transition))

    fake.deleteStaticReaction.assert_called_once_with(transition)


def test_default_transition_property_wraps_transition() -> None:
    transition = make_fake_element("Transition")
    fake = make_fake_element("State", properties={"defaultTransition": transition})

    result = IRPState(fake).default_transition

    assert isinstance(result, IRPTransition)
    assert result._com is transition


def test_entry_action_property_reads_and_writes() -> None:
    fake = make_fake_element("State", properties={"entryAction": "entry()"})
    state = IRPState(fake)

    assert state.entry_action == "entry()"

    state.entry_action = "new_entry()"

    assert fake.entryAction == "new_entry()"


def test_exit_action_property_reads_and_writes() -> None:
    fake = make_fake_element("State", properties={"exitAction": "exit()"})
    state = IRPState(fake)

    assert state.exit_action == "exit()"

    state.exit_action = "new_exit()"

    assert fake.exitAction == "new_exit()"


def test_get_full_name_in_statechart_returns_string() -> None:
    fake = make_fake_element("State", getFullNameInStatechart="ROOT.On.Idle")

    assert IRPState(fake).get_full_name_in_statechart() == "ROOT.On.Idle"


def test_get_inherits_from_wraps_state() -> None:
    fake = make_fake_element("State")
    inherited = make_fake_element("State")
    fake.getInheritsFrom.return_value = inherited

    result = IRPState(fake).get_inherits_from()

    fake.getInheritsFrom.assert_called_once_with()
    assert isinstance(result, IRPState)
    assert result._com is inherited


def test_get_internal_transitions_wraps_collection() -> None:
    fake = make_fake_element("State")
    transitions = make_fake_collection([make_fake_element("Transition")])
    fake.getInternalTransitions.return_value = transitions

    result = IRPState(fake).get_internal_transitions()

    fake.getInternalTransitions.assert_called_once_with()
    assert isinstance(result, IRPCollection)
    assert result._com is transitions


def test_is_overridden_property_returns_integer() -> None:
    fake = make_fake_element("State", properties={"isOverridden": 1})

    assert IRPState(fake).is_overridden == 1


def test_is_reference_activity_property_returns_integer() -> None:
    fake = make_fake_element("State", properties={"isReferenceActivity": 0})

    assert IRPState(fake).is_reference_activity == 0


def test_its_statechart_property_wraps_statechart() -> None:
    statechart = make_fake_element("Statechart")
    fake = make_fake_element("State", properties={"itsStatechart": statechart})

    result = IRPState(fake).its_statechart

    assert result._com is statechart


def test_its_swimlane_property_reads_and_writes() -> None:
    swimlane = make_fake_element("Swimlane")
    fake = make_fake_element("State", properties={"itsSwimlane": swimlane})
    state = IRPState(fake)
    new_swimlane = make_fake_element("Swimlane")

    assert state.its_swimlane._com is swimlane

    state.its_swimlane = IRPSwimlane(new_swimlane)

    assert fake.itsSwimlane is new_swimlane


def test_get_logical_states_wraps_collection() -> None:
    fake = make_fake_element("State")
    states = make_fake_collection([make_fake_element("State")])
    fake.getLogicalStates.return_value = states

    result = IRPState(fake).get_logical_states()

    fake.getLogicalStates.assert_called_once_with()
    assert isinstance(result, IRPCollection)
    assert result._com is states


def test_nested_statechart_property_wraps_statechart() -> None:
    statechart = make_fake_element("Statechart")
    fake = make_fake_element("State", properties={"nestedStatechart": statechart})

    result = IRPState(fake).nested_statechart

    assert result._com is statechart


def test_reference_to_activity_property_reads_and_writes() -> None:
    activity = make_fake_element("Activity")
    fake = make_fake_element("State", properties={"referenceToActivity": activity})
    state = IRPState(fake)
    new_activity = make_fake_element("Activity")

    assert state.reference_to_activity is not None
    assert state.reference_to_activity._com is activity

    state.reference_to_activity = IRPModelElement(new_activity)

    assert fake.referenceToActivity is new_activity


def test_get_send_action_wraps_send_action() -> None:
    fake = make_fake_element("State")
    send_action = make_fake_element("SendAction")
    fake.getSendAction.return_value = send_action

    result = IRPState(fake).get_send_action()

    fake.getSendAction.assert_called_once_with()
    assert result._com is send_action


def test_state_type_property_reads_and_writes() -> None:
    fake = make_fake_element("State", properties={"stateType": "And"})
    state = IRPState(fake)

    assert state.state_type == "And"

    state.state_type = "Or"

    assert fake.stateType == "Or"


def test_get_static_reactions_wraps_collection() -> None:
    fake = make_fake_element("State")
    reactions = make_fake_collection([make_fake_element("Transition")])
    fake.getStaticReactions.return_value = reactions

    result = IRPState(fake).get_static_reactions()

    fake.getStaticReactions.assert_called_once_with()
    assert isinstance(result, IRPCollection)
    assert result._com is reactions


def test_sub_state_vertices_property_wraps_collection() -> None:
    vertices = make_fake_collection([make_fake_element("State")])
    fake = make_fake_element("State", properties={"subStateVertices": vertices})

    result = IRPState(fake).sub_state_vertices

    assert isinstance(result, IRPCollection)
    assert result._com is vertices


def test_get_sub_states_wraps_collection() -> None:
    fake = make_fake_element("State")
    states = make_fake_collection([make_fake_element("State")])
    fake.getSubStates.return_value = states

    result = IRPState(fake).get_sub_states()

    fake.getSubStates.assert_called_once_with()
    assert isinstance(result, IRPCollection)
    assert result._com is states


def test_get_the_entry_action_wraps_action() -> None:
    fake = make_fake_element("State")
    action = make_fake_element("Action")
    fake.getTheEntryAction.return_value = action

    result = IRPState(fake).get_the_entry_action()

    fake.getTheEntryAction.assert_called_once_with()
    assert result._com is action


def test_get_the_exit_action_wraps_action() -> None:
    fake = make_fake_element("State")
    action = make_fake_element("Action")
    fake.getTheExitAction.return_value = action

    result = IRPState(fake).get_the_exit_action()

    fake.getTheExitAction.assert_called_once_with()
    assert result._com is action


@pytest.mark.parametrize("method_name", ["is_and", "is_compound", "is_leaf", "is_root", "is_send_action_state"])
def test_boolean_state_methods_use_catalog_member(method_name: str) -> None:
    com_name = {
        "is_and": "isAnd",
        "is_compound": "isCompound",
        "is_leaf": "isLeaf",
        "is_root": "isRoot",
        "is_send_action_state": "isSendActionState",
    }[method_name]
    fake = make_fake_element("State")
    getattr(fake, com_name).return_value = 1

    result = getattr(IRPState(fake), method_name)()

    getattr(fake, com_name).assert_called_once_with()
    assert result == 1


def test_override_inheritance_is_java_api_not_implemented_stub() -> None:
    fake = make_fake_element("State")

    with pytest.raises(NotImplementedError, match="Java API reports 'Not implemented'"):
        IRPState(fake).override_inheritance()

    fake.overrideInheritance.assert_not_called()


def test_reset_entry_action_inheritance_wraps_returned_state() -> None:
    fake = make_fake_element("State")
    fake.resetEntryActionInheritance.return_value = fake

    result = IRPState(fake).reset_entry_action_inheritance()

    fake.resetEntryActionInheritance.assert_called_once_with()
    assert isinstance(result, IRPState)
    assert result._com is fake


def test_reset_exit_action_inheritance_wraps_returned_state() -> None:
    fake = make_fake_element("State")
    fake.resetExitActionInheritance.return_value = fake

    result = IRPState(fake).reset_exit_action_inheritance()

    fake.resetExitActionInheritance.assert_called_once_with()
    assert isinstance(result, IRPState)
    assert result._com is fake


def test_set_internal_transition_passes_all_arguments() -> None:
    fake = make_fake_element("State")

    IRPState(fake).set_internal_transition("ev", "[g]", "act")

    fake.setInternalTransition.assert_called_once_with("ev", "[g]", "act")


def test_set_static_reaction_passes_all_arguments() -> None:
    fake = make_fake_element("State")

    IRPState(fake).set_static_reaction("ev", "[g]", "act")

    fake.setStaticReaction.assert_called_once_with("ev", "[g]", "act")


def test_unoverride_inheritance_is_java_api_not_implemented_stub() -> None:
    fake = make_fake_element("State")

    with pytest.raises(NotImplementedError, match="unoverrideInheritance: Java API reports 'Not implemented'"):
        IRPState(fake).unoverride_inheritance()

    fake.unoverrideInheritance.assert_not_called()
