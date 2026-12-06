"""Integration tests for IRPMessage with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.exceptions.core import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPMessageIntegration:
    """Integration tests for IRPMessage with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _message(self, pkg: IRPPackage) -> tuple[IRPMessage, IRPClassifierRole, IRPClassifierRole, IRPOperation]:
        """Create a collaboration message between two classifier roles."""
        diagram = pkg.add_collaboration_diagram(self._unique("MsgDiagram"))
        collaboration = IRPCollaboration(diagram.get_logical_collaboration()._com)
        sender_class = pkg.add_class(self._unique("MsgSenderClass"))
        receiver_class = pkg.add_class(self._unique("MsgReceiverClass"))
        sender = collaboration.add_classifier_role(self._unique("MsgSender"), sender_class)
        receiver = collaboration.add_classifier_role(self._unique("MsgReceiver"), receiver_class)
        operation = sender_class.add_operation(self._unique("MsgOperation"))

        # Live contract (2026-11-30): the signature must carry the operation
        # name; with an empty signature the message's members do not resolve.
        message = collaboration.add_message(operation, operation.name, sender, receiver)
        assert isinstance(message, IRPMessage)
        return message, sender, receiver, operation

    @staticmethod
    def _collaboration_for(message: IRPMessage) -> IRPCollaboration:
        owner = message.owner
        assert isinstance(owner, IRPCollaboration)
        # Windows-only import: keeps macOS collect-only green (pywin32 never installs off-Windows).
        from win32com.client import CastTo

        return IRPCollaboration(CastTo(owner._com, "IRPCollaboration"))

    def test_actual_parameter_list(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgParamPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            # Live contract (2026-11-30): the operation-name signature creates
            # one actual parameter on the message.
            assert message.actual_parameter_list.count == 1
        finally:
            pkg.delete_from_project()

    def test_communication_connection(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgConnectionPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            assert message.communication_connection is None
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: setting condition returns without error but the "
            "getter still reads '' on a fresh message; COM and Java API probes agree. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_condition(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgConditionPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            condition_mark = self._collaboration_for(message).add_condition_mark(sender)

            condition_mark.condition = "x > 0"
            assert condition_mark.condition == "x > 0"
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: durationConstraint faults with COM E_FAIL on a "
            "fresh message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_duration_constraint(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgDurationConstraintPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            collaboration = self._collaboration_for(message)
            start_state = collaboration.add_state_invariant("start", sender)
            end_state = collaboration.add_state_invariant("end", sender)
            duration = collaboration.add_duration_constraint("{1,2} UserTime", start_state, end_state)

            duration.duration_constraint = "{2,3} UserTime"
            assert duration.duration_constraint == "{2,3} UserTime"
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: durationObservation faults with COM E_FAIL on a "
            "fresh message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_duration_observation(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgDurationObservationPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            collaboration = self._collaboration_for(message)
            start_state = collaboration.add_state_invariant("start", sender)
            end_state = collaboration.add_state_invariant("end", sender)
            observation = collaboration.add_duration_observation("{1,2}", start_state, end_state)

            observation.duration_observation = "{3,4}"
            assert observation.duration_observation == "{3,4}"
        finally:
            pkg.delete_from_project()

    def test_flow_port(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgFlowPortPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            assert message.flow_port is None
        finally:
            pkg.delete_from_project()

    def test_formal_interface_item(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgFormalItemPkg"))
        try:
            message, _, _, operation = self._message(pkg)

            assert message.formal_interface_item is not None
            assert message.formal_interface_item.name == operation.name
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: formalType faults with COM E_FAIL on a fresh "
            "message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_formal_type(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgFormalTypePkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            formal_type = sender.formal_classifier
            assert formal_type is not None
            condition_mark = self._collaboration_for(message).add_condition_mark(sender)

            condition_mark.formal_type = formal_type
            resolved = condition_mark.formal_type
            assert resolved is not None
            assert resolved.name == formal_type.name
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: invariant faults with COM E_FAIL on a fresh "
            "message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_invariant(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgInvariantPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            state_invariant = self._collaboration_for(message).add_state_invariant("true", sender)

            # Both the Java API and COM report "Rhapsody COM API not available"
            # for invariant access in this build, so the wrapper surfaces the
            # runtime error instead of a value.
            with pytest.raises(RhapsodyRuntimeException):
                state_invariant.invariant = "false"
        finally:
            pkg.delete_from_project()

    def test_message_type(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTypePkg"))
        try:
            message, _, _, _ = self._message(pkg)

            # Live contract (2026-11-30): an operation message reports
            # messageType 'OPERATION'.
            assert message.message_type == "OPERATION"
        finally:
            pkg.delete_from_project()

    def test_port(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgPortPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            assert message.port is None
        finally:
            pkg.delete_from_project()

    def test_return_value(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgReturnValuePkg"))
        try:
            message, _, _, _ = self._message(pkg)

            message.return_value = "result"
            assert message.return_value == "result"
        finally:
            pkg.delete_from_project()

    def test_sequence_number(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSequencePkg"))
        try:
            message, _, _, _ = self._message(pkg)

            assert "." in message.sequence_number
        finally:
            pkg.delete_from_project()

    def test_source(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSourcePkg"))
        try:
            message, sender, _, _ = self._message(pkg)

            assert message.source is not None
            assert message.source.name == sender.name
        finally:
            pkg.delete_from_project()

    def test_source_execution_occurrence(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSourceOccurrencePkg"))
        try:
            message, _, _, _ = self._message(pkg)
            occurrence = message.add_source_execution_occurrence()

            assert message.source_execution_occurrence is not None
            assert message.source_execution_occurrence.name == occurrence.name
        finally:
            pkg.delete_from_project()

    def test_target(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTargetPkg"))
        try:
            message, _, receiver, _ = self._message(pkg)

            assert message.target is not None
            assert message.target.name == receiver.name
        finally:
            pkg.delete_from_project()

    def test_target_execution_occurrence(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTargetOccurrencePkg"))
        try:
            message, _, _, _ = self._message(pkg)
            occurrence = message.add_target_execution_occurrence()

            assert message.target_execution_occurrence is not None
            assert message.target_execution_occurrence.name == occurrence.name
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: timeConstraint faults with COM E_FAIL on a fresh "
            "message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_time_constraint(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTimeConstraintPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            collaboration = self._collaboration_for(message)
            state_invariant = collaboration.add_state_invariant("timed state", sender)
            time_constraint = collaboration.add_time_constraint("{d..t} UserTime", state_invariant)

            time_constraint.time_constraint = "{t..u} UserTime"
            assert time_constraint.time_constraint == "{t..u} UserTime"
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: timeObservation faults with COM E_FAIL on a fresh "
            "message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_time_observation(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTimeObservationPkg"))
        try:
            message, sender, _, _ = self._message(pkg)
            collaboration = self._collaboration_for(message)
            state_invariant = collaboration.add_state_invariant("observed state", sender)
            time_observation = collaboration.add_time_observation("{now}", state_invariant)

            time_observation.time_observation = "{later}"
            assert time_observation.time_observation == "{later}"
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: timerValue faults with COM E_FAIL on a fresh "
            "message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_timer_value(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgTimerPkg"))
        try:
            message, sender, receiver, operation = self._message(pkg)
            timeout = self._collaboration_for(message).add_timeout(operation, "100", sender, receiver)

            timeout.timer_value = "200"
            assert timeout.timer_value == "(200)"
        finally:
            pkg.delete_from_project()

    def test_add_source_execution_occurrence(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgAddSourcePkg"))
        try:
            message, _, _, _ = self._message(pkg)

            occurrence = message.add_source_execution_occurrence()

            linked = occurrence.message
            assert linked is not None
            assert linked.sequence_number == message.sequence_number
        finally:
            pkg.delete_from_project()

    def test_add_target_execution_occurrence(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgAddTargetPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            occurrence = message.add_target_execution_occurrence()

            linked = occurrence.message
            assert linked is not None
            assert linked.sequence_number == message.sequence_number
        finally:
            pkg.delete_from_project()

    def test_get_signature(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSignaturePkg"))
        try:
            message, _, _, operation = self._message(pkg)

            assert operation.name in message.get_signature()
        finally:
            pkg.delete_from_project()

    def test_reroute(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgReroutePkg"))
        try:
            message, sender, _, _ = self._message(pkg)

            message.reroute()

            source = message.source
            assert source is not None
            assert source.name == sender.name
        finally:
            pkg.delete_from_project()

    def test_set_actual_parameter_list(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSetParamsPkg"))
        try:
            message, _, _, _ = self._message(pkg)

            message.set_actual_parameter_list(message.actual_parameter_list)

            # Live contract (2026-11-30): the operation-name signature creates
            # one actual parameter, preserved by the set round-trip.
            assert message.actual_parameter_list.count == 1
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: setFormalInterfaceItem faults with COM E_FAIL on a "
            "fresh message; COM and Java API probes agree, GUI-attached session reproduces. "
            "Exact catalog binding retained; issue #202."
        )
    )
    def test_set_formal_interface_item(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("MsgSetFormalItemPkg"))
        try:
            message, _, receiver, _ = self._message(pkg)
            receiver_class = receiver.formal_classifier
            assert receiver_class is not None
            operation = receiver_class.add_operation(self._unique("FormalItemOp"))

            message.set_formal_interface_item(operation)

            assert message.formal_interface_item is not None
            assert message.formal_interface_item.name == operation.name
        finally:
            pkg.delete_from_project()
