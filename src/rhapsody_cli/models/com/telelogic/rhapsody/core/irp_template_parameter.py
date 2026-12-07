"""Wrapper for ``com.telelogic.rhapsody.core.IRPTemplateParameter``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_variable import IRPVariable


class IRPTemplateParameter(IRPVariable):
    """Wraps ``IRPTemplateParameter``: a parameter of a Rhapsody template."""

    # addNewAggr("TemplateParameter", ...) returns an IRPModelElement-typed
    # dispatch; cast it to the real interface so the COM properties resolve.
    _PYWIN_INTERFACE = "IRPTemplateParameter"

    # IRPTemplateParameter member parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPTemplateParameter"  (original: generic/foreign dispatch)
    # [x] parameter_kind     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] representative     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPModelElement]
    # [x] set_class_type     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_variable / irp_unit / irp_model_element members (covered by their own checklists)
    # No deprecated IRPTemplateParameter members.

    @property
    def parameter_kind(self) -> str:
        """Returns the type of the template parameter.

        Returns:
            The type of the template parameter.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateParameter::getParameterKind()
        """
        return str(self.get_com_property(self._com, "parameterKind"))

    @parameter_kind.setter
    def parameter_kind(self, parameter_kind: str) -> None:
        """Specifies the type of the template parameter.

        Args:
            parameter_kind: The type to use for the template parameter.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateParameter::setParameterKind(java.lang.String parameterKind)
        """
        self.set_com_property(self._com, "parameterKind", parameter_kind)

    @property
    def representative(self) -> IRPModelElement:
        """Returns the representative of this template parameter (for internal use only).

        Returns:
            The representative model element of this template parameter.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateParameter::getRepresentative()
        """
        return cast(IRPModelElement, self.wrap(self.get_com_property(self._com, "representative")))

    @representative.setter
    def representative(self, representative: IRPModelElement) -> None:
        """Sets the representative of this template parameter (for internal use only).

        Args:
            representative: The representative model element to set.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateParameter::setRepresentative(com.telelogic.rhapsody.core.IRPModelElement representative)
        """
        self.set_com_property(self._com, "representative", representative._com)

    def set_class_type(self) -> None:
        """Sets the type of the parameter to "class".

        The JavaDoc declares ``void setClassType()`` with no parameters; the
        pywin32 catalog likewise exposes a zero-parameter method.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateParameter::setClassType()
        """
        self.call_com(lambda: self._com.setClassType())


IRPModelElement.register_wrapper("TemplateParameter", IRPTemplateParameter)
