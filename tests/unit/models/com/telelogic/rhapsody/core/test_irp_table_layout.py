"""Unit tests for IRPTableLayout."""

from types import ModuleType
from unittest.mock import Mock

import pytest

import rhapsody_cli.models.core as core_module
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPTableLayout:
    def test_is_registered(self) -> None:
        fake = make_fake_element("TableLayout", properties={"name": "tl1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPTableLayout)

    def test_column_count_reads_com_property(self) -> None:
        fake = make_fake_element("TableLayout", properties={"ColumnCount": 3})

        assert IRPTableLayout(fake).column_count == 3
        fake.getColumnCount.assert_not_called()

    def test_add_column_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).add_column("GENERAL_ATTRIBUTE", "NAME", "Name")

        fake.AddColumn.assert_called_once_with("GENERAL_ATTRIBUTE", "NAME", "Name")
        fake.addColumn.assert_not_called()

    def test_add_column_ex_returns_index(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.AddColumnEx.return_value = 2

        assert IRPTableLayout(fake).add_column_ex("GENERAL_ATTRIBUTE", "NAME", "Name", "") == 2
        fake.AddColumnEx.assert_called_once_with("GENERAL_ATTRIBUTE", "NAME", "Name", "")
        fake.addColumnEx.assert_not_called()

    def test_get_collapse_first_column_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetCollapseFirstColumn.return_value = 1

        assert IRPTableLayout(fake).get_collapse_first_column() == 1
        fake.GetCollapseFirstColumn.assert_called_once_with()
        fake.getCollapseFirstColumn.assert_not_called()

    def test_get_column_context_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnContext.return_value = "MyLabel"

        assert IRPTableLayout(fake).get_column_context(0) == "MyLabel"
        fake.GetColumnContext.assert_called_once_with(0)

    def test_get_column_default_width_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnDefaultWidth.return_value = 120

        assert IRPTableLayout(fake).get_column_default_width(1) == 120
        fake.GetColumnDefaultWidth.assert_called_once_with(1)

    def test_get_column_implementation_allow_new_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationAllowNew.return_value = 1

        assert IRPTableLayout(fake).get_column_implementation_allow_new(0) == 1
        fake.GetColumnImplementationAllowNew.assert_called_once_with(0)

    def test_get_column_implementation_allow_select_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationAllowSelect.return_value = 0

        assert IRPTableLayout(fake).get_column_implementation_allow_select(0) == 0
        fake.GetColumnImplementationAllowSelect.assert_called_once_with(0)

    def test_get_column_implementation_cell_type_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationCellType.return_value = "MODEL_ELEMENT"

        assert IRPTableLayout(fake).get_column_implementation_cell_type(0) == "MODEL_ELEMENT"
        fake.GetColumnImplementationCellType.assert_called_once_with(0)

    def test_get_column_implementation_display_property_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationDisplayProperty.return_value = "NAME"

        assert IRPTableLayout(fake).get_column_implementation_display_property(0) == "NAME"
        fake.GetColumnImplementationDisplayProperty.assert_called_once_with(0)

    def test_get_column_implementation_getter_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationGetterCode.return_value = "return name;"

        assert IRPTableLayout(fake).get_column_implementation_getter_code(0) == "return name;"
        fake.GetColumnImplementationGetterCode.assert_called_once_with(0)

    def test_get_column_implementation_imports_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationImports.return_value = "java.util.List"

        assert IRPTableLayout(fake).get_column_implementation_imports(0) == "java.util.List"
        fake.GetColumnImplementationImports.assert_called_once_with(0)

    def test_get_column_implementation_picker_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationPickerCode.return_value = "return picker;"

        assert IRPTableLayout(fake).get_column_implementation_picker_code(0) == "return picker;"
        fake.GetColumnImplementationPickerCode.assert_called_once_with(0)

    def test_get_column_implementation_setter_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnImplementationSetterCode.return_value = "name = value;"

        assert IRPTableLayout(fake).get_column_implementation_setter_code(0) == "name = value;"
        fake.GetColumnImplementationSetterCode.assert_called_once_with(0)

    def test_get_column_name_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnName.return_value = "Col1"

        assert IRPTableLayout(fake).get_column_name(0) == "Col1"
        fake.GetColumnName.assert_called_once_with(0)
        fake.getColumnName.assert_not_called()

    def test_get_column_property_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnProperty.return_value = "NAME"

        assert IRPTableLayout(fake).get_column_property(0) == "NAME"
        fake.GetColumnProperty.assert_called_once_with(0)

    def test_get_column_type_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumnType.return_value = "GENERAL_ATTRIBUTE"

        assert IRPTableLayout(fake).get_column_type(0) == "GENERAL_ATTRIBUTE"
        fake.GetColumnType.assert_called_once_with(0)

    def test_get_columns_returns_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetColumns.return_value = make_fake_collection([])

        assert isinstance(IRPTableLayout(fake).get_columns(), IRPCollection)
        fake.GetColumns.assert_called_once_with()
        fake.getColumns.assert_not_called()

    def test_get_element_types_returns_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetElementTypes.return_value = make_fake_collection([])

        assert isinstance(IRPTableLayout(fake).get_element_types(), IRPCollection)
        fake.GetElementTypes.assert_called_once_with()
        fake.getElementTypes.assert_not_called()

    def test_get_from_element_types_returns_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetFromElementTypes.return_value = make_fake_collection([])

        assert isinstance(IRPTableLayout(fake).get_from_element_types(), IRPCollection)
        fake.GetFromElementTypes.assert_called_once_with()
        fake.getFromElementTypes.assert_not_called()

    def test_get_from_element_types_query_to_use_wraps_result(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetFromElementTypesQueryToUse.return_value = make_fake_element("TableLayout", properties={"name": "Query1"})

        result = IRPTableLayout(fake).get_from_element_types_query_to_use()

        assert isinstance(result, IRPTableLayout)
        assert result.name == "Query1"
        fake.GetFromElementTypesQueryToUse.assert_called_once_with()
        fake.getFromElementTypesQueryToUse.assert_not_called()

    def test_get_from_element_types_use_query_or_elements_list_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetFromElementTypesUseQueryOrElementsList.return_value = 1

        assert IRPTableLayout(fake).get_from_element_types_use_query_or_elements_list() == 1
        fake.GetFromElementTypesUseQueryOrElementsList.assert_called_once_with()

    def test_get_relation_table_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetRelationTable.return_value = 1

        assert IRPTableLayout(fake).get_relation_table() == 1
        fake.GetRelationTable.assert_called_once_with()
        fake.getRelationTable.assert_not_called()

    def test_get_result_list_passes_com_scope(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetResultList.return_value = make_fake_collection([])
        scope = IRPModelElement(make_fake_element("Class"))

        assert isinstance(IRPTableLayout(fake).get_result_list(scope), IRPCollection)
        fake.GetResultList.assert_called_once_with(scope._com)

    def test_get_to_element_types_returns_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetToElementTypes.return_value = make_fake_collection([])

        assert isinstance(IRPTableLayout(fake).get_to_element_types(), IRPCollection)
        fake.GetToElementTypes.assert_called_once_with()
        fake.getToElementTypes.assert_not_called()

    def test_get_to_element_types_query_to_use_wraps_result(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetToElementTypesQueryToUse.return_value = make_fake_element("TableLayout", properties={"name": "Query2"})

        result = IRPTableLayout(fake).get_to_element_types_query_to_use()

        assert isinstance(result, IRPTableLayout)
        assert result.name == "Query2"
        fake.GetToElementTypesQueryToUse.assert_called_once_with()

    def test_get_to_element_types_use_query_or_elements_list_delegates(self) -> None:
        fake = make_fake_element("TableLayout")
        fake.GetToElementTypesUseQueryOrElementsList.return_value = 0

        assert IRPTableLayout(fake).get_to_element_types_use_query_or_elements_list() == 0
        fake.GetToElementTypesUseQueryOrElementsList.assert_called_once_with()

    def test_remove_column_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).remove_column(2)

        fake.RemoveColumn.assert_called_once_with(2)
        fake.removeColumn.assert_not_called()

    def test_set_collapse_first_column_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_collapse_first_column(1)

        fake.SetCollapseFirstColumn.assert_called_once_with(1)
        fake.setCollapseFirstColumn.assert_not_called()

    def test_set_column_context_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_context(0, "MyLabel")

        fake.SetColumnContext.assert_called_once_with(0, "MyLabel")

    def test_set_column_default_width_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_default_width(1, 120)

        fake.SetColumnDefaultWidth.assert_called_once_with(1, 120)

    def test_set_column_implementation_allow_new_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_allow_new(0, 1)

        fake.SetColumnImplementationAllowNew.assert_called_once_with(0, 1)

    def test_set_column_implementation_allow_select_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_allow_select(0, 0)

        fake.SetColumnImplementationAllowSelect.assert_called_once_with(0, 0)

    def test_set_column_implementation_cell_type_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_cell_type(0, "MODEL_ELEMENT")

        fake.SetColumnImplementationCellType.assert_called_once_with(0, "MODEL_ELEMENT")

    def test_set_column_implementation_display_property_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_display_property(0, "NAME")

        fake.SetColumnImplementationDisplayProperty.assert_called_once_with(0, "NAME")

    def test_set_column_implementation_getter_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_getter_code(0, "return name;")

        fake.SetColumnImplementationGetterCode.assert_called_once_with(0, "return name;")

    def test_set_column_implementation_imports_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_imports(0, "java.util.List")

        fake.SetColumnImplementationImports.assert_called_once_with(0, "java.util.List")

    def test_set_column_implementation_picker_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_picker_code(0, "return picker;")

        fake.SetColumnImplementationPickerCode.assert_called_once_with(0, "return picker;")

    def test_set_column_implementation_setter_code_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_implementation_setter_code(0, "name = value;")

        fake.SetColumnImplementationSetterCode.assert_called_once_with(0, "name = value;")

    def test_set_column_name_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_name(0, "Col1")

        fake.SetColumnName.assert_called_once_with(0, "Col1")
        fake.setColumnName.assert_not_called()

    def test_set_column_property_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_property(0, "NAME")

        fake.SetColumnProperty.assert_called_once_with(0, "NAME")

    def test_set_column_type_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_column_type(0, "GENERAL_ATTRIBUTE")

        fake.SetColumnType.assert_called_once_with(0, "GENERAL_ATTRIBUTE")

    def test_set_element_types_passes_com_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        elements = IRPCollection(make_fake_collection([]))

        IRPTableLayout(fake).set_element_types(elements)

        fake.SetElementTypes.assert_called_once_with(elements._com)
        fake.setElementTypes.assert_not_called()

    def test_set_from_element_types_passes_com_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        elements = IRPCollection(make_fake_collection([]))

        IRPTableLayout(fake).set_from_element_types(elements)

        fake.SetFromElementTypes.assert_called_once_with(elements._com)
        fake.setFromElementTypes.assert_not_called()

    def test_set_from_element_types_query_to_use_passes_com_object(self) -> None:
        fake = make_fake_element("TableLayout")
        query = IRPTableLayout(make_fake_element("TableLayout"))

        IRPTableLayout(fake).set_from_element_types_query_to_use(query)

        fake.SetFromElementTypesQueryToUse.assert_called_once_with(query._com)
        fake.setFromElementTypesQueryToUse.assert_not_called()

    def test_set_from_element_types_query_to_use_accepts_none(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_from_element_types_query_to_use(None)

        fake.SetFromElementTypesQueryToUse.assert_called_once_with(None)

    def test_set_from_element_types_use_query_or_elements_list_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_from_element_types_use_query_or_elements_list(1)

        fake.SetFromElementTypesUseQueryOrElementsList.assert_called_once_with(1)

    def test_set_relation_table_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_relation_table(1)

        fake.SetRelationTable.assert_called_once_with(1)
        fake.setRelationTable.assert_not_called()

    def test_set_to_element_types_passes_com_collection(self) -> None:
        fake = make_fake_element("TableLayout")
        elements = IRPCollection(make_fake_collection([]))

        IRPTableLayout(fake).set_to_element_types(elements)

        fake.SetToElementTypes.assert_called_once_with(elements._com)
        fake.setToElementTypes.assert_not_called()

    def test_set_to_element_types_query_to_use_passes_com_object(self) -> None:
        fake = make_fake_element("TableLayout")
        query = IRPTableLayout(make_fake_element("TableLayout"))

        IRPTableLayout(fake).set_to_element_types_query_to_use(query)

        fake.SetToElementTypesQueryToUse.assert_called_once_with(query._com)
        fake.setToElementTypesQueryToUse.assert_not_called()

    def test_set_to_element_types_query_to_use_accepts_none(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_to_element_types_query_to_use(None)

        fake.SetToElementTypesQueryToUse.assert_called_once_with(None)

    def test_set_to_element_types_use_query_or_elements_list_delegates(self) -> None:
        fake = make_fake_element("TableLayout")

        IRPTableLayout(fake).set_to_element_types_use_query_or_elements_list(0)

        fake.SetToElementTypesUseQueryOrElementsList.assert_called_once_with(0)

    def test_init_casts_generic_pywin_dispatch_to_table_layout_interface(self, monkeypatch: pytest.MonkeyPatch) -> None:
        class RawDispatch:
            pass

        class TableLayoutDispatch:
            def __init__(self) -> None:
                self.ColumnCount = 3

        raw = RawDispatch()
        typed = TableLayoutDispatch()
        cast_to = Mock(return_value=typed)
        client_module = ModuleType("win32com.client")
        client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
        parent_module = ModuleType("win32com")
        parent_module.__dict__["client"] = client_module
        monkeypatch.setattr(core_module, "_win32com_client", client_module)
        layout = IRPTableLayout(raw)

        cast_to.assert_called_once_with(raw, "IRPTableLayout")
        assert layout.column_count == 3
