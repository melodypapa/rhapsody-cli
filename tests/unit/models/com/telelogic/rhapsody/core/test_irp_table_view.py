"""Unit tests for IRPTableView."""

from types import ModuleType
from unittest.mock import Mock

import pytest

import rhapsody_cli.models.core as core_module
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPTableView:
    def test_is_registered(self) -> None:
        fake = make_fake_element("TableView", properties={"name": "tv1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPTableView)

    def test_include_descendants_reads_com_property(self) -> None:
        fake = make_fake_element("TableView", properties={"includeDescendants": 1})

        assert IRPTableView(fake).include_descendants == 1
        fake.getIncludeDescendants.assert_not_called()

    def test_include_descendants_writes_com_property(self) -> None:
        fake = make_fake_element("TableView", properties={"includeDescendants": 1})

        IRPTableView(fake).include_descendants = 0

        assert fake.includeDescendants == 0
        fake.setIncludeDescendants.assert_not_called()

    def test_get_content_passes_format_to_authoritative_member(self) -> None:
        fake = make_fake_element("TableView")
        fake.GetContent.return_value = "row1,row2"

        assert IRPTableView(fake).get_content("CSV") == "row1,row2"
        fake.GetContent.assert_called_once_with("CSV")
        fake.getContent.assert_not_called()

    def test_get_html_content_uses_authoritative_member(self) -> None:
        fake = make_fake_element("TableView")
        fake.GetHTMLContent.return_value = "<table></table>"

        assert IRPTableView(fake).get_html_content() == "<table></table>"
        fake.GetHTMLContent.assert_called_once_with()
        fake.getHTMLContent.assert_not_called()

    def test_get_image_collection_passes_path_arguments(self) -> None:
        fake = make_fake_element("TableView")
        fake.GetImageCollection.return_value = make_fake_collection([])

        result = IRPTableView(fake).get_image_collection("out", "table", ".png")

        assert isinstance(result, IRPCollection)
        fake.GetImageCollection.assert_called_once_with("out", "table", ".png")
        fake.getImageCollection.assert_not_called()

    def test_get_its_table_layout_wraps_table_layout(self) -> None:
        fake = make_fake_element("TableView")
        fake.GetItsTableLayout.return_value = make_fake_element("TableLayout", properties={"name": "TL1"})

        result = IRPTableView(fake).get_its_table_layout()

        assert isinstance(result, IRPTableLayout)
        assert result.name == "TL1"
        fake.GetItsTableLayout.assert_called_once_with()
        fake.getItsTableLayout.assert_not_called()

    def test_set_its_table_layout_passes_com_object(self) -> None:
        fake = make_fake_element("TableView")
        layout = IRPTableLayout(make_fake_element("TableLayout"))

        IRPTableView(fake).set_its_table_layout(layout)

        fake.SetItsTableLayout.assert_called_once_with(layout._com)
        fake.setItsTableLayout.assert_not_called()

    def test_get_scope_returns_collection(self) -> None:
        fake = make_fake_element("TableView")
        fake.GetScope.return_value = make_fake_collection([])

        result = IRPTableView(fake).get_scope()

        assert isinstance(result, IRPCollection)
        fake.GetScope.assert_called_once_with()
        fake.getScope.assert_not_called()

    def test_set_scope_passes_com_collection(self) -> None:
        fake = make_fake_element("TableView")
        collection = IRPCollection(make_fake_collection([]))

        IRPTableView(fake).set_scope(collection)

        fake.SetScope.assert_called_once_with(collection._com)
        fake.setScope.assert_not_called()

    def test_open_delegates_to_com_member(self) -> None:
        fake = make_fake_element("TableView")

        IRPTableView(fake).open()

        fake.open.assert_called_once_with()

    def test_get_cell_elements_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).get_cell_elements(0, 0)

        fake.getCellElements.assert_not_called()

    def test_get_cell_string_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).get_cell_string(0, 0)

        fake.getCellString.assert_not_called()

    def test_get_column_count_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).get_column_count()

        fake.getColumnCount.assert_not_called()

    def test_get_row_count_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).get_row_count()

        fake.getRowCount.assert_not_called()

    def test_get_use_owner_scope_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).get_use_owner_scope()

        fake.getUseOwnerScope.assert_not_called()

    def test_set_use_owner_scope_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).set_use_owner_scope(1)

        fake.setUseOwnerScope.assert_not_called()

    def test_update_view_on_server_is_not_exposed(self) -> None:
        fake = make_fake_element("TableView")

        with pytest.raises(NotImplementedError):
            IRPTableView(fake).update_view_on_server(1)

        fake.updateViewOnServer.assert_not_called()

    def test_init_casts_generic_pywin_dispatch_to_table_view_interface(self, monkeypatch: pytest.MonkeyPatch) -> None:
        class RawDispatch:
            pass

        class TableViewDispatch:
            def __init__(self) -> None:
                self.GetContent = Mock(return_value="csv-content")

        raw = RawDispatch()
        typed = TableViewDispatch()
        cast_to = Mock(return_value=typed)
        client_module = ModuleType("win32com.client")
        client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
        parent_module = ModuleType("win32com")
        parent_module.__dict__["client"] = client_module
        monkeypatch.setattr(core_module, "_win32com_client", client_module)
        view = IRPTableView(raw)

        cast_to.assert_called_once_with(raw, "IRPTableView")
        assert view.get_content("CSV") == "csv-content"
