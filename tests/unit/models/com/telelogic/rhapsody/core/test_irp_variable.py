"""Tests for rhapsody_cli.models.com.telelogic.rhapsody.core.IRPVariable."""

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPUnit
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_variable import IRPVariable
from tests.unit.models.fakes import make_fake_collection, make_fake_element


def test_variable_is_a_unit() -> None:
    fake = make_fake_element("Variable", properties={"name": "count"})
    variable = IRPVariable(fake)

    assert isinstance(variable, IRPUnit)
    assert variable.name == "count"


def test_variable_add_element_default_value_wraps_result() -> None:
    fake = make_fake_element("Variable")
    new_value = make_fake_element("Class", properties={"name": "Extra"})
    element = make_fake_element("Class", properties={"name": "Extra"})
    fake.addElementDefaultValue.return_value = new_value
    variable = IRPVariable(fake)

    result = variable.add_element_default_value(cast(IRPModelElement, IRPModelElement.wrap(element)))

    fake.addElementDefaultValue.assert_called_once_with(element)
    assert result.name == "Extra"


def test_variable_add_string_default_value_wraps_result() -> None:
    fake = make_fake_element("Variable")
    literal = make_fake_element("LiteralSpecification", properties={"name": "42"})
    fake.addStringDefaultValue.return_value = literal
    variable = IRPVariable(fake)

    result = variable.add_string_default_value("42")

    fake.addStringDefaultValue.assert_called_once_with("42")
    assert result.name == "42"


def test_variable_declaration_reads_com_property() -> None:
    fake = make_fake_element("Variable", properties={"declaration": "int*"})
    assert IRPVariable(fake).declaration == "int*"


def test_variable_declaration_writes_com_property() -> None:
    fake = make_fake_element("Variable")
    IRPVariable(fake).declaration = "int*"
    assert fake.declaration == "int*"


def test_variable_default_value_reads_com_property() -> None:
    fake = make_fake_element("Variable", properties={"defaultValue": "0"})
    assert IRPVariable(fake).default_value == "0"


def test_variable_default_value_writes_com_property() -> None:
    fake = make_fake_element("Variable")
    IRPVariable(fake).default_value = "42"
    assert fake.defaultValue == "42"


def test_variable_type_wraps_com_property() -> None:
    type_com = make_fake_element("Class", properties={"name": "int"})
    fake = make_fake_element("Variable", properties={"type": type_com})
    result = IRPVariable(fake).type
    assert isinstance(result, IRPClassifier)
    assert result.name == "int"


def test_variable_type_writes_com_property() -> None:
    fake = make_fake_element("Variable")
    type_fake = make_fake_element("Class", properties={"name": "int"})
    IRPVariable(fake).type = IRPClassifier(type_fake)
    assert fake.type is type_fake


def test_variable_value_specifications_wraps_com_property() -> None:
    inner = make_fake_element("Class", properties={"name": "Spec"})
    fake = make_fake_element("Variable", properties={"valueSpecifications": make_fake_collection([inner])})
    result = IRPVariable(fake).value_specifications
    assert isinstance(result, IRPCollection)
    assert [item.name for item in result] == ["Spec"]


def test_variable_set_type_declaration_delegates_to_com() -> None:
    fake = make_fake_element("Variable")
    IRPVariable(fake).set_type_declaration("int*")
    fake.setTypeDeclaration.assert_called_once_with("int*")


# =============================================================================
# IRPAttribute tests
# =============================================================================


def test_attribute_inherits_default_value_property() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"defaultValue": "true"})
    attribute = IRPAttribute(fake)

    assert attribute.default_value == "true"


def test_attribute_get_is_constant_returns_int() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isConstant": 1})
    attr = IRPAttribute(fake)
    assert attr.is_constant == 1


def test_attribute_get_is_constant_returns_zero() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isConstant": 0})
    attr = IRPAttribute(fake)
    assert attr.is_constant == 0


def test_attribute_get_is_ordered_returns_int() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isOrdered": 1})
    attr = IRPAttribute(fake)
    assert attr.is_ordered == 1


def test_attribute_get_is_ordered_returns_zero() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isOrdered": 0})
    attr = IRPAttribute(fake)
    assert attr.is_ordered == 0


def test_attribute_get_is_reference_returns_int() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isReference": 1})
    attr = IRPAttribute(fake)
    assert attr.is_reference == 1


def test_attribute_get_is_reference_returns_zero() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute", properties={"isReference": 0})
    attr = IRPAttribute(fake)
    assert attr.is_reference == 0


def test_attribute_set_is_constant_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_constant = True

    assert fake.isConstant == 1


def test_attribute_set_is_constant_false_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_constant = False

    assert fake.isConstant == 0


def test_attribute_set_is_ordered_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_ordered = True

    assert fake.isOrdered == 1


def test_attribute_set_is_ordered_false_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_ordered = False

    assert fake.isOrdered == 0


def test_attribute_set_is_reference_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_reference = True

    assert fake.isReference == 1


def test_attribute_set_is_reference_false_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute

    fake = make_fake_element("Attribute")
    attr = IRPAttribute(fake)

    attr.is_reference = False

    assert fake.isReference == 0
