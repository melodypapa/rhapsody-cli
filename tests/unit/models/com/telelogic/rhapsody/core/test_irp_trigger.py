"""Unit tests for the ``IRPTrigger`` wrapper."""

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger import IRPTrigger
from tests.unit.models.fakes import make_fake_element


class TestIRPTrigger:
    """Unit tests for the ``IRPTrigger`` COM bindings."""

    def test_is_model_element(self) -> None:
        fake = make_fake_element("Trigger", properties={"name": "Trg1"})
        trigger = IRPTrigger(fake)
        assert isinstance(trigger, IRPModelElement)
        assert trigger.name == "Trg1"

    def test_is_registered(self) -> None:
        fake = make_fake_element("Trigger", properties={"name": "Trg1"})
        wrapped = IRPModelElement.wrap(fake)
        assert isinstance(wrapped, IRPTrigger)

    def test_interface_item_trigger_meta_class_is_registered(self) -> None:
        fake = make_fake_element("InterfaceItemTrigger", properties={"name": "Trg1", "body": "touchdown"})

        wrapped = IRPModelElement.wrap(fake)

        assert isinstance(wrapped, IRPTrigger)
        assert wrapped.body == "touchdown"

    def test_body_reads_property(self) -> None:
        fake = make_fake_element("Trigger", properties={"body": "evt"})
        trigger = IRPTrigger(fake)
        assert trigger.body == "evt"

    def test_body_writes_property(self) -> None:
        fake = make_fake_element("Trigger", properties={"body": "evt"})
        trigger = IRPTrigger(fake)
        trigger.body = "evt2"
        assert fake.body == "evt2"

    def test_get_its_operation_wraps_result(self) -> None:
        fake = make_fake_element("Trigger")
        operation = make_fake_element("Operation", properties={"name": "op"})
        fake.getItsOperation.return_value = operation
        trigger = IRPTrigger(fake)
        result = trigger.get_its_operation()
        assert result is not None
        assert result.name == "op"
        fake.getItsOperation.assert_called_once_with()

    def test_get_its_operation_none(self) -> None:
        fake = make_fake_element("Trigger")
        fake.getItsOperation.return_value = None
        trigger = IRPTrigger(fake)
        assert trigger.get_its_operation() is None

    def test_is_operation_returns_int(self) -> None:
        fake = make_fake_element("Trigger")
        fake.isOperation.return_value = True
        trigger = IRPTrigger(fake)
        assert trigger.is_operation() == 1
        fake.isOperation.assert_called_once_with()

    def test_is_timeout_returns_int(self) -> None:
        fake = make_fake_element("Trigger")
        fake.isTimeout.return_value = True
        trigger = IRPTrigger(fake)
        assert trigger.is_timeout() == 1
        fake.isTimeout.assert_called_once_with()
