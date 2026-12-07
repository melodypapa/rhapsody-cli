"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPObjectModelDiagram``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPObjectModelDiagram(IRPDiagram):
    """Wraps ``IRPObjectModelDiagram``: represents object model diagrams in Rhapsody models."""

    # IRPObjectModelDiagram method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPObjectModelDiagram"  (original: generic/foreign dispatch)
    # [inherited] IRPDiagram methods (covered by i_r_p_diagram checklist)

    _PYWIN_INTERFACE = "IRPObjectModelDiagram"

    # IRPObjectModelDiagram method parity checklist:
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPObjectModelDiagram methods; the interface owns no members.


IRPModelElement.register_wrapper("ObjectModelDiagram", IRPObjectModelDiagram)
