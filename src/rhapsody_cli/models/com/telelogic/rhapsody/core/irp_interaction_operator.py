"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPInteractionOperator``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPInteractionOperator(IRPModelElement):
    """Wraps ``IRPInteractionOperator``: a combined fragment in an interaction.

    pywin32 exposes both JavaDoc accessors as COM properties, so
    ``interaction_operands`` is a read-only property and ``interaction_type``
    is a read/write property.
    """

    # IRPInteractionOperator method parity checklist:
    # [x] interaction_operands          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] interaction_type              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPInteractionOperator methods.

    @property
    def interaction_operands(self) -> IRPCollection:
        """Returns the operands of the interaction operator.

        Returns:
            The collection of interaction operands.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperator::getInteractionOperands()
        """
        return IRPCollection(self.get_com_property(self._com, "interactionOperands"))

    @property
    def interaction_type(self) -> str:
        """Returns the type of the interaction operator.

        Returns:
            The interaction operator type (for example ``alt`` or ``loop``).

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperator::getInteractionType()
        """
        return str(self.get_com_property(self._com, "interactionType"))

    @interaction_type.setter
    def interaction_type(self, interaction_type: str) -> None:
        """Sets the type of the interaction operator.

        Args:
            interaction_type: The interaction operator type.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOperator::setInteractionType(java.lang.String interactionType)
        """
        self.set_com_property(self._com, "interactionType", interaction_type)


IRPModelElement.register_wrapper("InteractionOperator", IRPInteractionOperator)
