"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPTransition``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action import IRPAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_guard import IRPGuard
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger import IRPTrigger

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex


class IRPTransition(IRPModelElement):
    """Wraps ``IRPTransition``: a transition in a statechart.

    pywin32 exposes ``isOverridden``, ``itsLabel``, ``itsSource``,
    ``itsStatechart``, and ``itsTarget`` as COM properties. The three writable
    ones are read/write Python properties; ``its_label`` is read-only because
    ``setItsLabel`` takes three arguments and therefore stays a method. The
    remaining JavaDoc members are COM methods.
    """

    # IRPTransition method parity checklist:
    # [x] get_inherits_from             [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] get_its_action                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPAction]
    # [x] get_its_guard                 [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGuard]
    # [x] get_its_trigger               [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTrigger]
    # [x] get_of_state                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPState]
    # [x] is_default_transition         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_overridden                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_static_reaction            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] its_compound_source           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] its_label                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] its_source                    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPStateVertex]
    # [x] its_statechart                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPStatechart]
    # [x] its_target                    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPStateVertex]
    # [x] override_inheritance          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] reset_label_inheritance       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] set_its_action                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPAction]
    # [x] set_its_guard                 [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGuard]
    # [x] set_its_label                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_its_trigger               [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTrigger]
    # [x] unoverride_inheritance        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPTransition methods.

    @property
    def is_overridden(self) -> int:
        """Returns ``1`` when the transition overrides an inherited transition.

        Returns:
            ``1`` if overridden, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getIsOverridden()
        """
        return int(self.get_com_property(self._com, "isOverridden"))

    @property
    def its_label(self) -> str:
        """Returns the label of the transition.

        Returns:
            The transition label text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsLabel()
        """
        return str(self.get_com_property(self._com, "itsLabel"))

    @property
    def its_source(self) -> IRPStateVertex | None:
        """Returns the source state vertex of the transition.

        Returns:
            The source state vertex, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsSource()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex

        return cast(IRPStateVertex, self.wrap(self.get_com_property(self._com, "itsSource")))

    @its_source.setter
    def its_source(self, its_source: IRPStateVertex) -> None:
        """Sets the source state vertex of the transition.

        Args:
            its_source: The source state vertex.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsSource(com.telelogic.rhapsody.core.IRPStateVertex itsSource)
        """
        self.set_com_property(self._com, "itsSource", its_source._com)

    @property
    def its_statechart(self) -> IRPStatechart | None:
        """Returns the statechart that owns the transition.

        Returns:
            The owning statechart, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsStatechart()
        """

        return cast(IRPStatechart, self.wrap(self.get_com_property(self._com, "itsStatechart")))

    @its_statechart.setter
    def its_statechart(self, its_statechart: IRPStatechart) -> None:
        """Sets the statechart that owns the transition.

        Args:
            its_statechart: The owning statechart.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsStatechart(com.telelogic.rhapsody.core.IRPStatechart itsStatechart)
        """
        self.set_com_property(self._com, "itsStatechart", its_statechart._com)

    @property
    def its_target(self) -> IRPStateVertex | None:
        """Returns the target state vertex of the transition.

        Returns:
            The target state vertex, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsTarget()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex

        return cast(IRPStateVertex, self.wrap(self.get_com_property(self._com, "itsTarget")))

    @its_target.setter
    def its_target(self, its_target: IRPStateVertex) -> None:
        """Sets the target state vertex of the transition.

        Args:
            its_target: The target state vertex.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsTarget(com.telelogic.rhapsody.core.IRPStateVertex itsTarget)
        """
        self.set_com_property(self._com, "itsTarget", its_target._com)

    def get_inherits_from(self) -> IRPTransition | None:
        """Returns the transition this transition inherits from.

        Returns:
            The inherited transition, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getInheritsFrom()
        """
        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.getInheritsFrom())))

    def get_its_action(self) -> IRPAction | None:
        """Returns the action of the transition.

        Returns:
            The transition action, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsAction()
        """

        return cast(IRPAction, self.wrap(self.call_com(lambda: self._com.getItsAction())))

    def get_its_guard(self) -> IRPGuard | None:
        """Returns the guard of the transition.

        Returns:
            The transition guard, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsGuard()
        """

        return cast(IRPGuard, self.wrap(self.call_com(lambda: self._com.getItsGuard())))

    def get_its_trigger(self) -> IRPTrigger | None:
        """Returns the trigger of the transition.

        Returns:
            The transition trigger, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getItsTrigger()
        """

        return cast(IRPTrigger, self.wrap(self.call_com(lambda: self._com.getItsTrigger())))

    def get_of_state(self) -> IRPState | None:
        """Returns the state that owns the transition.

        Returns:
            The owning state, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::getOfState()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState

        return cast(IRPState, self.wrap(self.call_com(lambda: self._com.getOfState())))

    def is_default_transition(self) -> int:
        """Returns ``1`` when the transition is the default transition.

        Returns:
            ``1`` if this is a default transition, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::isDefaultTransition()
        """
        return int(self.call_com(lambda: self._com.isDefaultTransition()))

    def is_static_reaction(self) -> int:
        """Returns ``1`` when the transition is a static reaction.

        Returns:
            ``1`` if this is a static reaction, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::isStaticReaction()
        """
        return int(self.call_com(lambda: self._com.isStaticReaction()))

    def its_compound_source(self) -> IRPCollection:
        """Returns the compound source state vertices of the transition.

        Returns:
            The collection of compound source state vertices.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::itsCompoundSource()
        """
        return IRPCollection(self.call_com(lambda: self._com.itsCompoundSource()))

    def override_inheritance(self) -> None:
        """Breaks the inheritance relationship with the base transition.

        Note: The Java API probe reports ``RhapsodyRuntimeException: Not
        implemented`` for this member, matching the COM ``E_NOTIMPL`` result.
        The catalog-exposed COM member is therefore replaced by a no-dispatch
        stub recorded in ``java_api_not_implemented``.

        Raises:
            NotImplementedError: Always; the Java API reports Not implemented.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::overrideInheritance()
        """
        raise NotImplementedError("overrideInheritance: Java API reports 'Not implemented'; see java_api_not_implemented.")

    def reset_label_inheritance(self) -> IRPTransition:
        """Resets the label inheritance of the transition.

        Returns:
            The transition itself.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::resetLabelInheritance()
        """
        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.resetLabelInheritance())))

    def set_its_action(self, action: str) -> IRPAction:
        """Sets the action of the transition.

        Args:
            action: The action text.

        Returns:
            The action element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsAction(java.lang.String action)
        """

        return cast(IRPAction, self.wrap(self.call_com(lambda: self._com.setItsAction(action))))

    def set_its_guard(self, guard: str) -> IRPGuard:
        """Sets the guard of the transition.

        Args:
            guard: The guard text.

        Returns:
            The guard element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsGuard(java.lang.String guard)
        """

        return cast(IRPGuard, self.wrap(self.call_com(lambda: self._com.setItsGuard(guard))))

    def set_its_label(self, trigger: str, guard: str, action: str) -> None:
        """Sets the trigger, guard, and action portions of the transition label.

        Args:
            trigger: The trigger text.
            guard: The guard text.
            action: The action text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsLabel(java.lang.String trigger, java.lang.String guard, java.lang.String action)
        """
        self.call_com(lambda: self._com.setItsLabel(trigger, guard, action))

    def set_its_trigger(self, trigger: str) -> IRPTrigger:
        """Sets the trigger of the transition.

        Args:
            trigger: The trigger text.

        Returns:
            The trigger element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::setItsTrigger(java.lang.String trigger)
        """

        return cast(IRPTrigger, self.wrap(self.call_com(lambda: self._com.setItsTrigger(trigger))))

    def unoverride_inheritance(self) -> None:
        """Restores the base transition's inheritance.

        Note: The Java API probe reports ``RhapsodyRuntimeException: Not
        implemented`` for this member, matching the COM ``E_NOTIMPL`` result.
        The catalog-exposed COM member is therefore replaced by a no-dispatch
        stub recorded in ``java_api_not_implemented``.

        Raises:
            NotImplementedError: Always; the Java API reports Not implemented.

        Reference:
            com.telelogic.rhapsody.core.IRPTransition::unoverrideInheritance()
        """
        raise NotImplementedError("unoverrideInheritance: Java API reports 'Not implemented'; see java_api_not_implemented.")


IRPModelElement.register_wrapper("Transition", IRPTransition)
