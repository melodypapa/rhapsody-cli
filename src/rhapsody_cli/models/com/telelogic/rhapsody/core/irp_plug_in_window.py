"""IRPPlugInWindow wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPPlugInWindow(IRPModelElement):
    """Wraps ``IRPPlugInWindow``."""

    # IRPPlugInWindow method parity checklist:
    # [x] destroy_window                [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_docking                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_pos_string                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_window_handle              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_docking                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_pos_string                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_title                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] show_window                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)  [x] docstring  [x] unit test  [ ] integration test
    # No deprecated IRPPlugInWindow methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this plug-in window.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def destroy_window(self) -> None:
        """Destroy the window.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::destroyWindow()
        """
        self.call_com(lambda: self._com.DestroyWindow())

    def get_docking(self) -> int:
        """Get the docking mode.

        Returns:
            The current docking mode.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::getDocking()
        """
        return int(self.call_com(lambda: self._com.GetDocking()))

    def get_pos_string(self) -> str:
        """Get the position string.

        Returns:
            The position string of the window.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::getPosString()
        """
        return str(self.call_com(lambda: self._com.GetPosString()))

    def get_window_handle(self) -> int:
        """Get the window handle.

        Returns:
            The window handle.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::getWindowHandle()
        """
        return int(self.call_com(lambda: self._com.GetWindowHandle()))

    def set_docking(self, n_dock_pos: int) -> None:
        """Set the docking mode.

        Args:
            n_dock_pos: The docking position (0=floating, 1=top, 2=left, 3=right, 4=bottom).

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::setDocking(int nDockPos)
        """
        self.call_com(lambda: self._com.SetDocking(n_dock_pos))

    def set_pos_string(self, s_pos: str) -> None:
        """Set the position string.

        Args:
            s_pos: The position string to set.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::setPosString(java.lang.String sPos)
        """
        self.call_com(lambda: self._com.SetPosString(s_pos))

    def set_title(self, s_title: str) -> None:
        """Set the window title.

        Args:
            s_title: The title to set for the window.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::setTitle(java.lang.String sTitle)
        """
        self.call_com(lambda: self._com.SetTitle(s_title))

    def show_window(self, n_show: int) -> None:
        """Show or hide the window.

        Args:
            n_show: The show/hide flag.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPlugInWindow::showWindow(int nShow)
        """
        self.call_com(lambda: self._com.ShowWindow(n_show))
