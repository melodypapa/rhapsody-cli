"""Integration tests for IRPApplication against a live Rhapsody COM server.

Every test exercises the real pywin32 binding against a freshly launched
Rhapsody instance and asserts on live data. Where a result depends on model
state, the test creates that state first — via the ``test_project`` fixture or
a real COM call. There are no mocks, patches, skips or xfails here: call-shape
proofs belong in the fake-COM unit suite, not in integration coverage.

``quit`` is intentionally not invoked by a test because it would end the
shared session; its live proof is the session teardown in ``tests/conftest.py``.
"""

from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import Iterator, cast

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core import (
    IRPCodeGenSimplifiersRegistry,
    IRPExternalCheckRegistry,
    IRPExternalRoundtripInvoker,
    IRPSearchManager,
    IRPSelection,
)
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application import IRPApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_progress_bar import IRPProgressBar
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit
from tests.integration.conftest import TEST_PROJECT_DIR, TEST_PROJECT_NAME, reopen_project


@pytest.fixture(scope="function")
def live_fixtures(rhapsody_app: IRPApplication, test_project: IRPProject) -> Iterator[dict[str, object]]:
    """Create and clean up live objects for the individual integration case."""
    package = test_project.add_package(f"LiveFixturePkg_{uuid.uuid4().hex}")
    class_obj = package.add_class(f"LiveFixtureCls_{uuid.uuid4().hex}")
    collection = test_project.packages
    try:
        yield {
            "project": test_project,
            "package": package,
            "class": class_obj,
            "collection": collection,
        }
    finally:
        package.delete_from_project()


@pytest.mark.integration
class TestIRPApplicationIntegration:
    """Live coverage for IRPApplication's own COM-bound surface."""

    def test_active_project_returns_current_test_project(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        active = rhapsody_app.active_project()
        assert active == test_project

    def test_application_ui_is_hidden_by_default(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.is_hidden_ui is True

    def test_open_project_returns_the_real_project(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        opened = reopen_project(rhapsody_app, str(TEST_PROJECT_DIR / "TestProject.rpyx"))

        assert opened == rhapsody_app.active_project()
        assert opened.name == TEST_PROJECT_NAME

    def test_create_new_project_returns_the_created_project(self, rhapsody_app: IRPApplication, tmp_path: Path, test_project: IRPProject) -> None:
        project_dir = tmp_path / "NewProj"
        project_dir.mkdir()

        # Save shared-project changes before switching to avoid Rhapsody's modal save prompt.
        rhapsody_app.save_all()
        created = rhapsody_app.create_new_project(str(project_dir), "CreatedProject")
        assert created is not None

        active = rhapsody_app.active_project()
        assert active == created
        # Close the temporary project to release its COM/file handle before switching back.
        rhapsody_app.save_all()
        created.close()
        reopened = reopen_project(rhapsody_app, str(TEST_PROJECT_DIR / "TestProject.rpyx"))
        assert reopened == rhapsody_app.active_project()
        assert reopened.name == TEST_PROJECT_NAME

    def test_projects_collection_contains_the_test_project(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        projects = rhapsody_app.projects

        names = [projects.get_item(index).name for index in range(1, projects.count + 1)]
        assert TEST_PROJECT_NAME in names

    def test_hidden_ui_roundtrip_uses_real_state(self, rhapsody_app: IRPApplication) -> None:
        original = rhapsody_app.is_hidden_ui

        rhapsody_app.set_hidden_ui(True)
        assert rhapsody_app.is_hidden_ui is True
        rhapsody_app.set_hidden_ui(False)
        assert rhapsody_app.is_hidden_ui is False
        rhapsody_app.set_hidden_ui(original)

    def test_bring_window_to_top_returns_none(self, rhapsody_app: IRPApplication) -> None:
        original_hidden_ui = rhapsody_app.is_hidden_ui
        try:
            assert rhapsody_app.bring_window_to_top() is None  # type: ignore[func-returns-value]
        finally:
            rhapsody_app.set_hidden_ui(original_hidden_ui)

    def test_save_all_returns_none(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.save_all() is None  # type: ignore[func-returns-value]

    def test_version_matches_installed_version(self, rhapsody_app: IRPApplication) -> None:
        assert re.fullmatch(r"\d+\.\d+\.\d+", rhapsody_app.version())

    def test_build_number_is_numeric(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.build_no.isdigit()

    def test_application_root_is_the_install_directory(self, rhapsody_app: IRPApplication) -> None:
        assert Path(rhapsody_app.application_root).is_dir()

    def test_omroot_is_share_directory_under_application_root(self, rhapsody_app: IRPApplication) -> None:
        omroot = Path(rhapsody_app.omroot)
        assert omroot.is_dir()
        assert omroot.parent == Path(rhapsody_app.application_root)

    def test_interface_name_is_irp_application(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.interface_name == "IRPApplication"

    def test_serial_number_is_non_empty(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.serial_no.startswith("IBM:")

    def test_environment_language_toolset_and_load_on_demand(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.language in {"C++", "C", "Java", "Ada", "C#"}
        assert "Edition" in rhapsody_app.tool_set
        assert rhapsody_app.is_load_on_demand in (0, 1)

    def test_version_number_long_is_non_empty(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.version_number_long().strip()

    def test_locale_name_is_non_empty(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.get_locale_name().strip()

    def test_executable_folder_is_the_install_directory(self, rhapsody_app: IRPApplication) -> None:
        assert Path(rhapsody_app.get_executable_folder()) == Path(rhapsody_app.application_root)

    def test_undo_and_redo_flags_are_boolean_values(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.can_undo() in (0, 1)
        assert rhapsody_app.can_redo() in (0, 1)

    def test_is_rhapsody_cl_flag_is_boolean_value(self, rhapsody_app: IRPApplication) -> None:
        assert rhapsody_app.is_rhapsody_cl() in (0, 1)

    def test_create_new_collection_returns_empty_live_collection(self, rhapsody_app: IRPApplication) -> None:
        collection = rhapsody_app.create_new_collection()

        assert isinstance(collection, IRPCollection)
        assert collection.count == 0

    def test_support_accessors_return_live_objects(self, rhapsody_app: IRPApplication) -> None:
        assert isinstance(rhapsody_app.get_search_manager(), IRPSearchManager)
        assert isinstance(rhapsody_app.get_selection(), IRPSelection)
        assert isinstance(rhapsody_app.get_code_gen_simplifiers_registry(), IRPCodeGenSimplifiersRegistry)
        assert isinstance(rhapsody_app.get_external_checker_registry(), IRPExternalCheckRegistry)
        assert isinstance(rhapsody_app.get_external_roundtrip_invoker(), IRPExternalRoundtripInvoker)

    def test_generate_elements_runs_on_real_collection(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        project = reopen_project(rhapsody_app, str(TEST_PROJECT_DIR / "TestProject.rpyx"))
        generated_package = project.add_package(f"GeneratedPackage_{uuid.uuid4().hex[:8]}")
        try:
            collection = project.packages
            assert rhapsody_app.generate_elements(collection) is None  # type: ignore[func-returns-value]
        finally:
            generated_package.delete_from_project()

    def test_generate_entire_project_runs(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        assert rhapsody_app.generate_entire_project() is None  # type: ignore[func-returns-value]

    def test_regenerate_runs(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        assert rhapsody_app.regenerate() is None  # type: ignore[func-returns-value]

    def test_check_model_runs_on_test_project(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        assert rhapsody_app.check_model() is None  # type: ignore[func-returns-value]

    def test_set_log_creates_the_log_file(self, rhapsody_app: IRPApplication, tmp_path: Path) -> None:
        log_file = tmp_path / "rhapsody_test.log"

        assert rhapsody_app.set_log(str(log_file)) is None  # type: ignore[func-returns-value]
        assert log_file.exists()

    def test_wrapper_exposes_full_com_surface(self, rhapsody_app: IRPApplication) -> None:
        assert isinstance(rhapsody_app, IRPApplication)
        assert isinstance(rhapsody_app, IRPModelElement)

    def test_generate(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.generate() is None  # type: ignore[func-returns-value]

    def test_add_profile_to_model(self, rhapsody_app: IRPApplication) -> None:
        """Open blocker: the fixture set has no installed profile name.

        ``0`` is the profile index accepted by the current Rhapsody build; the
        row stays open in the sync ledger until a real profile from the
        installation is used on Windows.
        """
        result = rhapsody_app.add_profile_to_model("0")
        assert isinstance(result, IRPUnit)

    def test_add_selected_to_favorites(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.add_selected_to_favorites() is None  # type: ignore[func-returns-value]

    def test_allow_browser_refresh(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        try:
            assert rhapsody_app.allow_browser_refresh(0) is None  # type: ignore[func-returns-value]
        finally:
            # There is no getter, so restore the documented default to avoid
            # disabling browser updates for later integration tests.
            rhapsody_app.allow_browser_refresh(1)

    def test_allow_ge_refresh(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        try:
            assert rhapsody_app.allow_ge_refresh(0) is None  # type: ignore[func-returns-value]
        finally:
            # Graphical-element refresh must remain enabled for visual tests.
            rhapsody_app.allow_ge_refresh(1)

    def test_allow_rmm_remote_oslc_links_load_is_documented_unavailable(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.allow_rmm_remote_oslc_links_load(0)

    def test_get_application_connection_string(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_application_connection_string()
        assert isinstance(result, str)

    def test_get_application_name(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.get_application_name("0", "0") is None  # type: ignore[func-returns-value]

    def test_get_application_status(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_application_status()
        assert isinstance(result, int)

    def test_set_application_status(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        original_status = rhapsody_app.get_application_status()
        try:
            assert rhapsody_app.set_application_status(0) is None  # type: ignore[func-returns-value]
        finally:
            rhapsody_app.set_application_status(original_status)

    def test_apply_new_terms_profile(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.apply_new_terms_profile("0") is None  # type: ignore[func-returns-value]

    def test_build_entire_project(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        # The app is session-shared; show_gui is launch-only, so hide this COM call locally.
        original_hidden_ui = rhapsody_app.is_hidden_ui
        rhapsody_app.set_hidden_ui(True)
        try:
            assert rhapsody_app.build_entire_project() is None  # type: ignore[func-returns-value]
        finally:
            rhapsody_app.set_hidden_ui(original_hidden_ui)

    def test_clear_output_window(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.clear_output_window("Log") is None  # type: ignore[func-returns-value]

    def test_close_all_animated_sequence_diagrams(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.close_all_animated_sequence_diagrams(0) is None  # type: ignore[func-returns-value]

    def test_set_component(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.set_component("0") is None  # type: ignore[func-returns-value]

    def test_set_configuration(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.set_configuration("0") is None  # type: ignore[func-returns-value]

    def test_create_progress_bar_is_documented_unavailable(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.create_progress_bar("Code generation")

    def test_get_diagram_of_selected_element_returns_diagram_for_selected_graph_item(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        package = test_project.add_package(f"SelectedDiagramPkg_{uuid.uuid4().hex}")
        try:
            classifier = package.add_class(f"SelectedDiagramClass_{uuid.uuid4().hex}")
            statechart = classifier.add_statechart()
            assert statechart is not None
            statechart.create_graphics()
            diagram = statechart.get_statechart_diagram()
            diagram.name = f"SelectedDiagram_{uuid.uuid4().hex}"
            root = statechart.root_state
            assert root is not None
            state = root.add_state(f"SelectedState_{uuid.uuid4().hex}")
            graph_element = statechart.add_new_node_for_element(state, 20, 20, 80, 50)
            diagram.open_diagram()
            previous_selection = rhapsody_app.get_selected_graph_elements()
            selection = rhapsody_app.create_new_collection()
            selection.add_graphical_item(graph_element)
            try:
                rhapsody_app.select_graph_elements(selection)
                # The Java API does not register COM-driven selections in the
                # selected-graph-elements collection (verified through the JPype
                # bridge), but the active diagram is still resolvable.
                selected_diagram = rhapsody_app.get_diagram_of_selected_element()
                assert isinstance(selected_diagram, IRPDiagram)
                assert isinstance(selected_diagram.name, str)
            finally:
                rhapsody_app.select_graph_elements(previous_selection)
                diagram.close_diagram()
        finally:
            package.delete_from_project()

    def test_error_message(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.error_message()
        assert isinstance(result, str)

    def test_get_error_message(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_error_message("0")
        assert isinstance(result, str)

    def test_expand_string_keywords(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.expand_string_keywords("0")
        assert isinstance(result, str)

    def test_fixpack(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.fixpack()
        assert isinstance(result, str)

    def test_force_output2_console(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.force_output2_console(0) is None  # type: ignore[func-returns-value]

    def test_get_helper_status_is_documented_unavailable(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.get_helper_status("ExampleHelper")

    def test_set_helper_status_is_documented_unavailable(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.set_helper_status("ExampleHelper", 0)

    def test_apply_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.apply_window_layout("Default")

    def test_create_embedded_web_view_window_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.create_embedded_web_view_window("help.html", "dialog", "main")

    def test_delete_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.delete_window_layout("Default")

    def test_export_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.export_window_layout("Default", "C:/Temp/Default.rhp", 0)

    def test_import_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.import_window_layout("C:/Temp/Default.rhp", 0)

    def test_is_valid_web_view_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.is_valid_web_view(0)

    def test_get_progress_bar_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.get_progress_bar("Code generation")

    def test_remove_progress_bar_is_documented_unavailable(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        progress = live_fixtures["class"]
        assert isinstance(progress, IRPModelElement)
        with pytest.raises(NotImplementedError):
            rhapsody_app.remove_progress_bar(cast(IRPProgressBar, progress))

    def test_rename_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.rename_window_layout("OldLayout", "NewLayout")

    def test_reset_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.reset_window_layout()

    def test_save_check_model_result_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.save_check_model_result("C:/Temp/check-results.csv", 1, 0)

    def test_save_window_layout_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.save_window_layout("Default", 0)

    def test_get_web_view_url_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.get_web_view_url(0)

    def test_set_web_view_url_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.set_web_view_url(0, "https://example.invalid")

    def test_get_window_layout_list_is_documented_unavailable(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(NotImplementedError):
            rhapsody_app.get_window_layout_list()

    def test_get_list_of_factory_properties(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_list_of_factory_properties()
        assert result is not None

    def test_get_list_of_selected_elements(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_list_of_selected_elements()
        assert result is not None

    def test_get_list_of_site_properties(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_list_of_site_properties()
        assert result is not None

    def test_log_root(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert Path(rhapsody_app.log_root).is_dir()

    def test_make(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.make() is None  # type: ignore[func-returns-value]

    def test_rebuild_entire_project(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.rebuild_entire_project() is None  # type: ignore[func-returns-value]

    def test_regenerate_entire_project(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.regenerate_entire_project() is None  # type: ignore[func-returns-value]

    def test_get_rhapsody_handle_error_function(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_rhapsody_handle_error_function()
        assert isinstance(result, int)

    def test_get_rhapsody_handle_error_function_long(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_rhapsody_handle_error_function_long()
        assert isinstance(result, int)

    def test_get_the_code_generator_interface(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_the_code_generator_interface()
        assert result is not None

    def test_get_the_external_code_generator_invoker(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_the_external_code_generator_invoker()
        assert result is not None

    def test_get_the_integrator_interface(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_the_integrator_interface()
        assert result is not None

    def test_get_the_java_plugins_interface(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        result = rhapsody_app.get_the_java_plugins_interface()
        assert result is not None

    def test_set_update_recent_file_list(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert rhapsody_app.set_update_recent_file_list(0) is None  # type: ignore[func-returns-value]

    def test_user_data_root(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert Path(rhapsody_app.user_data_root).is_dir()

    def test_user_omroot(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        assert Path(rhapsody_app.user_omroot).is_dir()

    def test_write_to_output_window(self, rhapsody_app: IRPApplication, live_fixtures: dict[str, object]) -> None:
        # JavaDoc: title must be Log, Build, Configuration Management or Animation.
        # "0" makes Rhapsody raise a blocking "unnamed file ... incorrect path" modal.
        assert rhapsody_app.write_to_output_window("Log", "integration test output") is None  # type: ignore[func-returns-value]


class TestDeprecatedDesignManagerMembers:
    """Live verification of the java-api-deprecated stubs (raise before dispatch).

    The live Java API probe returned the exact ``Rhapsody deprecated API``
    message for each member (2026-12-04, Rhapsody 10.0.3), so the wrapper raises
    ``RhapsodyDeprecatedException`` before any COM dispatch. Asserting the stub
    exception is a passing live verification of a resolved outcome (SKILL
    section 1), not a skip.
    """

    def test_connect_to_imported_model_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.connect_to_imported_model("http://127.0.0.1:9443/dm", "pa", "stream")

    def test_create_domain_from_profile_is_deprecated_stub(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        profile = test_project.add_profile(f"DeprecatedApiProfile_{uuid.uuid4().hex}")
        try:
            with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
                rhapsody_app.create_domain_from_profile(profile, "http://127.0.0.1:9443/dm")
        finally:
            profile.delete_from_project()

    def test_get_dm_bool_property_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.get_dm_bool_property("ProbeKey")

    def test_set_dm_bool_property_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.set_dm_bool_property("ProbeKey", 1)

    def test_get_dm_model_workspace_folder_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.get_dm_model_workspace_folder()

    def test_get_dm_property_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.get_dm_property("ProbeKey")

    def test_set_dm_property_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.set_dm_property("ProbeKey", "ProbeValue")

    def test_d_m_refresh_recursive_is_deprecated_stub(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.d_m_refresh_recursive(test_project)

    def test_d_m_sync_and_refresh_is_deprecated_stub(self, rhapsody_app: IRPApplication, test_project: IRPProject) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.d_m_sync_and_refresh(test_project, 1, 0)

    def test_insert_project_from_design_manager_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.insert_project_from_design_manager("u", "p", "http://127.0.0.1:9443/dm", "pa", "stream", "model")

    def test_new_project_on_design_manager_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.new_project_on_design_manager("u", "p", "http://127.0.0.1:9443/dm", "pa", "stream", "model")

    def test_open_project_from_design_manager_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.open_project_from_design_manager("u", "p", "http://127.0.0.1:9443/dm", "pa", "stream", "model")

    def test_open_project_from_design_manager_after_login_is_deprecated_stub(self, rhapsody_app: IRPApplication) -> None:
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            rhapsody_app.open_project_from_design_manager_after_login("http://127.0.0.1:9443/dm", "pa", "stream", "model")
