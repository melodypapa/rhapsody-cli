"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPMessage``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_role import IRPAssociationRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence


class IRPMessage(IRPModelElement):
    """Wraps ``IRPMessage``: a message in a sequence diagram.

    pywin32 exposes most JavaDoc accessors as COM properties, so the writable
    ones are Python properties with setters. ``actualParameterList`` and
    ``formalInterfaceItem`` additionally have explicit COM setter methods;
    those write paths stay methods because the property itself is read-only.
    """

    # IRPMessage method parity checklist:
    # [x] actual_parameter_list         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] communication_connection      [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPAssociationRole]
    # [x] condition                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] duration_constraint           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] duration_observation          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] flow_port                     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSysMLPort]
    # [x] formal_interface_item         [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInterfaceItem]
    # [x] formal_type                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] invariant                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] message_type                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] port                          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPPort]
    # [x] return_value                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] sequence_number               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] source                        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifierRole]
    # [x] source_execution_occurrence   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPExecutionOccurrence]
    # [x] target                        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifierRole]
    # [x] target_execution_occurrence   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPExecutionOccurrence]
    # [x] time_constraint               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] time_observation              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] timer_value                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_source_execution_occurrence [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPExecutionOccurrence]
    # [x] add_target_execution_occurrence [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPExecutionOccurrence]
    # [x] get_signature                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] reroute                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_actual_parameter_list     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_formal_interface_item     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPMessage methods.

    @property
    def actual_parameter_list(self) -> IRPCollection:
        """Returns the actual parameters of the message.

        Returns:
            The collection of actual parameters.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getActualParameterList()
        """
        return IRPCollection(self.get_com_property(self._com, "actualParameterList"))

    @property
    def communication_connection(self) -> IRPAssociationRole | None:
        """Returns the communication connection associated with the message.

        Returns:
            The association role for the communication connection, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getCommunicationConnection()
        """

        return cast(IRPAssociationRole, self.wrap(self.get_com_property(self._com, "communicationConnection")))

    @property
    def condition(self) -> str:
        """Returns the condition specified for the message.

        Returns:
            The condition text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getCondition()
        """
        return str(self.get_com_property(self._com, "condition"))

    @condition.setter
    def condition(self, condition: str) -> None:
        """Sets the condition for the message.

        Args:
            condition: The condition text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setCondition(java.lang.String condition)
        """
        self.set_com_property(self._com, "condition", condition)

    @property
    def duration_constraint(self) -> str:
        """Returns the duration constraint specified for the message.

        Returns:
            The duration constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getDurationConstraint()
        """
        return str(self.get_com_property(self._com, "durationConstraint"))

    @duration_constraint.setter
    def duration_constraint(self, duration_constraint: str) -> None:
        """Sets the duration constraint for the message.

        Args:
            duration_constraint: The duration constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setDurationConstraint(java.lang.String durationConstraint)
        """
        self.set_com_property(self._com, "durationConstraint", duration_constraint)

    @property
    def duration_observation(self) -> str:
        """Returns the duration observation specified for the message.

        Returns:
            The duration observation text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getDurationObservation()
        """
        return str(self.get_com_property(self._com, "durationObservation"))

    @duration_observation.setter
    def duration_observation(self, duration_observation: str) -> None:
        """Sets the duration observation for the message.

        Args:
            duration_observation: The duration observation text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setDurationObservation(java.lang.String durationObservation)
        """
        self.set_com_property(self._com, "durationObservation", duration_observation)

    @property
    def flow_port(self) -> IRPSysMLPort | None:
        """Returns the flow port associated with the message.

        Returns:
            The SysML port, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getFlowPort()
        """

        return cast(IRPSysMLPort, self.wrap(self.get_com_property(self._com, "flowPort")))

    @flow_port.setter
    def flow_port(self, flow_port: IRPSysMLPort) -> None:
        """Sets the flow port associated with the message.

        Args:
            flow_port: The SysML port.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setFlowPort(com.telelogic.rhapsody.core.IRPSysMLPort flowPort)
        """
        self.set_com_property(self._com, "flowPort", flow_port._com)

    @property
    def formal_interface_item(self) -> IRPInterfaceItem | None:
        """Returns the interface item that formally specifies the message.

        Returns:
            The formal interface item, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getFormalInterfaceItem()
        """

        return cast(IRPInterfaceItem, self.wrap(self.get_com_property(self._com, "formalInterfaceItem")))

    @property
    def formal_type(self) -> IRPModelElement | None:
        """Returns the formal type associated with the message.

        Returns:
            The formal type model element, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getFormalType()
        """
        return self.wrap(self.get_com_property(self._com, "formalType"))

    @formal_type.setter
    def formal_type(self, formal_type: IRPModelElement) -> None:
        """Sets the formal type associated with the message.

        Args:
            formal_type: The formal type model element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setFormalType(com.telelogic.rhapsody.core.IRPModelElement formalType)
        """
        self.set_com_property(self._com, "formalType", formal_type._com)

    @property
    def invariant(self) -> str:
        """Returns the invariant specified for the message.

        Returns:
            The invariant text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getInvariant()
        """
        return str(self.get_com_property(self._com, "invariant"))

    @invariant.setter
    def invariant(self, invariant: str) -> None:
        """Sets the invariant for the message.

        Args:
            invariant: The invariant text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setInvariant(java.lang.String invariant)
        """
        self.set_com_property(self._com, "invariant", invariant)

    @property
    def message_type(self) -> str:
        """Returns the message type (for example ``asynch`` or ``synch``).

        Returns:
            The message type.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getMessageType()
        """
        return str(self.get_com_property(self._com, "messageType"))

    @property
    def port(self) -> IRPPort | None:
        """Returns the port associated with the message.

        Returns:
            The port, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getPort()
        """

        return cast(IRPPort, self.wrap(self.get_com_property(self._com, "Port")))

    @port.setter
    def port(self, port: IRPPort) -> None:
        """Sets the port associated with the message.

        Args:
            port: The port.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setPort(com.telelogic.rhapsody.core.IRPPort port)
        """
        self.set_com_property(self._com, "Port", port._com)

    @property
    def return_value(self) -> str:
        """Returns the return value specified for the message.

        Returns:
            The return value text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getReturnValue()
        """
        return str(self.get_com_property(self._com, "returnValue"))

    @return_value.setter
    def return_value(self, return_value: str) -> None:
        """Sets the return value for the message.

        Args:
            return_value: The return value text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setReturnValue(java.lang.String returnValue)
        """
        self.set_com_property(self._com, "returnValue", return_value)

    @property
    def sequence_number(self) -> str:
        """Returns the sequence number of the message.

        Returns:
            The sequence number.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getSequenceNumber()
        """
        return str(self.get_com_property(self._com, "sequenceNumber"))

    @property
    def source(self) -> IRPClassifierRole | None:
        """Returns the classifier role that sends the message.

        Returns:
            The source classifier role, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getSource()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap(self.get_com_property(self._com, "source")))

    @property
    def source_execution_occurrence(self) -> IRPExecutionOccurrence | None:
        """Returns the execution occurrence at the message source.

        Returns:
            The source execution occurrence, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getSourceExecutionOccurrence()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence

        return cast(IRPExecutionOccurrence, self.wrap(self.get_com_property(self._com, "sourceExecutionOccurrence")))

    @property
    def target(self) -> IRPClassifierRole | None:
        """Returns the classifier role that receives the message.

        Returns:
            The target classifier role, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getTarget()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap(self.get_com_property(self._com, "target")))

    @property
    def target_execution_occurrence(self) -> IRPExecutionOccurrence | None:
        """Returns the execution occurrence at the message target.

        Returns:
            The target execution occurrence, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getTargetExecutionOccurrence()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence

        return cast(IRPExecutionOccurrence, self.wrap(self.get_com_property(self._com, "targetExecutionOccurrence")))

    @property
    def time_constraint(self) -> str:
        """Returns the time constraint specified for the message.

        Returns:
            The time constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getTimeConstraint()
        """
        return str(self.get_com_property(self._com, "timeConstraint"))

    @time_constraint.setter
    def time_constraint(self, time_constraint: str) -> None:
        """Sets the time constraint for the message.

        Args:
            time_constraint: The time constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setTimeConstraint(java.lang.String timeConstraint)
        """
        self.set_com_property(self._com, "timeConstraint", time_constraint)

    @property
    def time_observation(self) -> str:
        """Returns the time observation specified for the message.

        Returns:
            The time observation text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getTimeObservation()
        """
        return str(self.get_com_property(self._com, "timeObservation"))

    @time_observation.setter
    def time_observation(self, time_observation: str) -> None:
        """Sets the time observation for the message.

        Args:
            time_observation: The time observation text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setTimeObservation(java.lang.String timeObservation)
        """
        self.set_com_property(self._com, "timeObservation", time_observation)

    @property
    def timer_value(self) -> str:
        """Returns the timer value specified for the message.

        Returns:
            The timer value text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getTimerValue()
        """
        return str(self.get_com_property(self._com, "timerValue"))

    @timer_value.setter
    def timer_value(self, timer_value: str) -> None:
        """Sets the timer value for the message.

        Args:
            timer_value: The timer value text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setTimerValue(java.lang.String timerValue)
        """
        self.set_com_property(self._com, "timerValue", timer_value)

    def add_source_execution_occurrence(self) -> IRPExecutionOccurrence:
        """Adds an execution occurrence at the message source.

        Returns:
            The newly created source execution occurrence.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::addSourceExecutionOccurrence()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence

        return cast(IRPExecutionOccurrence, self.wrap(self.call_com(lambda: self._com.addSourceExecutionOccurrence())))

    def add_target_execution_occurrence(self) -> IRPExecutionOccurrence:
        """Adds an execution occurrence at the message target.

        Returns:
            The newly created target execution occurrence.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::addTargetExecutionOccurrence()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence

        return cast(IRPExecutionOccurrence, self.wrap(self.call_com(lambda: self._com.addTargetExecutionOccurrence())))

    def get_signature(self) -> str:
        """Returns the signature of the message.

        Returns:
            The message signature.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::getSignature()
        """
        return str(self.call_com(lambda: self._com.getSignature()))

    def reroute(self) -> None:
        """Reroutes the message to its new source and target roles.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::reroute()
        """
        self.call_com(lambda: self._com.reroute())

    def set_actual_parameter_list(self, actual_parameter_list: IRPCollection) -> None:
        """Sets the actual parameters of the message.

        Args:
            actual_parameter_list: The collection of actual parameters.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setActualParameterList(com.telelogic.rhapsody.core.IRPCollection actualParameterList)
        """
        self.call_com(lambda: self._com.setActualParameterList(actual_parameter_list._com))

    def set_formal_interface_item(self, formal_interface_item: IRPInterfaceItem) -> None:
        """Sets the interface item that formally specifies the message.

        Args:
            formal_interface_item: The formal interface item.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessage::setFormalInterfaceItem(com.telelogic.rhapsody.core.IRPInterfaceItem formalInterfaceItem)
        """
        self.call_com(lambda: self._com.setFormalInterfaceItem(formal_interface_item._com))


IRPModelElement.register_wrapper("Message", IRPMessage)
