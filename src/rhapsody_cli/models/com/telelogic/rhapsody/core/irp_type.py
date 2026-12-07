"""Wrappers for ``com.telelogic.rhapsody.core.IRPType``.

Canonical module for :class:`IRPType`; see the class requirement document at
``docs/requirements/com/telelogic/rhapsody/core/irp_type.md``.
"""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_enumeration_literal import IRPEnumerationLiteral
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


def _cast_type_dispatch(com_obj: object) -> object:
    """Cast a generic pywin model-element dispatch to the concrete type interface."""
    try:
        from win32com.client import CastTo, DispatchBaseClass
    except ImportError:
        return com_obj
    if isinstance(com_obj, DispatchBaseClass):
        return CastTo(com_obj, "IRPType")
    return com_obj


class IRPType(IRPClassifier):
    """Wraps ``IRPType``."""

    def __init__(self, com_obj: object) -> None:
        super().__init__(_cast_type_dispatch(com_obj))

    # IRPType method parity checklist:
    # [x] add_enumeration_literal        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPEnumerationLiteral]
    # [x] declaration                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] delete_enumeration_literal     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] enumeration_literals           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_array                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_enum                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_equal_to                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_implicit                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_kind_enumeration            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_kind_language               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_kind_struct                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_kind_typedef                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_kind_union                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_pointer                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_pointer_to_pointer           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_predefined                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_reference                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_reference_to_pointer         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_struct                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_template                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_typedef                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_typedef_constant           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_typedef_ordered            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_typedef_reference          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_union                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] kind                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] typedef_base_type             [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [x] typedef_multiplicity          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_classifier methods (covered by rp_classifier checklist)
    # [inherited] irp_model_element methods (covered by rp_model_element checklist)
    # [inherited] irp_unit methods (covered by rp_unit checklist)
    # No deprecated IRPType methods.

    def add_enumeration_literal(self, name: str) -> IRPEnumerationLiteral:
        """Adds an enumeration literal with the specified name to this type.

        Args:
            name: The name for the new enumeration literal.

        Returns:
            The enumeration literal that was created.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::addEnumerationLiteral(java.lang.String name)
        """

        return cast(IRPEnumerationLiteral, self.wrap(self.call_com(lambda: self._com.addEnumerationLiteral(name))))

    def delete_enumeration_literal(self, literal: IRPEnumerationLiteral) -> None:
        """Deletes the specified enumeration literal from this type.

        Args:
            literal: The enumeration literal to delete.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::deleteEnumerationLiteral(com.telelogic.rhapsody.core.IRPEnumerationLiteral literal)
        """
        self.call_com(lambda: self._com.deleteEnumerationLiteral(literal._com))

    @property
    def declaration(self) -> str:
        """Returns the declaration of the type.

        Returns:
            The declaration of the type.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getDeclaration()
        """
        return str(self.get_com_property(self._com, "declaration"))

    @declaration.setter
    def declaration(self, declaration: str) -> None:
        """Sets the declaration of the type.

        Args:
            declaration: The declaration to set for the type.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setDeclaration(java.lang.String declaration)
        """
        self.set_com_property(self._com, "declaration", declaration)

    @property
    def enumeration_literals(self) -> IRPCollection:
        """Returns the enumeration literals of the type.

        Returns:
            A collection of the type's enumeration literals.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getEnumerationLiterals()
        """
        return IRPCollection(self.get_com_property(self._com, "enumerationLiterals"))

    @property
    def is_predefined(self) -> int:
        """Returns whether the type is predefined.

        Returns:
            1 if the type is predefined, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getIsPredefined()
        """
        return int(self.get_com_property(self._com, "isPredefined"))

    @property
    def is_typedef(self) -> int:
        """Returns whether the type is a typedef.

        Returns:
            1 if the type is a typedef, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getIsTypedef()
        """
        return int(self.get_com_property(self._com, "isTypedef"))

    @property
    def is_typedef_constant(self) -> int:
        """Returns whether the typedef is a constant.

        Returns:
            1 if the typedef is a constant, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getIsTypedefConstant()
        """
        return int(self.get_com_property(self._com, "isTypedefConstant"))

    @is_typedef_constant.setter
    def is_typedef_constant(self, is_typedef_constant: int) -> None:
        """Sets whether the typedef is a constant.

        Args:
            is_typedef_constant: Use 1 to specify that the typedef is a constant,
                0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setIsTypedefConstant(int isTypedefConstant)
        """
        self.set_com_property(self._com, "isTypedefConstant", is_typedef_constant)

    @property
    def is_typedef_ordered(self) -> int:
        """Returns whether the typedef is ordered.

        Returns:
            1 if the typedef is ordered, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getIsTypedefOrdered()
        """
        return int(self.get_com_property(self._com, "isTypedefOrdered"))

    @is_typedef_ordered.setter
    def is_typedef_ordered(self, is_typedef_ordered: int) -> None:
        """Sets whether the typedef is ordered.

        Args:
            is_typedef_ordered: Use 1 to specify that the typedef is ordered,
                0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setIsTypedefOrdered(int isTypedefOrdered)
        """
        self.set_com_property(self._com, "isTypedefOrdered", is_typedef_ordered)

    @property
    def is_typedef_reference(self) -> int:
        """Returns whether the typedef is a reference.

        Returns:
            1 if the typedef is a reference, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getIsTypedefReference()
        """
        return int(self.get_com_property(self._com, "isTypedefReference"))

    @is_typedef_reference.setter
    def is_typedef_reference(self, is_typedef_reference: int) -> None:
        """Sets whether the typedef is a reference.

        Args:
            is_typedef_reference: Use 1 to specify that the typedef is a reference,
                0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setIsTypedefReference(int isTypedefReference)
        """
        self.set_com_property(self._com, "isTypedefReference", is_typedef_reference)

    @property
    def kind(self) -> str:
        """Returns the kind of the type.

        Returns:
            The kind of the type.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getKind()
        """
        return str(self.get_com_property(self._com, "kind"))

    @kind.setter
    def kind(self, kind: str) -> None:
        """Sets the kind of the type.

        Args:
            kind: The kind to set for the type.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setKind(java.lang.String kind)
        """
        self.set_com_property(self._com, "kind", kind)

    @property
    def typedef_base_type(self) -> IRPClassifier:
        """Returns the base type of the typedef.

        Returns:
            The base type of the typedef.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getTypedefBaseType()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "typedefBaseType")))

    @typedef_base_type.setter
    def typedef_base_type(self, typedef_base_type: IRPClassifier) -> None:
        """Sets the base type of the typedef.

        Args:
            typedef_base_type: The base type to set for the typedef.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setTypedefBaseType(com.telelogic.rhapsody.core.IRPClassifier typedefBaseType)
        """
        self.set_com_property(self._com, "typedefBaseType", typedef_base_type._com)

    @property
    def typedef_multiplicity(self) -> str:
        """Returns the multiplicity of the typedef.

        Returns:
            The multiplicity of the typedef.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::getTypedefMultiplicity()
        """
        return str(self.get_com_property(self._com, "typedefMultiplicity"))

    @typedef_multiplicity.setter
    def typedef_multiplicity(self, typedef_multiplicity: str) -> None:
        """Sets the multiplicity of the typedef.

        Args:
            typedef_multiplicity: The multiplicity to set for the typedef.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::setTypedefMultiplicity(java.lang.String typedefMultiplicity)
        """
        self.set_com_property(self._com, "typedefMultiplicity", typedef_multiplicity)

    def is_array(self) -> int:
        """Checks whether the type is an array.

        Returns:
            1 if the type is an array, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isArray()
        """
        return int(self.call_com(lambda: self._com.isArray()))

    def is_enum(self) -> int:
        """For types whose kind was set to Language, parses the declaration to see if the type is actually an enum.

        Returns:
            1 if the type is an enum, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isEnum()
        """
        return int(self.call_com(lambda: self._com.isEnum()))

    def is_equal_to(self) -> int:
        """Checks whether the type is an equal-to type.

        Returns:
            1 if the type is an equal-to type, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isEqualTo()
        """
        return int(self.call_com(lambda: self._com.isEqualTo()))

    def is_implicit(self) -> int:
        """Checks whether the type is implicit.

        Returns:
            1 if the type is implicit, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isImplicit()
        """
        return int(self.call_com(lambda: self._com.isImplicit()))

    def is_kind_enumeration(self) -> int:
        """Checks whether the kind of the type is Enumeration.

        Returns:
            1 if the kind of the type is Enumeration, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isKindEnumeration()
        """
        return int(self.call_com(lambda: self._com.isKindEnumeration()))

    def is_kind_language(self) -> int:
        """Checks whether the kind of the type was set to Language.

        Returns:
            1 if the kind of the type is Language, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isKindLanguage()
        """
        return int(self.call_com(lambda: self._com.isKindLanguage()))

    def is_kind_struct(self) -> int:
        """Checks whether the kind of the type is Structure.

        Returns:
            1 if the kind of the type is Structure, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isKindStruct()
        """
        return int(self.call_com(lambda: self._com.isKindStruct()))

    def is_kind_typedef(self) -> int:
        """Checks whether the kind of the type is Typedef.

        Returns:
            1 if the kind of the type is Typedef, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isKindTypedef()
        """
        return int(self.call_com(lambda: self._com.isKindTypedef()))

    def is_kind_union(self) -> int:
        """Checks whether the kind of the type is Union.

        Returns:
            1 if the kind of the type is Union, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isKindUnion()
        """
        return int(self.call_com(lambda: self._com.isKindUnion()))

    def is_pointer(self) -> int:
        """Checks whether the type is a pointer.

        Returns:
            1 if the type is a pointer, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isPointer()
        """
        return int(self.call_com(lambda: self._com.isPointer()))

    def is_pointer_to_pointer(self) -> int:
        """Checks whether the type is a pointer to a pointer.

        Returns:
            1 if the type is a pointer to a pointer, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isPointerToPointer()
        """
        return int(self.call_com(lambda: self._com.isPointerToPointer()))

    def is_reference(self) -> int:
        """Checks whether the type is a reference.

        Returns:
            1 if the type is a reference, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isReference()
        """
        return int(self.call_com(lambda: self._com.isReference()))

    def is_reference_to_pointer(self) -> int:
        """Checks whether the type is a reference to a pointer.

        Returns:
            1 if the type is a reference to a pointer, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isReferenceToPointer()
        """
        return int(self.call_com(lambda: self._com.isReferenceToPointer()))

    def is_struct(self) -> int:
        """For types whose kind was set to Language, parses the declaration to see if the type is actually a struct.

        Returns:
            1 if the type is a struct, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isStruct()
        """
        return int(self.call_com(lambda: self._com.isStruct()))

    def is_template(self) -> int:
        """Checks whether the type is a template.

        Returns:
            1 if the type is a template, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isTemplate()
        """
        return int(self.call_com(lambda: self._com.isTemplate()))

    def is_union(self) -> int:
        """For types whose kind was set to Language, parses the declaration to see if the type is actually a union.

        Returns:
            1 if the type is a union, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPType::isUnion()
        """
        return int(self.call_com(lambda: self._com.isUnion()))


IRPModelElement.register_wrapper("Type", IRPType)
