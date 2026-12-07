"""IRPSelection wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPSelection(IRPModelElement):
    """Wraps ``IRPSelection``: contains methods for cutting, copying, pasting, and deleting graphic elements on diagrams."""

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this selection.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    # IRPSelection method parity checklist:
    # [x] can_copy                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] can_cut                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] can_delete                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] can_paste                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] copy_selected                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] cut_selected                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] delete_selected               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)  [x] docstring  [x] unit test  [ ] integration test
    # [x] paste_selected                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # No deprecated IRPSelection methods.

    def can_copy(self) -> int:
        """Check whether the current selection can be copied.

        Returns:
            1 if the current selection can be copied, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::canCopy()
        """
        return int(self.call_com(lambda: self._com.canCopy()))

    def can_cut(self) -> int:
        """Check whether the current selection can be cut.

        Returns:
            1 if the current selection can be cut, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::canCut()
        """
        return int(self.call_com(lambda: self._com.canCut()))

    def can_delete(self) -> int:
        """Check whether the current selection can be deleted.

        Returns:
            1 if the current selection can be deleted, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::canDelete()
        """
        return int(self.call_com(lambda: self._com.canDelete()))

    def can_paste(self) -> int:
        """Check whether the item in the clipboard can be pasted to the diagram that has the focus.

        Returns:
            1 if the item in the clipboard can be pasted, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::canPaste()
        """
        return int(self.call_com(lambda: self._com.canPaste()))

    def copy_selected(self) -> int:
        """Copy the currently selected graphic element.

        Returns:
            1 if the copy operation was successful, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::copySelected()
        """
        return int(self.call_com(lambda: self._com.copySelected()))

    def cut_selected(self) -> int:
        """Cut the currently selected graphic element.

        Returns:
            1 if the cut operation was successful, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::cutSelected()
        """
        return int(self.call_com(lambda: self._com.cutSelected()))

    def delete_selected(self) -> int:
        """Delete the currently selected graphic element.

        Returns:
            1 if the delete operation was successful, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::deleteSelected()
        """
        return int(self.call_com(lambda: self._com.deleteSelected()))

    def paste_selected(self) -> int:
        """Paste the item in the clipboard to the diagram that has the focus.

        Returns:
            1 if the paste operation was successful, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPSelection::pasteSelected()
        """
        return int(self.call_com(lambda: self._com.pasteSelected()))
