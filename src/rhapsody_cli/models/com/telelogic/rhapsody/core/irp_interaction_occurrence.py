"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPInteractionOccurrence``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram


class IRPInteractionOccurrence(IRPModelElement):
    """Wraps ``IRPInteractionOccurrence``: a reference to another interaction.

    pywin32 exposes both JavaDoc accessors as COM properties, so
    ``message_points`` is a read-only property and
    ``reference_sequence_diagram`` is a read/write property.
    """

    # IRPInteractionOccurrence method parity checklist:
    # [x] message_points                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] reference_sequence_diagram    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSequenceDiagram]
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPInteractionOccurrence methods.

    @property
    def message_points(self) -> IRPCollection:
        """Returns the message points of the interaction occurrence.

        Returns:
            The collection of message points.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOccurrence::getMessagePoints()
        """
        return IRPCollection(self.get_com_property(self._com, "messagePoints"))

    @property
    def reference_sequence_diagram(self) -> IRPSequenceDiagram | None:
        """Returns the sequence diagram referenced by the interaction occurrence.

        Returns:
            The referenced sequence diagram, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOccurrence::getReferenceSequenceDiagram()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram

        return cast(IRPSequenceDiagram, self.wrap(self.get_com_property(self._com, "referenceSequenceDiagram")))

    @reference_sequence_diagram.setter
    def reference_sequence_diagram(self, reference_sequence_diagram: IRPSequenceDiagram) -> None:
        """Sets the sequence diagram referenced by the interaction occurrence.

        Args:
            reference_sequence_diagram: The referenced sequence diagram.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPInteractionOccurrence::setReferenceSequenceDiagram(com.telelogic.rhapsody.core.IRPSequenceDiagram referenceSequenceDiagram)
        """
        self.set_com_property(self._com, "referenceSequenceDiagram", reference_sequence_diagram._com)


IRPModelElement.register_wrapper("InteractionOccurrence", IRPInteractionOccurrence)
