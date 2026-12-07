"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPInteractionOperand``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPInteractionOperand(IRPCollaboration):
    """Wraps ``IRPInteractionOperand``: an operand of a combined fragment.

    pywin32 exposes ``containedMessages`` as a read-only COM property and the
    ``getInteractionConstraint``/``setInteractionConstraint`` pair as the
    writable ``interactionConstraint`` property.
    """

    # IRPInteractionOperand method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPInteractionOperand"  (original: generic/foreign dispatch)
    # [x] contained_messages            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] interaction_constraint        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_collaboration methods (covered by irp_collaboration checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPInteractionOperand methods.

    # Generic collection dispatches only expose IRPCollaboration members; cast
    # to the concrete interface so containedMessages/interactionConstraint work.
    _PYWIN_INTERFACE = "IRPInteractionOperand"

    @property
    def contained_messages(self) -> IRPCollection:
        """Returns the messages contained in the interaction operand.

        Returns:
            The collection of contained messages.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperand::getContainedMessages()
        """
        return IRPCollection(self.get_com_property(self._com, "containedMessages"))

    @property
    def interaction_constraint(self) -> str:
        """Returns the interaction constraint of the operand.

        Returns:
            The interaction constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperand::getInteractionConstraint()
        """
        return str(self.get_com_property(self._com, "interactionConstraint"))

    @interaction_constraint.setter
    def interaction_constraint(self, interaction_constraint: str) -> None:
        """Sets the interaction constraint of the operand.

        Args:
            interaction_constraint: The interaction constraint text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperand::setInteractionConstraint(java.lang.String interactionConstraint)
        """
        self.set_com_property(self._com, "interactionConstraint", interaction_constraint)


IRPModelElement.register_wrapper("InteractionOperand", IRPInteractionOperand)
