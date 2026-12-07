"""IRPLiteralSpecification wrapper (com.telelogic.rhapsody.core)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_value_specification import IRPValueSpecification


class IRPLiteralSpecification(IRPValueSpecification):
    """The IRPLiteralSpecification interface is used in contexts where a single value must be stored.

    Reference:
        com.telelogic.rhapsody.core.IRPLiteralSpecification
    """

    # IRPLiteralSpecification method parity checklist:
    # [x] value                              [x] impl  [x] docstring  [x] unit test  [x] integration test

    @property
    def value(self) -> str:
        """Returns the stored value.

        Reference:
            com.telelogic.rhapsody.core.IRPLiteralSpecification::getValue()
        """
        return str(self.get_com_property(self._com, "value"))

    @value.setter
    def value(self, value: str) -> None:
        """Sets the value to store.

        Args:
            value: The value to store.

        Reference:
            com.telelogic.rhapsody.core.IRPLiteralSpecification::setValue(java.lang.String value)
        """
        self.set_com_property(self._com, "value", value)


IRPModelElement.register_wrapper("LiteralSpecification", IRPLiteralSpecification)
