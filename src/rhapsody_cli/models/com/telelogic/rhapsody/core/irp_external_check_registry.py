"""IRPExternalCheckRegistry wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPExternalCheckRegistry(IRPModelElement):
    """Wraps ``IRPExternalCheckRegistry``."""

    # IRPExternalCheckRegistry method parity checklist:
    # [x] append_failed_elements_comments [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)
    # [x] set_failed_elements_comments    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # No deprecated IRPExternalCheckRegistry methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this check registry.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalCheckRegistry::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def append_failed_elements_comments(self, str_val: str) -> None:
        """Appends comments for failed elements.

        Args:
            str_val: The comments string to append.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalCheckRegistry::appendFailedElementsComments(java.lang.String strVal)
        """
        self.call_com(lambda: self._com.appendFailedElementsComments(str_val))

    def set_failed_elements_comments(self, str_val: str) -> None:
        """Sets the comments for failed elements.

        Args:
            str_val: The comments string to set.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPExternalCheckRegistry::setFailedElementsComments(java.lang.String strVal)
        """
        self.call_com(lambda: self._com.setFailedElementsComments(str_val))
