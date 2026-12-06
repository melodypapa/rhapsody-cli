"""Unit tests for IRPExternalIDERegistry."""

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_ide_registry import IRPExternalIDERegistry
from tests.unit.models.fakes import make_fake_element


class TestIRPExternalIDERegistry:
    def test_interface_name_binding(self) -> None:
        fake = make_fake_element("ExternalIDERegistry", properties={"interfaceName": "IRPExternalIDERegistry"})
        assert IRPExternalIDERegistry(fake).interface_name == "IRPExternalIDERegistry"

    def test_progress_task_asynch_callback_binding(self) -> None:
        fake = make_fake_element("ExternalIDERegistry")
        IRPExternalIDERegistry(fake).progress_task_asynch_callback(1, 2)
        fake.ProgressTaskAsynchCallback.assert_called_once_with(1, 2)

    def test_progress_task_asynch_eliminate_binding(self) -> None:
        fake = make_fake_element("ExternalIDERegistry")
        IRPExternalIDERegistry(fake).progress_task_asynch_eliminate(1, 2)
        fake.ProgressTaskAsynchEliminate.assert_called_once_with(1, 2)

    def test_send_ide_text_message_binding(self) -> None:
        fake = make_fake_element("ExternalIDERegistry")
        IRPExternalIDERegistry(fake).send_ide_text_message("hello")
        fake.SendIDETextMessage.assert_called_once_with("hello")
