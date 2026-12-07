"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPComponentDiagram``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPComponentDiagram(IRPDiagram):
    """Wraps ``IRPComponentDiagram``: represents component diagrams in Rhapsody models."""

    # IRPComponentDiagram method parity checklist:
    # [inherited] IRPDiagram methods (covered by i_r_p_diagram checklist)

    # IRPComponentDiagram method parity checklist:
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPComponentDiagram methods; the interface owns no members.


IRPModelElement.register_wrapper("ComponentDiagram", IRPComponentDiagram)
