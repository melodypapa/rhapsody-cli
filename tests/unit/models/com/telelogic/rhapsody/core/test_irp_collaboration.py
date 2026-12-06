"""Fake-COM unit tests for the IRPCollaboration wrapper."""

import sys
from types import ModuleType
from unittest.mock import Mock

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action_block import IRPActionBlock
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence import IRPInteractionOccurrence
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator import IRPInteractionOperator
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort
from tests.unit.models.fakes import make_fake_collection, make_fake_element


def _role(name: str = "Role1") -> IRPClassifierRole:
    return IRPClassifierRole(make_fake_element("ClassifierRole", properties={"name": name}))


def test_init_casts_generic_pywin_dispatch_to_collaboration_interface(monkeypatch: pytest.MonkeyPatch) -> None:
    class RawDispatch:
        pass

    class CollaborationDispatch:
        def __init__(self) -> None:
            self.messagePoints = make_fake_collection([])

    raw = RawDispatch()
    typed = CollaborationDispatch()
    cast_to = Mock(return_value=typed)
    client_module = ModuleType("win32com.client")
    client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
    parent_module = ModuleType("win32com")
    parent_module.__dict__["client"] = client_module
    monkeypatch.setitem(sys.modules, "win32com", parent_module)
    monkeypatch.setitem(sys.modules, "win32com.client", client_module)

    collab = IRPCollaboration(raw)

    cast_to.assert_called_once_with(raw, "IRPCollaboration")
    assert isinstance(collab.message_points, IRPCollection)


def _message(name: str = "Message1") -> IRPMessage:
    return IRPMessage(make_fake_element("Message", properties={"name": name}))


def test_collaboration_is_registered() -> None:
    fake = make_fake_element("Collaboration", properties={"name": "C1"})
    wrapped = IRPModelElement.wrap(fake)
    assert isinstance(wrapped, IRPCollaboration)


def test_activation_condition() -> None:
    fake = make_fake_element("Collaboration", properties={"activationCondition": "value"})
    assert IRPCollaboration(fake).activation_condition == "value"


def test_activation_mode() -> None:
    fake = make_fake_element("Collaboration", properties={"activationMode": "Invariant"})
    assert IRPCollaboration(fake).activation_mode == "Invariant"


def test_associations() -> None:
    fake = make_fake_element("Collaboration", properties={"associations": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).associations) == 1


def test_classifier() -> None:
    role = make_fake_element("ClassifierRole", properties={"name": "R1"})
    classifier_com = make_fake_collection([role])
    fake = make_fake_element("Collaboration", properties={"classifier": classifier_com})

    classifier = IRPCollaboration(fake).classifier

    assert isinstance(classifier, IRPCollection)
    assert classifier._com is classifier_com


def test_execution_occurrences() -> None:
    fake = make_fake_element("Collaboration", properties={"executionOccurrences": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).execution_occurrences) == 1


def test_interaction_occurrences() -> None:
    fake = make_fake_element("Collaboration", properties={"interactionOccurrences": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).interaction_occurrences) == 1


def test_interaction_operators() -> None:
    fake = make_fake_element("Collaboration", properties={"interactionOperators": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).interaction_operators) == 1


def test_message_points() -> None:
    fake = make_fake_element("Collaboration", properties={"messagePoints": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).message_points) == 1


def test_messages() -> None:
    fake = make_fake_element("Collaboration", properties={"messages": make_fake_collection([make_fake_element("Unit")])})
    assert len(IRPCollaboration(fake).messages) == 1


def test_mode() -> None:
    fake = make_fake_element("Collaboration", properties={"mode": "EXISTENTIAL"})
    assert IRPCollaboration(fake).mode == "EXISTENTIAL"


def test_add_action_block() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    classifier = _role()
    action_com = make_fake_element("ActionBlock", properties={"name": "Action1"})
    fake.addActionBlock.return_value = action_com

    result = collab.add_action_block(classifier)

    fake.addActionBlock.assert_called_once_with(classifier._com)
    assert isinstance(result, IRPActionBlock)
    assert result._com is action_com


def test_add_cancelled_timeout() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    receiver = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addCancelledTimeout.return_value = message_com

    result = collab.add_cancelled_timeout(receiver)

    fake.addCancelledTimeout.assert_called_once_with(receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_classifier_role() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    classifier = IRPClassifier(make_fake_element("Class", properties={"name": "C1"}))
    role_com = make_fake_element("ClassifierRole", properties={"name": "R1"})
    fake.addClassifierRole.return_value = role_com

    result = collab.add_classifier_role("R1", classifier)

    fake.addClassifierRole.assert_called_once_with("R1", classifier._com)
    assert isinstance(result, IRPClassifierRole)
    assert result._com is role_com


def test_add_classifier_role_by_name() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    role_com = make_fake_element("ClassifierRole", properties={"name": "R1"})
    fake.addClassifierRoleByName.return_value = role_com

    result = collab.add_classifier_role_by_name("R1", "Pkg::Class1")

    fake.addClassifierRoleByName.assert_called_once_with("R1", "Pkg::Class1")
    assert isinstance(result, IRPClassifierRole)
    assert result._com is role_com


def test_add_classifier_role_for_instance() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    instance = IRPInstance(make_fake_element("Instance"))
    role_com = make_fake_element("ClassifierRole", properties={"name": "R1"})
    fake.addClassifierRoleForInstance.return_value = role_com

    result = collab.add_classifier_role_for_instance(instance)

    fake.addClassifierRoleForInstance.assert_called_once_with(instance._com)
    assert isinstance(result, IRPClassifierRole)
    assert result._com is role_com


def test_add_condition_mark() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    classifier = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addConditionMark.return_value = message_com

    result = collab.add_condition_mark(classifier)

    fake.addConditionMark.assert_called_once_with(classifier._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_ctor() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    interface_item = IRPInterfaceItem(make_fake_element("Operation", properties={"name": "Ctor"}))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addCtor.return_value = message_com

    result = collab.add_ctor(interface_item, "", sender, receiver)

    fake.addCtor.assert_called_once_with(interface_item._com, "", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_data_flow() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    flow_port = IRPSysMLPort(make_fake_element("SysMLPort"))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addDataFlow.return_value = message_com

    result = collab.add_data_flow(flow_port, "value", sender, receiver)

    fake.addDataFlow.assert_called_once_with(flow_port._com, "value", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_destruction_event() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    classifier = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addDestructionEvent.return_value = message_com

    result = collab.add_destruction_event(classifier)

    fake.addDestructionEvent.assert_called_once_with(classifier._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_dtor() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    interface_item = IRPInterfaceItem(make_fake_element("Operation", properties={"name": "Dtor"}))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addDtor.return_value = message_com

    result = collab.add_dtor(interface_item, "", sender, receiver)

    fake.addDtor.assert_called_once_with(interface_item._com, "", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_duration_constraint() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    start_state = _message("Start")
    end_state = _message("End")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addDurationConstraint.return_value = message_com

    result = collab.add_duration_constraint("5s", start_state, end_state)

    fake.addDurationConstraint.assert_called_once_with("5s", start_state._com, end_state._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_duration_observation() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    start_state = _message("Start")
    end_state = _message("End")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addDurationObservation.return_value = message_com

    result = collab.add_duration_observation("5s", start_state, end_state)

    fake.addDurationObservation.assert_called_once_with("5s", start_state._com, end_state._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_found_message() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    receiver = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addFoundMessage.return_value = message_com

    result = collab.add_found_message(receiver)

    fake.addFoundMessage.assert_called_once_with(receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_interaction_occurrence() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    occurrence_com = make_fake_element("InteractionOccurrence", properties={"name": "Occurrence1"})
    fake.addInteractionOccurrence.return_value = occurrence_com

    result = collab.add_interaction_occurrence()

    fake.addInteractionOccurrence.assert_called_once_with()
    assert isinstance(result, IRPInteractionOccurrence)
    assert result._com is occurrence_com


def test_add_interaction_operator() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    operator_com = make_fake_element("InteractionOperator", properties={"name": "Operator1"})
    fake.addInteractionOperator.return_value = operator_com

    result = collab.add_interaction_operator()

    fake.addInteractionOperator.assert_called_once_with()
    assert isinstance(result, IRPInteractionOperator)
    assert result._com is operator_com


def test_add_lost_message() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    sender = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addLostMessage.return_value = message_com

    result = collab.add_lost_message(sender)

    fake.addLostMessage.assert_called_once_with(sender._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_message() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    interface_item = IRPInterfaceItem(make_fake_element("Operation", properties={"name": "Call"}))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addMessage.return_value = message_com

    result = collab.add_message(interface_item, "", sender, receiver)

    fake.addMessage.assert_called_once_with(interface_item._com, "", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_reply_message() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    interface_item = IRPInterfaceItem(make_fake_element("Operation", properties={"name": "Call"}))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addReplyMessage.return_value = message_com

    result = collab.add_reply_message(interface_item, "", sender, receiver)

    fake.addReplyMessage.assert_called_once_with(interface_item._com, "", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_state_invariant() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    classifier = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addStateInvariant.return_value = message_com

    result = collab.add_state_invariant("invariant", classifier)

    fake.addStateInvariant.assert_called_once_with("invariant", classifier._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_system_border_is_no_arg_and_returns_classifier_role() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    role_com = make_fake_element("ClassifierRole", properties={"name": "Border1"})
    fake.addSystemBorder.return_value = role_com

    result = collab.add_system_border()

    fake.addSystemBorder.assert_called_once_with()
    assert isinstance(result, IRPClassifierRole)
    assert result._com is role_com


def test_add_time_constraint() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    state = _message("State")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addTimeConstraint.return_value = message_com

    result = collab.add_time_constraint("5ms", state)

    fake.addTimeConstraint.assert_called_once_with("5ms", state._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_time_interval() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    receiver = _role()
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addTimeInterval.return_value = message_com

    result = collab.add_time_interval(receiver)

    fake.addTimeInterval.assert_called_once_with(receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_time_observation() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    state = _message("State")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addTimeObservation.return_value = message_com

    result = collab.add_time_observation("5ms", state)

    fake.addTimeObservation.assert_called_once_with("5ms", state._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_add_timeout() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    interface_item = IRPInterfaceItem(make_fake_element("Operation", properties={"name": "Call"}))
    sender = _role("Sender")
    receiver = _role("Receiver")
    message_com = make_fake_element("Message", properties={"name": "Message1"})
    fake.addTimeout.return_value = message_com

    result = collab.add_timeout(interface_item, "", sender, receiver)

    fake.addTimeout.assert_called_once_with(interface_item._com, "", sender._com, receiver._com)
    assert isinstance(result, IRPMessage)
    assert result._com is message_com


def test_generate_sequence_wraps_documented_result() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    package_com = make_fake_element("Package")
    package = IRPPackage(package_com)
    sequence_com = make_fake_element("SequenceDiagram", properties={"name": "GeneratedSequence"})
    fake.generateSequence.return_value = sequence_com

    sequence = collab.generate_sequence("GeneratedSequence", package)

    fake.generateSequence.assert_called_once_with("GeneratedSequence", package_com)
    assert isinstance(sequence, IRPSequenceDiagram)
    assert sequence._com is sequence_com


def test_get_activator_none() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getActivator.return_value = None
    assert collab.get_activator(message) is None
    fake.getActivator.assert_called_once_with(message._com)


def test_get_activator_value() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    activator_com = make_fake_element("Message", properties={"name": "Activator1"})
    fake.getActivator.return_value = activator_com
    result = collab.get_activator(message)
    assert result is not None
    assert result.name == "Activator1"


def test_get_concurrent_group() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getConcurrentGroup.return_value = make_fake_collection([make_fake_element("Message")])

    result = collab.get_concurrent_group(message)

    fake.getConcurrentGroup.assert_called_once_with(message._com)
    assert isinstance(result, IRPCollection)
    assert len(result) == 1


def test_get_predecessor_none() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getPredecessor.return_value = None
    assert collab.get_predecessor(message) is None
    fake.getPredecessor.assert_called_once_with(message._com)


def test_get_predecessor_value() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getPredecessor.return_value = make_fake_element("Message", properties={"name": "Predecessor1"})
    result = collab.get_predecessor(message)
    assert result is not None
    assert result.name == "Predecessor1"


def test_get_successor_none() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getSuccessor.return_value = None
    assert collab.get_successor(message) is None
    fake.getSuccessor.assert_called_once_with(message._com)


def test_get_successor_value() -> None:
    fake = make_fake_element("Collaboration")
    collab = IRPCollaboration(fake)
    message = _message()
    fake.getSuccessor.return_value = make_fake_element("Message", properties={"name": "Successor1"})
    result = collab.get_successor(message)
    assert result is not None
    assert result.name == "Successor1"
