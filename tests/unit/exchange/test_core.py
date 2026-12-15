"""Tests for RhapsodyModelHelper base class.

UTS_XCH_00009: find_or_create_package sanitizes name and delegates to add_new_aggr
UTS_XCH_00010: find_or_create_class creates via add_new_aggr
UTS_XCH_00011: find_or_create_operation on package uses add_global_function
UTS_XCH_00012: find_or_create_operation on class uses add_new_aggr
UTS_XCH_00013: find_or_create_argument uses add_argument
UTS_XCH_00014: find_or_create_attribute creates via add_new_aggr
UTS_XCH_00015: find_or_create_type sets kind after creation
UTS_XCH_00016: find_or_create_object creates via add_new_aggr
UTS_XCH_00017: find_or_create_enumeration_literal creates via add_new_aggr
UTS_XCH_00018: find_child_by_name returns matching child
UTS_XCH_00019: find_child_by_name returns None when no match
UTS_XCH_00020: apply_stereotypes infers meta_type from element
UTS_XCH_00021: apply_stereotypes skips already-applied stereotypes
UTS_XCH_00022: apply_tags uses set_property_value
UTS_XCH_00023: resolve_classifier searches project recursively
UTS_XCH_00024: resolve_classifier returns None when not found
UTS_XCH_00025: get_classifier_name is None-safe
UTS_XCH_00026: _set_type_kind calls set_kind
UTS_XCH_00027: _collect_children returns nested elements
UTS_XCH_00028: _collect_children merges package globals
UTS_XCH_00029: _get_project_name walks owner chain
UTS_XCH_00030: find_or_create returns existing element without creating duplicate
UTS_XCH_00095: the lookup is symmetric with the export walk (package globals, association ends)
"""

from typing import TYPE_CHECKING, List, Optional, Tuple, cast
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.exchange.core import RhapsodyModelHelper
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class _UnreadableChild:
    """Fake child whose name cannot be read (its COM object is gone)."""

    meta_class = "Class"

    @property
    def name(self) -> str:
        raise RuntimeError("gone")


def _make_helper(project: Optional[IRPModelElement] = None, app: Optional[MagicMock] = None) -> RhapsodyModelHelper:
    """Build a RhapsodyModelHelper with a mocked app and project.

    Skips RhapsodyApplication.connect() entirely.
    """
    if app is None:
        app = MagicMock()
    helper = RhapsodyModelHelper.__new__(RhapsodyModelHelper)
    helper.app = app
    helper.project = cast(Optional["IRPProject"], project)
    return helper


class TestFindOrCreatePackage:
    """UTS_XCH_00009, UTS_XCH_00030: find_or_create_package."""

    def test_creates_package_with_sanitized_name(self) -> None:
        """UTS_XCH_00009: spaces in name replaced with underscores before add_new_aggr."""
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_pkg = MagicMock()
        new_pkg.name = "My_Pkg"
        parent.add_new_aggr.return_value = new_pkg
        helper = _make_helper()

        result = helper.find_or_create_package(parent, "My Pkg")

        parent.add_new_aggr.assert_called_once_with("Package", "My_Pkg")
        assert result.name == "My_Pkg"

    def test_returns_existing_package_without_creating(self) -> None:
        """UTS_XCH_00030: if a Package child with matching name exists, return it."""
        existing = MagicMock()
        existing.meta_class = "Package"
        existing.name = "Existing"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [existing]
        helper = _make_helper()

        result = helper.find_or_create_package(parent, "Existing")

        parent.add_new_aggr.assert_not_called()
        assert result.name == "Existing"


class TestFindOrCreateClass:
    """UTS_XCH_00010, UTS_XCH_00030: find_or_create_class."""

    def test_creates_class_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_cls = MagicMock()
        new_cls.name = "Widget"
        parent.add_new_aggr.return_value = new_cls
        helper = _make_helper()

        result = helper.find_or_create_class(parent, "Widget")

        parent.add_new_aggr.assert_called_once_with("Class", "Widget")
        assert result.name == "Widget"


class TestFindOrCreateOperation:
    """UTS_XCH_00011, UTS_XCH_00012: find_or_create_operation."""

    def test_on_package_uses_add_global_function(self) -> None:
        """UTS_XCH_00011: global function path when parent is a Package."""
        parent = MagicMock()
        parent.meta_class = "Package"
        parent.get_nested_elements.return_value = []
        new_op = MagicMock()
        new_op.name = "globalFn"
        parent.add_global_function.return_value = new_op
        helper = _make_helper()

        result = helper.find_or_create_operation(parent, "globalFn")

        parent.add_global_function.assert_called_once_with("globalFn")
        parent.add_new_aggr.assert_not_called()
        assert result.name == "globalFn"

    def test_on_class_uses_add_new_aggr(self) -> None:
        """UTS_XCH_00012: regular add_new_aggr path when parent is a Class."""
        parent = MagicMock()
        parent.meta_class = "Class"
        parent.get_nested_elements.return_value = []
        new_op = MagicMock()
        new_op.name = "method"
        parent.add_new_aggr.return_value = new_op
        helper = _make_helper()

        helper.find_or_create_operation(parent, "method")

        parent.add_new_aggr.assert_called_once_with("Operation", "method")
        parent.add_global_function.assert_not_called()

    def test_reimport_finds_the_global_function(self) -> None:
        """UTS_XCH_00095: getNestedElements() omits package globals; the lookup must still see them."""
        existing = MagicMock()
        existing.meta_class = "Operation"
        existing.name = "globalFn"
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.get_nested_elements.return_value = []
        pkg.global_functions = [existing]
        pkg.global_variables = []
        pkg.global_objects = []
        helper = _make_helper()

        result = helper.find_or_create_operation(pkg, "globalFn")

        pkg.add_global_function.assert_not_called()
        assert result is existing


class TestFindOrCreateArgument:
    """UTS_XCH_00013: find_or_create_argument."""

    def test_uses_add_argument(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_arg = MagicMock()
        new_arg.name = "x"
        parent.add_argument.return_value = new_arg
        helper = _make_helper()

        result = helper.find_or_create_argument(parent, "x")

        parent.add_argument.assert_called_once_with("x")
        assert result.name == "x"


class TestFindOrCreateAttribute:
    """UTS_XCH_00014: find_or_create_attribute."""

    def test_creates_attribute_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_attr = MagicMock()
        new_attr.name = "count"
        parent.add_new_aggr.return_value = new_attr
        helper = _make_helper()

        result = helper.find_or_create_attribute(parent, "count")

        parent.add_new_aggr.assert_called_once_with("Attribute", "count")
        assert result.name == "count"


class TestFindOrCreateType:
    """UTS_XCH_00015, UTS_XCH_00026: find_or_create_type + _set_type_kind."""

    def test_creates_type_and_sets_kind(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_type = MagicMock()
        new_type.name = "Color"
        parent.add_new_aggr.return_value = new_type
        helper = _make_helper()

        result = helper.find_or_create_type(parent, "Color", kind="Enumeration")

        parent.add_new_aggr.assert_called_once_with("Type", "Color")
        assert new_type.kind == "Enumeration"
        assert result.name == "Color"

    def test_creates_type_without_kind_skips_set_kind(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_type = MagicMock()
        new_type.name = "Plain"
        new_type.kind = "unchanged"
        parent.add_new_aggr.return_value = new_type
        helper = _make_helper()

        helper.find_or_create_type(parent, "Plain")

        assert new_type.kind == "unchanged"


class TestFindOrCreateObject:
    """UTS_XCH_00016: find_or_create_object."""

    def test_creates_object_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_obj = MagicMock()
        new_obj.name = "myObj"
        parent.add_new_aggr.return_value = new_obj
        helper = _make_helper()

        result = helper.find_or_create_object(parent, "myObj")

        parent.add_new_aggr.assert_called_once_with("Object", "myObj")
        assert result.name == "myObj"

    def test_creates_the_instance_metaclass_named_by_the_document(self) -> None:
        """'Instance' is a real metaclass too; the document ``type`` is what addNewAggr receives."""
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_obj = MagicMock()
        parent.add_new_aggr.return_value = new_obj
        helper = _make_helper()

        result = helper.find_or_create_object(parent, "obj", "Instance")

        parent.add_new_aggr.assert_called_once_with("Instance", "obj")
        assert result is new_obj


class TestFindOrCreateEnumerationLiteral:
    """UTS_XCH_00017: find_or_create_enumeration_literal."""

    def test_creates_literal_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_lit = MagicMock()
        new_lit.name = "RED"
        parent.add_new_aggr.return_value = new_lit
        helper = _make_helper()

        result = helper.find_or_create_enumeration_literal(parent, "RED")

        parent.add_new_aggr.assert_called_once_with("EnumerationLiteral", "RED")
        assert result.name == "RED"


class TestFindChildByName:
    """UTS_XCH_00018, UTS_XCH_00019: find_child_by_name."""

    def test_returns_matching_child(self) -> None:
        match = MagicMock()
        match.meta_class = "Class"
        match.name = "Widget"
        other = MagicMock()
        other.meta_class = "Class"
        other.name = "Other"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [other, match]
        helper = _make_helper()

        result = helper.find_child_by_name(parent, "Class", "Widget")

        assert result is not None
        assert result.name == "Widget"

    def test_returns_none_when_no_match(self) -> None:
        other = MagicMock()
        other.meta_class = "Class"
        other.name = "Other"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [other]
        helper = _make_helper()

        result = helper.find_child_by_name(parent, "Class", "Missing")

        assert result is None

    def test_filters_by_meta_class(self) -> None:
        """A child with the right name but wrong metaclass is not returned."""
        same_name_diff_type = MagicMock()
        same_name_diff_type.meta_class = "Package"
        same_name_diff_type.name = "Widget"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [same_name_diff_type]
        helper = _make_helper()

        result = helper.find_child_by_name(parent, "Class", "Widget")

        assert result is None

    def test_finds_package_global_function(self) -> None:
        """UTS_XCH_00095: the lookup walks the same children the exporter writes."""
        global_fn = MagicMock()
        global_fn.meta_class = "Operation"
        global_fn.name = "globalFn"
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.get_nested_elements.return_value = []
        pkg.global_functions = [global_fn]
        pkg.global_variables = []
        pkg.global_objects = []
        helper = _make_helper()

        result = helper.find_child_by_name(pkg, "Operation", "globalFn")

        assert result is global_fn

    def test_finds_association_end_by_exchange_type(self) -> None:
        """UTS_XCH_00095: a live association reports 'AssociationEnd', not 'Relation'."""
        end = MagicMock()
        end.meta_class = "AssociationEnd"
        end.name = "targets"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [end]
        helper = _make_helper()

        assert helper.find_child_by_name(parent, "Relation", "targets") is end
        assert helper.find_child_by_name(parent, "Association", "targets") is end

    def test_ignores_unreadable_children(self) -> None:
        match = MagicMock()
        match.meta_class = "Class"
        match.name = "Widget"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [_UnreadableChild(), match]
        helper = _make_helper()

        assert helper.find_child_by_name(parent, "Class", "Widget") is match


class TestApplyStereotypes:
    """UTS_XCH_00020, UTS_XCH_00021: apply_stereotypes."""

    def test_infers_meta_type_and_calls_add_stereotype(self) -> None:
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = []
        helper = _make_helper()

        helper.apply_stereotypes(element, ["Interface", "ExampleStereotype"])

        assert element.add_stereotype.call_count == 2
        element.add_stereotype.assert_any_call("Interface", "Class")
        element.add_stereotype.assert_any_call("ExampleStereotype", "Class")

    def test_skips_already_applied_stereotypes(self) -> None:
        """If get_stereotypes() returns an existing stereotype, don't re-add it."""
        existing = MagicMock()
        existing.name = "Interface"
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = [existing]
        helper = _make_helper()

        helper.apply_stereotypes(element, ["Interface", "ExampleStereotype"])

        # Only ExampleStereotype should be added; Interface already present
        element.add_stereotype.assert_called_once_with("ExampleStereotype", "Class")


class TestApplyTags:
    """UTS_XCH_00022: apply_tags uses set_property_value."""

    def test_calls_set_property_value_for_each_tag(self) -> None:
        element = MagicMock()
        helper = _make_helper()

        helper.apply_tags(element, {"status": "active", "count": "3"})

        assert element.set_property_value.call_count == 2
        element.set_property_value.assert_any_call("status", "active")
        element.set_property_value.assert_any_call("count", "3")

    def test_empty_tags_dict_does_nothing(self) -> None:
        element = MagicMock()
        helper = _make_helper()

        helper.apply_tags(element, {})

        element.set_property_value.assert_not_called()


class TestResolveClassifier:
    """UTS_XCH_00023, UTS_XCH_00024: resolve_classifier."""

    def test_searches_project_nested_elements_recursively(self) -> None:
        """Found classifier is returned."""
        target = MagicMock()
        target.name = "Widget"
        target.meta_class = "Class"
        target.get_nested_elements.return_value = []
        sibling = MagicMock()
        sibling.name = "Other"
        sibling.meta_class = "Class"
        sibling.get_nested_elements.return_value = []
        nested_pkg = MagicMock()
        nested_pkg.name = "Sub"
        nested_pkg.meta_class = "Package"
        nested_pkg.get_nested_elements.return_value = [target]
        project = MagicMock()
        project.name = "P"
        project.meta_class = "Project"
        project.get_nested_elements.return_value = [sibling, nested_pkg]
        helper = _make_helper(project=project)

        result = helper.resolve_classifier("Widget")

        assert result is not None
        assert result.name == "Widget"

    def test_returns_none_when_not_found(self) -> None:
        sibling = MagicMock()
        sibling.name = "Other"
        sibling.meta_class = "Class"
        sibling.get_nested_elements.return_value = []
        project = MagicMock()
        project.name = "P"
        project.meta_class = "Project"
        project.get_nested_elements.return_value = [sibling]
        helper = _make_helper(project=project)

        result = helper.resolve_classifier("Missing")

        assert result is None

    def test_returns_none_when_project_is_none(self) -> None:
        helper = _make_helper(project=None)

        result = helper.resolve_classifier("Anything")

        assert result is None

    def test_package_root_falls_back_to_find_type_for_builtins(self) -> None:
        """Built-in primitives (void/int/bool) resolve via the root's findType.

        ``import --path <pkg>`` hands the importer a package root; primitives
        are not nested under any package, so the findType fallback must run
        for package roots too (IRPProject inherits findType from IRPPackage).
        """
        root = IRPPackage(MagicMock())
        root.get_nested_elements = lambda: cast("IRPCollection", [])  # type: ignore[method-assign]
        fake_type = MagicMock()
        root.find_type = lambda name: fake_type  # type: ignore[method-assign]
        helper = _make_helper(project=cast(Optional["IRPProject"], root))

        resolved = helper.resolve_classifier("void")

        assert resolved is fake_type

    def test_class_reference_does_not_use_find_type_fallback(self) -> None:
        """A Class reference must not bind to an unrelated type from findType."""
        root = IRPPackage(MagicMock())
        root.get_nested_elements = lambda: cast("IRPCollection", [])  # type: ignore[method-assign]
        root.find_type = lambda name: MagicMock()  # type: ignore[method-assign]
        helper = _make_helper(project=cast(Optional["IRPProject"], root))

        assert helper.resolve_classifier("MissingIface", "Class") is None

    def test_non_package_root_skips_find_type_fallback(self) -> None:
        """A plain mock root is not an IRPPackage, so find_type is not called."""
        root = MagicMock()
        root.get_nested_elements.return_value = []
        helper = _make_helper(project=cast(Optional["IRPProject"], root))

        assert helper.resolve_classifier("void") is None

    def test_find_type_rejection_returns_none(self) -> None:
        """A live findType rejection degrades to unresolved, never aborts."""
        root = IRPPackage(MagicMock())
        root.get_nested_elements = lambda: cast("IRPCollection", [])  # type: ignore[method-assign]

        def _boom(name: str) -> IRPType:
            raise RhapsodyRuntimeException("no such type")

        root.find_type = _boom  # type: ignore[method-assign]
        helper = _make_helper(project=cast(Optional["IRPProject"], root))

        assert helper.resolve_classifier("void") is None

    def test_meta_class_prefers_typed_match_over_first_name_match(self) -> None:
        """Package/Class name collision: the requested metaclass wins.

        A Package (root) and Class (inside it) can share a name; Object.classifier
        must bind to the Class or the COM ofClass setter answers 'Type mismatch'.
        """
        package = MagicMock()
        package.name = "SharedName"
        package.meta_class = "Package"
        package.get_nested_elements.return_value = []
        cls = MagicMock()
        cls.name = "SharedName"
        cls.meta_class = "Class"
        cls.get_nested_elements.return_value = []
        root = MagicMock()
        root.get_nested_elements.return_value = [package, cls]
        helper = _make_helper(project=cast(Optional["IRPProject"], root))

        assert helper.resolve_classifier("SharedName", meta_class="Class") is cls
        assert helper.resolve_classifier("SharedName") is package  # unfiltered keeps preorder-first
        assert helper.resolve_classifier("SharedName", meta_class="Actor") is package  # no typed match → any match


class TestGetClassifierName:
    """UTS_XCH_00025: get_classifier_name."""

    def test_returns_name_of_classifier(self) -> None:
        classifier = MagicMock()
        classifier.name = "Widget"
        helper = _make_helper()

        assert helper.get_classifier_name(classifier) == "Widget"

    def test_returns_none_for_none_input(self) -> None:
        helper = _make_helper()

        assert helper.get_classifier_name(None) is None


class TestSetTypeKind:
    """UTS_XCH_00026: _set_type_kind."""

    def test_calls_set_kind_on_type_element(self) -> None:
        type_element = MagicMock()
        helper = _make_helper()

        helper._set_type_kind(type_element, "Enumeration")

        assert type_element.kind == "Enumeration"


class TestCollectChildren:
    """UTS_XCH_00027, UTS_XCH_00028: _collect_children."""

    def test_returns_nested_elements_for_class(self) -> None:
        child1 = MagicMock()
        child1.name = "a"
        child2 = MagicMock()
        child2.name = "b"
        container = MagicMock()
        container.meta_class = "Class"
        container.get_nested_elements.return_value = [child1, child2]
        helper = _make_helper()

        result = helper._collect_children(container)

        assert len(result) == 2
        assert result[0].name == "a"
        assert result[1].name == "b"

    def test_merges_package_globals_when_available(self) -> None:
        """UTS_XCH_00028: Package globals merged into children."""
        nested = MagicMock()
        nested.name = "Nested"
        global_fn = MagicMock()
        global_fn.name = "globalFn"
        global_var = MagicMock()
        global_var.name = "globalVar"
        global_obj = MagicMock()
        global_obj.name = "globalObj"
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.get_nested_elements.return_value = [nested]
        pkg.global_functions = [global_fn]
        pkg.global_variables = [global_var]
        pkg.global_objects = [global_obj]
        helper = _make_helper()

        result = helper._collect_children(pkg)

        names = [e.name for e in result]
        assert "Nested" in names
        assert "globalFn" in names
        assert "globalVar" in names
        assert "globalObj" in names

    def test_package_without_global_getters_returns_only_nested(self) -> None:
        """If global getters are unavailable, fall back to nested elements only.

        Uses spec=IRPModelElement so the package-specific global getters are
        absent (they live on IRPPackage, not the base class). The implementation's
        ``getattr(container, getter_name, None)`` returns None and skips them.
        """
        nested = MagicMock()
        nested.name = "Nested"
        pkg = MagicMock(spec=IRPModelElement)
        pkg.meta_class = "Package"
        pkg.get_nested_elements.return_value = [nested]
        helper = _make_helper()

        result = helper._collect_children(pkg)

        assert len(result) == 1
        assert result[0].name == "Nested"


class TestGetProjectName:
    """UTS_XCH_00029: _get_project_name."""

    def test_walks_owner_chain_to_project(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "MyProject"
        project.owner = None
        pkg = MagicMock()
        pkg.meta_class = "Package"
        pkg.name = "Sub"
        pkg.owner = project
        helper = _make_helper()

        result = helper._get_project_name(pkg)

        assert result == "MyProject"

    def test_returns_project_name_when_container_is_project(self) -> None:
        project = MagicMock()
        project.meta_class = "Project"
        project.name = "TopLevel"
        project.owner = None
        helper = _make_helper()

        result = helper._get_project_name(project)

        assert result == "TopLevel"

    def test_returns_empty_string_when_no_project_in_chain(self) -> None:
        """If owner chain never reaches a Project, return empty string (defensive)."""
        orphan = MagicMock()
        orphan.meta_class = "Package"
        orphan.name = "Orphan"
        orphan.owner = None
        helper = _make_helper()

        result = helper._get_project_name(orphan)

        assert result == ""


class TestFindOrCreateDependency:
    """UTS_XCH_00031: find_or_create_dependency."""

    def test_creates_dependency_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_dep = MagicMock()
        new_dep.name = "dep1"
        parent.add_new_aggr.return_value = new_dep
        helper = _make_helper()

        result = helper.find_or_create_dependency(parent, "dep1")

        parent.add_new_aggr.assert_called_once_with("Dependency", "dep1")
        assert result.name == "dep1"

    def test_returns_existing_dependency(self) -> None:
        existing = MagicMock()
        existing.meta_class = "Dependency"
        existing.name = "dep1"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [existing]
        helper = _make_helper()

        result = helper.find_or_create_dependency(parent, "dep1")

        parent.add_new_aggr.assert_not_called()
        assert result.name == "dep1"


class TestFindOrCreateGeneralization:
    """UTS_XCH_00032: find_or_create_generalization."""

    def test_creates_generalization_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_gen = MagicMock()
        new_gen.name = "gen1"
        parent.add_new_aggr.return_value = new_gen
        helper = _make_helper()

        result = helper.find_or_create_generalization(parent, "gen1")

        parent.add_new_aggr.assert_called_once_with("Generalization", "gen1")
        assert result.name == "gen1"


class TestFindOrCreateRelation:
    """UTS_XCH_00033: find_or_create_relation."""

    def test_creates_relation_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_rel = MagicMock()
        new_rel.name = "assoc1"
        parent.add_new_aggr.return_value = new_rel
        helper = _make_helper()

        result = helper.find_or_create_relation(parent, "assoc1")

        parent.add_new_aggr.assert_called_once_with("Association", "assoc1")
        assert result.name == "assoc1"

    def test_creates_explicit_metaclass_when_supplied(self) -> None:
        """An AssociationEnd document must create an AssociationEnd, not a bare Association."""
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_rel = MagicMock()
        parent.add_new_aggr.return_value = new_rel
        helper = _make_helper()

        helper.find_or_create_relation(parent, "assoc1", "AssociationEnd")

        parent.add_new_aggr.assert_called_once_with("AssociationEnd", "assoc1")

    def test_returns_existing_association_end(self) -> None:
        """A stored association ('AssociationEnd') satisfies the 'Relation' lookup."""
        existing = MagicMock()
        existing.meta_class = "AssociationEnd"
        existing.name = "assoc1"
        parent = MagicMock()
        parent.get_nested_elements.return_value = [existing]
        helper = _make_helper()

        result = helper.find_or_create_relation(parent, "assoc1")

        parent.add_new_aggr.assert_not_called()
        assert result is existing


class TestFindOrCreatePort:
    """UTS_XCH_00034: find_or_create_port."""

    def test_creates_port_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_port = MagicMock()
        new_port.name = "p1"
        parent.add_new_aggr.return_value = new_port
        helper = _make_helper()

        result = helper.find_or_create_port(parent, "p1")

        parent.add_new_aggr.assert_called_once_with("Port", "p1")
        assert result.name == "p1"


class TestFindOrCreateEvent:
    """UTS_XCH_00035: find_or_create_event."""

    def test_creates_event_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_evt = MagicMock()
        new_evt.name = "TickEvent"
        parent.add_new_aggr.return_value = new_evt
        helper = _make_helper()

        result = helper.find_or_create_event(parent, "TickEvent")

        parent.add_new_aggr.assert_called_once_with("Event", "TickEvent")
        assert result.name == "TickEvent"


class TestFindOrCreateEventReception:
    """UTS_XCH_00036: find_or_create_event_reception."""

    def test_creates_reception_via_add_new_aggr(self) -> None:
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_rec = MagicMock()
        new_rec.name = "onTick"
        parent.add_new_aggr.return_value = new_rec
        helper = _make_helper()

        result = helper.find_or_create_event_reception(parent, "onTick")

        parent.add_new_aggr.assert_called_once_with("EventReception", "onTick")
        assert result.name == "onTick"


class TestLazyConnect:
    """__init__ connects lazily when no app is supplied."""

    def test_none_app_triggers_attach_only_connect(self) -> None:
        with patch.object(RhapsodyApplication, "connect", return_value=MagicMock()) as mock_connect:
            helper = RhapsodyModelHelper(None)

        mock_connect.assert_called_once_with(attach_only=True)
        assert helper.project is None


class TestFindOrCreateFoundBranches:
    """Every find_or_create_* returns the existing child without creating."""

    @pytest.mark.parametrize(
        ("method_name", "meta_class"),
        [
            ("find_or_create_class", "Class"),
            ("find_or_create_operation", "Operation"),
            ("find_or_create_argument", "Argument"),
            ("find_or_create_attribute", "Attribute"),
            ("find_or_create_type", "Type"),
            ("find_or_create_object", "Object"),
            ("find_or_create_enumeration_literal", "EnumerationLiteral"),
            ("find_or_create_dependency", "Dependency"),
            ("find_or_create_generalization", "Generalization"),
            ("find_or_create_relation", "Relation"),
            ("find_or_create_port", "Port"),
            ("find_or_create_event", "Event"),
            ("find_or_create_event_reception", "EventReception"),
            ("find_or_create_actor", "Actor"),
            ("find_or_create_use_case", "UseCase"),
            ("find_or_create_statechart", "Statechart"),
            ("find_or_create_requirement", "Requirement"),
            ("find_or_create_constraint", "Constraint"),
        ],
    )
    def test_existing_child_is_returned_without_creation(self, method_name: str, meta_class: str) -> None:
        existing = MagicMock()
        existing.meta_class = meta_class
        existing.name = "Existing"
        parent = MagicMock()
        parent.meta_class = "Class"
        parent.get_nested_elements.return_value = [existing]
        helper = _make_helper()

        result = getattr(helper, method_name)(parent, "Existing")

        parent.add_new_aggr.assert_not_called()
        assert result is existing


class TestApplyStereotypesBranches:
    """apply_stereotypes is idempotent and defensive."""

    def test_empty_list_is_a_noop(self) -> None:
        element = MagicMock()
        helper = _make_helper()

        helper.apply_stereotypes(element, [])

        element.add_stereotype.assert_not_called()

    def test_already_applied_stereotypes_are_skipped(self) -> None:
        applied = MagicMock()
        applied.name = "Sensor"
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = [applied]
        helper = _make_helper()

        helper.apply_stereotypes(element, ["Sensor", "Device"])

        element.add_stereotype.assert_called_once_with("Device", "Class")

    def test_unreadable_applied_name_is_skipped_but_application_continues(self) -> None:
        applied = MagicMock()
        type(applied).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = [applied]
        helper = _make_helper()

        helper.apply_stereotypes(element, ["Sensor"])

        element.add_stereotype.assert_called_once_with("Sensor", "Class")

    def test_unreadable_existing_collection_applies_all(self) -> None:
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = MagicMock(side_effect=RuntimeError("cannot read"))
        helper = _make_helper()

        helper.apply_stereotypes(element, ["Sensor"])

        element.add_stereotype.assert_called_once_with("Sensor", "Class")

    def test_failing_add_stereotype_logs_and_continues(self) -> None:
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = []
        element.name = "Camera"
        element.add_stereotype.side_effect = RhapsodyRuntimeException("rejected")
        helper = _make_helper()

        with patch.object(RhapsodyModelHelper.logger, "warning") as mock_warning:
            helper.apply_stereotypes(element, ["Sensor", "Device"])

        assert element.add_stereotype.call_count == 2
        assert mock_warning.call_args_list[0].args == ("Cannot apply stereotype '%s' on '%s'; skipped", "Sensor", "Camera")


class TestResolveByPathBranches:
    """resolve_by_path strips the root segment and degrades safely."""

    def _project(self, children: List[IRPModelElement]) -> Tuple[RhapsodyModelHelper, MagicMock]:
        project = MagicMock()
        project.name = "MyProject"
        project.get_nested_elements.return_value = children
        helper = _make_helper()
        helper.project = cast("IRPProject", project)
        return helper, project

    def test_leading_root_name_segment_is_stripped(self) -> None:
        child = MagicMock()
        child.name = "Sensors"
        child.meta_class = "Package"
        helper, _project = self._project([child])

        assert helper.resolve_by_path("MyProject::Sensors", "Package") is child

    def test_unreadable_children_return_none(self) -> None:
        project = MagicMock()
        project.name = "MyProject"
        project.get_nested_elements.side_effect = RuntimeError("gone")
        helper = _make_helper()
        helper.project = cast("IRPProject", project)

        assert helper.resolve_by_path("MyProject::Sensors", "Package") is None

    def test_final_segment_metaclass_mismatch_is_skipped(self) -> None:
        child = MagicMock()
        child.name = "Sensors"
        child.meta_class = "Class"
        helper, _project = self._project([child])

        assert helper.resolve_by_path("MyProject::Sensors", "Package") is None

    def test_no_project_returns_none(self) -> None:
        helper = _make_helper()

        assert helper.resolve_by_path("MyProject::Sensors") is None

    def test_absolute_path_is_tried_before_import_root(self) -> None:
        """A path that resolves from the live project wins over --path.

        The exporter writes references relative to its export root, so the
        same relative path can exist both under the live project and under
        the package passed via ``--path``. Absolute resolution must win.
        """
        project_leaf = MagicMock()
        project_leaf.name = "Thing"
        project_leaf.meta_class = "Class"
        project_leaf.get_nested_elements.return_value = []
        project_pkg = MagicMock()
        project_pkg.name = "PkgX"
        project_pkg.meta_class = "Package"
        project_pkg.get_nested_elements.return_value = [project_leaf]
        live_project = MagicMock()
        live_project.name = "MyProject"
        live_project.get_nested_elements.return_value = [project_pkg]

        root_leaf = MagicMock()
        root_leaf.name = "Thing"
        root_leaf.meta_class = "Class"
        root_leaf.get_nested_elements.return_value = []
        root_pkg = MagicMock()
        root_pkg.name = "PkgX"
        root_pkg.meta_class = "Package"
        root_pkg.get_nested_elements.return_value = [root_leaf]
        import_root = MagicMock()
        import_root.name = "ImportPkg"
        import_root.get_nested_elements.return_value = [root_pkg]

        app = MagicMock()
        app.active_project.return_value = live_project
        helper = _make_helper(project=cast(Optional["IRPProject"], import_root), app=app)

        assert helper.resolve_by_path("PkgX::Thing", "Class") is project_leaf

    def test_absolute_path_strips_project_name_before_descending(self) -> None:
        """A full path from get_full_path_name drops the leading project name."""
        leaf = MagicMock()
        leaf.name = "Thing"
        leaf.meta_class = "Class"
        leaf.get_nested_elements.return_value = []
        pkg = MagicMock()
        pkg.name = "PkgX"
        pkg.meta_class = "Package"
        pkg.get_nested_elements.return_value = [leaf]
        live_project = MagicMock()
        live_project.name = "MyProject"
        live_project.get_nested_elements.return_value = [pkg]

        import_root = MagicMock()
        import_root.name = "ImportPkg"
        import_root.get_nested_elements.return_value = []
        app = MagicMock()
        app.active_project.return_value = live_project
        helper = _make_helper(project=cast(Optional["IRPProject"], import_root), app=app)

        assert helper.resolve_by_path("MyProject::PkgX::Thing", "Class") is leaf

    def test_relative_path_falls_back_to_import_root(self) -> None:
        """When the absolute lookup misses, --path + relative path resolves."""
        root_leaf = MagicMock()
        root_leaf.name = "Thing"
        root_leaf.meta_class = "Class"
        root_leaf.get_nested_elements.return_value = []
        root_pkg = MagicMock()
        root_pkg.name = "PkgX"
        root_pkg.meta_class = "Package"
        root_pkg.get_nested_elements.return_value = [root_leaf]
        import_root = MagicMock()
        import_root.name = "ImportPkg"
        import_root.get_nested_elements.return_value = [root_pkg]

        live_project = MagicMock()
        live_project.name = "MyProject"
        live_project.get_nested_elements.return_value = []
        app = MagicMock()
        app.active_project.return_value = live_project
        helper = _make_helper(project=cast(Optional["IRPProject"], import_root), app=app)

        assert helper.resolve_by_path("PkgX::Thing", "Class") is root_leaf


class TestGetClassifierNameEdgeCases:
    """get_classifier_name tolerates None and unreadable names."""

    def test_none_classifier(self) -> None:
        assert _make_helper().get_classifier_name(None) is None

    def test_unreadable_name(self) -> None:
        classifier = MagicMock()
        type(classifier).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert _make_helper().get_classifier_name(classifier) is None


class TestCollectChildrenBranches:
    """_collect_children degrades gracefully and merges package globals."""

    def test_unreadable_nested_elements_yield_empty_list(self) -> None:
        container = MagicMock()
        container.meta_class = "Class"
        container.get_nested_elements.side_effect = RuntimeError("gone")
        helper = _make_helper()

        assert helper._collect_children(container) == []

    def test_package_globals_reader_failure_is_skipped(self) -> None:
        container = MagicMock()
        container.meta_class = "Package"
        container.get_nested_elements.return_value = []
        type(container).global_functions = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        helper = _make_helper()

        assert helper._collect_children(container) == []


class TestGetProjectNameBranches:
    """_get_project_name handles cycles, unreadable owners, and depth caps."""

    def test_unreadable_meta_class_stops_the_walk(self) -> None:
        node = MagicMock(spec=["meta_class", "name", "_com", "owner"])
        node.meta_class = "Package"
        type(node).owner = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        helper = _make_helper()

        assert helper._get_project_name(node) == ""

    def test_project_with_unreadable_name_returns_empty_string(self) -> None:
        node = MagicMock()
        node.meta_class = "Project"
        node.name = "readable"
        helper = _make_helper()

        assert helper._get_project_name(node) == "readable"

        unreadable = MagicMock(spec=["meta_class", "_com", "owner"])
        unreadable.meta_class = "Project"
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        assert helper._get_project_name(unreadable) == ""

    def test_owner_chain_without_project_returns_empty_string(self) -> None:
        node = MagicMock()
        node.meta_class = "Package"
        node._com = MagicMock()
        node.owner = node  # cycle: the visited-set guard stops the walk
        helper = _make_helper()

        assert helper._get_project_name(node) == ""

    def test_owner_read_failure_stops_the_walk(self) -> None:
        node = MagicMock(spec=["meta_class", "_com"])
        node.meta_class = "Package"
        helper = _make_helper()

        assert helper._get_project_name(node) == ""

    def test_owner_chain_missing_com_uses_identity_guard(self) -> None:
        class _NoCom:
            def __init__(self) -> None:
                self.meta_class = "Package"
                self.owner = self

        helper = _make_helper()

        assert helper._get_project_name(cast(IRPModelElement, _NoCom())) == ""

    def test_deep_owner_chain_hits_the_depth_cap(self) -> None:
        helper = _make_helper()
        node = MagicMock()
        node.meta_class = "Package"
        node._com = MagicMock()
        current = node
        for _ in range(1010):
            nxt = MagicMock()
            nxt.meta_class = "Package"
            nxt._com = MagicMock()
            current.owner = nxt
            current = nxt

        assert helper._get_project_name(node) == ""


class TestRecursiveFinders:
    """_find_element_by_name / _and_type degrade on unreadable trees."""

    def test_name_finder_unreadable_children_return_none(self) -> None:
        container = MagicMock()
        container.get_nested_elements.side_effect = RuntimeError("gone")
        helper = _make_helper()

        assert helper._find_element_by_name(container, "x") is None

    def test_name_finder_skips_unreadable_child_names(self) -> None:
        unreadable = MagicMock()
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        container = MagicMock()
        container.get_nested_elements.return_value = [unreadable]
        helper = _make_helper()

        assert helper._find_element_by_name(container, "x") is None

    def test_typed_finder_unreadable_children_return_none(self) -> None:
        container = MagicMock()
        container.get_nested_elements.side_effect = RuntimeError("gone")
        helper = _make_helper()

        assert helper._find_element_by_name_and_type(container, "x", "Class") is None

    def test_typed_finder_skips_unreadable_child_names(self) -> None:
        unreadable = MagicMock()
        type(unreadable).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        container = MagicMock()
        container.get_nested_elements.return_value = [unreadable]
        helper = _make_helper()

        assert helper._find_element_by_name_and_type(container, "x", "Class") is None
