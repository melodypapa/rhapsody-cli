"""Wraps ``com.telelogic.rhapsody.core.IRPState``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action import IRPAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector import IRPConnector
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_send_action import IRPSendAction


class IRPState(IRPStateVertex):
    """Represents a state in a statechart."""

    # IRPState method parity checklist:
    # [x] add_activity_final                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_connector                      [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPConnector]
    # [x] add_internal_transition            [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] add_state                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_static_reaction                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] add_termination_state              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] create_default_transition          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] create_nested_statechart           [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] create_sub_statechart              [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] delete_connector                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] delete_internal_transition         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] delete_static_reaction             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] default_transition                 [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] entry_action                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] exit_action                        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_full_name_in_statechart        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_inherits_from                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_internal_transitions           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_overridden                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_reference_activity              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] its_statechart                     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPStatechart]
    # [x] its_swimlane                       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSwimlane]
    # [x] get_logical_states                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] nested_statechart                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPStatechart]
    # [x] reference_to_activity              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_send_action                    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSendAction]
    # [x] state_type                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_static_reactions               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] sub_state_vertices                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_sub_states                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_the_entry_action               [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPAction]
    # [x] get_the_exit_action                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPAction]
    # [x] is_and                             [x] impl  [x] docstring  [ ] unit test  [x] integration test
    # [x] is_compound                        [x] impl  [x] docstring  [ ] unit test  [x] integration test
    # [x] is_leaf                            [x] impl  [x] docstring  [ ] unit test  [x] integration test
    # [x] is_root                            [x] impl  [x] docstring  [ ] unit test  [x] integration test
    # [x] is_send_action_state               [x] impl  [x] docstring  [ ] unit test  [x] integration test
    # [x] override_inheritance               [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] reset_entry_action_inheritance     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] reset_exit_action_inheritance      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_internal_transition            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_static_reaction                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] unoverride_inheritance             [x] stub  [x] docstring  [x] unit test  [x] integration test

    def add_activity_final(self) -> IRPState:
        """Adds an ActivityFinal element to an Activity.

        This method should be called on the root state of the diagram, which
        can be obtained through ``IRPStatechart.root_state``.

        Returns:
            The ActivityFinal element that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addActivityFinal()
        """
        return IRPState(self.call_com(lambda: self._com.addActivityFinal()))

    def add_connector(self, type_: str) -> IRPConnector:
        """Adds a connector element of the specified type to the state.

        Args:
            type_: The type of connector to add. Valid values are ``"Condition"``,
                ``"Fork"``, ``"History"``, ``"Join"``, ``"Termination"``,
                ``"InPin"``, ``"OutPin"``, and ``"InOutPin"``.

        Returns:
            The connector element that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addConnector(java.lang.String type)
        """

        return cast(IRPConnector, self.wrap(self.call_com(lambda: self._com.addConnector(type_))))

    def add_internal_transition(self, trigger: IRPInterfaceItem) -> IRPTransition:
        """Adds an internal transition to the state.

        Args:
            trigger: The trigger to use for the internal transition.

        Returns:
            The internal transition that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addInternalTransition(
            com.telelogic.rhapsody.core.IRPInterfaceItem trigger)
        """

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.addInternalTransition(trigger._com))))

    def add_state(self, name: str) -> IRPState:
        """Adds a new substate to this state.

        To add a new top-level state to a statechart, call this method on the
        root state of the statechart, obtained through
        ``IRPStatechart.root_state``.

        Args:
            name: The name to use for the new state.

        Returns:
            The state that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addState(java.lang.String name)
        """
        return IRPState(self.call_com(lambda: self._com.addState(name)))

    def add_static_reaction(self, trigger: IRPInterfaceItem) -> IRPTransition:
        """Adds an internal transition to the state.

        Args:
            trigger: The trigger to use for the internal transition.

        Returns:
            The internal transition that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addStaticReaction(
            com.telelogic.rhapsody.core.IRPInterfaceItem trigger)
        """

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.addStaticReaction(trigger._com))))

    def add_termination_state(self) -> IRPState:
        """Adds a termination state to a statechart.

        This method should be called on the root state of the statechart,
        obtained through ``IRPStatechart.root_state``.

        Returns:
            The termination state that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::addTerminationState()
        """
        return IRPState(self.call_com(lambda: self._com.addTerminationState()))

    def create_default_transition(self, from_: IRPState) -> IRPTransition:
        """Creates a default transition to this state from the specified state.

        Args:
            from_: The source of the default transition, for example, the root
                state.

        Returns:
            The default transition that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::createDefaultTransition(
            com.telelogic.rhapsody.core.IRPState from)
        """

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.createDefaultTransition(from_._com))))

    def create_nested_statechart(self) -> IRPStatechart:
        """Creates a nested statechart for the state.

        Deprecated in the Java API; the wrapper raises before COM dispatch.
        ``create_sub_statechart`` is likewise unavailable (no pywin32 binding),
        so construct nested statecharts through the model API instead.

        Returns:
            The statechart that would have been created.

        Reference:
            com.telelogic.rhapsody.core.IRPState::createNestedStatechart()

        Raises:
            RhapsodyDeprecatedException: Always. The member is deprecated in the Java API.
        """

        raise RhapsodyDeprecatedException("createNestedStatechart is deprecated; use createSubStatechart() instead.")

    def create_sub_statechart(self) -> IRPStatechart:
        """Creates a sub-statechart for the state.

        The Java API declares this member, but the registered pywin32
        interface exposes no ``createSubStatechart`` member. The wrapper
        raises before attempting COM dispatch.

        Returns:
            The new statechart that would have been created.

        Raises:
            NotImplementedError: The registered pywin32 interface does not
                expose ``createSubStatechart``.

        Reference:
            com.telelogic.rhapsody.core.IRPState::createSubStatechart()
        """
        raise NotImplementedError("createSubStatechart is not exposed by the registered pywin32 interface.")

    def delete_connector(self, connector: IRPConnector) -> None:
        """Deletes the specified connector element.

        Args:
            connector: The connector element that should be deleted.

        Reference:
            com.telelogic.rhapsody.core.IRPState::deleteConnector(
            com.telelogic.rhapsody.core.IRPConnector connector)
        """
        self.call_com(lambda: self._com.deleteConnector(connector._com))

    def delete_internal_transition(self, p_val: IRPTransition) -> None:
        """Deletes the specified internal transition.

        Args:
            p_val: The internal transition to delete.

        Reference:
            com.telelogic.rhapsody.core.IRPState::deleteInternalTransition(
            com.telelogic.rhapsody.core.IRPTransition pVal)
        """
        self.call_com(lambda: self._com.deleteInternalTransition(p_val._com))

    def delete_static_reaction(self, p_val: IRPTransition) -> None:
        """Deletes the specified internal transition.

        Args:
            p_val: The internal transition that should be deleted.

        Reference:
            com.telelogic.rhapsody.core.IRPState::deleteStaticReaction(
            com.telelogic.rhapsody.core.IRPTransition pVal)
        """
        self.call_com(lambda: self._com.deleteStaticReaction(p_val._com))

    @property
    def default_transition(self) -> IRPTransition:
        """Returns the default transition within the state.

        Returns:
            The default transition within the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getDefaultTransition()
        """

        return cast(IRPTransition, self.wrap(self.get_com_property(self._com, "defaultTransition")))

    @property
    def entry_action(self) -> str:
        """Returns the entry action that was defined for the state.

        Returns:
            The entry action that was defined for the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getEntryAction()
        """
        return str(self.get_com_property(self._com, "entryAction"))

    @entry_action.setter
    def entry_action(self, entry_action: str) -> None:
        """Sets the entry action for the state.

        Args:
            entry_action: The code to use for the state's entry action.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setEntryAction(java.lang.String entryAction)
        """
        self.set_com_property(self._com, "entryAction", entry_action)

    @property
    def exit_action(self) -> str:
        """Returns the exit action that was defined for the state.

        Returns:
            The exit action that was defined for the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getExitAction()
        """
        return str(self.get_com_property(self._com, "exitAction"))

    @exit_action.setter
    def exit_action(self, exit_action: str) -> None:
        """Sets the exit action for the state.

        Args:
            exit_action: The code to use for the state's exit action.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setExitAction(java.lang.String exitAction)
        """
        self.set_com_property(self._com, "exitAction", exit_action)

    def get_full_name_in_statechart(self) -> str:
        """Returns the full name of the state within the statechart.

        For example, if the statechart includes a state called ``Listening``
        within a top-level state called ``On``, the full name would be
        ``ROOT.On.Listening``.

        Returns:
            The full name of the state within the statechart.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getFullNameInStatechart()
        """
        return str(self.call_com(lambda: self._com.getFullNameInStatechart()))

    def get_inherits_from(self) -> IRPState:
        """Returns the corresponding state from the base class statechart.

        Returns:
            The corresponding state from the statechart of the class that this
            class is derived from.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getInheritsFrom()
        """
        return IRPState(self.call_com(lambda: self._com.getInheritsFrom()))

    def get_internal_transitions(self) -> IRPCollection:
        """Returns a collection of the state's internal transitions.

        Returns:
            The state's internal transitions.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getInternalTransitions()
        """
        return IRPCollection(self.call_com(lambda: self._com.getInternalTransitions()))

    @property
    def is_overridden(self) -> int:
        """Checks whether the inheritance relationship to the base state was overridden.

        Returns:
            1 if the inheritance relationship is overridden, 0 if there is an
            inheritance relationship.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getIsOverridden()
        """
        return int(self.get_com_property(self._com, "isOverridden"))

    @property
    def is_reference_activity(self) -> int:
        """Checks whether this element is a call behavior element.

        The Rhapsody API does not provide a method to change an existing
        ``IRPState`` element to a call behavior element. The only way to create
        a call behavior element is to call ``IRPFlowchart.addCallBehavior`` or
        ``IRPFlowchart.addReferenceActivity``.

        Returns:
            1 if the element is a call behavior element, 0 if it is not.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getIsReferenceActivity()
        """
        return int(self.get_com_property(self._com, "isReferenceActivity"))

    @property
    def its_statechart(self) -> IRPStatechart:
        """Returns the statechart that this state belongs to.

        Returns:
            The statechart that this state belongs to.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getItsStatechart()
        """

        return cast(IRPStatechart, self.wrap(self.get_com_property(self._com, "itsStatechart")))

    @property
    def its_swimlane(self) -> IRPSwimlane:
        """Returns the swimlane that the action is located in.

        Returns:
            The swimlane that the action is located in.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getItsSwimlane()
        """

        return cast(IRPSwimlane, self.wrap(self.get_com_property(self._com, "itsSwimlane")))

    @its_swimlane.setter
    def its_swimlane(self, its_swimlane: IRPSwimlane) -> None:
        """Specifies the swimlane that the action should be in.

        Args:
            its_swimlane: The swimlane that the action should be in.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setItsSwimlane(
            com.telelogic.rhapsody.core.IRPSwimlane itsSwimlane)
        """
        self.set_com_property(self._com, "itsSwimlane", its_swimlane._com)

    def get_logical_states(self) -> IRPCollection:
        """Returns the substates of this state down to the second level.

        Returns:
            A collection of all the substates of the current state and all the
            first-level substates of those states.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getLogicalStates()
        """
        return IRPCollection(self.call_com(lambda: self._com.getLogicalStates()))

    @property
    def nested_statechart(self) -> IRPStatechart:
        """Returns the state's sub-statechart.

        Returns:
            The state's sub-statechart.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getNestedStatechart()
        """

        return cast(IRPStatechart, self.wrap(self.get_com_property(self._com, "nestedStatechart")))

    @property
    def reference_to_activity(self) -> IRPModelElement | None:
        """For call behavior elements, returns the activity that is referenced.

        Returns:
            The activity that is referenced.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getReferenceToActivity()
        """
        return self.wrap(self.get_com_property(self._com, "referenceToActivity"))

    @reference_to_activity.setter
    def reference_to_activity(self, reference_to_activity: IRPModelElement) -> None:
        """For call behavior elements, sets the activity that is referenced.

        Args:
            reference_to_activity: The activity that should be referenced by the
                call behavior element.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setReferenceToActivity(
            com.telelogic.rhapsody.core.IRPModelElement referenceToActivity)
        """
        self.set_com_property(self._com, "referenceToActivity", reference_to_activity._com)

    def get_send_action(self) -> IRPSendAction:
        """Returns the Send Action element associated with the state.

        A Send Action element is an object of type ``IRPState`` for which the
        state type was set to ``"EventState"``. To manipulate a Send Action
        element (for example, to set the event), first get the Send Action
        element using this method.

        Returns:
            The Send Action element associated with the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getSendAction()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_send_action import IRPSendAction

        return cast(IRPSendAction, self.wrap(self.call_com(lambda: self._com.getSendAction())))

    @property
    def state_type(self) -> str:
        """Returns the type of the state, for example, an And state or a Termination state.

        Returns:
            The state's type.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getStateType()
        """
        return str(self.get_com_property(self._com, "stateType"))

    @state_type.setter
    def state_type(self, state_type: str) -> None:
        """Specifies the type of the state.

        Args:
            state_type: The type of the state. Valid values are ``"And"``,
                ``"Or"`` (for a state that is not an "And" state),
                ``"LocalTermination"`` (for Termination State), ``"Block"``
                (for Action Block), ``"Action"``, ``"SubActivity"``,
                ``"EventState"`` (for Send Action), and ``"FlowFinal"``.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setStateType(java.lang.String stateType)
        """
        self.set_com_property(self._com, "stateType", state_type)

    def get_static_reactions(self) -> IRPCollection:
        """Returns a collection of the state's internal transitions.

        Returns:
            The state's internal transitions.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getStaticReactions()
        """
        return IRPCollection(self.call_com(lambda: self._com.getStaticReactions()))

    @property
    def sub_state_vertices(self) -> IRPCollection:
        """Returns all the first-level elements contained in this state.

        Both node and connector elements are returned. The method does not
        return elements nested within these first-level elements.

        Returns:
            A collection of all the first-level elements contained in this
            state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getSubStateVertices()
        """
        return IRPCollection(self.get_com_property(self._com, "subStateVertices"))

    def get_sub_states(self) -> IRPCollection:
        """Returns a collection of the substates contained in this state.

        This method does not work if a state contains a sub-statechart. In such
        a case, navigate to the sub-statechart's root state first.

        Returns:
            The substates contained in this state (collection of ``IRPState``
            objects).

        Reference:
            com.telelogic.rhapsody.core.IRPState::getSubStates()
        """
        return IRPCollection(self.call_com(lambda: self._com.getSubStates()))

    def get_the_entry_action(self) -> IRPAction:
        """Returns the entry action element of the state.

        Returns:
            The entry action element of the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getTheEntryAction()
        """

        return cast(IRPAction, self.wrap(self.call_com(lambda: self._com.getTheEntryAction())))

    def get_the_exit_action(self) -> IRPAction:
        """Returns the exit action element of the state.

        Returns:
            The exit action element of the state.

        Reference:
            com.telelogic.rhapsody.core.IRPState::getTheExitAction()
        """

        return cast(IRPAction, self.wrap(self.call_com(lambda: self._com.getTheExitAction())))

    def is_and(self) -> int:
        """Checks whether the state contains one or more And Lines.

        Returns:
            1 if the state contains one or more And Lines, 0 otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPState::isAnd()
        """
        return int(self.call_com(lambda: self._com.isAnd()))

    def is_compound(self) -> int:
        """Checks whether the state is a compound state.

        A compound state contains one or more substates.

        Returns:
            1 if the state is a compound state, 0 otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPState::isCompound()
        """
        return int(self.call_com(lambda: self._com.isCompound()))

    def is_leaf(self) -> int:
        """Checks whether the state is a leaf state.

        A leaf state does not contain any substates.

        Returns:
            1 if the state is a leaf state, 0 if the state contains one or more
            substates.

        Reference:
            com.telelogic.rhapsody.core.IRPState::isLeaf()
        """
        return int(self.call_com(lambda: self._com.isLeaf()))

    def is_root(self) -> int:
        """Checks whether the state is the root state of the statechart.

        Returns:
            1 if the state is the root state of the statechart, 0 otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPState::isRoot()
        """
        return int(self.call_com(lambda: self._com.isRoot()))

    def is_send_action_state(self) -> int:
        """Checks whether the state is a Send Action element.

        Returns:
            1 if it is a Send Action element, 0 otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPState::isSendActionState()
        """
        return int(self.call_com(lambda: self._com.isSendActionState()))

    def override_inheritance(self) -> None:
        """Breaks the inheritance relationship between this state and the base-class state.

        Note: A Java API probe reports ``RhapsodyRuntimeException: Not implemented``
        on Rhapsody 10.03, and the COM binding returns E_NOTIMPL on an inherited
        state. The member is a no-dispatch stub recorded in
        ``java_api_not_implemented``.

        Raises:
            NotImplementedError: Always; the Java API reports Not implemented.

        Reference:
            com.telelogic.rhapsody.core.IRPState::overrideInheritance()
        """
        raise NotImplementedError("overrideInheritance: Java API reports 'Not implemented'; see java_api_not_implemented.")

    def reset_entry_action_inheritance(self) -> IRPState:
        """Restores the entry action inheritance relationship with the base-class state.

        Returns:
            The state on which the method was called.

        Reference:
            com.telelogic.rhapsody.core.IRPState::resetEntryActionInheritance()
        """
        return IRPState(self.call_com(lambda: self._com.resetEntryActionInheritance()))

    def reset_exit_action_inheritance(self) -> IRPState:
        """Restores the exit action inheritance relationship with the base-class state.

        Returns:
            The state on which the method was called.

        Reference:
            com.telelogic.rhapsody.core.IRPState::resetExitActionInheritance()
        """
        return IRPState(self.call_com(lambda: self._com.resetExitActionInheritance()))

    def set_internal_transition(self, trig_val: str, guard_val: str, action_val: str) -> None:
        """Sets the internal transition for the state.

        Args:
            trig_val: The trigger to set for the internal transition.
            guard_val: The guard to set for the internal transition.
            action_val: The action to set for the internal transition.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setInternalTransition(
            java.lang.String trigVal, java.lang.String guardVal, java.lang.String actionVal)
        """
        self.call_com(lambda: self._com.setInternalTransition(trig_val, guard_val, action_val))

    def set_static_reaction(self, trig_val: str, guard_val: str, action_val: str) -> None:
        """Adds a new internal transition to the state.

        Args:
            trig_val: The trigger to set for the internal transition.
            guard_val: The guard to set for the internal transition.
            action_val: The action to set for the internal transition.

        Reference:
            com.telelogic.rhapsody.core.IRPState::setStaticReaction(
            java.lang.String trigVal, java.lang.String guardVal, java.lang.String actionVal)
        """
        self.call_com(lambda: self._com.setStaticReaction(trig_val, guard_val, action_val))

    def unoverride_inheritance(self) -> None:
        """Restores the inheritance relationship with the base-class state.

        Note: A Java API probe reports ``RhapsodyRuntimeException: Not implemented``
        on Rhapsody 10.03, and the COM binding returns E_NOTIMPL on an inherited
        state. The member is a no-dispatch stub recorded in
        ``java_api_not_implemented``.

        Raises:
            NotImplementedError: Always; the Java API reports Not implemented.

        Reference:
            com.telelogic.rhapsody.core.IRPState::unoverrideInheritance()
        """
        raise NotImplementedError("unoverrideInheritance: Java API reports 'Not implemented'; see java_api_not_implemented.")


IRPModelElement.register_wrapper("State", IRPState)
