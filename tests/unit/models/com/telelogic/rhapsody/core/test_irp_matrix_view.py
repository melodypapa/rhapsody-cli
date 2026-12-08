"""Unit tests for IRPMatrixView."""

from types import ModuleType
from unittest.mock import Mock

import pytest

import rhapsody_cli.models.core as core_module
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_view import IRPMatrixView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPMatrixView:
    def test_is_registered(self) -> None:
        fake = make_fake_element("MatrixView", properties={"name": "mv1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPMatrixView)

    def test_include_descendants_from_scope_reads_com_property(self) -> None:
        fake = make_fake_element("MatrixView", properties={"includeDescendantsFromScope": 1})

        assert IRPMatrixView(fake).include_descendants_from_scope == 1
        fake.getIncludeDescendantsFromScope.assert_not_called()

    def test_include_descendants_from_scope_writes_com_property(self) -> None:
        fake = make_fake_element("MatrixView", properties={"includeDescendantsFromScope": 1})

        IRPMatrixView(fake).include_descendants_from_scope = 0

        assert fake.includeDescendantsFromScope == 0
        fake.setIncludeDescendantsFromScope.assert_not_called()

    def test_include_descendants_to_scope_reads_com_property(self) -> None:
        fake = make_fake_element("MatrixView", properties={"includeDescendantsToScope": 1})

        assert IRPMatrixView(fake).include_descendants_to_scope == 1
        fake.getIncludeDescendantsToScope.assert_not_called()

    def test_include_descendants_to_scope_writes_com_property(self) -> None:
        fake = make_fake_element("MatrixView", properties={"includeDescendantsToScope": 1})

        IRPMatrixView(fake).include_descendants_to_scope = 0

        assert fake.includeDescendantsToScope == 0
        fake.setIncludeDescendantsToScope.assert_not_called()

    def test_get_content_passes_format_to_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetContent.return_value = "row1,row2"

        assert IRPMatrixView(fake).get_content("CSV") == "row1,row2"
        fake.GetContent.assert_called_once_with("CSV")
        fake.getContent.assert_not_called()

    def test_get_from_scope_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetFromScope.return_value = make_fake_collection([])

        result = IRPMatrixView(fake).get_from_scope()

        assert isinstance(result, IRPCollection)
        fake.GetFromScope.assert_called_once_with()
        fake.getFromScope.assert_not_called()

    def test_get_html_content_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetHTMLContent.return_value = "<table></table>"

        assert IRPMatrixView(fake).get_html_content() == "<table></table>"
        fake.GetHTMLContent.assert_called_once_with()
        fake.getHTMLContent.assert_not_called()

    def test_get_image_collection_passes_path_arguments(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetImageCollection.return_value = make_fake_collection([])

        result = IRPMatrixView(fake).get_image_collection("out", "matrix", ".png")

        assert isinstance(result, IRPCollection)
        fake.GetImageCollection.assert_called_once_with("out", "matrix", ".png")
        fake.getImageCollection.assert_not_called()

    def test_get_its_matrix_layout_wraps_matrix_layout(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetItsMatrixLayout.return_value = make_fake_element("MatrixLayout", properties={"name": "ML1"})

        result = IRPMatrixView(fake).get_its_matrix_layout()

        assert isinstance(result, IRPMatrixLayout)
        assert result.name == "ML1"
        fake.GetItsMatrixLayout.assert_called_once_with()
        fake.getItsMatrixLayout.assert_not_called()

    def test_get_to_scope_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixView")
        fake.GetToScope.return_value = make_fake_collection([])

        result = IRPMatrixView(fake).get_to_scope()

        assert isinstance(result, IRPCollection)
        fake.GetToScope.assert_called_once_with()
        fake.getToScope.assert_not_called()

    def test_set_from_scope_passes_com_collection(self) -> None:
        fake = make_fake_element("MatrixView")
        collection = IRPCollection(make_fake_collection([]))

        IRPMatrixView(fake).set_from_scope(collection)

        fake.SetFromScope.assert_called_once_with(collection._com)
        fake.setFromScope.assert_not_called()

    def test_set_its_matrix_layout_passes_com_object(self) -> None:
        fake = make_fake_element("MatrixView")
        layout = IRPMatrixLayout(make_fake_element("MatrixLayout"))

        IRPMatrixView(fake).set_its_matrix_layout(layout)

        fake.SetItsMatrixLayout.assert_called_once_with(layout._com)
        fake.setItsMatrixLayout.assert_not_called()

    def test_set_to_scope_passes_com_collection(self) -> None:
        fake = make_fake_element("MatrixView")
        collection = IRPCollection(make_fake_collection([]))

        IRPMatrixView(fake).set_to_scope(collection)

        fake.SetToScope.assert_called_once_with(collection._com)
        fake.setToScope.assert_not_called()

    def test_open_delegates_to_com_member(self) -> None:
        fake = make_fake_element("MatrixView")

        IRPMatrixView(fake).open()

        fake.open.assert_called_once_with()

    def test_get_cell_elements_is_not_exposed(self) -> None:
        fake = make_fake_element("MatrixView")

        with pytest.raises(NotImplementedError):
            IRPMatrixView(fake).get_cell_elements(0, 0)

        fake.getCellElements.assert_not_called()

    def test_get_cell_string_is_not_exposed(self) -> None:
        fake = make_fake_element("MatrixView")

        with pytest.raises(NotImplementedError):
            IRPMatrixView(fake).get_cell_string(0, 0)

        fake.getCellString.assert_not_called()

    def test_get_column_count_is_not_exposed(self) -> None:
        fake = make_fake_element("MatrixView")

        with pytest.raises(NotImplementedError):
            IRPMatrixView(fake).get_column_count()

        fake.getColumnCount.assert_not_called()

    def test_get_row_count_is_not_exposed(self) -> None:
        fake = make_fake_element("MatrixView")

        with pytest.raises(NotImplementedError):
            IRPMatrixView(fake).get_row_count()

        fake.getRowCount.assert_not_called()

    def test_update_view_on_server_is_not_exposed(self) -> None:
        fake = make_fake_element("MatrixView")

        with pytest.raises(NotImplementedError):
            IRPMatrixView(fake).update_view_on_server(1)

        fake.updateViewOnServer.assert_not_called()

    def test_init_casts_generic_pywin_dispatch_to_matrix_view_interface(self, monkeypatch: pytest.MonkeyPatch) -> None:
        class RawDispatch:
            pass

        class MatrixViewDispatch:
            def __init__(self) -> None:
                self.GetContent = Mock(return_value="csv-content")

        raw = RawDispatch()
        typed = MatrixViewDispatch()
        cast_to = Mock(return_value=typed)
        client_module = ModuleType("win32com.client")
        client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
        parent_module = ModuleType("win32com")
        parent_module.__dict__["client"] = client_module
        monkeypatch.setattr(core_module, "_win32com_client", client_module)
        view = IRPMatrixView(raw)

        cast_to.assert_called_once_with(raw, "IRPMatrixView")
        assert view.get_content("CSV") == "csv-content"
