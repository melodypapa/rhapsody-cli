"""IRPInstanceSlot wrapper (com.telelogic.rhapsody.core)."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_value import IRPInstanceValue
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_literal_specification import IRPLiteralSpecification
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPInstanceSlot(IRPModelElement):
    """Wraps ``IRPInstanceSlot``: one property slot of an instance specification.

    JavaDoc ``getSlotProperty`` / ``setSlotProperty`` and ``getValues`` are
    exposed by pywin32 as the read/write ``slotProperty`` and read-only
    ``values`` properties, so the Python surface mirrors that shape.
    """

    # IRPInstanceSlot method parity checklist:
    # [x] add_element_value                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInstanceValue]
    # [x] add_string_value                   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPLiteralSpecification]
    # [x] slot_property                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] values                             [x] impl  [x] docstring  [x] unit test  [x] integration test

    def add_element_value(self, val: IRPModelElement) -> IRPInstanceValue:
        """Adds an element value to this instance slot.

        Args:
            val: The model element value to add.

        Returns:
            The ``IRPInstanceValue`` created for the element value.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSlot::addElementValue(com.telelogic.rhapsody.core.IRPModelElement val)
        """
        return cast(IRPInstanceValue, self.wrap(self.call_com(lambda: self._com.addElementValue(val._com))))

    def add_string_value(self, val: str) -> IRPLiteralSpecification:
        """Adds a string value to this instance slot.

        Args:
            val: The string value to add.

        Returns:
            The ``IRPLiteralSpecification`` created for the string value.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSlot::addStringValue(java.lang.String val)
        """
        return cast(IRPLiteralSpecification, self.wrap(self.call_com(lambda: self._com.addStringValue(val))))

    @property
    def slot_property(self) -> IRPModelElement | None:
        """Returns the slot property of this instance slot, or None if unset.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSlot::getSlotProperty()
        """
        return self.wrap(self.get_com_property(self._com, "slotProperty"))

    @slot_property.setter
    def slot_property(self, slot_property: IRPModelElement) -> None:
        """Sets the slot property of this instance slot.

        Args:
            slot_property: The property to set.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSlot::setSlotProperty(com.telelogic.rhapsody.core.IRPModelElement slotProperty)
        """
        self.set_com_property(self._com, "slotProperty", slot_property._com)

    @property
    def values(self) -> IRPCollection:
        """Returns the values of this instance slot.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSlot::getValues()
        """
        return IRPCollection(self.get_com_property(self._com, "values"))


IRPModelElement.register_wrapper("InstanceSlot", IRPInstanceSlot)
