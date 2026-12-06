"""Tests for rhapsody_cli.elements.project.IRPProject."""

from typing import Protocol, cast

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component import IRPComponent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration import IRPConfiguration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class _ResolveOnDemandProject(Protocol):
    def is_resolve_on_demand(self) -> int: ...

    def set_resolve_on_demand(self, resolve_on_demand: int) -> None: ...


def test_project_is_a_package() -> None:
    fake = make_fake_element("Project", properties={"name": "MyProject"})
    project = IRPProject(fake)

    assert isinstance(project, IRPPackage)
    assert project.name == "MyProject"


class TestDeprecatedDesignManagerMembers:
    """JavaDoc-deprecated Design Manager members (feature removed in Rhapsody 8.4).

    Disposition per the ledger's 'Deprecated members' table: raise
    ``RhapsodyDeprecatedException`` before COM dispatch, naming the replacement
    (RMM via the RMM profile/Gateway). Live probe 2026-12-04 (Rhapsody 10.0.3):
    the Java API rejects these calls with ``Rhapsody deprecated API`` and COM
    fails with ``E_FAIL`` / ``0x80040010``.
    """

    def test_move_to_design_manager_raises_before_dispatch(self) -> None:
        fake = make_fake_element("Project")
        project = IRPProject(fake)
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            project.move_to_design_manager("u", "p", "url", "pa", "stream")
        fake.moveToDesignManager.assert_not_called()

    def test_move_to_design_manager_after_login_raises_before_dispatch(self) -> None:
        fake = make_fake_element("Project")
        project = IRPProject(fake)
        with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
            project.move_to_design_manager_after_login("url", "pa", "stream")
        fake.moveToDesignManagerAfterLogin.assert_not_called()


@pytest.mark.parametrize("member_name", ["add_actor", "add_class", "add_node", "find_node", "nodes", "packages"])
def test_project_inherits_package_member_without_duplicate_override(member_name: str) -> None:
    assert getattr(IRPProject, member_name) is getattr(IRPPackage, member_name)


def test_project_add_package_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    new_pkg = make_fake_element("Package", properties={"name": "NewPkg"})
    fake.addPackage.return_value = new_pkg
    project = IRPProject(fake)

    result = project.add_package("NewPkg")

    fake.addPackage.assert_called_once_with("NewPkg")
    assert result.name == "NewPkg"


def test_project_close_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.close()

    fake.close.assert_called_once_with()


def test_project_become_active_project_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.become_active_project()

    fake.becomeActiveProject.assert_called_once_with()


def test_project_find_component_wraps_result() -> None:
    fake = make_fake_element("Project")
    found = make_fake_element("Component", properties={"name": "Comp1"})
    fake.findComponent.return_value = found
    project = IRPProject(fake)

    result = project.find_component("Comp1")

    fake.findComponent.assert_called_once_with("Comp1")
    assert result.name == "Comp1"


def test_project_is_registered_for_meta_class_project() -> None:

    fake = make_fake_element("Project", properties={"name": "MyProject"})

    wrapped = IRPModelElement.wrap(fake)

    assert isinstance(wrapped, IRPProject)


def test_project_components_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    comp1 = make_fake_element("Component", properties={"name": "Comp1"})
    fake.components = make_fake_collection([comp1])
    project = IRPProject(fake)

    result = project.components

    assert isinstance(result, IRPCollection)


def test_project_find_element_by_guid_returns_wrapped_element() -> None:
    fake = make_fake_element("Project")
    found = make_fake_element("Class", properties={"name": "MyClass"})
    fake.findElementByGUID.return_value = found
    project = IRPProject(fake)

    result = project.find_element_by_guid("12345")

    fake.findElementByGUID.assert_called_once_with("12345")
    assert result is not None and result.name == "MyClass"


# --- New tests for IRPProject ---
def test_project_add_component_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    comp = make_fake_element("Component", properties={"name": "Comp1"})
    fake.addComponent.return_value = comp
    project = IRPProject(fake)

    result = project.add_component("Comp1")

    fake.addComponent.assert_called_once_with("Comp1")
    assert result.name == "Comp1"


def test_project_delete_component_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPUnit

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    comp_fake = make_fake_element("Component", properties={"name": "ToDelete"})

    project.delete_component(cast(IRPComponent, IRPUnit(comp_fake)))

    fake.deleteComponent.assert_called_once_with(comp_fake)


def test_project_all_stereotypes_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    st = make_fake_element("Stereotype", properties={"name": "MyStereotype"})
    fake.allStereotypes = make_fake_collection([st])
    project = IRPProject(fake)

    result = project.all_stereotypes

    assert isinstance(result, IRPCollection)


def test_project_save_delegates_to_zero_argument_com_method() -> None:
    fake = make_fake_element("Project")

    IRPProject(fake).save()

    fake.save.assert_called_once_with()


def test_project_move_to_design_manager_raises_deprecated_exception() -> None:
    fake = make_fake_element("Project")

    with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
        IRPProject(fake).move_to_design_manager("user", "password", "https://server", "area", "stream")

    fake.moveToDesignManager.assert_not_called()


def test_project_move_to_design_manager_after_login_raises_deprecated_exception() -> None:
    fake = make_fake_element("Project")

    with pytest.raises(RhapsodyDeprecatedException, match="Design Manager"):
        IRPProject(fake).move_to_design_manager_after_login("https://server", "area", "stream")

    fake.moveToDesignManagerAfterLogin.assert_not_called()


def test_project_save_as_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.save_as("C:/path/to/project.rpy")

    fake.saveAs.assert_called_once_with("C:/path/to/project.rpy")


def test_project_find_element_by_binary_id_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    found = make_fake_element("Class", properties={"name": "MyClass"})
    fake.findElementByBinaryID.return_value = found
    project = IRPProject(fake)
    binary_id = b"\x01\x02\x03\x04"

    result = project.find_element_by_binary_id(binary_id)

    fake.findElementByBinaryID.assert_called_once_with(binary_id)
    assert result is not None and result.name == "MyClass"


def test_project_find_element_by_binary_id_uses_bytes_annotation() -> None:
    import inspect

    # Live COM requires a VT_UI1 SAFEARRAY; a hex string raises TypeError.
    annotation = inspect.signature(IRPProject.find_element_by_binary_id).parameters["binary_id"].annotation
    assert annotation in ("bytes", bytes)


def test_project_default_directory_scheme_uses_str_annotations() -> None:
    from typing import get_type_hints

    # Live COM reads/writes a string scheme such as "Flat" or "Nested".
    prop = IRPProject.__dict__["default_directory_scheme"]
    assert isinstance(prop, property) and prop.fget is not None and prop.fset is not None
    assert get_type_hints(prop.fget)["return"] is str
    assert get_type_hints(prop.fset)["scheme"] is str


def test_project_check_events_base_ids_solve_collisions_calls_catalog_member() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    assert project.check_events_base_ids_solve_collisions() is None  # type: ignore[func-returns-value]

    fake.checkEventsBaseIdsSolveCollisions.assert_called_once_with()


# --- Task 6: Gateway/Report methods ---
def test_project_gateway_export_to_xml_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.gateway_export_to_xml("C:/out.xml", "-verbose")

    fake.GatewayExportToXML.assert_called_once_with("C:/out.xml", "-verbose")


def test_project_gateway_export_to_xml2_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)
    other_fake = make_fake_element("Project")

    project.gateway_export_to_xml2("C:/out.xml", "-verbose", IRPProject(other_fake))

    fake.GatewayExportToXML2.assert_called_once_with("C:/out.xml", "-verbose", other_fake)


def test_project_generate_report_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.generate_report("Package", "MyTemplate", "HTML", "C:/report.html", 1, 0)

    fake.GenerateReport.assert_called_once_with("Package", "MyTemplate", "HTML", "C:/report.html", 1, 0)


# --- Task 7: Custom Views methods ---
def test_project_add_custom_view_on_browser_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    view_fake = make_fake_element("CustomView", properties={"name": "V1"})

    project.add_custom_view_on_browser(cast(IRPPackage, IRPModelElement(view_fake)))

    fake.addCustomViewOnBrowser.assert_called_once_with(view_fake)


def test_project_add_custom_view_on_diagram_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})
    view_fake = make_fake_element("CustomView", properties={"name": "V1"})

    project.add_custom_view_on_diagram(IRPDiagram(diagram_fake), cast(IRPPackage, IRPModelElement(view_fake)))

    fake.addCustomViewOnDiagram.assert_called_once_with(diagram_fake, view_fake)


def test_project_apply_browser_custom_views_on_diagrams_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.apply_browser_custom_views_on_diagrams(1)

    fake.applyBrowserCustomViewsOnDiagrams.assert_called_once_with(1)


def test_project_get_active_custom_views_on_browser_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    view = make_fake_element("CustomView", properties={"name": "V1"})
    fake.getActiveCustomViewsOnBrowser.return_value = make_fake_collection([view])
    project = IRPProject(fake)

    result = project.get_active_custom_views_on_browser()

    assert isinstance(result, IRPCollection)
    assert len(result) == 1
    assert result[0].name == "V1"


def test_project_get_active_custom_views_on_diagram_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    view = make_fake_element("CustomView", properties={"name": "V1"})
    fake.getActiveCustomViewsOnDiagram.return_value = make_fake_collection([view])
    project = IRPProject(fake)
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})

    result = project.get_active_custom_views_on_diagram(IRPDiagram(diagram_fake))

    fake.getActiveCustomViewsOnDiagram.assert_called_once_with(diagram_fake)
    assert isinstance(result, IRPCollection)
    assert len(result) == 1
    assert result[0].name == "V1"


def test_project_remove_custom_view_on_browser_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    view_fake = make_fake_element("CustomView", properties={"name": "V1"})

    project.remove_custom_view_on_browser(cast(IRPPackage, IRPModelElement(view_fake)))

    fake.removeCustomViewOnBrowser.assert_called_once_with(view_fake)


def test_project_remove_custom_view_on_diagram_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})
    view_fake = make_fake_element("CustomView", properties={"name": "V1"})

    project.remove_custom_view_on_diagram(IRPDiagram(diagram_fake), cast(IRPPackage, IRPModelElement(view_fake)))

    fake.removeCustomViewOnDiagram.assert_called_once_with(diagram_fake, view_fake)


# --- Task 8: CSV methods ---
def test_project_close_csv_file_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.close_csv_file("C:/data.csv")

    fake.closeCSVFile.assert_called_once_with("C:/data.csv")


def test_project_open_csv_file_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.open_csv_file("C:/data.csv", 1)

    fake.openCSVFile.assert_called_once_with("C:/data.csv", 1)


def test_project_reload_csv_file_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.reload_csv_file("C:/data.csv")

    fake.reloadCSVFile.assert_called_once_with("C:/data.csv")


# --- Task 9: Remote/Roundtrip methods ---
def test_project_apply_roundtrip_diff_merge_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    shadow_fake = make_fake_element("Class", properties={"name": "Shadow"})
    files_fake = make_fake_collection([])

    project.apply_roundtrip_diff_merge(42, cast(IRPProject, IRPModelElement(shadow_fake)), IRPCollection(files_fake))

    fake.applyRoundtripDiffMerge.assert_called_once_with(42, shadow_fake, files_fake)


def test_project_is_resolve_on_demand_raises_not_implemented_without_com_dispatch() -> None:
    fake = make_fake_element("Project")
    project = cast(_ResolveOnDemandProject, IRPProject(fake))

    with pytest.raises(NotImplementedError):
        project.is_resolve_on_demand()

    fake.isResolveOnDemand.assert_not_called()


def test_project_set_resolve_on_demand_raises_not_implemented_without_com_dispatch() -> None:
    fake = make_fake_element("Project")
    project = cast(_ResolveOnDemandProject, IRPProject(fake))

    with pytest.raises(NotImplementedError):
        project.set_resolve_on_demand(1)

    fake.setResolveOnDemand.assert_not_called()


def test_project_enable_rhapsody_model_manager_raises_not_implemented() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    with pytest.raises(NotImplementedError):
        project.enable_rhapsody_model_manager()

    fake.enableRhapsodyModelManager.assert_not_called()


def test_project_find_elements_with_oslc_link_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    elem = make_fake_element("Class", properties={"name": "C1"})
    fake.findElementsWithOSLCLink.return_value = make_fake_collection([elem])
    project = IRPProject(fake)

    result = project.find_elements_with_oslc_link("http://example.com/link", "http://example.com/purl")

    fake.findElementsWithOSLCLink.assert_called_once_with("http://example.com/link", "http://example.com/purl")
    assert isinstance(result, IRPCollection)
    assert len(result) == 1
    assert result[0].name == "C1"


def test_project_get_remote_resource_packages_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    pkg = make_fake_element("Package", properties={"name": "RemotePkg"})
    fake.getRemoteResourcePackages.return_value = make_fake_collection([pkg])
    project = IRPProject(fake)

    result = project.get_remote_resource_packages()

    assert isinstance(result, IRPCollection)
    assert len(result) == 1
    assert result[0].name == "RemotePkg"


def test_project_get_roundtrip_shadow_model_returns_wrapped_element() -> None:
    fake = make_fake_element("Project")
    shadow = make_fake_element("Model", properties={"name": "ShadowModel"})
    fake.getRoundtripShadowModel.return_value = shadow
    project = IRPProject(fake)

    result = project.get_roundtrip_shadow_model(7)
    result_elem = cast(IRPModelElement, result)
    fake.getRoundtripShadowModel.assert_called_once_with(7)
    assert result_elem.name == "ShadowModel"


def test_project_is_actively_managed_returns_int() -> None:
    fake = make_fake_element("Project", isActivelyManaged=1)
    project = IRPProject(fake)

    result = project.is_actively_managed()

    fake.isActivelyManaged.assert_called_once_with()
    assert result == 1


def test_project_migrate_design_manager_links_raises_not_implemented() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    with pytest.raises(NotImplementedError):
        project.migrate_design_manager_links()

    fake.migrateDesignManagerLinks.assert_not_called()


# --- Task 10: Rose Import methods ---
def test_project_import_package_from_rose_returns_wrapped_element() -> None:
    fake = make_fake_element("Project")
    pkg = make_fake_element("Package", properties={"name": "RosePkg"})
    fake.importPackageFromRose.return_value = pkg
    project = IRPProject(fake)

    result = project.import_package_from_rose("Proj", "RosePkg", "C:/rose.log")

    fake.importPackageFromRose.assert_called_once_with("Proj", "RosePkg", "C:/rose.log")
    assert result.name == "RosePkg"


def test_project_import_project_from_rose_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.import_project_from_rose("Proj", "C:/rose.log")

    fake.importProjectFromRose.assert_called_once_with("Proj", "C:/rose.log")


# --- Task 11: Events methods ---
def test_project_check_events_base_ids_solve_collisions_returns_none() -> None:
    fake = make_fake_element("Project", checkEventsBaseIdsSolveCollisions=None)
    project = IRPProject(fake)

    result = project.check_events_base_ids_solve_collisions()  # type: ignore[func-returns-value]

    fake.checkEventsBaseIdsSolveCollisions.assert_called_once_with()
    assert result is None


def test_project_recalculate_events_base_ids_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.recalculate_events_base_ids()

    fake.recalculateEventsBaseIds.assert_called_once_with()


# --- Task 12: Misc methods ---
def test_project_add_spell_checker_result_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.add_spell_checker_result("misspel")

    fake.addSpellCheckerResult.assert_called_once_with("misspel")


def test_project_clean_unresolved_elements_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)
    root_fake = make_fake_element("Package", properties={"name": "Root"})

    project.clean_unresolved_elements(IRPModelElement(root_fake))

    fake.cleanUnresolvedElements.assert_called_once_with(root_fake)


def test_project_end_transaction_of_no_cg_interest_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.end_transaction_of_no_cg_interest()

    fake.endTransactionOfNoCGInterest.assert_called_once_with()


def test_project_default_directory_scheme_returns_str() -> None:
    fake = make_fake_element("Project", properties={"defaultDirectoryScheme": "Flat"})
    project = IRPProject(fake)

    result = project.default_directory_scheme
    assert result == "Flat"


def test_project_get_new_progress_bar_returns_wrapped_element() -> None:
    fake = make_fake_element("Project")
    bar = make_fake_element("ProgressBar", properties={"name": "PB1"})
    fake.getNewProgressBar.return_value = bar
    project = IRPProject(fake)

    result = project.get_new_progress_bar(100, "Loading")
    fake.getNewProgressBar.assert_called_once_with(100, "Loading")
    assert result.name == "PB1"


def test_project_get_notify_plugin_on_elements_changed_returns_int() -> None:
    fake = make_fake_element("Project", getNotifyPluginOnElementsChanged=1)
    project = IRPProject(fake)

    result = project.get_notify_plugin_on_elements_changed()
    assert result == 1


def test_project_get_requirements_by_id_returns_collection() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    req = make_fake_element("Requirement", properties={"name": "Req1"})
    fake.getRequirementsByID.return_value = make_fake_collection([req])
    project = IRPProject(fake)

    result = project.get_requirements_by_id("REQ-001", 1)

    fake.getRequirementsByID.assert_called_once_with("REQ-001", 1)
    assert isinstance(result, IRPCollection)
    assert len(result) == 1
    assert result[0].name == "Req1"


def test_project_remove_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.remove()

    fake.remove.assert_called_once_with()


def test_project_save_as_prev_version_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.save_as_prev_version("C:/old.rpy", "8.0")

    fake.saveAsPrevVersion.assert_called_once_with("C:/old.rpy", "8.0")


def test_project_default_directory_scheme_writes_com_property() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.default_directory_scheme = "Nested"

    assert fake.defaultDirectoryScheme == "Nested"


def test_project_set_global_configuration_raises_not_implemented() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    with pytest.raises(NotImplementedError):
        project.set_global_configuration("gc://uri", "MyConfig")

    fake.setGlobalConfiguration.assert_not_called()


def test_project_set_notify_plugin_on_elements_changed_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.set_notify_plugin_on_elements_changed(1)

    fake.setNotifyPluginOnElementsChanged.assert_called_once_with(1)


def test_project_set_object_explicit_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    obj_fake = make_fake_element("Class", properties={"name": "Obj1"})

    project.set_object_explicit(cast(IRPInstance, IRPModelElement(obj_fake)))

    fake.setObjectExplicit.assert_called_once_with(obj_fake)


def test_project_set_object_implicit_delegates_to_com() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

    fake = make_fake_element("Project")
    project = IRPProject(fake)
    obj_fake = make_fake_element("Class", properties={"name": "Obj1"})

    project.set_object_implicit(cast(IRPInstance, IRPModelElement(obj_fake)))

    fake.setObjectImplicit.assert_called_once_with(obj_fake)


def test_project_use_unique_stereotype_and_ref_cache_is_write_only() -> None:
    descriptor = vars(IRPProject)["use_unique_stereotype_and_ref_cache"]

    assert isinstance(descriptor, property)
    assert descriptor.fget is None
    assert descriptor.fset is not None


def test_project_use_unique_stereotype_and_ref_cache_writes_com_property() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.use_unique_stereotype_and_ref_cache = 1

    assert fake.UseUniqueStereotypeAndRefCache == 1


def test_project_set_wait_dialog_watchdog_value_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.set_wait_dialog_watchdog_value("5000")

    fake.setWaitDialogWatchdogValue.assert_called_once_with("5000")


def test_project_set_wait_dialog_watchdog_value_parameter_is_string() -> None:
    from typing import get_type_hints

    assert get_type_hints(IRPProject.set_wait_dialog_watchdog_value)["value"] is str


def test_project_start_transaction_of_no_cg_interest_delegates_to_com() -> None:
    fake = make_fake_element("Project")
    project = IRPProject(fake)

    project.start_transaction_of_no_cg_interest()

    fake.startTransactionOfNoCGInterest.assert_called_once_with()


def test_generated_add_package() -> None:
    fake = make_fake_element("Project")
    fake.addPackage.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).add_package("x")
    assert result is not None


def test_generated_close() -> None:
    fake = make_fake_element("Project")
    fake.close.return_value = None
    IRPProject(fake).close()


def test_generated_become_active_project() -> None:
    fake = make_fake_element("Project")
    fake.becomeActiveProject.return_value = None
    IRPProject(fake).become_active_project()


def test_generated_find_component() -> None:
    fake = make_fake_element("Project")
    fake.findComponent.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).find_component("x")
    assert result is not None


def test_generated_components() -> None:
    fake = make_fake_element("Project", properties={"components": make_fake_collection([])})
    result = IRPProject(fake).components
    assert result is not None


def test_generated_find_element_by_guid() -> None:
    fake = make_fake_element("Project")
    fake.findElementByGUID.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).find_element_by_guid("x")
    assert result is not None


def test_generated_add_component() -> None:
    fake = make_fake_element("Project")
    fake.addComponent.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).add_component("x")
    assert result is not None


def test_generated_delete_component() -> None:
    fake = make_fake_element("Project")
    fake.deleteComponent.return_value = None
    IRPProject(fake).delete_component(make_fake_element("Class", properties={"name": "x"}))


def test_generated_active_configuration() -> None:
    fake = make_fake_element("Project", properties={"activeConfiguration": make_fake_collection([])})
    result = IRPProject(fake).active_configuration
    assert result is not None


def test_generated_set_active_configuration_uses_name_string() -> None:
    fake = make_fake_element("Project")

    IRPProject(fake).set_active_configuration("Debug")

    fake.setActiveConfiguration.assert_called_once_with("Debug")


def test_set_active_configuration_parameter_is_string() -> None:
    from typing import get_type_hints

    assert get_type_hints(IRPProject.set_active_configuration)["name"] is str


def test_generated_active_component() -> None:
    fake = make_fake_element("Project", properties={"activeComponent": make_fake_collection([])})
    result = IRPProject(fake).active_component
    assert result is not None


def test_generated_set_active_component_uses_name_string() -> None:
    fake = make_fake_element("Project")

    IRPProject(fake).set_active_component("Application")

    fake.setActiveComponent.assert_called_once_with("Application")


def test_set_active_component_parameter_is_string() -> None:
    from typing import get_type_hints

    assert get_type_hints(IRPProject.set_active_component)["name"] is str


def test_generated_all_stereotypes() -> None:
    fake = make_fake_element("Project", properties={"allStereotypes": make_fake_collection([])})
    result = IRPProject(fake).all_stereotypes
    assert result is not None


def test_generated_get_new_collaboration() -> None:
    fake = make_fake_element("Project")
    fake.getNewCollaboration.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).get_new_collaboration()
    assert result is not None


def test_generated_add_profile() -> None:
    fake = make_fake_element("Project")
    fake.addProfile.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).add_profile("x")
    assert result is not None


def test_generated_profiles() -> None:
    fake = make_fake_element("Project", properties={"profiles": make_fake_collection([])})
    result = IRPProject(fake).profiles
    assert result is not None


def test_generated_save_as() -> None:
    fake = make_fake_element("Project")
    fake.saveAs.return_value = None
    IRPProject(fake).save_as("x")


def test_generated_find_element_by_binary_id() -> None:
    fake = make_fake_element("Project")
    fake.findElementByBinaryID.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).find_element_by_binary_id(b"x")
    assert result is not None


def test_generated_find_element_by_file_name() -> None:
    fake = make_fake_element("Project")
    fake.findElementByFileName.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).find_element_by_file_name("folder", "x")
    fake.findElementByFileName.assert_called_once_with("folder", "x")
    assert result is not None


def test_generated_get_code_generated_files() -> None:
    fake = make_fake_element("Project")
    fake.getCodeGeneratedFiles.return_value = make_fake_collection([])
    result = IRPProject(fake).get_code_generated_files()
    assert result is not None


def test_generated_allow_auto_save() -> None:
    fake = make_fake_element("Project")
    fake.allowAutoSave.return_value = None
    IRPProject(fake).allow_auto_save(1)


def test_generated_allow_non_unique_names() -> None:
    fake = make_fake_element("Project")
    fake.allowNonUniqueNames.return_value = None
    IRPProject(fake).allow_non_unique_names(1)


def test_generated_cg_simplified_model_package() -> None:
    fake = make_fake_element("Project", properties={"cgSimplifiedModelPackage": make_fake_collection([])})
    result = IRPProject(fake).cg_simplified_model_package
    assert result is not None


def test_generated_locate_in_ide() -> None:
    fake = make_fake_element("Project")
    config_fake = make_fake_element("Configuration")
    fake.locateInIDE.return_value = None
    IRPProject(fake).locate_in_ide(IRPConfiguration(config_fake), "x.cpp", 7)
    fake.locateInIDE.assert_called_once_with(config_fake, "x.cpp", 7)


def test_generated_is_modified_recursive() -> None:
    fake = make_fake_element("Project")
    fake.isModifiedRecursive.return_value = True
    result = IRPProject(fake).is_modified_recursive()
    assert result is not None


def test_generated_highlight_from_code() -> None:
    fake = make_fake_element("Project")
    fake.highlightFromCode.return_value = None
    IRPProject(fake).highlight_from_code("x", 1)


def test_generated_gateway_export_to_xml() -> None:
    fake = make_fake_element("Project")
    fake.GatewayExportToXML.return_value = None
    IRPProject(fake).gateway_export_to_xml("x", "-verbose")


def test_generated_gateway_export_to_xml2() -> None:
    fake = make_fake_element("Project")
    other_fake = make_fake_element("Project")
    fake.GatewayExportToXML2.return_value = None
    IRPProject(fake).gateway_export_to_xml2("x", "x", IRPProject(other_fake))


def test_generated_generate_report() -> None:
    fake = make_fake_element("Project")
    fake.GenerateReport.return_value = None
    IRPProject(fake).generate_report("x", "x", "x", "x", 1, 0)


def test_generated_add_custom_view_on_browser() -> None:
    fake = make_fake_element("Project")
    fake.addCustomViewOnBrowser.return_value = None
    IRPProject(fake).add_custom_view_on_browser(make_fake_element("Class", properties={"name": "x"}))


def test_generated_add_custom_view_on_diagram() -> None:
    fake = make_fake_element("Project")
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})
    fake.addCustomViewOnDiagram.return_value = None
    IRPProject(fake).add_custom_view_on_diagram(IRPDiagram(diagram_fake), make_fake_element("Class", properties={"name": "x"}))


def test_generated_apply_browser_custom_views_on_diagrams() -> None:
    fake = make_fake_element("Project")
    fake.applyBrowserCustomViewsOnDiagrams.return_value = None
    IRPProject(fake).apply_browser_custom_views_on_diagrams(1)


def test_generated_get_active_custom_views_on_browser() -> None:
    fake = make_fake_element("Project")
    fake.getActiveCustomViewsOnBrowser.return_value = make_fake_collection([])
    result = IRPProject(fake).get_active_custom_views_on_browser()
    assert result is not None


def test_generated_get_active_custom_views_on_diagram() -> None:
    fake = make_fake_element("Project")
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})
    fake.getActiveCustomViewsOnDiagram.return_value = make_fake_collection([])
    result = IRPProject(fake).get_active_custom_views_on_diagram(IRPDiagram(diagram_fake))
    assert result is not None


def test_generated_remove_custom_view_on_browser() -> None:
    fake = make_fake_element("Project")
    fake.removeCustomViewOnBrowser.return_value = None
    IRPProject(fake).remove_custom_view_on_browser(make_fake_element("Class", properties={"name": "x"}))


def test_generated_remove_custom_view_on_diagram() -> None:
    fake = make_fake_element("Project")
    diagram_fake = make_fake_element("Diagram", properties={"name": "D1"})
    fake.removeCustomViewOnDiagram.return_value = None
    IRPProject(fake).remove_custom_view_on_diagram(IRPDiagram(diagram_fake), make_fake_element("Class", properties={"name": "x"}))


def test_generated_close_csv_file() -> None:
    fake = make_fake_element("Project")
    fake.closeCSVFile.return_value = None
    IRPProject(fake).close_csv_file("x")


def test_generated_open_csv_file() -> None:
    fake = make_fake_element("Project")
    fake.openCSVFile.return_value = None
    IRPProject(fake).open_csv_file("x", 1)


def test_generated_reload_csv_file() -> None:
    fake = make_fake_element("Project")
    fake.reloadCSVFile.return_value = None
    IRPProject(fake).reload_csv_file("x")


def test_generated_apply_roundtrip_diff_merge() -> None:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

    fake = make_fake_element("Project")
    fake.applyRoundtripDiffMerge.return_value = None
    IRPProject(fake).apply_roundtrip_diff_merge(1, make_fake_element("Class", properties={"name": "x"}), IRPCollection(make_fake_collection([])))


def test_generated_enable_rhapsody_model_manager_raises_not_implemented() -> None:
    fake = make_fake_element("Project")

    with pytest.raises(NotImplementedError):
        IRPProject(fake).enable_rhapsody_model_manager()

    fake.enableRhapsodyModelManager.assert_not_called()


def test_generated_find_elements_with_oslc_link() -> None:
    fake = make_fake_element("Project")
    fake.findElementsWithOSLCLink.return_value = make_fake_collection([])
    result = IRPProject(fake).find_elements_with_oslc_link("x", "y")
    fake.findElementsWithOSLCLink.assert_called_once_with("x", "y")
    assert result is not None


def test_generated_get_remote_resource_packages() -> None:
    fake = make_fake_element("Project")
    fake.getRemoteResourcePackages.return_value = make_fake_collection([])
    result = IRPProject(fake).get_remote_resource_packages()
    assert result is not None


def test_generated_get_roundtrip_shadow_model() -> None:
    fake = make_fake_element("Project")
    fake.getRoundtripShadowModel.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).get_roundtrip_shadow_model(7)
    fake.getRoundtripShadowModel.assert_called_once_with(7)
    assert result is not None


def test_generated_is_actively_managed() -> None:
    fake = make_fake_element("Project")
    fake.isActivelyManaged.return_value = 1
    result = IRPProject(fake).is_actively_managed()
    assert result is not None


def test_generated_migrate_design_manager_links_raises_not_implemented() -> None:
    fake = make_fake_element("Project")

    with pytest.raises(NotImplementedError):
        IRPProject(fake).migrate_design_manager_links()

    fake.migrateDesignManagerLinks.assert_not_called()


def test_generated_import_package_from_rose() -> None:
    fake = make_fake_element("Project")
    fake.importPackageFromRose.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).import_package_from_rose("proj", "pkg", "log")
    assert result is not None


def test_generated_import_project_from_rose() -> None:
    fake = make_fake_element("Project")
    fake.importProjectFromRose.return_value = None
    IRPProject(fake).import_project_from_rose("proj", "log")


def test_generated_check_events_base_ids_solve_collisions() -> None:
    fake = make_fake_element("Project")
    fake.checkEventsBaseIdsSolveCollisions.return_value = None
    result = IRPProject(fake).check_events_base_ids_solve_collisions()  # type: ignore[func-returns-value]
    assert result is None


def test_generated_recalculate_events_base_ids() -> None:
    fake = make_fake_element("Project")
    fake.recalculateEventsBaseIds.return_value = None
    IRPProject(fake).recalculate_events_base_ids()


def test_generated_add_spell_checker_result() -> None:
    fake = make_fake_element("Project")
    fake.addSpellCheckerResult.return_value = None
    IRPProject(fake).add_spell_checker_result("x")


def test_generated_clean_unresolved_elements() -> None:
    fake = make_fake_element("Project")
    fake.cleanUnresolvedElements.return_value = None
    IRPProject(fake).clean_unresolved_elements(make_fake_element("Class", properties={"name": "x"}))


def test_generated_end_transaction_of_no_cg_interest() -> None:
    fake = make_fake_element("Project")
    fake.endTransactionOfNoCGInterest.return_value = None
    IRPProject(fake).end_transaction_of_no_cg_interest()


def test_generated_default_directory_scheme() -> None:
    fake = make_fake_element("Project", properties={"defaultDirectoryScheme": make_fake_collection([])})
    result = IRPProject(fake).default_directory_scheme
    assert result is not None


def test_generated_get_new_progress_bar() -> None:
    fake = make_fake_element("Project")
    fake.getNewProgressBar.return_value = make_fake_element("Class", properties={"name": "x"})
    result = IRPProject(fake).get_new_progress_bar(1, "x")
    assert result is not None


def test_generated_get_notify_plugin_on_elements_changed() -> None:
    fake = make_fake_element("Project")
    fake.getNotifyPluginOnElementsChanged.return_value = 1
    result = IRPProject(fake).get_notify_plugin_on_elements_changed()
    assert result is not None


def test_generated_get_requirements_by_id() -> None:
    fake = make_fake_element("Project")
    fake.getRequirementsByID.return_value = make_fake_collection([])
    result = IRPProject(fake).get_requirements_by_id("x", 1)
    assert result is not None


def test_generated_remove() -> None:
    fake = make_fake_element("Project")
    fake.remove.return_value = 3
    assert IRPProject(fake).remove() == 3
    fake.remove.assert_called_once_with()


def test_generated_save_as_prev_version() -> None:
    fake = make_fake_element("Project")
    fake.saveAsPrevVersion.return_value = None
    IRPProject(fake).save_as_prev_version("x", "8.0")


def test_generated_default_directory_scheme_write() -> None:
    fake = make_fake_element("Project")
    IRPProject(fake).default_directory_scheme = "Flat"


def test_generated_set_global_configuration_raises_not_implemented() -> None:
    fake = make_fake_element("Project")

    with pytest.raises(NotImplementedError):
        IRPProject(fake).set_global_configuration("uri", "x")

    fake.setGlobalConfiguration.assert_not_called()


def test_generated_set_notify_plugin_on_elements_changed() -> None:
    fake = make_fake_element("Project")
    fake.setNotifyPluginOnElementsChanged.return_value = None
    IRPProject(fake).set_notify_plugin_on_elements_changed(1)


def test_generated_set_object_explicit() -> None:
    fake = make_fake_element("Project")
    fake.setObjectExplicit.return_value = None
    IRPProject(fake).set_object_explicit(make_fake_element("Class", properties={"name": "x"}))


def test_generated_set_object_implicit() -> None:
    fake = make_fake_element("Project")
    fake.setObjectImplicit.return_value = None
    IRPProject(fake).set_object_implicit(make_fake_element("Class", properties={"name": "x"}))


def test_generated_use_unique_stereotype_and_ref_cache() -> None:
    fake = make_fake_element("Project")
    IRPProject(fake).use_unique_stereotype_and_ref_cache = 1


def test_generated_set_wait_dialog_watchdog_value() -> None:
    fake = make_fake_element("Project")
    fake.setWaitDialogWatchdogValue.return_value = None
    IRPProject(fake).set_wait_dialog_watchdog_value("")


def test_generated_start_transaction_of_no_cg_interest() -> None:
    fake = make_fake_element("Project")
    fake.startTransactionOfNoCGInterest.return_value = None
    IRPProject(fake).start_transaction_of_no_cg_interest()
