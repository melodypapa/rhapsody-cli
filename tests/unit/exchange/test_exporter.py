"""Tests for RhapsodyExporter.

UTS_XCH_00065: export returns dict with version, project, rhapsody-model keys
UTS_XCH_00066: export includes project name from container
UTS_XCH_00067: _export_element dispatches Package
UTS_XCH_00068: _export_element dispatches Class
UTS_XCH_00069: _export_operation emits return_type, is_static, arguments
UTS_XCH_00070: _export_argument emits data_type and direction
UTS_XCH_00071: _export_attribute emits data_type, visibility, multiplicity, is_static
UTS_XCH_00072: _export_type emits kind and enumeration literals
UTS_XCH_00073: _export_type emits children for Structure kind
UTS_XCH_00074: _export_object emits classifier
UTS_XCH_00075: _export_enumeration_literal emits name only
UTS_XCH_00076: _export_stereotypes returns names
UTS_XCH_00077: _export_tags returns name/value dict
UTS_XCH_00078: _export_element reports an unreadable element and keeps going
UTS_XCH_00079: _export_element attaches stereotypes and tags
UTS_XCH_00080: _export_dependency emits depends_on
UTS_XCH_00081: _export_generalization emits base_class, visibility, is_virtual
UTS_XCH_00082: _export_relation emits relation_type, from, to, extras
UTS_XCH_00083: _export_port emits flags, contract, interfaces
UTS_XCH_00084: _export_event emits base_event and super_event
UTS_XCH_00085: _export_event_reception emits event reference
UTS_XCH_00096: every metaclass without a curated exporter is exported structurally
UTS_XCH_00100: element description round-trips as a common field
UTS_XCH_00101: tags are read through the pywin32 ``value`` property
"""

import logging
from types import SimpleNamespace
from typing import TYPE_CHECKING, Dict, Generator, List, Optional, cast
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.exchange.exporter import _EXPORTERS, RhapsodyExporter
from rhapsody_cli.exchange.schema import ExchangeSchema
from rhapsody_cli.models import register_all_wrappers
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
from rhapsody_cli.models.core import ComHelper

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject

# Populate the meta-class -> wrapper registry so the "nothing is skipped" test
# below can enumerate every metaclass the live wrapper machinery knows.
register_all_wrappers()


class _UnreadableElement:
    """Fake element whose name cannot be read (its COM object is gone)."""

    meta_class = "Comment"

    def get_meta_class(self) -> str:
        """Makes the exporter keep this object as-is instead of wrapping it."""
        return self.meta_class

    @property
    def name(self) -> str:
        raise RuntimeError("gone")


def _make_exporter(project: Optional[IRPModelElement] = None) -> RhapsodyExporter:
    """Build a RhapsodyExporter with mocked app and project."""
    exporter = RhapsodyExporter.__new__(RhapsodyExporter)
    exporter.app = MagicMock()
    exporter.project = cast(Optional["IRPProject"], project)
    return exporter


class TestSafeRead:
    """_safe_read returns None on any read failure instead of raising."""

    def test_returns_value(self) -> None:
        exporter = _make_exporter()

        assert exporter._safe_read(lambda: "abc") == "abc"

    def test_returns_none_on_exception(self) -> None:
        exporter = _make_exporter()

        def _boom() -> str:
            raise RhapsodyRuntimeException("COM said no")

        assert exporter._safe_read(_boom) is None


class TestCollectionNames:
    """_collection_names reads a 1-based IRPCollection statically."""

    def test_reads_names_from_collection(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        collection.count = 2
        member_a, member_b = MagicMock(), MagicMock()
        member_a.name, member_b.name = "a", "b"  # assign post-construction: name kwarg sets the repr name
        collection.get_item.side_effect = [member_a, member_b]

        names = exporter._collection_names(cast("IRPCollection", collection))

        assert names == ["a", "b"]

    def test_returns_empty_for_none(self) -> None:
        exporter = _make_exporter()

        assert exporter._collection_names(None) == []


def _fake(meta_class: str, name: str, **attrs: object) -> MagicMock:
    """A fake element with empty collections and a blank description.

    Every collection a curated exporter iterates is a real empty list, so a
    reading mistake surfaces as a wrong value instead of a swallowed TypeError.
    """
    element = MagicMock()
    element.meta_class = meta_class
    element.name = name
    element.description = ""
    element.stereotypes = []
    element.all_tags = []
    element.get_nested_elements.return_value = []
    for collection in ("arguments", "enumeration_literals", "provided_interfaces", "required_interfaces"):
        setattr(element, collection, [])
    for key, value in attrs.items():
        setattr(element, key, value)
    return element


class TestExport:
    """UTS_XCH_00065, UTS_XCH_00066: export() top-level dict shape."""

    def test_returns_dict_with_required_keys(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "MyProject"
        project.get_nested_elements.return_value = []
        exporter = _make_exporter()

        result = exporter.export(project)

        assert result["version"] == ExchangeSchema.SCHEMA_VERSION
        assert result["project"] == "MyProject"
        assert result["rhapsody-model"] == []

    def test_includes_project_name_from_container(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "TopLevel"
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.name = "Sub"
        pkg.owner = project
        pkg.get_nested_elements.return_value = []
        exporter = _make_exporter()

        result = exporter.export(pkg)

        assert result["project"] == "TopLevel"

    def test_includes_exported_children(self) -> None:
        cls = MagicMock()
        cls.meta_class = "Class"
        cls.name = "Widget"
        cls.get_nested_elements.return_value = []
        cls.stereotypes = []
        cls.all_tags = []
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "P"
        project.get_nested_elements.return_value = [cls]
        exporter = _make_exporter()

        result = exporter.export(project)

        model_list = cast(List[Dict[str, object]], result["rhapsody-model"])
        assert len(model_list) == 1
        assert model_list[0]["name"] == "Widget"
        assert model_list[0]["type"] == "Class"


class TestExportPackage:
    """UTS_XCH_00067: _export_package."""

    def test_emits_name_type_and_children(self) -> None:
        child = MagicMock()
        child.meta_class = "Class"
        child.name = "Inner"
        child.get_nested_elements.return_value = []
        child.stereotypes = []
        child.all_tags = []
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.name = "Outer"
        pkg.get_nested_elements.return_value = [child]
        pkg.stereotypes = []
        pkg.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(pkg)

        assert result is not None
        assert result["name"] == "Outer"
        assert result["type"] == "Package"
        assert "children" in result
        children = cast(List[Dict[str, object]], result["children"])
        assert children[0]["name"] == "Inner"


class TestExportClass:
    """UTS_XCH_00068: _export_class."""

    def test_emits_name_type(self) -> None:
        cls = MagicMock()
        cls.meta_class = "Class"
        cls.name = "Widget"
        cls.get_nested_elements.return_value = []
        cls.stereotypes = []
        cls.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(cls)

        assert result is not None
        assert result["name"] == "Widget"
        assert result["type"] == "Class"


class TestExportOperation:
    """UTS_XCH_00069: _export_operation."""

    def test_emits_return_type_is_static_and_arguments(self) -> None:
        return_classifier = SimpleNamespace(name="int")
        arg = MagicMock()
        arg.meta_class = "Argument"
        arg.name = "x"
        arg.type = return_classifier
        arg.argument_direction = "in"
        arg.stereotypes = []
        arg.all_tags = []
        op = MagicMock()
        op.meta_class = "Operation"
        op.name = "reset"
        op.returns = return_classifier
        op.is_static = True
        op.arguments = [arg]
        op.stereotypes = []
        op.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(op)

        assert result is not None
        assert result["return_type"] == "int"
        assert result["is_static"] is True
        arguments = cast(List[Dict[str, object]], result["arguments"])
        assert len(arguments) == 1
        assert arguments[0]["name"] == "x"
        assert arguments[0]["data_type"] == "int"
        assert arguments[0]["direction"] == "in"


class TestExportReferencePaths:
    """Reference fields export full paths relative to the export root."""

    def test_reference_strips_export_root_prefix(self) -> None:
        exporter = _make_exporter()
        exporter._root_path = "Root"
        target = MagicMock()
        target.name = "Iface"
        target.get_full_path_name.return_value = "Root::Pkg::Iface"

        assert exporter._reference(target) == "Pkg::Iface"

    def test_reference_appends_name_when_path_ends_at_owner(self) -> None:
        exporter = _make_exporter()
        exporter._root_path = "Root"
        target = MagicMock()
        target.name = "port_0_implicitContract"
        target.get_full_path_name.return_value = "Root::Pkg::port_0"

        assert exporter._reference(target) == "Pkg::port_0::port_0_implicitContract"

    def test_reference_splits_dotted_owner_segment(self) -> None:
        exporter = _make_exporter()
        exporter._root_path = "Root"
        target = MagicMock()
        target.name = "ExampleElement"
        target.get_full_path_name.return_value = "Root::Owner.ExampleElement"

        assert exporter._reference(target) == "Owner::ExampleElement"

    def test_returns_name_when_full_path_is_unavailable(self) -> None:
        exporter = _make_exporter()
        target = SimpleNamespace(name="int")

        assert exporter._reference(target) == "int"


class TestExportArgument:
    """UTS_XCH_00070: _export_argument."""

    def test_emits_data_type_and_direction(self) -> None:
        classifier = MagicMock()
        classifier.name = "String"
        arg = MagicMock()
        arg.meta_class = "Argument"
        arg.name = "name"
        arg.type = classifier
        arg.argument_direction = "in"
        arg.stereotypes = []
        arg.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(arg)

        assert result is not None
        assert result["name"] == "name"
        assert result["type"] == "Argument"
        assert result["data_type"] == "String"
        assert result["direction"] == "in"


class TestExportAttribute:
    """UTS_XCH_00071: _export_attribute."""

    def test_emits_all_fields(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        attr = MagicMock()
        attr.meta_class = "Attribute"
        attr.name = "count"
        attr.type = classifier
        attr.visibility = "public"
        attr.multiplicity = "1"
        attr.is_static = False
        attr.stereotypes = []
        attr.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(attr)

        assert result is not None
        assert result["data_type"] == "int"
        assert result["visibility"] == "public"
        assert result["multiplicity"] == "1"
        assert result["is_static"] is False


class TestExportType:
    """UTS_XCH_00072, UTS_XCH_00073: _export_type."""

    def test_emits_kind_and_enumeration_literals(self) -> None:
        literal = MagicMock()
        literal.meta_class = "EnumerationLiteral"
        literal.name = "RED"
        literal.stereotypes = []
        literal.all_tags = []
        type_element = MagicMock()
        type_element.meta_class = "Type"
        type_element.name = "Color"
        type_element.kind = "Enumeration"
        type_element.enumeration_literals = [literal]
        type_element.get_nested_elements.return_value = []
        type_element.stereotypes = []
        type_element.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(type_element)

        assert result is not None
        assert result["kind"] == "Enumeration"
        assert "literals" in result
        literals = cast(List[Dict[str, object]], result["literals"])
        assert literals[0]["name"] == "RED"

    def test_emits_children_for_structure_kind(self) -> None:
        child = MagicMock()
        child.meta_class = "Attribute"
        child.name = "x"
        child.type = None
        child.visibility = None
        child.multiplicity = None
        child.is_static = None
        child.stereotypes = []
        child.all_tags = []
        type_element = MagicMock()
        type_element.meta_class = "Type"
        type_element.name = "Point"
        type_element.kind = "Structure"
        type_element.get_nested_elements.return_value = [child]
        type_element.stereotypes = []
        type_element.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(type_element)

        assert result is not None
        assert result["kind"] == "Structure"
        assert "children" in result
        children = cast(List[Dict[str, object]], result["children"])
        assert children[0]["name"] == "x"


class TestExportObject:
    """UTS_XCH_00074: _export_object."""

    def test_emits_other_class_as_classifier_not_implicit_of_class(self) -> None:
        implicit_owner_class = MagicMock()
        implicit_owner_class.name = "OwnerClass"
        explicit_classifier = MagicMock()
        explicit_classifier.name = "TargetClass"
        obj = MagicMock()
        obj.meta_class = "Object"
        obj.name = "myObj"
        obj.of_class = implicit_owner_class
        obj.other_class = explicit_classifier
        obj.stereotypes = []
        obj.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(obj)

        assert result is not None
        assert result["classifier"] == "TargetClass"


class TestExportEnumerationLiteral:
    """UTS_XCH_00075: _export_enumeration_literal."""

    def test_emits_name_only(self) -> None:
        literal = _fake("EnumerationLiteral", "RED")

        result = _make_exporter()._export_element(literal)

        assert result is not None
        assert result == {"name": "RED", "type": "EnumerationLiteral"}


class TestExportStereotypesAndTags:
    """UTS_XCH_00076, UTS_XCH_00077, UTS_XCH_00079: common property exporters."""

    def test_export_stereotypes_returns_names(self) -> None:
        st1 = MagicMock()
        st1.name = "Interface"
        st2 = MagicMock()
        st2.name = "ExampleStereotype"
        element = MagicMock()
        element.stereotypes = [st1, st2]
        exporter = _make_exporter()

        result = exporter._export_stereotypes(element)

        assert result == ["Interface", "ExampleStereotype"]

    def test_export_tags_returns_name_value_dict(self) -> None:
        tag1 = MagicMock()
        tag1.name = "status"
        tag1.value = "active"
        tag2 = MagicMock()
        tag2.name = "count"
        tag2.value = "3"
        element = MagicMock()
        element.all_tags = [tag1, tag2]
        exporter = _make_exporter()

        result = exporter._export_tags(element)

        assert result == {"status": "active", "count": "3"}

    def test_export_tags_through_the_real_wrapper_surface(self) -> None:
        """UTS_XCH_00101: IRPTag exposes ``value``; ``get_value()`` does not exist.

        The old call was swallowed per tag, so an export never contained a tag.
        ``spec=IRPTag`` keeps this honest: a renamed member cannot be mocked in.
        """
        tag = MagicMock(spec=IRPTag)
        tag.name = "status"
        tag.value = "active"
        element = MagicMock()
        element.all_tags = [tag]
        exporter = _make_exporter()

        with pytest.raises(AttributeError):
            tag.get_value()
        assert exporter._export_tags(element) == {"status": "active"}

    def test_export_element_attaches_stereotypes_and_tags(self) -> None:
        st = MagicMock()
        st.name = "Interface"
        tag = MagicMock()
        tag.name = "status"
        tag.value = "active"
        cls = MagicMock()
        cls.meta_class = "Class"
        cls.name = "Widget"
        cls.get_nested_elements.return_value = []
        cls.stereotypes = [st]
        cls.all_tags = [tag]
        exporter = _make_exporter()

        result = exporter._export_element(cls)

        assert result is not None
        assert result["stereotypes"] == ["Interface"]
        assert result["tags"] == {"status": "active"}


class TestExportElementSkipUnreadable:
    """An element that cannot be read is reported instead of aborting the export."""

    def test_returns_none_for_none_input(self) -> None:
        exporter = _make_exporter()

        result = exporter._export_element(None)

        assert result is None

    def test_records_unreadable_element_and_keeps_going(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "MyProject"
        good = _fake("Package", "GoodPkg")
        project.get_nested_elements.return_value = [good, _UnreadableElement()]
        exporter = _make_exporter()

        data = exporter.export(project)

        model_list = cast(List[Dict[str, object]], data["rhapsody-model"])
        assert [spec["name"] for spec in model_list] == ["GoodPkg"]
        stats = exporter.exchange_stats
        assert stats is not None
        assert stats["elements"] == 1
        assert stats["skipped"] == [{"name": None, "meta_class": "Comment", "error": "gone"}]


class TestExportDependency:
    """UTS_XCH_00080: _export_dependency emits depends_on."""

    def test_emits_depends_on(self) -> None:
        target = MagicMock()
        target.name = "OtherClass"
        dep = MagicMock()
        dep.meta_class = "Dependency"
        dep.name = "dep1"
        dep.depends_on = target
        dep.stereotypes = []
        dep.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(dep)

        assert result is not None
        assert result["type"] == "Dependency"
        assert result["depends_on"] == "OtherClass"

    def test_omits_depends_on_when_unresolvable(self) -> None:
        dep = MagicMock()
        dep.meta_class = "Dependency"
        dep.name = "dep1"
        dep.depends_on = None
        dep.stereotypes = []
        dep.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(dep)

        assert result is not None
        assert result["type"] == "Dependency"
        assert "depends_on" not in result


class TestExportGeneralization:
    """UTS_XCH_00081: _export_generalization emits base_class, visibility, is_virtual."""

    def test_emits_all_fields(self) -> None:
        base = MagicMock()
        base.name = "BaseClass"
        gen = MagicMock()
        gen.meta_class = "Generalization"
        gen.name = "gen1"
        gen.base_class = base
        gen.visibility = "public"
        gen.is_virtual = True
        gen.stereotypes = []
        gen.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(gen)

        assert result is not None
        assert result["type"] == "Generalization"
        assert result["base_class"] == "BaseClass"
        assert result["visibility"] == "public"
        assert result["is_virtual"] is True


class TestExportRelation:
    """UTS_XCH_00082: _export_relation emits relation_type, from, to, extras."""

    def test_emits_all_fields(self) -> None:
        source = MagicMock()
        source.name = "MyClass"
        target = MagicMock()
        target.name = "OtherClass"
        rel = MagicMock()
        rel.meta_class = "Relation"
        rel.name = "assoc1"
        rel.relation_type = "Association"
        rel.of_class = source
        rel.other_class = target
        rel.multiplicity = "0..*"
        rel.is_navigable = True
        rel.relation_role_name = "items"
        rel.visibility = "public"
        rel.stereotypes = []
        rel.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(rel)

        assert result is not None
        assert result["type"] == "Relation"
        assert result["relation_type"] == "Association"
        assert result["from"] == "MyClass"
        assert result["to"] == "OtherClass"
        assert result["multiplicity"] == "0..*"
        assert result["is_navigable"] is True
        assert result["role"] == "items"
        assert result["visibility"] == "public"

    def test_omits_optional_fields_when_none(self) -> None:
        source = MagicMock()
        source.name = "MyClass"
        target = MagicMock()
        target.name = "OtherClass"
        rel = MagicMock()
        rel.meta_class = "Relation"
        rel.name = "assoc1"
        rel.relation_type = "Aggregation"
        rel.of_class = source
        rel.other_class = target
        rel.multiplicity = None
        rel.is_navigable = None
        rel.relation_role_name = None
        rel.visibility = None
        rel.stereotypes = []
        rel.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(rel)

        assert result is not None
        assert result["relation_type"] == "Aggregation"
        assert "multiplicity" not in result
        assert "is_navigable" not in result
        assert "role" not in result
        assert "visibility" not in result


class TestExportPort:
    """UTS_XCH_00083: _export_port emits flags, contract, interfaces."""

    def test_emits_flags_and_contract(self) -> None:
        contract = MagicMock()
        contract.name = "IFoo"
        port = MagicMock()
        port.meta_class = "Port"
        port.name = "p1"
        port.is_behavioral = True
        port.is_reversed = False
        port.port_contract = contract
        port.provided_interfaces = []
        port.required_interfaces = []
        port.stereotypes = []
        port.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(port)

        assert result is not None
        assert result["type"] == "Port"
        assert result["is_behavioral"] is True
        assert result["is_reversed"] is False
        assert result["contract"] == "IFoo"

    def test_omits_implicit_contract(self) -> None:
        """Rhapsody's <port>_implicitContract means no explicit contract is set."""
        contract = MagicMock()
        contract.name = "p1_implicitContract"
        port = MagicMock()
        port.meta_class = "Port"
        port.name = "p1"
        port.is_behavioral = None
        port.is_reversed = None
        port.port_contract = contract
        port.provided_interfaces = []
        port.required_interfaces = []
        port.stereotypes = []
        port.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(port)

        assert result is not None
        assert "contract" not in result

    def test_emits_provided_and_required_interfaces(self) -> None:
        iface1 = MagicMock()
        iface1.name = "IFoo"
        iface2 = MagicMock()
        iface2.name = "IBar"
        port = MagicMock()
        port.meta_class = "Port"
        port.name = "p1"
        port.is_behavioral = None
        port.is_reversed = None
        port.port_contract = None
        port.provided_interfaces = [iface1]
        port.required_interfaces = [iface2]
        port.stereotypes = []
        port.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(port)

        assert result is not None
        assert result["provided_interfaces"] == ["IFoo"]
        assert result["required_interfaces"] == ["IBar"]


class TestExportEvent:
    """UTS_XCH_00084: _export_event emits base_event and super_event."""

    def test_emits_base_and_super_event(self) -> None:
        base = MagicMock()
        base.name = "BaseEvt"
        sup = MagicMock()
        sup.name = "SuperEvt"
        event = MagicMock()
        event.meta_class = "Event"
        event.name = "TickEvent"
        event.base_event = base
        event.super_event = sup
        event.stereotypes = []
        event.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(event)

        assert result is not None
        assert result["type"] == "Event"
        assert result["base_event"] == "BaseEvt"
        assert result["super_event"] == "SuperEvt"

    def test_omits_optional_fields_when_none(self) -> None:
        event = MagicMock()
        event.meta_class = "Event"
        event.name = "TickEvent"
        event.base_event = None
        event.super_event = None
        event.stereotypes = []
        event.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(event)

        assert result is not None
        assert "base_event" not in result
        assert "super_event" not in result


class TestExportEventReception:
    """UTS_XCH_00085: _export_event_reception emits event reference."""

    def test_emits_event(self) -> None:
        evt = MagicMock()
        evt.name = "TickEvent"
        reception = MagicMock()
        reception.meta_class = "EventReception"
        reception.name = "onTick"
        reception.get_event.return_value = evt
        reception.stereotypes = []
        reception.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(reception)

        assert result is not None
        assert result["type"] == "EventReception"
        assert result["event"] == "TickEvent"

    def test_omits_event_when_none(self) -> None:
        reception = MagicMock()
        reception.meta_class = "EventReception"
        reception.name = "onTick"
        reception.get_event.return_value = None
        reception.stereotypes = []
        reception.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(reception)

        assert result is not None
        assert "event" not in result


class TestExportStats:
    """Task 2b: export records element count and skipped unsupported elements.

    The YAML file shape stays version 1 — stats live in command output only.
    """

    def test_export_exports_unlisted_metaclass_instead_of_skipping_it(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "MyProject"
        supported = _fake("Package", "GoodPkg")
        unlisted = _fake("SomeUnknownType", "Weird")
        project.get_nested_elements.return_value = [supported, unlisted]
        exporter = _make_exporter()

        data = exporter.export(project)

        assert data["version"] == ExchangeSchema.SCHEMA_VERSION  # file schema version
        stats = exporter.exchange_stats
        assert stats is not None
        assert stats["elements"] == 2
        assert stats["skipped"] == []
        model_list = cast(List[Dict[str, object]], data["rhapsody-model"])
        assert model_list[1] == {"name": "Weird", "type": "SomeUnknownType"}

    def test_stats_reset_between_exports(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "MyProject"
        project.get_nested_elements.return_value = [_UnreadableElement()]
        exporter = _make_exporter()

        exporter.export(project)

        assert exporter.exchange_stats is not None
        assert len(exporter.exchange_stats["skipped"]) == 1
        project.get_nested_elements.return_value = []
        exporter.export(project)

        assert exporter.exchange_stats == {"elements": 0, "skipped": []}


class TestNewMetaclasses:
    """Task 11b: Actor/UseCase/Statechart/Requirement/Constraint export."""

    @staticmethod
    def _element(meta_class: str, name: str) -> MagicMock:
        element = MagicMock()
        element.meta_class = meta_class
        element.name = name
        element.description = ""
        element.stereotypes = []
        element.all_tags = []
        element.get_nested_elements.return_value = []
        return element

    def test_exports_actor_and_use_case_as_containers(self) -> None:
        exporter = _make_exporter()

        actor = exporter._export_element(self._element("Actor", "User"))
        use_case = exporter._export_element(self._element("UseCase", "Checkout"))

        assert actor is not None and actor["type"] == "Actor" and actor["name"] == "User"
        assert use_case is not None and use_case["type"] == "UseCase" and use_case["name"] == "Checkout"

    def test_exports_statechart_shell(self) -> None:
        exporter = _make_exporter()
        statechart = self._element("Statechart", "Demo_Statechart")
        statechart.is_main_behavior = 1

        spec = exporter._export_element(statechart)

        assert spec is not None
        assert spec["type"] == "Statechart"
        assert spec["is_main_behavior"] is True

    def test_exports_requirement_id_without_body(self) -> None:
        """pywin32 exposes no IRPRequirement.body; only requirement_id is exported."""
        exporter = _make_exporter()
        requirement = self._element("Requirement", "REQ_Login")
        requirement.requirement_id = "REQ-42"
        requirement.body = "The system shall log in."  # must not be read

        spec = exporter._export_element(requirement)

        assert spec is not None
        assert spec["requirement_id"] == "REQ-42"
        assert "body" not in spec

    def test_exports_constraint(self) -> None:
        exporter = _make_exporter()

        spec = exporter._export_element(self._element("Constraint", "MaxLatency"))

        assert spec is not None
        assert spec["type"] == "Constraint"
        assert spec["name"] == "MaxLatency"


class TestGenericExport:
    """UTS_XCH_00096: every metaclass without a curated exporter is exported structurally."""

    def test_exports_unlisted_metaclass_with_name_and_type(self) -> None:
        spec = _make_exporter()._export_element(_fake("Comment", "Note"))

        assert spec == {"name": "Note", "type": "Comment"}

    def test_exports_children_of_a_generic_container(self) -> None:
        state = _fake("State", "Idle")
        transition = _fake("Transition", "t1")
        flowchart = _fake("Flowchart", "Flow")
        flowchart.get_nested_elements.return_value = [state, transition]

        spec = _make_exporter()._export_element(flowchart)

        assert spec is not None
        assert spec["name"] == "Flow"
        assert spec["type"] == "Flowchart"
        children = cast(List[Dict[str, object]], spec["children"])
        assert [child["name"] for child in children] == ["Idle", "t1"]
        assert children[1] == {"name": "t1", "type": "Transition"}

    def test_generic_elements_carry_stereotypes_and_tags(self) -> None:
        stereotype = MagicMock()
        stereotype.name = "Block"
        tag = MagicMock()
        tag.name = "status"
        tag.value = "active"
        comment = _fake("Comment", "Note", stereotypes=[stereotype], all_tags=[tag])

        spec = _make_exporter()._export_element(comment)

        assert spec == {"name": "Note", "type": "Comment", "stereotypes": ["Block"], "tags": {"status": "active"}}

    @pytest.mark.parametrize("meta_class", sorted(ComHelper._WRAPPER_REGISTRY))
    def test_no_registered_metaclass_is_skipped(self, meta_class: str) -> None:
        """Every metaclass the live wrapper machinery knows exports as itself."""
        spec = _make_exporter()._export_element(_fake(meta_class, "x"))

        assert spec is not None, meta_class
        assert spec["type"] == meta_class
        assert spec["name"] == "x"

    def test_dispatch_table_matches_the_curated_types(self) -> None:
        """The exporter and the importer agree on which types are curated."""
        assert set(_EXPORTERS) == ExchangeSchema.CURATED_TYPES

    def test_exports_association_end_through_the_relation_exporter(self) -> None:
        """A live association reports 'AssociationEnd'; the literal 'Relation' never appears."""
        source = MagicMock()
        source.name = "MyClass"
        target = MagicMock()
        target.name = "OtherClass"
        end = _fake("AssociationEnd", "targets", of_class=source, other_class=target, relation_type="Association")

        spec = _make_exporter()._export_element(end)

        assert spec is not None
        assert spec["type"] == "AssociationEnd"
        assert spec["from"] == "MyClass"
        assert spec["to"] == "OtherClass"
        assert spec["relation_type"] == "Association"

    def test_exports_an_instance_through_the_object_exporter(self) -> None:
        classifier = MagicMock()
        classifier.name = "MyClass"
        instance = _fake("Instance", "obj", other_class=classifier)

        spec = _make_exporter()._export_element(instance)

        assert spec is not None
        assert spec["type"] == "Instance"
        assert spec["classifier"] == "MyClass"


class TestExportDescription:
    """UTS_XCH_00100: the element description is a common field for every metaclass."""

    def test_exports_description(self) -> None:
        spec = _make_exporter()._export_element(_fake("Class", "Widget", description="A widget"))

        assert spec is not None
        assert spec["description"] == "A widget"

    def test_omits_blank_description(self) -> None:
        spec = _make_exporter()._export_element(_fake("Class", "Widget"))

        assert spec is not None
        assert "description" not in spec

    def test_curated_elements_carry_description_too(self) -> None:
        spec = _make_exporter()._export_element(_fake("Requirement", "REQ_1", requirement_id="REQ-1", description="Shall log in"))

        assert spec is not None
        assert spec["description"] == "Shall log in"


class TestExportOperationTyped:
    """The Operation exporter reads IRPOperation members statically."""

    def test_emits_return_type_static_read(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        op = MagicMock()
        op.meta_class = "Operation"
        op.name = "run"
        op.returns = classifier
        op.is_static = True
        op.arguments = []
        op.stereotypes = []
        op.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_operation(cast("IRPModelElement", op))

        assert result["return_type"] == "int"
        assert result["is_static"] is True


class TestExportRelationTyped:
    """The Relation exporter reads IRPRelation members statically."""

    def test_emits_all_fields(self) -> None:
        source = MagicMock()
        source.name = "Src"
        target = MagicMock()
        target.name = "Dst"
        rel = MagicMock()
        rel.meta_class = "AssociationEnd"
        rel.name = "itsTask"
        rel.relation_type = "Composition"
        rel.of_class = source
        rel.other_class = target
        rel.multiplicity = "1"
        rel.is_navigable = True
        rel.relation_role_name = "itsTask"
        rel.stereotypes = []
        rel.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(rel)

        assert result is not None
        assert result["type"] == "AssociationEnd"  # live metaclass, per schema contract
        assert result["relation_type"] == "Composition"
        assert result["from"] == "Src"
        assert result["to"] == "Dst"
        assert result["multiplicity"] == "1"
        assert result["is_navigable"] is True
        assert result["role"] == "itsTask"


class TestExportTableViewTyped:
    """The TableView exporter never touches ``use_owner_scope``: the pywin32
    wrapper's ``get/set_use_owner_scope`` are JavaDoc-only stubs (documented
    unavailable) that raise NotImplementedError — there is no live value."""

    def test_use_owner_scope_is_not_exported(self) -> None:
        view = MagicMock()
        view.meta_class = "TableView"
        view.name = "ExampleView"
        view.include_descendants = 1
        view.get_use_owner_scope.side_effect = NotImplementedError("setUseOwnerScope is not exposed")
        view.get_scope.return_value = None
        view.get_content.return_value = ""
        view.stereotypes = []
        view.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(view)

        assert result is not None
        assert result["include_descendants"] == 1
        assert "use_owner_scope" not in result
        assert "content" not in result
        assert "scope" not in result


class TestExportRequirementTyped:
    """The Requirement exporter has no body member in pywin32 — never emits body."""

    def test_emits_requirement_id_only(self) -> None:
        requirement = MagicMock()
        requirement.meta_class = "Requirement"
        requirement.name = "ExampleRequirement"
        requirement.requirement_id = "REQ-1"
        requirement.body = "unused"  # MagicMock would answer any read; the typed code must not read it
        requirement.stereotypes = []
        requirement.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(requirement)

        assert result is not None
        assert result["requirement_id"] == "REQ-1"
        assert "body" not in result


class TestExportExtendedTypes:
    """UTS_XCH_00086: extended element types are exported, not skipped."""

    @staticmethod
    def _element(meta_class: str, name: str) -> MagicMock:
        element = MagicMock()
        element.meta_class = meta_class
        element.name = name
        element.stereotypes = []
        element.all_tags = []
        element.get_nested_elements.return_value = []
        return element

    def test_exports_tag_and_hyperlink(self) -> None:
        exporter = _make_exporter()
        tag = self._element("Tag", "Find_As")
        tag.value = "find"
        tag.multiplicity = "1"
        tag.tag_meta_class = "String"

        spec = exporter._export_element(tag)
        assert spec is not None
        assert spec["type"] == "Tag"
        assert spec["value"] == "find"
        assert spec["multiplicity"] == "1"
        assert spec["tag_meta_class"] == "String"

        link = self._element("HyperLink", "doc_link")
        link.url = "https://example.invalid/doc"
        link_spec = exporter._export_element(link)
        assert link_spec is not None
        assert link_spec["type"] == "HyperLink"
        assert link_spec["url"] == "https://example.invalid/doc"

    def test_exports_table_view_and_diagram_membership(self) -> None:
        exporter = _make_exporter()

        view = self._element("TableView", "table_view")
        view.include_descendants = 1
        view.get_content.return_value = "col1,col2"
        members = MagicMock()
        members.count = 2
        member_a, member_b = MagicMock(), MagicMock()
        member_a.name, member_b.name = "A", "B"
        members.get_item.side_effect = [member_a, member_b]
        view.get_scope.return_value = members
        view_spec = exporter._export_element(view)
        assert view_spec is not None
        assert view_spec["type"] == "TableView"
        assert view_spec["include_descendants"] == 1
        assert view_spec["content"] == "col1,col2"
        assert view_spec["scope"] == ["A", "B"]

        diagram = self._element("ObjectModelDiagram", "omd")
        members.get_item.side_effect = [member_a, member_b]
        diagram.get_elements_in_diagram.return_value = members
        diagram.graphical_elements = MagicMock()
        diagram.graphical_elements.count = 0
        diagram_spec = exporter._export_element(diagram)
        assert diagram_spec is not None
        assert diagram_spec["type"] == "ObjectModelDiagram"
        assert diagram_spec["elements"] == ["A", "B"]
        assert diagram_spec["graphics"] == []

    def test_exports_graphical_geometry(self) -> None:
        exporter = _make_exporter()
        diagram = self._element("ObjectModelDiagram", "omd")
        node = MagicMock()
        node.model_object = None
        values = {"Position": "185,257", "Width": "399", "Height": "254"}
        node.get_graphical_property.side_effect = lambda name: MagicMock(value=values[name])
        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.return_value = node
        diagram.graphical_elements = graphics
        diagram.get_elements_in_diagram.return_value = MagicMock(count=0)

        spec = exporter._export_element(diagram)

        assert spec is not None
        entries = cast(List[Dict[str, object]], spec["graphics"])
        assert entries[0]["geometry"] == {"x": 185, "y": 257, "width": 399, "height": 254}

    def test_omits_geometry_when_property_is_unreadable(self) -> None:
        exporter = _make_exporter()
        diagram = self._element("ObjectModelDiagram", "omd")
        node = MagicMock()
        node.model_object = None
        node.get_graphical_property.side_effect = RhapsodyRuntimeException("no property")
        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.return_value = node
        diagram.graphical_elements = graphics
        diagram.get_elements_in_diagram.return_value = MagicMock(count=0)

        spec = exporter._export_element(diagram)

        assert spec is not None
        entries = cast(List[Dict[str, object]], spec["graphics"])
        assert "geometry" not in entries[0]


class TestExportProgress:
    """Export logs one progress line per top-level child."""

    @pytest.fixture(autouse=True)
    def _restore_propagation(self) -> "Generator[None, None, None]":
        """CliLoggingConfigurator.configure() sets rhapsody_cli.propagate=False globally;
        caplog needs propagation to root, so re-enable it for the duration of the test."""
        chain_logger = logging.getLogger("rhapsody_cli")
        core_logger = logging.getLogger("rhapsody_cli.exchange.core")
        saved = (chain_logger.propagate, core_logger.propagate)
        chain_logger.propagate = True
        core_logger.propagate = True
        yield
        chain_logger.propagate, core_logger.propagate = saved

    def test_progress_lines_per_child(self, caplog: pytest.LogCaptureFixture) -> None:
        exporter = _make_exporter()
        child = MagicMock()
        child.name = "Sensors"
        child.meta_class = "Class"
        with patch.object(exporter, "_collect_children", return_value=[child]):
            with patch.object(exporter, "_get_project_name", return_value="P"):
                with patch.object(exporter, "_export_element", return_value={"name": "Sensors", "type": "Class"}):
                    with caplog.at_level("INFO", logger="rhapsody_cli.exchange.core"):
                        exporter.export(child)
        assert "Exporting package '" in caplog.text
        assert "Exporting 1/1: Class Sensors" in caplog.text


class TestExporterGuardedHelpers:
    """Every collection/reference read degrades instead of raising."""

    def test_wrap_if_needed_returns_wrappers_verbatim(self) -> None:
        exporter = _make_exporter()
        wrapped = MagicMock(spec=IRPModelElement)

        assert exporter._wrap_if_needed(wrapped) is wrapped

    def test_export_collection_none_is_empty(self) -> None:
        exporter = _make_exporter()

        assert exporter._export_collection(None) == []

    def test_export_collection_unreadable_is_empty(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        collection.__iter__ = MagicMock(side_effect=RuntimeError("gone"))

        assert exporter._export_collection(collection) == []

    def test_collection_names_skip_unreadable_item_names(self) -> None:
        exporter = _make_exporter()
        unreadable = MagicMock()
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        readable = MagicMock()
        readable.name = "Sensors"
        collection = MagicMock()
        collection.count = 2
        collection.get_item.side_effect = [unreadable, readable]

        assert exporter._collection_names(collection) == ["Sensors"]

    def test_collection_names_survive_collection_failure(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        type(collection).count = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert exporter._collection_names(collection) == []

    def test_collection_references_survive_collection_failure(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        type(collection).count = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert exporter._collection_references(collection) == []

    def test_export_stereotypes_survive_collection_failure(self) -> None:
        exporter = _make_exporter()
        element = MagicMock()
        type(element).stereotypes = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert exporter._export_stereotypes(element) == []

    def test_export_stereotypes_skip_unreadable_names(self) -> None:
        exporter = _make_exporter()
        unreadable = MagicMock()
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        element = MagicMock()
        element.stereotypes = [unreadable]

        assert exporter._export_stereotypes(element) == []

    def test_export_tags_survive_collection_failure(self) -> None:
        exporter = _make_exporter()
        element = MagicMock()
        type(element).all_tags = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert exporter._export_tags(element) == {}

    def test_export_tags_skip_unreadable_entries(self) -> None:
        exporter = _make_exporter()
        unreadable = MagicMock()
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        element = MagicMock()
        element.all_tags = [unreadable]

        assert exporter._export_tags(element) == {}

    def test_interface_names_none_is_empty(self) -> None:
        exporter = _make_exporter()

        assert exporter._interface_names(None) == []

    def test_interface_names_survive_collection_failure(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        collection.__iter__ = MagicMock(side_effect=RuntimeError("gone"))

        assert exporter._interface_names(collection) == []

    def test_reference_without_root_prefix_is_kept_verbatim(self) -> None:
        exporter = _make_exporter()
        exporter._root_path = ""
        element = MagicMock()
        element.name = "Sensors"
        element.owner = None

        assert exporter._reference(element) == "Sensors"

    def test_export_graphics_unreadable_graphical_elements_is_empty(self) -> None:
        exporter = _make_exporter()
        diagram = MagicMock()
        type(diagram).graphical_elements = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert exporter._export_graphics(diagram) == []

    def test_export_graphics_skip_unreadable_model_objects(self) -> None:
        exporter = _make_exporter()
        graphic = MagicMock()
        type(graphic).model_object = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        graphic.__class__.__name__ = "IRPGraphNode"
        graphic.get_graphical_property.return_value = None
        diagram = MagicMock()
        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.return_value = graphic
        diagram.graphical_elements = graphics

        entries = exporter._export_graphics(diagram)

        assert len(entries) == 1
        assert "model_element" not in entries[0]

    def test_read_geometry_missing_value_returns_none(self) -> None:
        exporter = _make_exporter()
        position = MagicMock()
        position.value = "10,20"
        width = MagicMock()
        width.value = None
        item = MagicMock()
        item.get_graphical_property.side_effect = lambda key: {"Position": position, "Width": width}.get(key)

        assert exporter._read_geometry(item) is None

    def test_export_tag_includes_base_and_profile_names(self) -> None:
        exporter = _make_exporter()
        base = MagicMock()
        base.name = "BaseTag"
        profile = MagicMock()
        profile.name = "SensorProfile"
        tag = MagicMock()
        tag.name = "Strictness"
        tag.value = "high"
        tag.multiplicity = "1"
        tag.tag_meta_class = "Class"
        tag.base = base
        tag.from_profile = profile

        spec = exporter._export_tag(tag)

        assert spec["base"] == "BaseTag"
        assert spec["from_profile"] == "SensorProfile"
        assert spec["value"] == "high"

    def test_export_diagram_includes_description(self) -> None:
        exporter = _make_exporter()
        diagram = MagicMock()
        diagram.name = "Classes"
        diagram.description = "the class diagram"
        diagram.get_elements_in_diagram.return_value = MagicMock(count=0)
        graphics = MagicMock()
        graphics.count = 0
        diagram.graphical_elements = graphics

        spec = exporter._export_diagram(diagram, "ObjectModelDiagram")

        assert spec["description"] == "the class diagram"
        assert spec["type"] == "ObjectModelDiagram"
