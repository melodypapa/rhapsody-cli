"""Integration coverage for IRPInstanceSlot.

The fixture is a real slot of an InstanceSpecification created through COM
and wrapped through pywin32's concrete interface. Every owned member is
exercised against that real element.
"""

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot import IRPInstanceSlot
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_specification import IRPInstanceSpecification


@pytest.mark.integration
def test_slot_property_returns_real_attribute(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    _spec, slot, _value_spec = spec_and_slot
    property_element = slot.slot_property
    assert property_element is not None
    assert property_element.name == "key"


@pytest.mark.integration
def test_values_contains_new_string_value(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    _spec, slot, _value_spec = spec_and_slot
    value = slot.add_string_value("sample")
    assert value in list(slot.values)


@pytest.mark.integration
def test_add_element_value_appends_value(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    _spec, slot, value_spec = spec_and_slot
    value = slot.add_element_value(value_spec)
    assert value in list(slot.values)


@pytest.mark.integration
def test_add_string_value_returns_literal(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    _spec, slot, _value_spec = spec_and_slot
    value = slot.add_string_value("literal")
    assert value is not None
    assert len(list(slot.values)) >= 1
