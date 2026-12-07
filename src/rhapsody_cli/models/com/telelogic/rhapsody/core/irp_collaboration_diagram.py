"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPCollaborationDiagram``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPCollaborationDiagram(IRPDiagram):
    """Wraps ``IRPCollaborationDiagram``: represents collaboration diagrams in a Rhapsody model."""

    # IRPCollaborationDiagram method parity checklist:
    # [x] get_logical_collaboration      [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPCollaboration]
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPCollaborationDiagram methods.

    def get_logical_collaboration(self) -> IRPCollaboration:
        """Returns the collaboration object underlying the collaboration diagram.

        Returns:
            The IRPCollaboration object underlying the collaboration diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPCollaborationDiagram::getLogicalCollaboration()
        """
        result = self.call_com(lambda: self._com.getLogicalCollaboration())
        return cast(IRPCollaboration, self.wrap(result))


IRPModelElement.register_wrapper("CollaborationDiagram", IRPCollaborationDiagram)
