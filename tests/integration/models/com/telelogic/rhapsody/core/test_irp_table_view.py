"""Integration tests for IRPTableView with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView


@pytest.mark.integration
class TestIRPTableViewIntegration:
    """Integration tests for IRPTableView with real Rhapsody COM API.

    The fixture creates the view and its layout through ``addNewAggr``, then
    casts both COM dispatches to their published interfaces and attaches the
    layout with ``setItsTableLayout``. The seven members absent from the
    pywin32 catalog raise ``NotImplementedError`` before dispatch and are
    asserted here with their documented evidence.
    """

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _table_view(self, project: IRPProject, prefix: str) -> tuple[IRPPackage, IRPTableView]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        raw_view = package.add_new_aggr("TableView", self._unique(f"{prefix}View"))
        raw_layout = package.add_new_aggr("TableLayout", self._unique(f"{prefix}Layout"))
        assert isinstance(raw_view, IRPTableView)
        assert isinstance(raw_layout, IRPTableLayout)
        # Windows-only import: keeps macOS collect-only green (pywin32 never installs off-Windows).
        from win32com.client import CastTo

        view = IRPTableView(CastTo(raw_view._com, "IRPTableView"))
        layout = IRPTableLayout(CastTo(raw_layout._com, "IRPTableLayout"))
        view.set_its_table_layout(layout)
        return package, view

    def test_get_content(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewContent")
        try:
            assert isinstance(view.get_content("CSV"), str)
        finally:
            package.delete_from_project()

    def test_get_html_content(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewHtml")
        try:
            assert isinstance(view.get_html_content(), str)
        finally:
            package.delete_from_project()

    def test_get_image_collection(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewImages")
        try:
            images = view.get_image_collection(self._unique("images"), "table", ".png")

            assert isinstance(images, IRPCollection)
        finally:
            package.delete_from_project()

    def test_include_descendants(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewDescendants")
        try:
            view.include_descendants = 1

            assert view.include_descendants == 1
        finally:
            package.delete_from_project()

    def _table_layout(self, package: IRPPackage, prefix: str) -> IRPTableLayout:
        """Live COM: a fresh view has no layout until one is created and attached."""
        created = package.add_new_aggr("TableLayout", self._unique(f"{prefix}Layout"))
        assert isinstance(created, IRPTableLayout)
        return created

    def test_get_its_table_layout(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewLayout")
        try:
            view.set_its_table_layout(self._table_layout(package, "TableViewLayout"))

            assert isinstance(view.get_its_table_layout(), IRPTableLayout)
        finally:
            package.delete_from_project()

    def test_set_its_table_layout(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewSetLayout")
        try:
            first = self._table_layout(package, "TableViewSetLayout1")
            view.set_its_table_layout(first)

            assert view.get_its_table_layout() == first

            second = self._table_layout(package, "TableViewSetLayout2")
            view.set_its_table_layout(second)

            assert view.get_its_table_layout() == second
        finally:
            package.delete_from_project()

    def test_get_scope(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewScope")
        try:
            assert isinstance(view.get_scope(), IRPCollection)
        finally:
            package.delete_from_project()

    def test_set_scope(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewSetScope")
        try:
            scope = view.get_scope()

            view.set_scope(scope)

            assert view.get_scope().count == scope.count
        finally:
            package.delete_from_project()

    def test_open(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewOpen")
        try:
            view.open()

            assert view.include_descendants in (0, 1)
        finally:
            package.delete_from_project()

    def test_get_cell_elements_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewCellElements")
        try:
            with pytest.raises(NotImplementedError):
                view.get_cell_elements(0, 0)
        finally:
            package.delete_from_project()

    def test_get_cell_string_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewCellString")
        try:
            with pytest.raises(NotImplementedError):
                view.get_cell_string(0, 0)
        finally:
            package.delete_from_project()

    def test_get_column_count_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewColumns")
        try:
            with pytest.raises(NotImplementedError):
                view.get_column_count()
        finally:
            package.delete_from_project()

    def test_get_row_count_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewRows")
        try:
            with pytest.raises(NotImplementedError):
                view.get_row_count()
        finally:
            package.delete_from_project()

    def test_get_use_owner_scope_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewOwnerScope")
        try:
            with pytest.raises(NotImplementedError):
                view.get_use_owner_scope()
        finally:
            package.delete_from_project()

    def test_set_use_owner_scope_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewSetOwnerScope")
        try:
            with pytest.raises(NotImplementedError):
                view.set_use_owner_scope(1)
        finally:
            package.delete_from_project()

    def test_update_view_on_server_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._table_view(test_project, "TableViewUpdate")
        try:
            with pytest.raises(NotImplementedError):
                view.update_view_on_server(1)
        finally:
            package.delete_from_project()
