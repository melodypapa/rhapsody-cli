"""Integration coverage for IRPInstanceSpecification.

The two NotImplementedError stubs are asserted without COM dispatch. The
populated cases use a real InstanceSpecification created through COM, then
wrap it through pywin32's concrete interface.
"""

from unittest.mock import MagicMock

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot import IRPInstanceSlot
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_specification import IRPInstanceSpecification


def test_add_instance_slot_stub() -> None:
    spec = IRPInstanceSpecification(MagicMock())
    with pytest.raises(NotImplementedError):
        spec.add_instance_slot("slot", MagicMock())


def test_is_root_instance_specification_stub() -> None:
    spec = IRPInstanceSpecification(MagicMock())
    with pytest.raises(NotImplementedError):
        spec.is_root_instance_specification()


@pytest.mark.integration
def test_classifier_returns_real_classifier(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    spec, _slot, _value_spec = spec_and_slot
    classifier = spec.classifier
    assert classifier is not None
    assert classifier.name == "SpecCls"


@pytest.mark.integration
def test_instance_slots_contains_real_slot(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    spec, slot, _value_spec = spec_and_slot
    assert slot in list(spec.instance_slots)


@pytest.mark.integration
def test_populate_slots_succeeds_on_real_specification(spec_and_slot: tuple[IRPInstanceSpecification, IRPInstanceSlot, IRPInstanceSpecification]) -> None:
    spec, _slot, _value_spec = spec_and_slot
    spec.populate_slots()
