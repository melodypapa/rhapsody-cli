"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPConstraint``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_annotation import IRPAnnotation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPConstraint(IRPAnnotation):
    """Wraps ``IRPConstraint``: a constraint element.

    The JavaDoc ``getConstraintsByMe`` accessor is exposed by pywin32 as a
    read-only ``constraintsByMe`` property.
    """

    _PYWIN_INTERFACE = "IRPConstraint"

    # IRPConstraint method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPConstraint"  (original: generic/foreign dispatch)
    # [x] constraints_by_me              [x] impl  [x] docstring  [x] unit test  [x] integration test (populated and empty states verified live)
    # [inherited] IRPAnnotation and IRPUnit methods
    # [inherited] IRPModelElement methods (covered by their own checklists)

    @property
    def constraints_by_me(self) -> IRPCollection:
        """Returns all model elements affected by this constraint.

        Returns:
            The affected elements as an ``IRPCollection``.

        Reference:
            com.telelogic.rhapsody.core.IRPConstraint::getConstraintsByMe()
        """
        return IRPCollection(self.get_com_property(self._com, "constraintsByMe"))


IRPModelElement.register_wrapper("Constraint", IRPConstraint)
