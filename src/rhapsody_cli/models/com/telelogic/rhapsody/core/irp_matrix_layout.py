"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPMatrixLayout``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout


class IRPMatrixLayout(IRPUnit):
    """Wraps ``IRPMatrixLayout``: the element-type layout of a matrix view.

    pywin32 exposes every JavaDoc accessor as a COM method whose name starts
    with a capital ``Get`` / ``Set`` prefix, so the wrapper calls those exact
    members while keeping the JavaDoc-derived snake_case Python surface.
    """

    #: Live COM paths return matrix layouts typed at a foreign/generic
    #: interface; the base constructor casts such dispatches to the interface
    #: below before storing them.
    _PYWIN_INTERFACE = "IRPMatrixLayout"

    # IRPMatrixLayout method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPMatrixLayout"  (original: generic/foreign dispatch)
    # [x] get_cell_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_from_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_from_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTableLayout]
    # [x] get_from_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_to_element_types            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_to_element_types_query_to_use  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTableLayout]
    # [x] get_to_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_cell_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types_query_to_use [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types_query_to_use  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_element_types_use_query_or_elements_list [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPMatrixLayout methods.

    def get_cell_element_types(self) -> IRPCollection:
        """Returns a collection of the element types that were specified to be displayed in the cells of the matrix.

        Returns:
            The element types that were specified to be displayed in the cells
            of the matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getCellElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetCellElementTypes()))

    def get_from_element_types(self) -> IRPCollection:
        """Returns a collection of the "from" element types specified to be displayed in the matrix.

        Returns:
            The "from" element types specified to be displayed in the matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getFromElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFromElementTypes()))

    def get_from_element_types_query_to_use(self) -> IRPTableLayout:
        """Returns the query that was specified to determine the "from" element types.

        Returns:
            The query that was specified to determine the "from" element types
            for the matrix layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getFromElementTypesQueryToUse()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout

        return cast(IRPTableLayout, self.wrap(self.call_com(lambda: self._com.GetFromElementTypesQueryToUse())))

    def get_from_element_types_use_query_or_elements_list(self) -> int:
        """Checks whether a query or collection of element types was used to specify the "from" element types.

        Returns:
            One of the constants contained in the class
            IRPMatrixLayout.QueryOrElementsList: QUERY if a query was used,
            ELEMENTS_LIST if a collection of element types was used.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getFromElementTypesUseQueryOrElementsList()
        """
        return int(self.call_com(lambda: self._com.GetFromElementTypesUseQueryOrElementsList()))

    def get_to_element_types(self) -> IRPCollection:
        """Returns a collection of the "to" element types specified to be displayed in the matrix.

        Returns:
            The "to" element types specified to be displayed in the matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getToElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetToElementTypes()))

    def get_to_element_types_query_to_use(self) -> IRPTableLayout:
        """Returns the query that was specified to determine the "to" element types.

        Returns:
            The query that was specified to determine the "to" element types
            for the matrix layout.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getToElementTypesQueryToUse()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout

        return cast(IRPTableLayout, self.wrap(self.call_com(lambda: self._com.GetToElementTypesQueryToUse())))

    def get_to_element_types_use_query_or_elements_list(self) -> int:
        """Checks whether a query or collection of element types was used to specify the "to" element types.

        Returns:
            One of the constants contained in the class
            IRPMatrixLayout.QueryOrElementsList: QUERY if a query was used,
            ELEMENTS_LIST if a collection of element types was used.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::getToElementTypesUseQueryOrElementsList()
        """
        return int(self.call_com(lambda: self._com.GetToElementTypesUseQueryOrElementsList()))

    def set_cell_element_types(self, p_collection: IRPCollection) -> None:
        """Specifies the element types to display in the cells of the matrix.

        Args:
            p_collection: The element types to display in the cells of the matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setCellElementTypes(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetCellElementTypes(p_collection._com))

    def set_from_element_types(self, p_collection: IRPCollection) -> None:
        """Specifies the "from" element types that should be displayed in the matrix.

        Args:
            p_collection: The "from" element types that should be displayed in the
                matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setFromElementTypes(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetFromElementTypes(p_collection._com))

    def set_from_element_types_query_to_use(self, query: IRPTableLayout | None) -> None:
        """Specifies the query to use to determine the "from" element types for the matrix layout.

        Args:
            query: The query to use to determine the "from" element types for
                the matrix layout. To clear a previous query, use None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setFromElementTypesQueryToUse(com.telelogic.rhapsody.core.IRPTableLayout query)
        """
        self.call_com(lambda: self._com.SetFromElementTypesQueryToUse(query._com if query is not None else None))

    def set_from_element_types_use_query_or_elements_list(self, query_or_elements_list: int) -> None:
        """Specifies whether a query or collection of element types should be used to determine the "from" element types.

        Args:
            query_or_elements_list: One of the constants contained in the class
                IRPMatrixLayout.QueryOrElementsList: QUERY if a query should be
                used, ELEMENTS_LIST if a collection of element types should be
                used.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setFromElementTypesUseQueryOrElementsList(int queryOrElementsList)
        """
        self.call_com(lambda: self._com.SetFromElementTypesUseQueryOrElementsList(query_or_elements_list))

    def set_to_element_types(self, p_collection: IRPCollection) -> None:
        """Specifies the "to" element types that should be displayed in the matrix.

        Args:
            p_collection: The "to" element types that should be displayed in the
                matrix.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setToElementTypes(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetToElementTypes(p_collection._com))

    def set_to_element_types_query_to_use(self, query: IRPTableLayout | None) -> None:
        """Specifies the query to use to determine the "to" element types for the matrix layout.

        Args:
            query: The query to use to determine the "to" element types for the
                matrix layout. To clear a previous query, use None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setToElementTypesQueryToUse(com.telelogic.rhapsody.core.IRPTableLayout query)
        """
        self.call_com(lambda: self._com.SetToElementTypesQueryToUse(query._com if query is not None else None))

    def set_to_element_types_use_query_or_elements_list(self, query_or_elements_list: int) -> None:
        """Specifies whether a query or collection of element types should be used to determine the "to" element types.

        Args:
            query_or_elements_list: One of the constants contained in the class
                IRPMatrixLayout.QueryOrElementsList: QUERY if a query should be
                used, ELEMENTS_LIST if a collection of element types should be
                used.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixLayout::setToElementTypesUseQueryOrElementsList(int queryOrElementsList)
        """
        self.call_com(lambda: self._com.SetToElementTypesUseQueryOrElementsList(query_or_elements_list))


IRPModelElement.register_wrapper("MatrixLayout", IRPMatrixLayout)
