"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPStructureDiagram``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPStructureDiagram(IRPDiagram):
    """Wraps ``IRPStructureDiagram``: represents structure diagrams in a Rhapsody model."""

    # IRPStructureDiagram method parity checklist:
    # [inherited] IRPDiagram methods (covered by i_r_p_diagram checklist)

    # IRPStructureDiagram method parity checklist:
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPStructureDiagram methods; the interface owns no members.


IRPModelElement.register_wrapper("StructureDiagram", IRPStructureDiagram)
