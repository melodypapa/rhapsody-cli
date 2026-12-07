"""Wraps ``com.telelogic.rhapsody.core.IRPHyperLink``."""

from __future__ import annotations

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPHyperLink(IRPDependency):
    """Wraps ``IRPHyperLink``: a hyperlink that extends ``IRPDependency``."""

    # addNewAggr returns a generic IRPModelElement dispatch; IRPDependency's
    # cast cannot be inherited, so declare the real interface to expose URL.
    _PYWIN_INTERFACE = "IRPHyperLink"

    # IRPHyperLink member parity checklist:
    # [deprecated] get_text_to_display, get_text_to_display_type, get_display_option - skipped (deprecated in Rhapsody Java API)
    # [cast] _PYWIN_INTERFACE = "IRPHyperLink"  (original: generic/foreign dispatch)
    # [x] url               [x] impl (property)  [x] docstring  [x] unit test  [x] integration test
    # [x] target            [x] impl (property)  [x] docstring  [x] unit test  [x] integration test
    # [x] get_display_option [x] impl (method)   [x] docstring  [x] unit test  [x] integration test
    # [x] set_display_option [x] impl (method)   [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_dependency / irp_model_element methods (covered by their own checklists)

    @property
    def url(self) -> str:
        """The URL of the hyperlink.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::getURL()
        """
        return str(self.get_com_property(self._com, "URL"))

    @url.setter
    def url(self, url: str) -> None:
        """Sets the URL of the hyperlink.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::setURL(java.lang.String url)
        """
        self.set_com_property(self._com, "URL", url)

    @property
    def target(self) -> IRPModelElement | None:
        """The target model element of the hyperlink, or ``None`` if unset.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::getTarget()
        """
        return self.wrap(self.get_com_property(self._com, "target"))

    @target.setter
    def target(self, target: IRPModelElement) -> None:
        """Sets the target model element of the hyperlink.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::setTarget(com.telelogic.rhapsody.core.IRPModelElement target)
        """
        self.set_com_property(self._com, "target", target._com)

    def get_display_option(self) -> None:
        """Deprecated Java member; the wrapper raises before COM dispatch.

        Note: JavaDoc declares ``void getDisplayOption(char pVal, String pDisplayName)``
        and marks it deprecated; use the text-to-display accessors instead.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::getDisplayOption(char pVal, java.lang.String pDisplayName)

        Raises:
            RhapsodyDeprecatedException: Always. The member is deprecated in the Java API.
        """

        raise RhapsodyDeprecatedException("getDisplayOption is deprecated; use getTextToDisplayType() and getTextToDisplay() instead.")

    def set_display_option(self, new_text_to_display_type: int, new_text_to_display: str) -> None:
        """Sets the display option for the hyperlink.

        Args:
            new_text_to_display_type: The text-to-display type value.
            new_text_to_display: The text to display for the hyperlink.

        Reference:
            com.telelogic.rhapsody.core.IRPHyperLink::setDisplayOption(int newTextToDisplayType, java.lang.String newTextToDisplay)
        """
        self.call_com(lambda: self._com.setDisplayOption(new_text_to_display_type, new_text_to_display))


IRPModelElement.register_wrapper("HyperLink", IRPHyperLink)
