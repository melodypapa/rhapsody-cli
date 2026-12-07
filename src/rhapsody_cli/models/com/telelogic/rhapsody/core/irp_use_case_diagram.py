"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPUseCaseDiagram``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPUseCaseDiagram(IRPDiagram):
    """Wraps ``IRPUseCaseDiagram``: represents use case diagrams in a Rhapsody model."""

    # IRPUseCaseDiagram method parity checklist:
    # [inherited] IRPDiagram methods (covered by i_r_p_diagram checklist)

    # IRPUseCaseDiagram method parity checklist:
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPUseCaseDiagram methods; the interface owns no members.


IRPModelElement.register_wrapper("UseCaseDiagram", IRPUseCaseDiagram)
