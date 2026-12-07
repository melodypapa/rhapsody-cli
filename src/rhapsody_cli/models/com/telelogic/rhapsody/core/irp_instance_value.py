"""IRPInstanceValue wrapper (com.telelogic.rhapsody.core)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_value_specification import IRPValueSpecification


class IRPInstanceValue(IRPValueSpecification):
    """Wraps ``IRPInstanceValue``: stores a single model element as a value.

    The JavaDoc ``getValue`` / ``setValue`` pair is exposed by pywin32 as one
    read/write ``value`` property, so the wrapper uses ``get_com_property`` and
    ``set_com_property`` and exposes it as ``@property`` with a setter.
    """

    # IRPInstanceValue method parity checklist:
    # [x] value                              [x] impl  [x] docstring  [x] unit test  [x] integration test

    @property
    def value(self) -> IRPModelElement | None:
        """Returns the stored model element value, or None if not set.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceValue::getValue()
        """
        return self.wrap(self.get_com_property(self._com, "value"))

    @value.setter
    def value(self, value: IRPModelElement) -> None:
        """Sets the model element value to store.

        Args:
            value: The model element to store as the value.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceValue::setValue(com.telelogic.rhapsody.core.IRPModelElement value)
        """
        self.set_com_property(self._com, "value", value._com)


IRPModelElement.register_wrapper("InstanceValue", IRPInstanceValue)
