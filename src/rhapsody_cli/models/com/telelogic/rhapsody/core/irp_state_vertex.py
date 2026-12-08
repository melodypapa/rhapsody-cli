"""Wraps ``com.telelogic.rhapsody.core.IRPStateVertex``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState


class IRPStateVertex(IRPModelElement):
    """Represents the characteristics shared by statechart elements.

    States, join/fork connectors, and condition connectors all derive from
    this interface.
    """

    # IRPStateVertex method parity checklist:
    # [x] add_flow                           [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] add_transition                     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] delete_transition                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_in_transitions                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_out_transitions                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] parent                             [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPState]

    def add_flow(self, type_: str, to: IRPStateVertex) -> IRPTransition:
        """Adds a control flow or object flow from this element to the specified element.

        Args:
            type_: The type of flow to create — valid values are ``"ControlFlow"``
                and ``"ObjectFlow"``.
            to: The target element for the new flow.

        Returns:
            The flow that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::addFlow(
            java.lang.String type, com.telelogic.rhapsody.core.IRPStateVertex to)
        """

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.addFlow(type_, to._com))))

    def add_transition(self, to: IRPStateVertex) -> IRPTransition:
        """Adds a transition from this element to the specified element.

        Args:
            to: The target element for the new transition.

        Returns:
            The transition that was created.

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::addTransition(
            com.telelogic.rhapsody.core.IRPStateVertex to)
        """

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.addTransition(to._com))))

    def delete_transition(self, transition: IRPTransition) -> None:
        """Deletes the specified transition.

        Args:
            transition: The transition to delete.

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::deleteTransition(
            com.telelogic.rhapsody.core.IRPTransition transition)
        """
        self.call_com(lambda: self._com.deleteTransition(transition._com))

    def get_in_transitions(self) -> IRPCollection:
        """Returns all of the transitions that enter the element.

        Internal transitions are also included in the returned collection. To
        identify which transitions are internal, use
        ``IRPTransition.is_static_reaction``.

        Returns:
            All the transitions that enter the element (collection of
            ``IRPTransition`` elements).

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::getInTransitions()
        """
        return IRPCollection(self.call_com(lambda: self._com.getInTransitions()))

    def get_out_transitions(self) -> IRPCollection:
        """Returns all of the transitions that exit the element.

        Internal transitions are also included in the returned collection. To
        identify which transitions are internal, use
        ``IRPTransition.is_static_reaction``.

        Returns:
            All the transitions that exit the element (collection of
            ``IRPTransition`` elements).

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::getOutTransitions()
        """
        return IRPCollection(self.call_com(lambda: self._com.getOutTransitions()))

    @property
    def parent(self) -> IRPState:
        """Returns the element's parent.

        If the element is not contained in a specific state, the root state of
        the diagram is returned.

        Returns:
            The element's parent.

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::getParent()
        """
        # Exception: a module-level import of IRPState closes a real cycle
        # (irp_state imports irp_state_vertex).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState

        return cast(IRPState, self.wrap(self.get_com_property(self._com, "parent")))

    @parent.setter
    def parent(self, parent: IRPState) -> None:
        """Sets the parent state of the element.

        Args:
            parent: The state that should serve as the parent of the element.

        Reference:
            com.telelogic.rhapsody.core.IRPStateVertex::setParent(
            com.telelogic.rhapsody.core.IRPState parent)
        """
        self.set_com_property(self._com, "parent", parent._com)


IRPModelElement.register_wrapper("StateVertex", IRPStateVertex)
