"""Wrapper for ``com.telelogic.rhapsody.core.IRPVariable``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_value import IRPInstanceValue
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_literal_specification import IRPLiteralSpecification
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier


class IRPVariable(IRPUnit):
    """Wraps ``IRPVariable``: the base interface for typed elements that carry a type and default value."""

    # IRPVariable member parity checklist:
    # [x] add_element_default_value  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInstanceValue]
    # [x] add_string_default_value   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPLiteralSpecification]
    # [x] declaration                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] default_value              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] type                       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [x] value_specifications       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_type_declaration       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_unit / irp_model_element members (covered by their own checklists)
    # No deprecated IRPVariable members.

    def add_element_default_value(self, new_default_val: IRPModelElement) -> IRPInstanceValue:
        """For tags with multiplicity greater than 1, adds a model element as an additional value.

        Args:
            new_default_val: The model element to add as an additional default value.

        Returns:
            The wrapped ``IRPInstanceValue`` created for the new default value.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::addElementDefaultValue(com.telelogic.rhapsody.core.IRPModelElement newDefaultVal)
        """

        return cast(IRPInstanceValue, self.wrap(self.call_com(lambda: self._com.addElementDefaultValue(new_default_val._com))))

    def add_string_default_value(self, new_default_val: str) -> IRPLiteralSpecification:
        """For tags with multiplicity greater than 1, adds a string as an additional value.

        Args:
            new_default_val: The string to add as an additional default value.

        Returns:
            The wrapped ``IRPLiteralSpecification`` created for the new default value.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::addStringDefaultValue(java.lang.String newDefaultVal)
        """

        return cast(IRPLiteralSpecification, self.wrap(self.call_com(lambda: self._com.addStringDefaultValue(new_default_val))))

    @property
    def declaration(self) -> str:
        """Returns the type declaration if an on-the-fly type was used for the element.

        Returns:
            The on-the-fly type declaration, or an existing type's info if one was used.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::getDeclaration()
        """
        return str(self.get_com_property(self._com, "declaration"))

    @declaration.setter
    def declaration(self, declaration: str) -> None:
        """Specifies an on-the-fly declaration for the type of the element.

        Args:
            declaration: The on-the-fly type declaration to use instead of an existing type.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::setDeclaration(java.lang.String declaration)
        """
        self.set_com_property(self._com, "declaration", declaration)

    @property
    def default_value(self) -> str:
        """Returns the default value that was set for the variable.

        Returns:
            The default value as a string.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::getDefaultValue()
        """
        return str(self.get_com_property(self._com, "defaultValue"))

    @default_value.setter
    def default_value(self, default_value: str) -> None:
        """Sets a new default value for the variable.

        Args:
            default_value: The new default value.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::setDefaultValue(java.lang.String defaultValue)
        """
        self.set_com_property(self._com, "defaultValue", default_value)

    @property
    def type(self) -> IRPClassifier:
        """Returns the type of the variable.

        Returns:
            The wrapped ``IRPClassifier`` that is the type of the variable.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::getType()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier

        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "type")))

    @type.setter
    def type(self, type_: IRPClassifier) -> None:
        """Sets the type of the variable.

        Args:
            type_: The classifier to use as the variable's type.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::setType(com.telelogic.rhapsody.core.IRPClassifier type)
        """
        self.set_com_property(self._com, "type", type_._com)

    @property
    def value_specifications(self) -> IRPCollection:
        """Returns the initial values declared for elements with multiplicity greater than one.

        Returns:
            An ``IRPCollection`` of the declared initial value specifications.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::getValueSpecifications()
        """
        return IRPCollection(self.get_com_property(self._com, "valueSpecifications"))

    def set_type_declaration(self, new_val: str) -> None:
        """Specifies an on-the-fly type declaration, reusing a matching existing type if found.

        Args:
            new_val: The on-the-fly type declaration.

        Reference:
            com.telelogic.rhapsody.core.IRPVariable::setTypeDeclaration(java.lang.String newVal)
        """
        self.call_com(lambda: self._com.setTypeDeclaration(new_val))


IRPModelElement.register_wrapper("Variable", IRPVariable)
