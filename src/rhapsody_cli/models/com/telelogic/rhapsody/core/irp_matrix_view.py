"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPMatrixView``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout


class IRPMatrixView(IRPUnit):
    """Wraps ``IRPMatrixView``: represents Matrix View elements in Rhapsody models.

    The pywin32 catalog exposes the JavaDoc content, HTML, image, layout, and
    scope accessors as capital-prefixed COM methods and the include-descendants
    pairs as the read/write ``includeDescendantsFromScope`` /
    ``includeDescendantsToScope`` COM properties, so the Python surface follows
    those shapes. Members absent from the catalog raise ``NotImplementedError``
    before any COM dispatch.
    """

    #: Live COM paths (``addNewAggr``) return matrix views typed at the generic
    #: ``IRPModelElement`` interface; the base constructor casts such dispatches
    #: to the interface below before storing them.
    _PYWIN_INTERFACE = "IRPMatrixView"

    # IRPMatrixView method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPMatrixView"  (original: generic/foreign dispatch)
    # [x] get_cell_elements              JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_cell_string                JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_column_count               JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_content                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_from_scope                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_html_content               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_image_collection           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_its_matrix_layout          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPMatrixLayout]
    # [x] get_row_count                  JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [x] get_to_scope                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] include_descendants_from_scope [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] include_descendants_to_scope   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] open                           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_from_scope                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_its_matrix_layout          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_to_scope                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_cell_elements                  [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_cell_string                    [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_column_count                   [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_row_count                      [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] update_view_on_server              [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] update_view_on_server          JavaDoc-only      NotImplementedError stub (documented_unavailable)  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPMatrixView methods.

    @property
    def include_descendants_from_scope(self) -> int:
        """Returns whether descendants are included in the "from" scope.

        Returns:
            Whether descendants are included in the "from" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getIncludeDescendantsFromScope()
        """
        return int(self.get_com_property(self._com, "includeDescendantsFromScope"))

    @include_descendants_from_scope.setter
    def include_descendants_from_scope(self, include_descendants_from_scope: int) -> None:
        """Sets whether descendants are included in the "from" scope.

        Args:
            include_descendants_from_scope: Whether descendants should be
                included in the "from" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::setIncludeDescendantsFromScope(int includeDescendantsFromScope)
        """
        self.set_com_property(self._com, "includeDescendantsFromScope", include_descendants_from_scope)

    @property
    def include_descendants_to_scope(self) -> int:
        """Returns whether descendants are included in the "to" scope.

        Returns:
            Whether descendants are included in the "to" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getIncludeDescendantsToScope()
        """
        return int(self.get_com_property(self._com, "includeDescendantsToScope"))

    @include_descendants_to_scope.setter
    def include_descendants_to_scope(self, include_descendants_to_scope: int) -> None:
        """Sets whether descendants are included in the "to" scope.

        Args:
            include_descendants_to_scope: Whether descendants should be
                included in the "to" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::setIncludeDescendantsToScope(int includeDescendantsToScope)
        """
        self.set_com_property(self._com, "includeDescendantsToScope", include_descendants_to_scope)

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
            com.telelogic.rhapsody.core.IRPMatrixView::getCellElements(int row, int column)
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
            com.telelogic.rhapsody.core.IRPMatrixView::getCellString(int row, int column)
        """
        raise NotImplementedError("getCellString is not exposed in the Rhapsody COM automation type library.")

    def get_column_count(self) -> int:
        """Returns the number of columns in the matrix.

        Returns:
            The number of columns in the matrix.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getColumnCount()
        """
        raise NotImplementedError("getColumnCount is not exposed in the Rhapsody COM automation type library.")

    def get_content(self, format_: str) -> str:
        """Retrieves the content of the matrix in the specified format.

        Args:
            format_: One of the formats defined in the class
                IRPMatrixView.ContentFormat, for example,
                IRPMatrixView.ContentFormat.CSV.

        Returns:
            The content of the matrix in the specified format.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getContent(java.lang.String format)
        """
        return str(self.call_com(lambda: self._com.GetContent(format_)))

    def get_from_scope(self) -> IRPCollection:
        """Returns the "from" scope of this matrix view.

        Returns:
            The "from" scope of this matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getFromScope()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFromScope()))

    def get_html_content(self) -> str:
        """Returns the content of the matrix as HTML.

        Returns:
            The content of the matrix as HTML.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getHTMLContent()
        """
        return str(self.call_com(lambda: self._com.GetHTMLContent()))

    def get_image_collection(self, s_folder: str, s_filename: str, s_extension: str) -> IRPCollection:
        """Returns a collection of images for the matrix view.

        Args:
            s_folder: The folder path for the images.
            s_filename: The filename for the images.
            s_extension: The file extension for the images.

        Returns:
            A collection of images for the matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getImageCollection(java.lang.String sFolder, java.lang.String sFilename, java.lang.String sExtension)
        """
        return IRPCollection(self.call_com(lambda: self._com.GetImageCollection(s_folder, s_filename, s_extension)))

    def get_its_matrix_layout(self) -> IRPMatrixLayout:
        """Returns the matrix layout used by this matrix view.

        Returns:
            The matrix layout used by this matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getItsMatrixLayout()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout

        return cast(IRPMatrixLayout, self.wrap(self.call_com(lambda: self._com.GetItsMatrixLayout())))

    def get_row_count(self) -> int:
        """Returns the number of rows in the matrix.

        Returns:
            The number of rows in the matrix.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getRowCount()
        """
        raise NotImplementedError("getRowCount is not exposed in the Rhapsody COM automation type library.")

    def get_to_scope(self) -> IRPCollection:
        """Returns the "to" scope of this matrix view.

        Returns:
            The "to" scope of this matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::getToScope()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetToScope()))

    def set_from_scope(self, p_collection: IRPCollection) -> None:
        """Specifies the "from" scope to use for this matrix view.

        Args:
            p_collection: The "from" scope to use for this matrix view. Note that
                the parameter is a Rhapsody collection, but at the moment, only
                the first value in the collection is used for the "from" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::setFromScope(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetFromScope(p_collection._com))

    def set_its_matrix_layout(self, p_val: IRPMatrixLayout) -> None:
        """Specifies the matrix layout to use for this matrix view.

        Args:
            p_val: The matrix layout to use for this matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::setItsMatrixLayout(com.telelogic.rhapsody.core.IRPMatrixLayout pVal)
        """
        self.call_com(lambda: self._com.SetItsMatrixLayout(p_val._com))

    def set_to_scope(self, p_collection: IRPCollection) -> None:
        """Specifies the "to" scope to use for this matrix view.

        Args:
            p_collection: The "to" scope to use for this matrix view. Note that
                the parameter is a Rhapsody collection, but at the moment, only
                the first value in the collection is used for the "to" scope.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::setToScope(com.telelogic.rhapsody.core.IRPCollection pCollection)
        """
        self.call_com(lambda: self._com.SetToScope(p_collection._com))

    def update_view_on_server(self, enforce_update: int) -> int:
        """Updates the view for the matrix on the Rhapsody Model Manager server.

        Args:
            enforce_update: Use 0 to specify that the view should be updated
                only if changes that affect the matrix were made since the last
                update. Use 1 to specify that the view should be updated
                regardless of whether or not changes were made.

        Returns:
            1 if the view for the matrix was updated on the server. If the
            matrix does not require an update, 0 is returned. If the update
            attempt failed, -1 is returned.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::updateViewOnServer(int enforceUpdate)
        """
        raise NotImplementedError("updateViewOnServer is not exposed in the Rhapsody COM automation type library.")

    def open(self) -> None:
        """Opens this matrix view.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMatrixView::open()
        """
        self.call_com(lambda: self._com.open())


IRPModelElement.register_wrapper("MatrixView", IRPMatrixView)
