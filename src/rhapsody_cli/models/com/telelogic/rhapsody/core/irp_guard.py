"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPGuard``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPGuard(IRPModelElement):
    """Wraps ``IRPGuard``: the guard condition of a transition.

    pywin32 exposes ``getBody``/``setBody`` as the COM property ``body``, so the
    wrapper uses a read/write Python property.
    """

    # IRPGuard method parity checklist:
    # [x] body                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPGuard methods.

    @property
    def body(self) -> str:
        """Returns the guard condition text.

        Returns:
            The guard body text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGuard::getBody()
        """
        return str(self.get_com_property(self._com, "body"))

    @body.setter
    def body(self, body: str) -> None:
        """Sets the guard condition text.

        Args:
            body: The guard body text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGuard::setBody(java.lang.String body)
        """
        self.set_com_property(self._com, "body", body)


IRPModelElement.register_wrapper("Guard", IRPGuard)
