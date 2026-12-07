"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPSequenceDiagram``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPSequenceDiagram(IRPDiagram):
    """Wraps ``IRPSequenceDiagram``: represents sequence diagrams in a Rhapsody model."""

    _PYWIN_INTERFACE = "IRPSequenceDiagram"

    # IRPSequenceDiagram method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPSequenceDiagram"  (original: generic/foreign dispatch)
    # [x] get_logical_collaboration      [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPCollaboration]
    # [x] get_related_use_cases           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPSequenceDiagram methods.

    def get_logical_collaboration(self) -> IRPCollaboration:
        """Returns the collaboration object underlying the sequence diagram.

        Returns:
            The IRPCollaboration object underlying the sequence diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPSequenceDiagram::getLogicalCollaboration()
        """
        result = self.call_com(lambda: self._com.getLogicalCollaboration())
        return cast(IRPCollaboration, self.wrap(result))

    def get_related_use_cases(self) -> IRPCollection:
        """Returns use cases related to this sequence diagram.

        For internal use only.

        Returns:
            A collection of use cases related to the sequence diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPSequenceDiagram::getRelatedUseCases()
        """
        return IRPCollection(self.call_com(lambda: self._com.getRelatedUseCases()))


IRPModelElement.register_wrapper("SequenceDiagram", IRPSequenceDiagram)
