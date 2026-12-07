"""Wrapper for ``com.telelogic.rhapsody.core.IRPTemplateInstantiationParameter``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPTemplateInstantiationParameter(IRPModelElement):
    """Wraps ``IRPTemplateInstantiationParameter``: one argument of a template instantiation."""

    # The instantiation-parameter collection returns IRPModelElement-typed
    # dispatches; cast to the real interface so the COM properties resolve.
    _PYWIN_INTERFACE = "IRPTemplateInstantiationParameter"

    # IRPTemplateInstantiationParameter member parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPTemplateInstantiationParameter"  (original: generic/foreign dispatch)
    # [x] arg_value  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] type       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [inherited] irp_model_element members (covered by irp_model_element checklist)
    # No deprecated IRPTemplateInstantiationParameter members.

    @property
    def arg_value(self) -> str:
        """Returns the argument value of this template instantiation parameter.

        Returns:
            The argument value as a string.

        Raises:
            RhapsodyRuntimeException: If the property cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateInstantiationParameter::getArgValue()
        """
        return str(self.get_com_property(self._com, "argValue"))

    @arg_value.setter
    def arg_value(self, arg_value: str) -> None:
        """Sets the argument value of this template instantiation parameter.

        Args:
            arg_value: The argument value to set.

        Raises:
            RhapsodyRuntimeException: If the property cannot be set.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateInstantiationParameter::setArgValue(java.lang.String argValue)
        """
        self.set_com_property(self._com, "argValue", arg_value)

    @property
    def type(self) -> IRPClassifier:
        """Returns the type of this template instantiation parameter.

        Returns:
            The classifier that types this instantiation parameter.

        Raises:
            RhapsodyRuntimeException: If the property cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateInstantiationParameter::getType()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "type")))

    @type.setter
    def type(self, type_: IRPClassifier) -> None:
        """Sets the type of this template instantiation parameter.

        Args:
            type_: The classifier to use as the type.

        Raises:
            RhapsodyRuntimeException: If the property cannot be set.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateInstantiationParameter::setType(com.telelogic.rhapsody.core.IRPClassifier type)
        """
        self.set_com_property(self._com, "type", type_._com)


IRPModelElement.register_wrapper("TemplateInstantiationParameter", IRPTemplateInstantiationParameter)
