"""Wraps ``com.telelogic.rhapsody.core.IRPCollaboration``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action_block import IRPActionBlock
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence import IRPInteractionOccurrence
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator import IRPInteractionOperator
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort


class IRPCollaboration(IRPUnit):
    """Wraps ``IRPCollaboration``: a collaboration that extends ``IRPUnit``."""

    #: ``IRPDiagram.getLogicalCollaboration`` returns the collaboration typed
    #: at the diagram's own interface on live COM; the base constructor casts
    #: such dispatches to the interface below before storing them.
    _PYWIN_INTERFACE = "IRPCollaboration"

    # IRPCollaboration method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPCollaboration"  (original: generic/foreign dispatch)
    # [x] add_action_block  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_cancelled_timeout  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_classifier_role  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_classifier_role_by_name  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_classifier_role_for_instance  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_condition_mark  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPMessage]
    # [x] add_ctor  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_data_flow  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_destruction_event  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPMessage]
    # [x] add_dtor  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_duration_constraint  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_duration_observation  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_found_message  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_interaction_occurrence  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_interaction_operator  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_lost_message  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_message  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_reply_message  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_state_invariant  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_system_border  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_time_constraint  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_time_interval  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_time_observation  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_timeout  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] generate_sequence  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_activation_condition  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_activation_mode  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_activator  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_associations  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_classifier  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [wrong-interface] get_classifier_roles  - REMOVED; exists on IRPAssociationRole, not IRPCollaboration (use IRPAssociationRole instead)
    # [x] get_concurrent_group  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_execution_occurrences  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interaction_occurrences  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interaction_operators  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_message_points  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_messages  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_mode  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_predecessor  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_successor  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [inherited] irp_unit / irp_model_element methods (covered by rp_unit / rp_model_element checklists)
    # No deprecated IRPCollaboration methods.

    def add_action_block(self, classifier: IRPClassifierRole) -> IRPActionBlock:
        """Adds an action block to the collaboration.

        Args:
            classifier: The lifeline the action block belongs to.

        Returns:
            The action block created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addActionBlock(
                com.telelogic.rhapsody.core.IRPClassifierRole classifier)
        """
        return IRPActionBlock(self.call_com(lambda: self._com.addActionBlock(classifier._com)))

    def add_cancelled_timeout(self, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a cancelled timeout to the collaboration.

        Args:
            receiver: The lifeline that receives the cancelled timeout.

        Returns:
            The cancelled-timeout message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addCancelledTimeout(
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addCancelledTimeout(receiver._com)))

    def add_classifier_role(self, name: str, classifier: IRPClassifier) -> IRPClassifierRole:
        """Adds an instance line based on the specified classifier.

        Args:
            name: The name to use for the new instance line.
            classifier: The class on which the instance line is based.

        Returns:
            The new classifier role.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addClassifierRole(java.lang.String newVal, com.telelogic.rhapsody.core.IRPClassifier cls)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap_as(self.call_com(lambda: self._com.addClassifierRole(name, classifier._com)), "IRPClassifierRole"))

    def add_classifier_role_by_name(self, name: str, class_full_path: str) -> IRPClassifierRole:
        """Adds an instance line based on the classifier with the given full path.

        Args:
            name: The name to use for the new instance line.
            class_full_path: The full path of the classifier the instance line is based on.

        Returns:
            The new classifier role.

        Reference:
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

            com.telelogic.rhapsody.core.IRPCollaboration::addClassifierRoleByName(
                java.lang.String newVal, java.lang.String classFullPath)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap_as(self.call_com(lambda: self._com.addClassifierRoleByName(name, class_full_path)), "IRPClassifierRole"))

    def add_classifier_role_for_instance(self, instance: IRPInstance) -> IRPClassifierRole:
        """Adds an instance line for the specified instance.

        Args:
            instance: The instance to create an instance line for.

        Returns:
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

            The new classifier role.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addClassifierRoleForInstance(
                com.telelogic.rhapsody.core.IRPInstance inst)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap_as(self.call_com(lambda: self._com.addClassifierRoleForInstance(instance._com)), "IRPClassifierRole"))

    def add_condition_mark(self, classifier: IRPClassifierRole) -> IRPMessage:
        """Adds a condition mark to the collaboration.

        Args:
            classifier: The lifeline the condition mark belongs to.

        Returns:
            The condition-mark message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addConditionMark(
                com.telelogic.rhapsody.core.IRPClassifierRole classifier)
        """

        # Live objects report meta class "ConditionMark"; resolve through the
        # registry so the concrete IRPConditionMark wrapper (an IRPMessage) is
        # returned rather than a hard-coded IRPMessage.
        return cast(IRPMessage, self.wrap(self.call_com(lambda: self._com.addConditionMark(classifier._com))))

    def add_ctor(self, inter_item: IRPInterfaceItem, actual_param_list: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a constructor message to the collaboration.

        Args:
            inter_item: The operation call represented by the message.
            actual_param_list: Arguments to pass to the operation, or an empty
                string when the operation has no arguments.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The constructor message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addCtor(
                com.telelogic.rhapsody.core.IRPInterfaceItem interItem, java.lang.String actualParamList,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addCtor(inter_item._com, actual_param_list, sender._com, receiver._com)))

    def add_data_flow(self, flow_port: IRPSysMLPort, value: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a data-flow message between the specified sequence-diagram roles.

        Args:
            flow_port: The flow port represented by the message.
            value: The value to pass through the flow port.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The data-flow message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addDataFlow(
                com.telelogic.rhapsody.core.IRPSysMLPort flowPort, java.lang.String value,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addDataFlow(flow_port._com, value, sender._com, receiver._com)))

    def add_destruction_event(self, classifier: IRPClassifierRole) -> IRPMessage:
        """Adds a destruction event to the collaboration.

        Args:
            classifier: The lifeline the destruction event belongs to.

        Returns:
            The destruction-event message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addDestructionEvent(
                com.telelogic.rhapsody.core.IRPClassifierRole classifier)
        """

        # Live objects report meta class "DestructionEvent"; resolve through the
        # registry so the concrete IRPDestructionEvent wrapper (an IRPMessage) is
        # returned rather than a hard-coded IRPMessage.
        return cast(IRPMessage, self.wrap(self.call_com(lambda: self._com.addDestructionEvent(classifier._com))))

    def add_dtor(self, inter_item: IRPInterfaceItem, actual_param_list: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a destructor message to the collaboration.

        Args:
            inter_item: The operation call represented by the message.
            actual_param_list: Arguments to pass to the operation, or an empty
                string when the operation has no arguments.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The destructor message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addDtor(
                com.telelogic.rhapsody.core.IRPInterfaceItem interItem, java.lang.String actualParamList,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addDtor(inter_item._com, actual_param_list, sender._com, receiver._com)))

    def add_duration_constraint(self, duration_constraint: str, start_state: IRPMessage, end_state: IRPMessage) -> IRPMessage:
        """Adds a duration constraint to the collaboration.

        Args:
            duration_constraint: The text to display for the new duration constraint.
            start_state: The message where the duration starts.
            end_state: The message where the duration ends.

        Returns:
            The duration-constraint message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addDurationConstraint(
                java.lang.String durationConstraint, com.telelogic.rhapsody.core.IRPMessage startState,
                com.telelogic.rhapsody.core.IRPMessage endState)
        """

        return IRPMessage(self.call_com(lambda: self._com.addDurationConstraint(duration_constraint, start_state._com, end_state._com)))

    def add_duration_observation(self, duration_observation: str, start_state: IRPMessage, end_state: IRPMessage) -> IRPMessage:
        """Adds a duration observation to the collaboration.

        Args:
            duration_observation: The text to display for the new duration observation.
            start_state: The message where the duration starts.
            end_state: The message where the duration ends.

        Returns:
            The duration-observation message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addDurationObservation(
                java.lang.String durationObservation, com.telelogic.rhapsody.core.IRPMessage startState,
                com.telelogic.rhapsody.core.IRPMessage endState)
        """

        return IRPMessage(self.call_com(lambda: self._com.addDurationObservation(duration_observation, start_state._com, end_state._com)))

    def add_found_message(self, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a found message to the specified lifeline.

        Args:
            receiver: The lifeline that the found message is added to.

        Returns:
            The found message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addFoundMessage(
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addFoundMessage(receiver._com)))

    def add_interaction_occurrence(self) -> IRPInteractionOccurrence:
        """Adds an interaction occurrence to the collaboration.

        Returns:
            The interaction occurrence created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addInteractionOccurrence()
        """

        return IRPInteractionOccurrence(self.call_com(lambda: self._com.addInteractionOccurrence()))

    def add_interaction_operator(self) -> IRPInteractionOperator:
        """Adds an interaction operator to the collaboration.

        Returns:
            The interaction operator created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addInteractionOperator()
        """

        return IRPInteractionOperator(self.call_com(lambda: self._com.addInteractionOperator()))

    def add_lost_message(self, sender: IRPClassifierRole) -> IRPMessage:
        """Adds a lost message to the specified lifeline.

        Args:
            sender: The lifeline that the lost message is added to.

        Returns:
            The lost message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addLostMessage(
                com.telelogic.rhapsody.core.IRPClassifierRole sender)
        """

        return IRPMessage(self.call_com(lambda: self._com.addLostMessage(sender._com)))

    def add_message(self, inter_item: IRPInterfaceItem, actual_param_list: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a message between the specified sequence-diagram roles.

        Args:
            inter_item: The operation call represented by the message.
            actual_param_list: Arguments to pass to the operation, or an empty
                string when the operation has no arguments.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The message added to the diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addMessage(
                com.telelogic.rhapsody.core.IRPInterfaceItem interItem, java.lang.String actualParamList,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addMessage(inter_item._com, actual_param_list, sender._com, receiver._com)))

    def add_reply_message(self, inter_item: IRPInterfaceItem, actual_param_list: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a reply message between the specified sequence-diagram roles.

        Args:
            inter_item: The operation call represented by the message.
            actual_param_list: Arguments to pass to the operation, or an empty
                string when the operation has no arguments.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The reply message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addReplyMessage(
                com.telelogic.rhapsody.core.IRPInterfaceItem interItem, java.lang.String actualParamList,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addReplyMessage(inter_item._com, actual_param_list, sender._com, receiver._com)))

    def add_state_invariant(self, invariant: str, classifier: IRPClassifierRole) -> IRPMessage:
        """Adds a state invariant to the specified lifeline.

        Args:
            invariant: The text to use for the Invariant field of the new state invariant.
            classifier: The lifeline the state invariant belongs to.

        Returns:
            The state-invariant message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addStateInvariant(
                java.lang.String invariant, com.telelogic.rhapsody.core.IRPClassifierRole classifier)
        """

        return IRPMessage(self.call_com(lambda: self._com.addStateInvariant(invariant, classifier._com)))

        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).

    def add_system_border(self) -> IRPClassifierRole:
        """Adds a system border element to the collaboration.

        Returns:
            The system border created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addSystemBorder()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole

        return cast(IRPClassifierRole, self.wrap_as(self.call_com(lambda: self._com.addSystemBorder()), "IRPClassifierRole"))

    def add_time_constraint(self, time_constraint: str, state: IRPMessage) -> IRPMessage:
        """Adds a time constraint to the specified state invariant.

        Args:
            time_constraint: The text to display for the new time constraint.
            state: The state invariant to which the time constraint is added.

        Returns:
            The time-constraint message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addTimeConstraint(
                java.lang.String timeConstraint, com.telelogic.rhapsody.core.IRPMessage state)
        """

        return IRPMessage(self.call_com(lambda: self._com.addTimeConstraint(time_constraint, state._com)))

    def add_time_interval(self, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a time interval to the specified lifeline.

        Args:
            receiver: The lifeline that receives the time interval.

        Returns:
            The time-interval message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addTimeInterval(
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addTimeInterval(receiver._com)))

    def add_time_observation(self, time_observation: str, state: IRPMessage) -> IRPMessage:
        """Adds a time observation to the specified state invariant.

        Args:
            time_observation: The text to display for the new time observation.
            state: The state invariant to which the time observation is added.

        Returns:
            The time-observation message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addTimeObservation(
                java.lang.String timeObservation, com.telelogic.rhapsody.core.IRPMessage state)
        """

        return IRPMessage(self.call_com(lambda: self._com.addTimeObservation(time_observation, state._com)))

    def add_timeout(self, inter_item: IRPInterfaceItem, actual_param_list: str, sender: IRPClassifierRole, receiver: IRPClassifierRole) -> IRPMessage:
        """Adds a timeout message between the specified sequence-diagram roles.

        Args:
            inter_item: The operation call represented by the message.
            actual_param_list: Arguments to pass to the operation, or an empty
                string when the operation has no arguments.
            sender: The instance line sending the message.
            receiver: The instance line receiving the message.

        Returns:
            The timeout message created.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::addTimeout(
                com.telelogic.rhapsody.core.IRPInterfaceItem interItem, java.lang.String actualParamList,
                com.telelogic.rhapsody.core.IRPClassifierRole sender,
                com.telelogic.rhapsody.core.IRPClassifierRole receiver)
        """

        return IRPMessage(self.call_com(lambda: self._com.addTimeout(inter_item._com, actual_param_list, sender._com, receiver._com)))

    def generate_sequence(self, name: str, owner: IRPPackage) -> IRPSequenceDiagram:
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram

        """Generates a sequence diagram from the collaboration content.

        Args:
            name: The name to give to the generated diagram.
            owner: The package to which the generated diagram belongs.

        Returns:
            The generated sequence diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::generateSequence(java.lang.String newVal, com.telelogic.rhapsody.core.IRPPackage owner)
        """

        return cast(IRPSequenceDiagram, self.wrap_as(self.call_com(lambda: self._com.generateSequence(name, owner._com)), "IRPSequenceDiagram"))

    @property
    def activation_condition(self) -> str:
        """COM-backed ``activationCondition`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_activation_condition()
        """
        return str(self.get_com_property(self._com, "activationCondition"))

    @property
    def activation_mode(self) -> str:
        """Returns the collaboration's activation mode.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getActivationMode()
        """
        return str(self.get_com_property(self._com, "activationMode"))

    def get_activator(self, msg: IRPMessage) -> IRPMessage | None:
        """Returns the activator of the specified message.

        Args:
            msg: The message whose activator is requested.

        Returns:
            The activator message if set, ``None`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getActivator(
                com.telelogic.rhapsody.core.IRPMessage msg)
        """

        result = self.call_com(lambda: self._com.getActivator(msg._com))
        if result is None:
            return None
        return IRPMessage(result)

    @property
    def associations(self) -> IRPCollection:
        """COM-backed ``associations`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_associations()
        """
        return IRPCollection(self.get_com_property(self._com, "associations"))

    @property
    def classifier(self) -> IRPCollection:
        """Returns the instance lines in the sequence diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getClassifier()
        """
        return IRPCollection(self.get_com_property(self._com, "classifier"))

    def get_concurrent_group(self, msg: IRPMessage) -> IRPCollection:
        """Returns the concurrent group of the specified message.

        Args:
            msg: The message whose concurrent group is requested.

        Returns:
            The collection of messages in the concurrent group.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getConcurrentGroup(
                com.telelogic.rhapsody.core.IRPMessage msg)
        """
        return IRPCollection(self.call_com(lambda: self._com.getConcurrentGroup(msg._com)))

    @property
    def execution_occurrences(self) -> IRPCollection:
        """COM-backed ``executionOccurrences`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_execution_occurrences()
        """
        return IRPCollection(self.get_com_property(self._com, "executionOccurrences"))

    @property
    def interaction_occurrences(self) -> IRPCollection:
        """COM-backed ``interactionOccurrences`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_interaction_occurrences()
        """
        return IRPCollection(self.get_com_property(self._com, "interactionOccurrences"))

    @property
    def interaction_operators(self) -> IRPCollection:
        """COM-backed ``interactionOperators`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_interaction_operators()
        """
        return IRPCollection(self.get_com_property(self._com, "interactionOperators"))

    @property
    def message_points(self) -> IRPCollection:
        """COM-backed ``messagePoints`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_message_points()
        """
        return IRPCollection(self.get_com_property(self._com, "messagePoints"))

    @property
    def messages(self) -> IRPCollection:
        """COM-backed ``messages`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::get_messages()
        """
        return IRPCollection(self.get_com_property(self._com, "messages"))

    @property
    def mode(self) -> str:
        """Returns the collaboration's mode.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getMode()
        """
        return str(self.get_com_property(self._com, "mode"))

    def get_predecessor(self, msg: IRPMessage) -> IRPMessage | None:
        """Returns the predecessor of the specified message.

        Args:
            msg: The message whose predecessor is requested.

        Returns:
            The predecessor message if set, ``None`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getPredecessor(
                com.telelogic.rhapsody.core.IRPMessage msg)
        """

        result = self.call_com(lambda: self._com.getPredecessor(msg._com))
        if result is None:
            return None
        return IRPMessage(result)

    def get_successor(self, msg: IRPMessage) -> IRPMessage | None:
        """Returns the successor of the specified message.

        Args:
            msg: The message whose successor is requested.

        Returns:
            The successor message if set, ``None`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaboration::getSuccessor(
                com.telelogic.rhapsody.core.IRPMessage msg)
        """

        result = self.call_com(lambda: self._com.getSuccessor(msg._com))
        if result is None:
            return None
        return IRPMessage(result)


IRPModelElement.register_wrapper("Collaboration", IRPCollaboration)
