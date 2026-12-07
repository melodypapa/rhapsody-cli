"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPTableLayout``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit


class IRPTableLayout(IRPUnit):
    """Wraps ``IRPTableLayout``: the column layout of a table or matrix view.

    pywin32 exposes the JavaDoc accessors as capital-prefixed COM methods
    (``GetColumnName``, ``SetColumnName``, ``AddColumn``, ...) and
    ``getColumnCount`` as the read-only ``ColumnCount`` COM property, so the
    wrapper calls those exact members while keeping the JavaDoc-derived
    snake_case Python surface. ``GetResultList`` and the query setters use
    the capital spellings — the live pywin32 surface exposes only those; the
    catalog's lowercase twins are not callable (verified live 2026-11-30).
    """

    #: Live COM paths return table layouts typed at a foreign/generic
    #: interface; the base constructor casts such dispatches to the interface
    #: below before storing them.
    _PYWIN_INTERFACE = "IRPTableLayout"

    # IRPTableLayout method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPTableLayout"  (original: generic/foreign dispatch)
    # [x] add_column                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_column_ex                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] column_count                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_collapse_first_column     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_context            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_default_width      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_allow_new [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_allow_select [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_cell_type [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_display_property [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_getter_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_imports [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_picker_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_implementation_setter_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_name               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_property           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_type               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_columns                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_element_types             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_from_element_types        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_from_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTableLayout]
    # [x] get_from_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_relation_table            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_result_list               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_to_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_to_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTableLayout]
    # [x] get_to_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] remove_column                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_collapse_first_column     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_context            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_default_width      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_allow_new [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_allow_select [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_cell_type [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_display_property [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_getter_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_imports [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_picker_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_implementation_setter_code [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_name               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_property           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_column_type               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_element_types             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_relation_table            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPTableLayout methods.

    @property
    def column_count(self) -> int:
        """Returns the number of columns in the table layout.

        Returns:
            The number of columns in the table layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnCount()
        """
        return int(self.get_com_property(self._com, "ColumnCount"))

    def add_column(self, type_: str, property: str, column_name: str) -> None:
        """Adds a new column to the table layout.

        Args:
            type_: The column type (the Type field in the UI), one of the
                constants in IRPTableLayout.Column.
            property: The column property (the Property field in the UI), one
                of the constants in the classes nested under IRPTableLayout.Column.
            column_name: The text to use as the heading for the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::addColumn(java.lang.String type, java.lang.String Property, java.lang.String ColumnName)
        """
        self.call_com(lambda: self._com.AddColumn(type_, property, column_name))

    def add_column_ex(self, type_: str, property: str, column_name: str, context: str) -> int:
        """Adds a new column to the table layout and returns its index.

        Args:
            type_: The column type, one of the constants in IRPTableLayout.Column.
            property: The column property, one of the constants in the classes
                nested under IRPTableLayout.Column.
            column_name: The text to use as the heading for the column.
            context: A label from the defined context pattern, or an empty string.

        Returns:
            The index of the newly created column (the first column is 0).

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::addColumnEx(java.lang.String type, java.lang.String Property, java.lang.String ColumnName, java.lang.String Context)
        """
        return int(self.call_com(lambda: self._com.AddColumnEx(type_, property, column_name, context)))

    def get_collapse_first_column(self) -> int:
        """Checks whether the first column includes collapse/expand controls.

        Returns:
            ``1`` if the first column includes collapse/expand controls, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getCollapseFirstColumn()
        """
        return int(self.call_com(lambda: self._com.GetCollapseFirstColumn()))

    def get_column_context(self, index: int) -> str:
        """Returns the context pattern label specified for the column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The context pattern label that was specified for the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnContext(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnContext(index)))

    def get_column_default_width(self, index: int) -> int:
        """Returns the default width defined for the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The default width of the column, in pixels.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnDefaultWidth(int Index)
        """
        return int(self.call_com(lambda: self._com.GetColumnDefaultWidth(index)))

    def get_column_implementation_allow_new(self, index: int) -> int:
        """Checks whether the user-defined picker for the column includes the New option.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            ``1`` if the picker includes the New option, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationAllowNew(int Index)
        """
        return int(self.call_com(lambda: self._com.GetColumnImplementationAllowNew(index)))

    def get_column_implementation_allow_select(self, index: int) -> int:
        """Checks whether the user-defined picker for the column includes the Select option.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            ``1`` if the picker includes the Select option, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationAllowSelect(int Index)
        """
        return int(self.call_com(lambda: self._com.GetColumnImplementationAllowSelect(index)))

    def get_column_implementation_cell_type(self, index: int) -> str:
        """Returns the type of information displayed in the column's cells.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            One of the constants in IRPTableLayout.Column.ImplementationCellType.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationCellType(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationCellType(index)))

    def get_column_implementation_display_property(self, index: int) -> str:
        """Returns the element information displayed when the cell value type is a model element or list.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            One of the constants in IRPTableLayout.Column.GeneralAttribute.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationDisplayProperty(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationDisplayProperty(index)))

    def get_column_implementation_getter_code(self, index: int) -> str:
        """Returns the Java code for the getter of the cells in the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The Java code for the getter of the cells in the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationGetterCode(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationGetterCode(index)))

    def get_column_implementation_imports(self, index: int) -> str:
        """Returns the list of imports specified for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            A comma-separated list of the imports specified for the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationImports(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationImports(index)))

    def get_column_implementation_picker_code(self, index: int) -> str:
        """Returns the Java code for the picker of the cells in the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The Java code for the picker of the cells in the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationPickerCode(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationPickerCode(index)))

    def get_column_implementation_setter_code(self, index: int) -> str:
        """Returns the Java code for the setter of the cells in the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The Java code for the setter of the cells in the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnImplementationSetterCode(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnImplementationSetterCode(index)))

    def get_column_name(self, index: int) -> str:
        """Returns the name of the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            The name of the specified column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnName(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnName(index)))

    def get_column_property(self, index: int) -> str:
        """Returns the property of the specified column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            One of the constants in the classes nested under IRPTableLayout.Column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnProperty(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnProperty(index)))

    def get_column_type(self, index: int) -> str:
        """Returns the type of the specified table column.

        Args:
            index: The index of the column (the first column is 0).

        Returns:
            One of the constants in IRPTableLayout.Column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumnType(int Index)
        """
        return str(self.call_com(lambda: self._com.GetColumnType(index)))

    def get_columns(self) -> IRPCollection:
        """Returns a collection of the columns in this table layout.

        Returns:
            The columns in this table layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getColumns()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetColumns()))

    def get_element_types(self) -> IRPCollection:
        """Returns a collection of the element types displayed in the table.

        Returns:
            The element types specified to be displayed in the table.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetElementTypes()))

    def get_from_element_types(self) -> IRPCollection:
        """Returns the "from" element types for "relation tables".

        Returns:
            The types specified as the "from" element types for the table layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getFromElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFromElementTypes()))

    def get_from_element_types_query_to_use(self) -> IRPTableLayout:
        """Returns the query used to determine the "from" element types for "relation tables".

        Returns:
            The query specified to determine the "from" element types.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getFromElementTypesQueryToUse()
        """
        return cast(IRPTableLayout, self.wrap(self.call_com(lambda: self._com.GetFromElementTypesQueryToUse())))

    def get_from_element_types_use_query_or_elements_list(self) -> int:
        """Checks whether a query or element-types collection specifies the "from" element types.

        Returns:
            One of the constants in IRPTableLayout.QueryOrElementsList.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getFromElementTypesUseQueryOrElementsList()
        """
        return int(self.call_com(lambda: self._com.GetFromElementTypesUseQueryOrElementsList()))

    def get_relation_table(self) -> int:
        """Checks whether the table was defined as a "relation table".

        Returns:
            ``1`` if the table was defined as a "relation table", ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getRelationTable()
        """
        return int(self.call_com(lambda: self._com.GetRelationTable()))

    def get_result_list(self, scope: IRPModelElement) -> IRPCollection:
        """Returns the result list for the given scope.

        Args:
            scope: The scope for which to compute the result list.

        Returns:
            The result list for the given scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getResultList(com.telelogic.rhapsody.core.IRPModelElement scope)
        """
        return IRPCollection(self.call_com(lambda: self._com.GetResultList(scope._com)))

    def get_to_element_types(self) -> IRPCollection:
        """Returns the "to" element types for "relation tables".

        Returns:
            The types specified as the "to" element types for the table layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getToElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetToElementTypes()))

    def get_to_element_types_query_to_use(self) -> IRPTableLayout:
        """Returns the query used to determine the "to" element types for "relation tables".

        Returns:
            The query specified to determine the "to" element types.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getToElementTypesQueryToUse()
        """
        return cast(IRPTableLayout, self.wrap(self.call_com(lambda: self._com.GetToElementTypesQueryToUse())))

    def get_to_element_types_use_query_or_elements_list(self) -> int:
        """Checks whether a query or element-types collection specifies the "to" element types.

        Returns:
            One of the constants in IRPTableLayout.QueryOrElementsList.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::getToElementTypesUseQueryOrElementsList()
        """
        return int(self.call_com(lambda: self._com.GetToElementTypesUseQueryOrElementsList()))

    def remove_column(self, index: int) -> None:
        """Removes the specified column from the table layout.

        Args:
            index: The index of the column to remove (the first column is 0).

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::removeColumn(int Index)
        """
        self.call_com(lambda: self._com.RemoveColumn(index))

    def set_collapse_first_column(self, collapse: int) -> None:
        """Specifies whether the first column includes collapse/expand controls.

        Args:
            collapse: ``1`` to include collapse/expand controls, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setCollapseFirstColumn(int collapse)
        """
        self.call_com(lambda: self._com.SetCollapseFirstColumn(collapse))

    def set_column_context(self, index: int, context: str) -> None:
        """Specifies a context pattern label for the specified column.

        Args:
            index: The index of the column (the first column is 0).
            context: A label from the defined context pattern.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnContext(int Index, java.lang.String Context)
        """
        self.call_com(lambda: self._com.SetColumnContext(index, context))

    def set_column_default_width(self, index: int, width: int) -> None:
        """Sets the default width of the specified column.

        Args:
            index: The index of the column (the first column is 0).
            width: The default width to use for the column, in pixels.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnDefaultWidth(int Index, int width)
        """
        self.call_com(lambda: self._com.SetColumnDefaultWidth(index, width))

    def set_column_implementation_allow_new(self, index: int, value: int) -> None:
        """Includes the New option in the picker for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            value: ``1`` to include the New option, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationAllowNew(int Index, int value)
        """
        self.call_com(lambda: self._com.SetColumnImplementationAllowNew(index, value))

    def set_column_implementation_allow_select(self, index: int, value: int) -> None:
        """Includes the Select option in the picker for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            value: ``1`` to include the Select option, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationAllowSelect(int Index, int value)
        """
        self.call_com(lambda: self._com.SetColumnImplementationAllowSelect(index, value))

    def set_column_implementation_cell_type(self, index: int, cell_type: str) -> None:
        """Specifies the cell information type for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            cell_type: One of the constants in IRPTableLayout.Column.ImplementationCellType.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationCellType(int Index, java.lang.String cellType)
        """
        self.call_com(lambda: self._com.SetColumnImplementationCellType(index, cell_type))

    def set_column_implementation_display_property(self, index: int, property_to_display: str) -> None:
        """Specifies the displayed element information for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            property_to_display: One of the constants in IRPTableLayout.Column.GeneralAttribute.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationDisplayProperty(int Index, java.lang.String propertyToDisplay)
        """
        self.call_com(lambda: self._com.SetColumnImplementationDisplayProperty(index, property_to_display))

    def set_column_implementation_getter_code(self, index: int, code: str) -> None:
        """Specifies the getter Java code for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            code: The Java code to use for the getter.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationGetterCode(int Index, java.lang.String code)
        """
        self.call_com(lambda: self._com.SetColumnImplementationGetterCode(index, code))

    def set_column_implementation_imports(self, index: int, imports: str) -> None:
        """Specifies the imports for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            imports: A comma-separated list of classes to import.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationImports(int Index, java.lang.String imports)
        """
        self.call_com(lambda: self._com.SetColumnImplementationImports(index, imports))

    def set_column_implementation_picker_code(self, index: int, code: str) -> None:
        """Specifies the picker Java code for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            code: The Java code to use for the picker.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationPickerCode(int Index, java.lang.String code)
        """
        self.call_com(lambda: self._com.SetColumnImplementationPickerCode(index, code))

    def set_column_implementation_setter_code(self, index: int, code: str) -> None:
        """Specifies the setter Java code for a column with customized cell behavior.

        Args:
            index: The index of the column (the first column is 0).
            code: The Java code to use for the setter.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnImplementationSetterCode(int Index, java.lang.String code)
        """
        self.call_com(lambda: self._com.SetColumnImplementationSetterCode(index, code))

    def set_column_name(self, index: int, name: str) -> None:
        """Sets the name of the specified column.

        Args:
            index: The index of the column (the first column is 0).
            name: The name to use for the column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnName(int Index, java.lang.String name)
        """
        self.call_com(lambda: self._com.SetColumnName(index, name))

    def set_column_property(self, index: int, property: str) -> None:
        """Sets the property of the specified column.

        Args:
            index: The index of the column (the first column is 0).
            property: One of the constants in the classes nested under
                IRPTableLayout.Column; the value must match the column type.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnProperty(int Index, java.lang.String Property)
        """
        self.call_com(lambda: self._com.SetColumnProperty(index, property))

    def set_column_type(self, index: int, type_: str) -> None:
        """Sets the type of the specified table column.

        Args:
            index: The index of the column (the first column is 0).
            type_: One of the constants in IRPTableLayout.Column.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setColumnType(int Index, java.lang.String type)
        """
        self.call_com(lambda: self._com.SetColumnType(index, type_))

    def set_element_types(self, elements: IRPCollection) -> None:
        """Specifies the element types displayed in the table.

        Args:
            elements: The element types that should be displayed in the table.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setElementTypes(com.telelogic.rhapsody.core.IRPCollection elements)
        """
        self.call_com(lambda: self._com.SetElementTypes(elements._com))

    def set_from_element_types(self, elements: IRPCollection) -> None:
        """Specifies the "from" element types for "relation tables".

        Args:
            elements: The element types to use as the "from" element types.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setFromElementTypes(com.telelogic.rhapsody.core.IRPCollection elements)
        """
        self.call_com(lambda: self._com.SetFromElementTypes(elements._com))

    def set_from_element_types_query_to_use(self, query: IRPTableLayout | None) -> None:
        """Specifies the query used to determine the "from" element types for "relation tables".

        Args:
            query: The query to use, or ``None`` to clear a previous query.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setFromElementTypesQueryToUse(com.telelogic.rhapsody.core.IRPTableLayout query)
        """
        self.call_com(lambda: self._com.SetFromElementTypesQueryToUse(query._com if query is not None else None))

    def set_from_element_types_use_query_or_elements_list(self, query_or_elements_list: int) -> None:
        """Specifies whether a query or element-types collection determines the "from" element types.

        Args:
            query_or_elements_list: One of the constants in IRPTableLayout.QueryOrElementsList.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setFromElementTypesUseQueryOrElementsList(int queryOrElementsList)
        """
        self.call_com(lambda: self._com.SetFromElementTypesUseQueryOrElementsList(query_or_elements_list))

    def set_relation_table(self, relation: int) -> None:
        """Specifies whether the table is defined as a "relation table".

        Args:
            relation: ``1`` to define the table as a "relation table", ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setRelationTable(int relation)
        """
        self.call_com(lambda: self._com.SetRelationTable(relation))

    def set_to_element_types(self, elements: IRPCollection) -> None:
        """Specifies the "to" element types for "relation tables".

        Args:
            elements: The element types to use as the "to" element types.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setToElementTypes(com.telelogic.rhapsody.core.IRPCollection elements)
        """
        self.call_com(lambda: self._com.SetToElementTypes(elements._com))

    def set_to_element_types_query_to_use(self, query: IRPTableLayout | None) -> None:
        """Specifies the query used to determine the "to" element types for "relation tables".

        Args:
            query: The query to use, or ``None`` to clear a previous query.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setToElementTypesQueryToUse(com.telelogic.rhapsody.core.IRPTableLayout query)
        """
        self.call_com(lambda: self._com.SetToElementTypesQueryToUse(query._com if query is not None else None))

    def set_to_element_types_use_query_or_elements_list(self, query_or_elements_list: int) -> None:
        """Specifies whether a query or element-types collection determines the "to" element types.

        Args:
            query_or_elements_list: One of the constants in IRPTableLayout.QueryOrElementsList.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableLayout::setToElementTypesUseQueryOrElementsList(int queryOrElementsList)
        """
        self.call_com(lambda: self._com.SetToElementTypesUseQueryOrElementsList(query_or_elements_list))


IRPModelElement.register_wrapper("TableLayout", IRPTableLayout)
