"""Integration tests for IRPMatrixView with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_view import IRPMatrixView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPMatrixViewIntegration:
    """Integration tests for IRPMatrixView with real Rhapsody COM API.

    The fixture creates the view and its layout through ``addNewAggr``, then
    attaches them through the documented ``setItsMatrixLayout`` method. The
    five members absent from the pywin32 catalog raise ``NotImplementedError``
    before dispatch and are asserted here with their documented evidence.
    """

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _matrix_view(self, project: IRPProject, prefix: str) -> tuple[IRPPackage, IRPMatrixView]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        view = package.add_new_aggr("MatrixView", self._unique(f"{prefix}View"))
        assert isinstance(view, IRPMatrixView)
        # Live COM: the scope accessors fault on a fresh view until a layout is
        # attached; create and set one (2026-11-30 Java-bridge finding).
        created = package.add_new_aggr("MatrixLayout", self._unique(f"{prefix}Layout"))
        assert isinstance(created, IRPMatrixLayout)
        view.set_its_matrix_layout(created)
        return package, view

    def test_include_descendants_from_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewFromScope")
        try:
            view.include_descendants_from_scope = 1

            assert view.include_descendants_from_scope == 1
        finally:
            package.delete_from_project()

    def test_include_descendants_to_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewToScope")
        try:
            view.include_descendants_to_scope = 1

            assert view.include_descendants_to_scope == 1
        finally:
            package.delete_from_project()

    def test_get_content(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewContent")
        try:
            assert isinstance(view.get_content("CSV"), str)
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: GetFromScope faults with COM E_FAIL even after "
            "a MatrixLayout is created and attached; COM and Java API probes agree and "
            "a GUI-attached session reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_get_from_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewFromScopeCollection")
        try:
            scope_class = package.add_class(self._unique("FromScopeClass"))
            view.set_from_scope(package.classes)

            assert any(element.name == scope_class.name for element in view.get_from_scope())
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetFromScope faults with COM E_FAIL even after "
            "a MatrixLayout is created and attached; COM and Java API probes agree and "
            "a GUI-attached session reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_set_from_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewSetFromScope")
        try:
            scope_class = package.add_class(self._unique("FromScopeClass"))

            view.set_from_scope(package.classes)

            assert any(element.name == scope_class.name for element in view.get_from_scope())
        finally:
            package.delete_from_project()

    def test_get_html_content(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewHtml")
        try:
            assert isinstance(view.get_html_content(), str)
        finally:
            package.delete_from_project()

    def test_get_image_collection(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewImages")
        try:
            images = view.get_image_collection(self._unique("images"), "matrix", ".png")

            assert isinstance(images, IRPCollection)
        finally:
            package.delete_from_project()

    def _matrix_layout(self, package: IRPPackage, prefix: str) -> IRPMatrixLayout:
        """Live COM: a fresh view has no layout until one is created and attached."""
        created = package.add_new_aggr("MatrixLayout", self._unique(f"{prefix}Layout"))
        assert isinstance(created, IRPMatrixLayout)
        return created

    def test_get_its_matrix_layout(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewLayout")
        try:
            view.set_its_matrix_layout(self._matrix_layout(package, "MatrixViewLayout"))

            assert isinstance(view.get_its_matrix_layout(), IRPMatrixLayout)
        finally:
            package.delete_from_project()

    def test_set_its_matrix_layout(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewSetLayout")
        try:
            first = self._matrix_layout(package, "MatrixViewSetLayout1")
            view.set_its_matrix_layout(first)

            assert view.get_its_matrix_layout() == first

            second = self._matrix_layout(package, "MatrixViewSetLayout2")
            view.set_its_matrix_layout(second)

            assert view.get_its_matrix_layout() == second
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: GetToScope faults with COM E_FAIL even after "
            "a MatrixLayout is created and attached; COM and Java API probes agree and "
            "a GUI-attached session reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_get_to_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewToScopeCollection")
        try:
            scope_class = package.add_class(self._unique("ToScopeClass"))
            view.set_to_scope(package.classes)

            assert any(element.name == scope_class.name for element in view.get_to_scope())
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: SetToScope faults with COM E_FAIL even after "
            "a MatrixLayout is created and attached; COM and Java API probes agree and "
            "a GUI-attached session reproduces. Exact catalog binding retained; issue #202."
        )
    )
    def test_set_to_scope(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewSetToScope")
        try:
            scope_class = package.add_class(self._unique("ToScopeClass"))

            view.set_to_scope(package.classes)

            assert any(element.name == scope_class.name for element in view.get_to_scope())
        finally:
            package.delete_from_project()

    def test_open(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewOpen")
        try:
            view.open()

            assert view.include_descendants_from_scope in (0, 1)
        finally:
            package.delete_from_project()

    def test_get_cell_elements_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewCellElements")
        try:
            with pytest.raises(NotImplementedError):
                view.get_cell_elements(0, 0)
        finally:
            package.delete_from_project()

    def test_get_cell_string_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewCellString")
        try:
            with pytest.raises(NotImplementedError):
                view.get_cell_string(0, 0)
        finally:
            package.delete_from_project()

    def test_get_column_count_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewColumns")
        try:
            with pytest.raises(NotImplementedError):
                view.get_column_count()
        finally:
            package.delete_from_project()

    def test_get_row_count_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewRows")
        try:
            with pytest.raises(NotImplementedError):
                view.get_row_count()
        finally:
            package.delete_from_project()

    def test_update_view_on_server_is_not_exposed(self, test_project: IRPProject) -> None:
        package, view = self._matrix_view(test_project, "MatrixViewUpdate")
        try:
            with pytest.raises(NotImplementedError):
                view.update_view_on_server(1)
        finally:
            package.delete_from_project()
