"""Wraps ``com.telelogic.rhapsody.core.IRPAssociationRole``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPAssociationRole(IRPInstance):
    """Wraps ``IRPAssociationRole``: an association role that extends ``IRPInstance``."""

    # IRPAssociationRole member parity checklist:
    # [x] get_classifier_roles  [x] impl (method)     [x] docstring  [x] unit test  [x] integration test
    # [x] get_formal_relations  [x] impl (method)     [x] docstring  [x] unit test  [x] integration test
    # [x] role_type             [x] impl (property)  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [inherited] irp_instance / irp_relation / irp_unit / irp_model_element methods (covered by their own checklists)
    # No deprecated IRPAssociationRole methods.

    def get_classifier_roles(self) -> IRPCollection:
        """Returns the classifier roles associated with this association role.

        Returns:
            An ``IRPCollection`` of classifier roles.

        Reference:
            com.telelogic.rhapsody.core.IRPAssociationRole::getClassifierRoles()
        """
        return IRPCollection(self.call_com(lambda: self._com.getClassifierRoles()))

    def get_formal_relations(self) -> IRPCollection:
        """Returns the formal relations for this association role.

        Returns:
            An ``IRPCollection`` of relations.

        Reference:
            com.telelogic.rhapsody.core.IRPAssociationRole::getFormalRelations()
        """
        return IRPCollection(self.call_com(lambda: self._com.getFormalRelations()))

    @property
    def role_type(self) -> IRPClassifier:
        """The classifier that is the role type for this association role.

        Reference:
            com.telelogic.rhapsody.core.IRPAssociationRole::getRoleType()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "roleType")))


IRPModelElement.register_wrapper("AssociationRole", IRPAssociationRole)
