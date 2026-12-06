"""IRPExternalIDERegistry wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPExternalIDERegistry(IRPModelElement):
    """Wraps ``IRPExternalIDERegistry``."""

    # IRPExternalIDERegistry method parity checklist:
    # [x] progress_task_asynch_callback   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] progress_task_asynch_eliminate  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] send_ide_text_message           [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)  [x] docstring  [x] unit test  [ ] integration test
    # No deprecated IRPExternalIDERegistry methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this registry.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalIDERegistry::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def progress_task_asynch_callback(self, n_group_number: int, n_task_number: int) -> None:
        """Initiate progress task execution.

        Args:
            n_group_number: The group number of the task.
            n_task_number: The task number within the group.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalIDERegistry::progressTaskAsynchCallback(int nGroupNumber, int nTaskNumber)
        """
        self.call_com(lambda: self._com.ProgressTaskAsynchCallback(n_group_number, n_task_number))

    def progress_task_asynch_eliminate(self, n_group_number: int, n_task_number: int) -> None:
        """Initiate progress task execution.

        Args:
            n_group_number: The group number of the task.
            n_task_number: The task number within the group.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalIDERegistry::progressTaskAsynchEliminate(int nGroupNumber, int nTaskNumber)
        """
        self.call_com(lambda: self._com.ProgressTaskAsynchEliminate(n_group_number, n_task_number))

    def send_ide_text_message(self, message: str) -> None:
        """Send an IDE text message.

        Args:
            message: The text message to send to the IDE.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalIDERegistry::sendIDETextMessage(java.lang.String message)
        """
        self.call_com(lambda: self._com.SendIDETextMessage(message))
