"""Wrapper for the Java ``IRPRequirement`` interface."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_annotation import IRPAnnotation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPRequirement(IRPAnnotation):
    """Wraps ``IRPRequirement``: represents a requirement in the model."""

    # Override the IRPAnnotation base value so IRPModelElement's constructor
    # casts addNewAggr's generic dispatch to IRPRequirement, not IRPAnnotation
    # (which hides requirementID).
    _PYWIN_INTERFACE = "IRPRequirement"

    # IRPRequirement property parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPRequirement"  (original: generic/foreign dispatch)
    # [x] requirement_id  [x] getter  [x] setter  [x] unit test  [x] integration test
    # [x] requirement_id                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_annotation / irp_unit / irp_model_element methods

    @property
    def requirement_id(self) -> str:
        """Returns the ID that was set for the requirement.

        Returns:
            The requirement ID string.

        Reference:
            com.telelogic.rhapsody.core.IRPRequirement::getRequirementID()
        """
        return str(self.get_com_property(self._com, "requirementID"))

    @requirement_id.setter
    def requirement_id(self, requirement_id: str) -> None:
        """Sets the ID for the requirement.

        Args:
            requirement_id: The new requirement ID to set.

        Reference:
            com.telelogic.rhapsody.core.IRPRequirement::setRequirementID(java.lang.String requirementID)
        """
        self.set_com_property(self._com, "requirementID", requirement_id)


IRPModelElement.register_wrapper("Requirement", IRPRequirement)
