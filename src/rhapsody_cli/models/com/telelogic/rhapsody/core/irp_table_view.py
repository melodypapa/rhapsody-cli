"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPTableView``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout


class IRPTableView(IRPUnit):
    """Wraps ``IRPTableView``: represents Table View elements in Rhapsody models.

    The pywin32 catalog exposes the JavaDoc ``getIncludeDescendants`` /
    ``setIncludeDescendants`` accessors as the read/write ``includeDescendants``
    COM property, so the Python surface uses an ``include_descendants``
    property. Members absent from the catalog raise ``NotImplementedError``
    before any COM dispatch.
    """

    #: Live COM paths (``addNewAggr``) return table views typed at the generic
    #: ``IRPModelElement`` interface; the base constructor casts such dispatches
    #: to the interface below before storing them.
    _PYWIN_INTERFACE = "IRPTableView"

    # IRPTableView method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPTableView"  (original: generic/foreign dispatch)
    # [x] get_cell_elements              JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_cell_string                JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_column_count               JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_content                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_html_content               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_image_collection           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] include_descendants            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_its_table_layout           [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTableLayout]
    # [x] get_row_count                  JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_scope                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_its_table_layout           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_scope                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_use_owner_scope            JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] set_use_owner_scope            JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] update_view_on_server          JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] open                           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_cell_elements                  [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_cell_string                    [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_count                   [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_row_count                      [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_use_owner_scope                [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] set_use_owner_scope                [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] update_view_on_server              [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPTableView methods.

    @property
    def include_descendants(self) -> int:
        """Returns whether descendants are included in the scope.

        Returns:
            Whether descendants are included in the scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getIncludeDescendants()
        """
        return int(self.get_com_property(self._com, "includeDescendants"))

    @include_descendants.setter
    def include_descendants(self, include_descendants: int) -> None:
        """Sets whether descendants are included in the scope.

        Args:
            include_descendants: Whether descendants should be included in the scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::setIncludeDescendants(int includeDescendants)
        """
        self.set_com_property(self._com, "includeDescendants", include_descendants)

    def get_cell_elements(self, row: int, column: int) -> IRPCollection:
        """Returns the model elements contained in the specified cell.

        Args:
            row: The number of the row that the cell is in - row count begins
                at zero.
            column: The number of the column that the cell is in - column count
                begins at zero.

        Returns:
            The model elements contained in the specified cell.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getCellElements(int row, int column)
        """
        raise NotImplementedError("getCellElements is not exposed in the Rhapsody COM automation type library.")

    def get_cell_string(self, row: int, column: int) -> str:
        """Returns the text contained in the specified cell.

        Args:
            row: The number of the row that the cell is in - row count begins
                at zero.
            column: The number of the column that the cell is in - column count
                begins at zero.

        Returns:
            The text contained in the specified cell.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getCellString(int row, int column)
        """
        raise NotImplementedError("getCellString is not exposed in the Rhapsody COM automation type library.")

    def get_column_count(self) -> int:
        """Returns the number of columns in the table.

        Returns:
            The number of columns in the table.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getColumnCount()
        """
        raise NotImplementedError("getColumnCount is not exposed in the Rhapsody COM automation type library.")

    def get_content(self, format_: str) -> str:
        """Retrieves the content of the table in the specified format.

        Args:
            format_: One of the formats defined in the class
                IRPTableView.ContentFormat, for example,
                IRPTableView.ContentFormat.CSV.

        Returns:
            The content of the table in the specified format.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getContent(java.lang.String format)
        """
        return str(self.call_com(lambda: self._com.GetContent(format_)))

    def get_html_content(self) -> str:
        """Returns the content of the table as HTML.

        Returns:
            The content of the table as HTML.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getHTMLContent()
        """
        return str(self.call_com(lambda: self._com.GetHTMLContent()))

    def get_image_collection(self, s_folder: str, s_filename: str, s_extension: str) -> IRPCollection:
        """Returns a collection of images for the table view.

        Args:
            s_folder: The folder path for the images.
            s_filename: The filename for the images.
            s_extension: The file extension for the images.

        Returns:
            A collection of images for the table view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getImageCollection(java.lang.String sFolder, java.lang.String sFilename, java.lang.String sExtension)
        """
        return IRPCollection(self.call_com(lambda: self._com.GetImageCollection(s_folder, s_filename, s_extension)))

    def get_its_table_layout(self) -> IRPTableLayout:
        """Returns the table layout used by this table view.

        Returns:
            The table layout used by this table view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getItsTableLayout()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout

        return cast(IRPTableLayout, self.wrap(self.call_com(lambda: self._com.GetItsTableLayout())))

    def get_row_count(self) -> int:
        """Returns the number of rows in the table.

        Returns:
            The number of rows in the table.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getRowCount()
        """
        raise NotImplementedError("getRowCount is not exposed in the Rhapsody COM automation type library.")

    def get_scope(self) -> IRPCollection:
        """Returns the scope of this table view.

        Returns:
            The scope of this table view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getScope()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetScope()))

    def get_use_owner_scope(self) -> int:
        """Checks whether the scope of the table view was defined as including the "owner" of the table view.

        Returns:
            1 if the scope of the table view was defined as including the
            "owner", 0 otherwise.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::getUseOwnerScope()
        """
        raise NotImplementedError("getUseOwnerScope is not exposed in the Rhapsody COM automation type library.")

    def set_its_table_layout(self, p_val: IRPTableLayout) -> None:
        """Specifies the table layout to use for this table view.

        Args:
            p_val: The table layout to use for this table view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::setItsTableLayout(com.telelogic.rhapsody.core.IRPTableLayout pVal)
        """
        self.call_com(lambda: self._com.SetItsTableLayout(p_val._com))

    def set_scope(self, p_collection: IRPCollection) -> None:
        """Specifies the scope to use for this table view.

        Args:
            p_collection: The scope to use for this table view. Note that the
                parameter is a Rhapsody collection, but at the moment, only the
                first value in the collection is used for the scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::setScope(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetScope(p_collection._com))

    def set_use_owner_scope(self, p_val: int) -> None:
        """Specifies whether the scope of the table view should include the element that owns the table view.

        Args:
            p_val: Use 1 to have the scope of the table view include the owner,
                use 0 to clear the setting.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::setUseOwnerScope(int pVal)
        """
        raise NotImplementedError("setUseOwnerScope is not exposed in the Rhapsody COM automation type library.")

    def update_view_on_server(self, enforce_update: int) -> int:
        """Updates the view for the table on the Rhapsody Model Manager server.

        Args:
            enforce_update: Use 0 to specify that the view should be updated
                only if changes that affect the table were made since the last
                update. Use 1 to specify that the view should be updated
                regardless of whether or not changes were made.

        Returns:
            1 if the view for the table was updated on the server. If the
            table does not require an update, 0 is returned. If the update
            attempt failed, -1 is returned.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::updateViewOnServer(int enforceUpdate)
        """
        raise NotImplementedError("updateViewOnServer is not exposed in the Rhapsody COM automation type library.")

    def open(self) -> None:
        """Opens this table view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTableView::open()
        """
        self.call_com(lambda: self._com.open())


IRPModelElement.register_wrapper("TableView", IRPTableView)
