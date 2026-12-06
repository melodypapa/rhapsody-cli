"""Integration tests for IRPTableLayout with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application import IRPApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView


@pytest.mark.integration
class TestIRPTableLayoutIntegration:
    """Integration tests for IRPTableLayout with real Rhapsody COM API.

    A fresh ``addNewAggr("TableView")`` view has no layout attached (live COM
    faults ``GetItsTableLayout`` with ``Unspecified error`` until one is set),
    so the fixture creates a table layout through ``addNewAggr("TableLayout")``
    and attaches it with ``setItsTableLayout`` before reading it back. The
    fixture then adds one general-attribute column so the column accessors
    have a real column to work with.
    """

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _layout(self, project: IRPProject, prefix: str) -> tuple[IRPPackage, IRPTableLayout]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        view = package.add_new_aggr("TableView", self._unique(f"{prefix}View"))
        assert isinstance(view, IRPTableView)
        created = package.add_new_aggr("TableLayout", self._unique(f"{prefix}Layout"))
        assert isinstance(created, IRPTableLayout)
        view.set_its_table_layout(created)
        layout = view.get_its_table_layout()
        layout.add_column("GENERAL_ATTRIBUTE", "NAME", self._unique(f"{prefix}Column"))
        return package, layout

    def _implementation_layout(self, project: IRPProject, prefix: str) -> tuple[IRPPackage, IRPTableLayout, int]:
        """Add a user-defined-method column; implementation setters require one."""
        package, layout = self._layout(project, prefix)
        # Rhapsody only accepts implementation setters on a genuine
        # "User Defined Method" column; the Java constant name does not create one.
        layout.add_column("User Defined Method", "NAME", self._unique(f"{prefix}ImplColumn"))
        return package, layout, 1

    @staticmethod
    def _strings(app: IRPApplication, values: list[str]) -> IRPCollection:
        collection = app.create_new_collection()
        collection.set_size(len(values))
        for index, value in enumerate(values, start=1):
            collection.set_string(index, value)
        return collection

    def test_column_count(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutCount")
        try:
            assert layout.column_count == 1
        finally:
            package.delete_from_project()

    def test_add_column(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutAddColumn")
        try:
            layout.add_column("GENERAL_ATTRIBUTE", "NAME", self._unique("Extra"))

            assert layout.column_count == 2
        finally:
            package.delete_from_project()

    def test_add_column_ex(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutAddColumnEx")
        try:
            index = layout.add_column_ex("GENERAL_ATTRIBUTE", "NAME", self._unique("Extra"), "")

            assert index == 1
        finally:
            package.delete_from_project()

    def test_collapse_first_column(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutCollapse")
        try:
            layout.set_collapse_first_column(1)

            assert layout.get_collapse_first_column() == 1
        finally:
            package.delete_from_project()

    def test_column_context(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutContext")
        try:
            layout.set_column_context(0, "MyLabel")

            assert layout.get_column_context(0) == "MyLabel"
        finally:
            package.delete_from_project()

    def test_column_default_width(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutWidth")
        try:
            layout.set_column_default_width(0, 150)

            assert layout.get_column_default_width(0) == 150
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_allow_new(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutAllowNew")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_allow_new(0, 1)

            assert layout.get_column_implementation_allow_new(index) == 1
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_allow_select(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutAllowSelect")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_allow_select(0, 1)

            assert layout.get_column_implementation_allow_select(index) == 1
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_cell_type(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutCellType")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")

            assert layout.get_column_implementation_cell_type(0) == "Model element"
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_display_property(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutDisplayProperty")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_display_property(0, "NAME")

            assert layout.get_column_implementation_display_property(index) == "NAME"
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_getter_code(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutGetterCode")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_getter_code(0, "return name;")

            assert layout.get_column_implementation_getter_code(index) == "return name;"
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_imports(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutImports")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_imports(0, "java.util.List")

            # Rhapsody appends its own default imports after the requested one.
            assert "java.util.List" in layout.get_column_implementation_imports(index)
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_picker_code(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutPickerCode")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_picker_code(0, "return picker;")

            assert layout.get_column_implementation_picker_code(index) == "return picker;"
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL "
            "for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, "
            "GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202."
        )
    )
    def test_column_implementation_setter_code(self, test_project: IRPProject) -> None:
        package, layout, index = self._implementation_layout(test_project, "TableLayoutSetterCode")
        try:
            layout.set_column_implementation_cell_type(0, "Model element")
            layout.set_column_implementation_setter_code(0, "name = value;")

            assert layout.get_column_implementation_setter_code(index) == "name = value;"
        finally:
            package.delete_from_project()

    def test_column_name(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutName")
        try:
            name = self._unique("Renamed")

            layout.set_column_name(0, name)

            assert layout.get_column_name(0) == name
        finally:
            package.delete_from_project()

    def test_column_property(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutProperty")
        try:
            layout.set_column_property(0, "NAME")

            assert layout.get_column_property(0) == "NAME"
        finally:
            package.delete_from_project()

    def test_column_type(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutType")
        try:
            layout.set_column_type(0, "GENERAL_ATTRIBUTE")

            assert layout.get_column_type(0) == "GENERAL_ATTRIBUTE"
        finally:
            package.delete_from_project()

    def test_get_columns(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutColumns")
        try:
            columns = layout.get_columns()

            assert isinstance(columns, IRPCollection)
            assert columns.count == 1
        finally:
            package.delete_from_project()

    def test_element_types(self, test_project: IRPProject, rhapsody_app: IRPApplication) -> None:
        package, layout = self._layout(test_project, "TableLayoutElementTypes")
        try:
            layout.set_element_types(self._strings(rhapsody_app, ["Class"]))

            assert layout.get_element_types().count == 1
        finally:
            package.delete_from_project()

    def test_from_element_types(self, test_project: IRPProject, rhapsody_app: IRPApplication) -> None:
        package, layout = self._layout(test_project, "TableLayoutFromElementTypes")
        try:
            layout.set_relation_table(1)
            layout.set_from_element_types(self._strings(rhapsody_app, ["Class"]))

            assert layout.get_from_element_types().count == 1
        finally:
            package.delete_from_project()

    def test_from_element_types_query_to_use(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutFromQuery")
        try:
            layout.set_from_element_types_query_to_use(None)

            assert layout.get_from_element_types_query_to_use() is None
        finally:
            package.delete_from_project()

    def test_from_element_types_use_query_or_elements_list(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutFromQuerySwitch")
        try:
            layout.set_relation_table(1)
            layout.set_from_element_types_use_query_or_elements_list(1)

            assert layout.get_from_element_types_use_query_or_elements_list() == 1
        finally:
            package.delete_from_project()

    def test_relation_table(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutRelation")
        try:
            layout.set_relation_table(1)

            assert layout.get_relation_table() == 1
        finally:
            package.delete_from_project()

    def test_get_result_list(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutResultList")
        try:
            assert isinstance(layout.get_result_list(package), IRPCollection)
        finally:
            package.delete_from_project()

    def test_to_element_types(self, test_project: IRPProject, rhapsody_app: IRPApplication) -> None:
        package, layout = self._layout(test_project, "TableLayoutToElementTypes")
        try:
            layout.set_relation_table(1)
            layout.set_to_element_types(self._strings(rhapsody_app, ["Class"]))

            assert layout.get_to_element_types().count == 1
        finally:
            package.delete_from_project()

    def test_to_element_types_query_to_use(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutToQuery")
        try:
            layout.set_to_element_types_query_to_use(None)

            assert layout.get_to_element_types_query_to_use() is None
        finally:
            package.delete_from_project()

    def test_to_element_types_use_query_or_elements_list(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutToQuerySwitch")
        try:
            layout.set_relation_table(1)
            layout.set_to_element_types_use_query_or_elements_list(0)

            assert layout.get_to_element_types_use_query_or_elements_list() == 0
        finally:
            package.delete_from_project()

    def test_remove_column(self, test_project: IRPProject) -> None:
        package, layout = self._layout(test_project, "TableLayoutRemoveColumn")
        try:
            layout.add_column("GENERAL_ATTRIBUTE", "NAME", self._unique("Extra"))

            layout.remove_column(1)

            assert layout.column_count == 1
        finally:
            package.delete_from_project()
