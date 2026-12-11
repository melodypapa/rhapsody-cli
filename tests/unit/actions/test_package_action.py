"""Tests for package actions.

UTS_PKG_00019: Path validation fails for non-existent path
UTS_PKG_00020: Path validation fails for non-package element
"""

import json
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.abstract_action import ElementManagementAction
from rhapsody_cli.actions.package import (
    AbstractPackageAction,
    PackageCreateAction,
)
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError


class TestAbstractPackageAction:
    """Test AbstractPackageAction base class.

    SWR_PKG_0005: Path Validation
    SWR_PKG_0010: Error Handling and Logging
    """

    def test_resolve_and_validate_package_success(self) -> None:
        """UTS_PKG_00019: Test successful package resolution."""
        action = AbstractPackageAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                return_value=mock_package,
            ):
                result = action._resolve_and_validate_package("Sensors")
                assert result == mock_package

    def test_resolve_and_validate_package_not_package(self) -> None:
        """UTS_PKG_00020: Test validation fails for non-package element."""
        action = AbstractPackageAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                return_value=mock_class,
            ):
                with pytest.raises(CliExecutionError) as exc_info:
                    action._resolve_and_validate_package("Sensors/MyClass")

                assert "does not resolve to a Package" in str(exc_info.value)
                assert "found Class" in str(exc_info.value)

    def test_resolve_and_validate_package_path_not_found(self) -> None:
        """UTS_PKG_00019: Test path not found raises CliExecutionError."""
        from rhapsody_cli.cli.path_resolver import PathResolverError

        action = AbstractPackageAction()

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                side_effect=PathResolverError("Could not navigate to 'Invalid'"),
            ):
                with pytest.raises(CliExecutionError) as exc_info:
                    action._resolve_and_validate_package("Invalid")

                assert "Could not navigate" in str(exc_info.value)


class TestPackageCreateAction:
    """Test PackageCreateAction.

    UTS_PKG_00001: Create single package with inline JSON
    UTS_PKG_00002: Create multiple packages from JSON file
    UTS_PKG_00003: Create with stereotypes
    UTS_PKG_00004: Create with tags
    UTS_PKG_00006: Create skips unknown attributes
    UTS_PKG_00007: Create fails without name
    """

    def test_create_single_package_inline_json(self) -> None:
        """UTS_PKG_00001: Test creating single package with inline JSON."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_package = MagicMock()
        mock_parent.add_nested_package.return_value = mock_package

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"TempSensors","description":"Temperature sensors"}'

            action.execute(args)

            mock_parent.add_nested_package.assert_called_once_with("TempSensors")
            assert mock_package.description == "Temperature sensors"

    def test_create_bulk_packages_from_file(self, tmp_path: Any) -> None:
        """UTS_PKG_00002: Test creating multiple packages from JSON file."""
        json_file = tmp_path / "packages.json"
        json_file.write_text('[{"name":"TempSensors","description":"Temperature"},{"name":"PressureSensors","description":"Pressure"}]')

        action = PackageCreateAction()
        mock_parent = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_parent.add_nested_package.call_count == 2

    def test_create_with_stereotypes(self) -> None:
        """UTS_PKG_00003: Test creating package with stereotypes."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_package = MagicMock()
        mock_parent.add_nested_package.return_value = mock_package

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"TempSensors","stereotypes":["auto_generated"]}'

            action.execute(args)

            mock_package.add_stereotype.assert_called_once_with("auto_generated", "Package")

    def test_create_with_tags(self) -> None:
        """UTS_PKG_00004: Test creating package with tags."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_package = MagicMock()
        mock_parent.add_nested_package.return_value = mock_package

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"TempSensors","tags":{"status":"active"}}'

            action.execute(args)

            mock_package.set_property_value.assert_called_once_with("status", "active")

    def test_create_skips_unknown_attributes(self) -> None:
        """UTS_PKG_00006: Test that unknown attributes are skipped with warning."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_package = MagicMock()
        mock_parent.add_nested_package.return_value = mock_package

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"TempSensors","unknown_field":"value"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)

    def test_create_missing_name_raises_error(self) -> None:
        """UTS_PKG_00007: Test that missing name raises error."""
        action = PackageCreateAction()
        mock_parent = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"description":"No name"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "'name' is required" in str(exc_info.value)

    def test_create_from_invalid_json_raises_error(self) -> None:
        """UTS_PKG_00009: Test that invalid JSON raises error."""
        action = PackageCreateAction()

        args = MagicMock()
        args.path = "Sensors"
        args.input = None
        args.attributes = "{invalid json"

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Invalid JSON" in str(exc_info.value)

    def test_create_from_missing_file_raises_error(self) -> None:
        """UTS_PKG_00010: Test that missing file raises error."""
        action = PackageCreateAction()

        args = MagicMock()
        args.path = "Sensors"
        args.input = None
        args.attributes = "nonexistent_file.json"

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "File not found" in str(exc_info.value)

    def test_create_at_root_with_none_path(self) -> None:
        """UTS_PKG_00026: Create package at root when --path is None."""
        action = PackageCreateAction()
        mock_root = MagicMock()
        mock_package = MagicMock()
        mock_root.add_package.return_value = mock_package

        with patch.object(action, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = None
            args.input = None
            args.attributes = '{"name":"TopLevel"}'

            action.execute(args)

            # Root should call addPackage, NOT addNestedPackage
            mock_root.add_package.assert_called_once_with("TopLevel")
            mock_root.add_nested_package.assert_not_called()

    def test_create_at_root_with_empty_path(self) -> None:
        """UTS_PKG_00027: Create package at root when --path is empty string."""
        action = PackageCreateAction()
        mock_root = MagicMock()
        mock_package = MagicMock()
        mock_root.add_package.return_value = mock_package

        with patch.object(action, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = ""
            args.input = None
            args.attributes = '{"name":"TopLevel"}'

            action.execute(args)

            # Root should call addPackage, NOT addNestedPackage
            mock_root.add_package.assert_called_once_with("TopLevel")
            mock_root.add_nested_package.assert_not_called()

    def test_create_duplicate_at_root_raises_error(self) -> None:
        """UTS_PKG_00032: Duplicate package name rejected at project root."""
        action = PackageCreateAction()
        mock_root = MagicMock()

        # Project root exposes top-level packages through the packages property
        existing_pkg = MagicMock()
        existing_pkg.name = "TopLevel"
        mock_root.packages = [existing_pkg]

        with patch.object(action, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = None
            args.input = None
            args.attributes = '{"name":"TopLevel"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "TopLevel" in str(exc_info.value)
            assert "already exists" in str(exc_info.value)
            assert "project root" in str(exc_info.value)
            # addPackage should NOT have been called
            mock_root.add_package.assert_not_called()

    def test_create_duplicate_nested_raises_error(self) -> None:
        """UTS_PKG_00033: Duplicate package name rejected in parent package."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_parent.name = "Sensors"

        # Mock getNestedPackages() to return collection with existing package named "Temp"
        existing_pkg = MagicMock()
        existing_pkg.name = "Temp"
        mock_parent.packages = [existing_pkg]

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"Temp"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Temp" in str(exc_info.value)
            assert "already exists" in str(exc_info.value)
            assert "Sensors" in str(exc_info.value)
            # addNestedPackage should NOT have been called
            mock_parent.add_nested_package.assert_not_called()

    def test_create_non_duplicate_nested_succeeds(self) -> None:
        """UTS_PKG_00034: Non-duplicate nested package creation succeeds."""
        action = PackageCreateAction()
        mock_parent = MagicMock()
        mock_package = MagicMock()
        mock_parent.add_nested_package.return_value = mock_package

        # Model the package's read-only packages property as an empty collection.
        mock_parent.packages = []

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"Humidity"}'

            action.execute(args)

            # addNestedPackage should have been called
            mock_parent.add_nested_package.assert_called_once_with("Humidity")


class TestPackageDeleteAction:
    """Test PackageDeleteAction.

    UTS_PKG_00011: Delete package successfully
    UTS_PKG_00012: Delete handles COM error
    """

    def test_delete_package_success(self) -> None:
        """UTS_PKG_00011: Test successful package deletion."""
        from rhapsody_cli.actions.package import PackageDeleteAction

        action = PackageDeleteAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors/OldPackage"

            action.execute(args)

            mock_package.delete_from_project.assert_called_once()

    def test_delete_package_handles_error(self) -> None:
        """UTS_PKG_00012: Test error handling during deletion."""
        from rhapsody_cli.actions.package import PackageDeleteAction

        action = PackageDeleteAction()
        mock_package = MagicMock()
        mock_package.delete_from_project.side_effect = Exception("COM error")

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors/OldPackage"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "COM error" in str(exc_info.value)


class TestPackageViewAction:
    """Test PackageViewAction.

    UTS_PKG_00013: View table output
    UTS_PKG_00014: View JSON output to file
    UTS_PKG_00015: View CSV output
    """

    def test_view_table_output(self, capsys: Any) -> None:
        """UTS_PKG_00013: Test table format output."""
        from rhapsody_cli.actions.package import PackageViewAction

        action = PackageViewAction()
        mock_package = MagicMock()
        mock_package.name = "TempSensors"
        mock_package.guid = "{12345}"
        mock_package.description = "Temperature sensors"
        mock_package.meta_class = "Package"
        mock_package.get_full_path_name.return_value = "Sensors/TempSensors"

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors/TempSensors"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "TempSensors" in captured.out
            assert "{12345}" in captured.out

    def test_view_json_output_to_file(self, tmp_path: Any) -> None:
        """UTS_PKG_00014: Test JSON output to file."""
        from rhapsody_cli.actions.package import PackageViewAction

        action = PackageViewAction()
        mock_package = MagicMock()
        mock_package.name = "TempSensors"
        mock_package.guid = "{12345}"
        mock_package.description = "Temperature sensors"
        mock_package.meta_class = "Package"
        mock_package.get_full_path_name.return_value = "Sensors/TempSensors"

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            output_file = tmp_path / "package.json"
            args = MagicMock()
            args.path = "Sensors/TempSensors"
            args.format = "json"
            args.output = str(output_file)

            action.execute(args)

            data = json.loads(output_file.read_text())
            assert data["name"] == "TempSensors"
            assert data["guid"] == "{12345}"

    def test_view_csv_output(self, capsys: Any) -> None:
        """UTS_PKG_00015: Test CSV format output."""
        from rhapsody_cli.actions.package import PackageViewAction

        action = PackageViewAction()
        mock_package = MagicMock()
        mock_package.name = "TempSensors"
        mock_package.guid = "{12345}"
        mock_package.description = "Temperature sensors"
        mock_package.meta_class = "Package"
        mock_package.get_full_path_name.return_value = "Sensors/TempSensors"

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors/TempSensors"
            args.format = "csv"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            lines = captured.out.strip().split("\n")
            assert len(lines) == 2
            assert "Name" in lines[0]
            assert "GUID" in lines[0]
            assert "TempSensors" in lines[1]


class TestPackageListAction:
    """Test PackageListAction.

    UTS_PKG_00016: List nested packages
    UTS_PKG_00017: List empty package
    UTS_PKG_00018: List JSON output
    """

    def test_list_nested_packages(self, capsys: Any) -> None:
        """UTS_PKG_00016: Test listing nested packages."""
        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        mock_parent = MagicMock()
        pkg1 = MagicMock()
        pkg1.name = "TempSensors"
        pkg2 = MagicMock()
        pkg2.name = "PressureSensors"
        mock_parent.packages = [pkg1, pkg2]

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "TempSensors" in captured.out
            assert "PressureSensors" in captured.out

    def test_list_empty_package(self, capsys: Any) -> None:
        """UTS_PKG_00017: Test listing empty package."""
        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        mock_parent = MagicMock()
        mock_parent.packages = []

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "EmptyPackage"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "no data" in captured.out

    def test_list_json_output(self, capsys: Any) -> None:
        """UTS_PKG_00018: Test JSON output format."""
        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        mock_parent = MagicMock()
        pkg1 = MagicMock()
        pkg1.name = "TempSensors"
        pkg2 = MagicMock()
        pkg2.name = "PressureSensors"
        mock_parent.packages = [pkg1, pkg2]

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "json"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            data = json.loads(captured.out)
            assert data == ["TempSensors", "PressureSensors"]


class TestPackageUpdateAction:
    """Test PackageUpdateAction.

    UTS_PKG_00035: Update package via path
    UTS_PKG_00036: Update package via GUID with type validation
    UTS_PKG_00037: Update GUID wrong type raises error
    UTS_PKG_00038: Partial update only modifies provided fields
    UTS_PKG_00039: Unknown fields skipped with warning
    UTS_PKG_00040: Update from JSON file
    UTS_PKG_00041: Update requires path or guid
    """

    def test_update_package_with_path(self) -> None:
        """UTS_PKG_00035: Test updating package via --path."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors/TempSensors"
            args.guid = None
            args.input = None
            args.attributes = '{"description":"Updated description"}'

            action.execute(args)

            assert mock_package.description == "Updated description"

    def test_update_package_with_guid(self) -> None:
        """UTS_PKG_00036: Test updating package via --guid with type validation."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_root = MagicMock()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"
        mock_root.find_element_by_guid.return_value = mock_package

        with patch.object(action, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = None
            args.guid = "{ABC-123}"
            args.input = None
            args.attributes = '{"description":"Updated"}'

            action.execute(args)

            mock_root.find_element_by_guid.assert_called_once_with("{ABC-123}")
            assert mock_package.description == "Updated"

    def test_update_package_guid_wrong_type(self) -> None:
        """UTS_PKG_00037: Test --guid resolving to non-Package raises error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_root = MagicMock()
        mock_element = MagicMock()
        mock_element.meta_class = "Class"
        mock_root.find_element_by_guid.return_value = mock_element

        with patch.object(action, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = None
            args.guid = "{ABC-123}"
            args.input = None
            args.attributes = '{"description":"x"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "does not resolve to a Package" in str(exc_info.value)
            assert "found Class" in str(exc_info.value)

    def test_update_package_partial_update(self) -> None:
        """UTS_PKG_00038: Test partial update - only tags field applied."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = '{"tags":{"status":"active"}}'

            action.execute(args)

            mock_package.set_property_value.assert_called_once_with("status", "active")
            mock_package.set_description.assert_not_called()
            mock_package.set_name.assert_not_called()

    def test_update_package_skips_unknown_fields(self) -> None:
        """UTS_PKG_00039: Test unknown field triggers warning, known field still applied."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = '{"unknown_field":"value","description":"real desc"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)
                assert mock_package.description == "real desc"

    def test_update_package_from_file(self, tmp_path: Any) -> None:
        """UTS_PKG_00040: Test loading JSON from --input file."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        json_file = tmp_path / "update.json"
        json_file.write_text('{"description":"From file"}')

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_package.description == "From file"

    def test_update_package_requires_path_or_guid(self) -> None:
        """UTS_PKG_00041: Test that neither --path nor --guid raises error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()

        args = MagicMock()
        args.path = None
        args.guid = None
        args.input = None
        args.attributes = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path or --guid is required" in str(exc_info.value)

    def test_update_package_guid_not_found(self) -> None:
        """A --guid that resolves to nothing raises a user-facing error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_root = MagicMock()
        mock_root.find_element_by_guid.return_value = None

        with patch.object(ElementManagementAction, "_get_active_root", return_value=mock_root):
            args = MagicMock()
            args.path = None
            args.guid = "{ABC-123}"
            args.input = None
            args.attributes = '{"description":"x"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "GUID '{ABC-123}' not found" in str(exc_info.value)

    def test_update_package_input_file_not_found(self, tmp_path: Any) -> None:
        """A missing --input file raises a user-facing error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = str(tmp_path / "missing.json")
            args.attributes = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "File not found" in str(exc_info.value)

    def test_update_package_input_file_invalid_json(self, tmp_path: Any) -> None:
        """An --input file with broken JSON raises a parse error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        json_file = tmp_path / "broken.json"
        json_file.write_text("{not json")

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = str(json_file)
            args.attributes = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_package_attributes_argument_invalid_json(self) -> None:
        """An inline attributes argument with broken JSON raises a parse error."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = "{not json"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_package_attributes_argument_from_file(self, tmp_path: Any) -> None:
        """A non-JSON attributes argument is treated as a JSON file path."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        json_file = tmp_path / "payload.json"
        json_file.write_text('{"display_name":"Sensors Package"}')

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = str(json_file)

            action.execute(args)

            assert mock_package.display_name == "Sensors Package"

    def test_update_package_attributes_argument_file_not_found(self) -> None:
        """A non-JSON attributes argument pointing at a missing file raises."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = "no/such/file.json"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "File not found" in str(exc_info.value)

    def test_update_package_attributes_argument_file_invalid_json(self, tmp_path: Any) -> None:
        """A non-JSON attributes argument pointing at broken JSON raises."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        json_file = tmp_path / "broken.json"
        json_file.write_text("[not, json")

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = str(json_file)

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_package_name_stereotypes_and_properties(self) -> None:
        """Name, stereotype list, and property map are applied to the package."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = '{"name":"SensorPkg","stereotypes":["Sensor"],"properties":{"CG_Visibility":"public"}}'

            action.execute(args)

            assert mock_package.name == "SensorPkg"
            mock_package.add_stereotype.assert_called_once_with("Sensor", "Package")
            mock_package.set_property_value.assert_called_once_with("CG_Visibility", "public")

    def test_update_package_tags(self) -> None:
        """The tags map is applied through set_property_value."""
        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        mock_package = MagicMock()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.guid = None
            args.input = None
            args.attributes = '{"tags":{"Owner":"platform team"}}'

            action.execute(args)

            mock_package.set_property_value.assert_called_once_with("Owner", "platform team")

    def test_update_package_registration(self) -> None:
        """The update subcommand registers with path, --guid, --input, and inline attributes."""
        import argparse

        from rhapsody_cli.actions.package import PackageUpdateAction

        action = PackageUpdateAction()
        assert action.command_id == "update"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["update", "--path", "Sensors", "--input", "pkg.json"])
        assert args.path == "Sensors"
        assert args.input == "pkg.json"
        assert args.guid is None
        assert args.attributes is None

    def test_list_writes_output_file(self, tmp_path: Any) -> None:
        """The --output option writes the rendered table to the file."""

        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"
        item = MagicMock()
        item.name = "First"
        mock_parent.packages = [item]

        output_file = tmp_path / "out.txt"

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Model"
            args.format = "table"
            args.output = str(output_file)

            action.execute(args)

        content = output_file.read_text(encoding="utf-8")
        assert "First" in content

    def test_list_wraps_unexpected_errors(self) -> None:
        """A collection error is wrapped into a CliExecutionError."""

        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"

        with patch.object(action, "_collect_nested_package_names", side_effect=RuntimeError("com exploded")):
            with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
                args = MagicMock()
                args.path = "Model"
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

        assert "com exploded" in str(exc_info.value)
        assert str(exc_info.value).startswith("Error:")

    def test_list_registration(self) -> None:
        """The list subcommand registers with a required path and an optional --output."""
        import argparse

        from rhapsody_cli.actions.package import PackageListAction

        action = PackageListAction()
        assert action.command_id == "list"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["list", "--path", "Model"])
        assert args.path == "Model"
        assert args.output is None


def test_create_package_registration() -> None:
    """The create subcommand registers an optional path, --input, and inline attributes."""
    import argparse

    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    assert action.command_id == "create"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["create", "--path", "Sensors", "--input", "pkgs.json"])
    assert args.path == "Sensors"
    assert args.input == "pkgs.json"
    assert args.attributes is None


def test_create_package_requires_input_data() -> None:
    """Neither --input nor inline attributes raises."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    args = MagicMock()
    args.path = "Sensors"
    args.input = None
    args.attributes = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --input or attributes argument" in str(exc_info.value)


def test_create_package_at_project_root_uses_add_package() -> None:
    """Without a path the container is the project root and addPackage is used."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_root = MagicMock()

    with patch.object(action, "_get_active_root", return_value=mock_root):
        args = MagicMock()
        args.path = None
        args.input = None
        args.attributes = '{"name":"TopLevel"}'
        args.format = "json"

        action.execute(args)

    mock_root.add_package.assert_called_once_with("TopLevel")


def test_create_package_duplicate_check_raises_for_existing_name() -> None:
    """A sibling package with the same name blocks creation before addNestedPackage."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    existing = MagicMock()
    existing.name = "Vehicles"
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = [existing]

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        args = MagicMock()
        args.path = "Model"
        args.input = None
        args.attributes = '{"name":"Vehicles"}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

    assert "Package 'Vehicles' already exists in package 'Model'" in str(exc_info.value)
    mock_parent.add_nested_package.assert_not_called()


def test_create_package_duplicate_check_failure_is_not_fatal() -> None:
    """An error while enumerating siblings defers to the creation attempt."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = MagicMock(side_effect=RuntimeError("cannot enumerate"))
    mock_parent.add_nested_package.return_value = MagicMock()

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        args = MagicMock()
        args.path = "Model"
        args.input = None
        args.attributes = '{"name":"Vehicles"}'
        args.format = "json"

        action.execute(args)

    mock_parent.add_nested_package.assert_called_once_with("Vehicles")


def test_create_package_maps_com_duplicate_error() -> None:
    """A COM duplicate error code is translated into an already-exists message."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = []
    mock_parent.add_nested_package.side_effect = RuntimeError("COM call failed -2147221495")

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        args = MagicMock()
        args.path = "Model"
        args.input = None
        args.attributes = '{"name":"Vehicles"}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

    assert "Package 'Vehicles' already exists in parent package" in str(exc_info.value)


def test_create_package_wraps_generic_com_error() -> None:
    """A non-duplicate COM failure is wrapped with its message."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = []
    mock_parent.add_nested_package.side_effect = RuntimeError("server exploded")

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        args = MagicMock()
        args.path = "Model"
        args.input = None
        args.attributes = '{"name":"Vehicles"}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

    assert "Failed to create package 'Vehicles': server exploded" in str(exc_info.value)


def test_create_package_attribute_failure_does_not_fail_the_creation() -> None:
    """A failing attribute setter logs a warning but the package still counts as created."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = []
    created_pkg = MagicMock()
    created_pkg.set_property_value.side_effect = RuntimeError("property exploded")
    mock_parent.add_nested_package.return_value = created_pkg

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        with patch.object(action.logger, "warning") as mock_warning:
            args = MagicMock()
            args.path = "Model"
            args.input = None
            args.attributes = '{"name":"Vehicles","properties":{"Key":"value"}}'
            args.format = "json"

            action.execute(args)

    assert mock_warning.call_count >= 1
    assert "property exploded" in str(mock_warning.call_args)


def test_create_package_applies_rich_attribute_fields() -> None:
    """The description/display-name variants, properties, and stereotype/tag appliers run."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = []
    created_pkg = MagicMock()
    mock_parent.add_nested_package.return_value = created_pkg

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        with patch.object(ActionSupport, "apply_stereotypes") as mock_stereo, patch.object(ActionSupport, "apply_tags") as mock_tags:
            args = MagicMock()
            args.path = "Model"
            args.input = None
            args.attributes = (
                '{"name":"Vehicles","description":"cars","description_html":"<b>cars</b>",'
                '"description_rtf":"cars","display_name":"VehiclesPkg","display_name_rtf":"VehiclesPkg",'
                '"properties":{"Key":"value"},"stereotypes":["Domain"],"tags":{"Owner":"team"}}'
            )
            args.format = "json"

            action.execute(args)

    assert created_pkg.description == "cars"
    created_pkg.set_description_html.assert_called_once_with("<b>cars</b>")
    assert created_pkg.description_rtf == "cars"
    assert created_pkg.display_name == "VehiclesPkg"
    created_pkg.set_display_name_rtf.assert_called_once_with("VehiclesPkg")
    created_pkg.set_property_value.assert_called_once_with("Key", "value")
    stereo_args = mock_stereo.call_args.args
    assert stereo_args[0] is created_pkg
    assert stereo_args[2] == "Package"
    assert stereo_args[1]["stereotypes"] == ["Domain"]
    mock_tags.assert_called_once()


def test_create_package_bulk_partial_failure_reports_errors() -> None:
    """One failing item in a bulk payload lands in the errors list."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()
    mock_parent.name = "Model"
    mock_parent.packages = []

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        with patch.object(action, "_create_single_package", side_effect=["first", RuntimeError("com exploded")]):
            with patch.object(action, "emit_result") as mock_emit:
                args = MagicMock()
                args.path = "Model"
                args.input = None
                args.attributes = '[{"name":"a"},{"name":"b"}]'
                args.format = "json"

                action.execute(args)

    message = mock_emit.call_args.args[0]
    assert message == "Created 1/2 packages with 1 error(s)"
    assert mock_emit.call_args.args[1]["errors"] == ["b"]


def test_create_package_bulk_all_failures_raise() -> None:
    """A payload where every item fails raises an aggregate error."""
    from rhapsody_cli.actions.package import PackageCreateAction

    action = PackageCreateAction()
    mock_parent = MagicMock()

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
        with patch.object(action, "_create_single_package", side_effect=RuntimeError("com exploded")):
            args = MagicMock()
            args.path = "Model"
            args.input = None
            args.attributes = '[{"name":"a"},{"name":"b"}]'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "Created 0/2 packages; all failed" in str(exc_info.value)


def test_delete_package_registration() -> None:
    """The delete subcommand registers its path, --guid, --dry-run, and --yes."""
    import argparse

    from rhapsody_cli.actions.package import PackageDeleteAction

    action = PackageDeleteAction()
    assert action.command_id == "delete"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["delete", "--path", "Sensors", "--yes"])
    assert args.path == "Sensors"
    assert args.yes is True
    assert args.dry_run is False


def test_view_package_wraps_unexpected_errors() -> None:
    """A collection failure is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.package import PackageViewAction

    action = PackageViewAction()
    mock_package = MagicMock()

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
        with patch.object(action, "_collect_package_data", side_effect=RuntimeError("com exploded")):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "table"
            args.output = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_view_package_reraises_cli_errors_unchanged() -> None:
    """A CliExecutionError from collection propagates without the generic wrapper."""
    from rhapsody_cli.actions.package import PackageViewAction

    action = PackageViewAction()
    mock_package = MagicMock()

    with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
        with patch.object(action, "_collect_package_data", side_effect=CliExecutionError("upstream problem")):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "table"
            args.output = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert str(exc_info.value) == "upstream problem"


def test_view_package_registration() -> None:
    """The view subcommand registers its path and --output."""
    import argparse

    from rhapsody_cli.actions.package import PackageViewAction

    action = PackageViewAction()
    assert action.command_id == "view"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["view", "--path", "Sensors", "--output", "out.txt"])
    assert args.path == "Sensors"
    assert args.output == "out.txt"
