"""Unit tests for IRPMatrixLayout."""

from types import ModuleType
from unittest.mock import Mock

import pytest

import rhapsody_cli.models.core as core_module
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPMatrixLayout:
    def test_is_registered(self) -> None:
        fake = make_fake_element("MatrixLayout", properties={"name": "ml1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPMatrixLayout)

    def test_get_cell_element_types_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixLayout")
        fake.GetCellElementTypes.return_value = make_fake_collection([])

        result = IRPMatrixLayout(fake).get_cell_element_types()

        assert isinstance(result, IRPCollection)
        fake.GetCellElementTypes.assert_called_once_with()
        fake.getCellElementTypes.assert_not_called()

    def test_get_from_element_types_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixLayout")
        fake.GetFromElementTypes.return_value = make_fake_collection([])

        result = IRPMatrixLayout(fake).get_from_element_types()

        assert isinstance(result, IRPCollection)
        fake.GetFromElementTypes.assert_called_once_with()
        fake.getFromElementTypes.assert_not_called()

    def test_get_from_element_types_query_to_use_wraps_table_layout(self) -> None:
        fake = make_fake_element("MatrixLayout")
        query = make_fake_element("TableLayout", properties={"name": "fromQuery"})
        fake.GetFromElementTypesQueryToUse.return_value = query

        result = IRPMatrixLayout(fake).get_from_element_types_query_to_use()

        assert isinstance(result, IRPTableLayout)
        assert result.name == "fromQuery"
        fake.GetFromElementTypesQueryToUse.assert_called_once_with()
        fake.getFromElementTypesQueryToUse.assert_not_called()

    def test_get_from_element_types_use_query_or_elements_list_returns_int(self) -> None:
        fake = make_fake_element("MatrixLayout")
        fake.GetFromElementTypesUseQueryOrElementsList.return_value = 1

        assert IRPMatrixLayout(fake).get_from_element_types_use_query_or_elements_list() == 1
        fake.getFromElementTypesUseQueryOrElementsList.assert_not_called()

    def test_get_to_element_types_uses_authoritative_member(self) -> None:
        fake = make_fake_element("MatrixLayout")
        fake.GetToElementTypes.return_value = make_fake_collection([])

        result = IRPMatrixLayout(fake).get_to_element_types()

        assert isinstance(result, IRPCollection)
        fake.GetToElementTypes.assert_called_once_with()
        fake.getToElementTypes.assert_not_called()

    def test_get_to_element_types_query_to_use_wraps_table_layout(self) -> None:
        fake = make_fake_element("MatrixLayout")
        query = make_fake_element("TableLayout", properties={"name": "toQuery"})
        fake.GetToElementTypesQueryToUse.return_value = query

        result = IRPMatrixLayout(fake).get_to_element_types_query_to_use()

        assert isinstance(result, IRPTableLayout)
        assert result.name == "toQuery"
        fake.GetToElementTypesQueryToUse.assert_called_once_with()
        fake.getToElementTypesQueryToUse.assert_not_called()

    def test_get_to_element_types_use_query_or_elements_list_returns_int(self) -> None:
        fake = make_fake_element("MatrixLayout")
        fake.GetToElementTypesUseQueryOrElementsList.return_value = 0

        assert IRPMatrixLayout(fake).get_to_element_types_use_query_or_elements_list() == 0
        fake.getToElementTypesUseQueryOrElementsList.assert_not_called()

    def test_set_cell_element_types_passes_collection_com_object(self) -> None:
        fake = make_fake_element("MatrixLayout")
        collection = IRPCollection(make_fake_collection([]))

        IRPMatrixLayout(fake).set_cell_element_types(collection)

        fake.SetCellElementTypes.assert_called_once_with(collection._com)
        fake.setCellElementTypes.assert_not_called()

    def test_set_from_element_types_passes_collection_com_object(self) -> None:
        fake = make_fake_element("MatrixLayout")
        collection = IRPCollection(make_fake_collection([]))

        IRPMatrixLayout(fake).set_from_element_types(collection)

        fake.SetFromElementTypes.assert_called_once_with(collection._com)
        fake.setFromElementTypes.assert_not_called()

    def test_set_from_element_types_query_to_use_passes_query_com_object(self) -> None:
        fake = make_fake_element("MatrixLayout")
        query = IRPTableLayout(make_fake_element("TableLayout"))

        IRPMatrixLayout(fake).set_from_element_types_query_to_use(query)

        fake.SetFromElementTypesQueryToUse.assert_called_once_with(query._com)

    def test_set_from_element_types_query_to_use_accepts_none(self) -> None:
        fake = make_fake_element("MatrixLayout")

        IRPMatrixLayout(fake).set_from_element_types_query_to_use(None)

        fake.SetFromElementTypesQueryToUse.assert_called_once_with(None)

    def test_set_from_element_types_use_query_or_elements_list_passes_int(self) -> None:
        fake = make_fake_element("MatrixLayout")

        IRPMatrixLayout(fake).set_from_element_types_use_query_or_elements_list(1)

        fake.SetFromElementTypesUseQueryOrElementsList.assert_called_once_with(1)
        fake.setFromElementTypesUseQueryOrElementsList.assert_not_called()

    def test_set_to_element_types_passes_collection_com_object(self) -> None:
        fake = make_fake_element("MatrixLayout")
        collection = IRPCollection(make_fake_collection([]))

        IRPMatrixLayout(fake).set_to_element_types(collection)

        fake.SetToElementTypes.assert_called_once_with(collection._com)
        fake.setToElementTypes.assert_not_called()

    def test_set_to_element_types_query_to_use_passes_query_com_object(self) -> None:
        fake = make_fake_element("MatrixLayout")
        query = IRPTableLayout(make_fake_element("TableLayout"))

        IRPMatrixLayout(fake).set_to_element_types_query_to_use(query)

        fake.SetToElementTypesQueryToUse.assert_called_once_with(query._com)

    def test_set_to_element_types_query_to_use_accepts_none(self) -> None:
        fake = make_fake_element("MatrixLayout")

        IRPMatrixLayout(fake).set_to_element_types_query_to_use(None)

        fake.SetToElementTypesQueryToUse.assert_called_once_with(None)

    def test_set_to_element_types_use_query_or_elements_list_passes_int(self) -> None:
        fake = make_fake_element("MatrixLayout")

        IRPMatrixLayout(fake).set_to_element_types_use_query_or_elements_list(0)

        fake.SetToElementTypesUseQueryOrElementsList.assert_called_once_with(0)
        fake.setToElementTypesUseQueryOrElementsList.assert_not_called()

    def test_init_casts_generic_pywin_dispatch_to_matrix_layout_interface(self, monkeypatch: pytest.MonkeyPatch) -> None:
        class RawDispatch:
            pass

        class MatrixLayoutDispatch:
            def __init__(self) -> None:
                self.GetCellElementTypes = Mock(return_value=make_fake_collection([]))

        raw = RawDispatch()
        typed = MatrixLayoutDispatch()
        cast_to = Mock(return_value=typed)
        client_module = ModuleType("win32com.client")
        client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
        parent_module = ModuleType("win32com")
        parent_module.__dict__["client"] = client_module
        monkeypatch.setattr(core_module, "_win32com_client", client_module)
        layout = IRPMatrixLayout(raw)

        cast_to.assert_called_once_with(raw, "IRPMatrixLayout")
        assert isinstance(layout.get_cell_element_types(), IRPCollection)
