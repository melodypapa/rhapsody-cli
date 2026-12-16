"""AbstractPackageAction — split from package_action.py."""

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class AbstractPackageAction(SessionAwareAction, ElementManagementAction):
    """Base class for package actions with common path validation.

    SWR_PKG_0005: Path Validation
    SWR_PKG_0010: Error Handling and Logging
    """

    def _resolve_and_validate_package(self, path: str) -> IRPModelElement:
        """Resolve path and validate it's a Package element.

        Args:
            path: Package path to resolve.

        Returns:
            Package COM object.

        Raises:
            CliExecutionError: If path not found or not a Package.
        """
        root = self._get_active_root()
        return self.resolve_and_validate_meta_classes(root, path, {"Package"}, label="Package", operation=f"resolve package path '{path}'")
