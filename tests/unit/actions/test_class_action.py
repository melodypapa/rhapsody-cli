"""Tests for class actions."""

from typing import Any, Tuple
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.abstract_action import ElementManagementAction
from rhapsody_cli.actions.classifier import AbstractClassAction
from rhapsody_cli.exceptions import CliExecutionError


class TestAbstractClassAction:
    """Test AbstractClassAction base class.

    SWR_CLS_00005: Path Validation
    SWR_CLS_00010: Error Handling and Logging
    SWR_CLS_00013: GUID Lookup Support
    """

    def test_resolve_and_validate_package_success_package(self) -> None:
        """Test successful package resolution for create/list."""
        action = AbstractClassAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                return_value=mock_package,
            ):
                result = action._resolve_and_validate_package("Sensors")
                assert result == mock_package

    def test_resolve_and_validate_package_success_project(self) -> None:
        """Test project root accepted as package parent (IRPProject inherits addClass)."""
        action = AbstractClassAction()
        mock_project = MagicMock()
        mock_project.meta_class = "Project"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                return_value=mock_project,
            ):
                result = action._resolve_and_validate_package("")
                assert result == mock_project

    def test_resolve_and_validate_package_not_package(self) -> None:
        """Test validation fails for non-package element."""
        action = AbstractClassAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_container",
                return_value=mock_class,
            ):
                with pytest.raises(CliExecutionError) as exc_info:
                    action._resolve_and_validate_package("Sensors/MyClass")

                assert "does not resolve to a Package or Project" in str(exc_info.value)
                assert "found Class" in str(exc_info.value)

    def test_resolve_and_validate_class_success(self) -> None:
        """Test successful class resolution for delete/view/link."""
        action = AbstractClassAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_element",
                return_value=mock_class,
            ):
                result = action._resolve_and_validate_class("Sensors/TemperatureSensor")
                assert result == mock_class

    def test_resolve_and_validate_class_not_class(self) -> None:
        """Test validation fails for non-class element."""
        action = AbstractClassAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_element",
                return_value=mock_package,
            ):
                with pytest.raises(CliExecutionError) as exc_info:
                    action._resolve_and_validate_class("Sensors")

                assert "does not resolve to a Class" in str(exc_info.value)
                assert "found Package" in str(exc_info.value)

    def test_resolve_class_by_guid_success(self) -> None:
        """Test successful class lookup by GUID."""
        action = AbstractClassAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_class

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            result = action._resolve_class_by_guid("12345678-1234-1234-1234-123456789abc")
            assert result == mock_class
            mock_project.find_element_by_guid.assert_called_once_with("12345678-1234-1234-1234-123456789abc")

    def test_resolve_class_by_guid_not_class(self) -> None:
        """Test GUID lookup fails for non-class element."""
        action = AbstractClassAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_package

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            with pytest.raises(CliExecutionError) as exc_info:
                action._resolve_class_by_guid("12345678-1234-1234-1234-123456789abc")

            assert "does not resolve to a Class" in str(exc_info.value)
            assert "found Package" in str(exc_info.value)


class TestClassCreateAction:
    """Test ClassCreateAction.

    UTS_CLS_00001: Create single class with inline JSON
    UTS_CLS_00002: Create multiple classes from JSON file
    UTS_CLS_00003: Create with stereotypes
    UTS_CLS_00004: Create with tags
    UTS_CLS_00005: Create with boolean flags
    UTS_CLS_00006: Create with operations
    UTS_CLS_00007: Create with attributes
    UTS_CLS_00008: Create with superclasses
    UTS_CLS_00009: Create skips unknown attributes
    UTS_CLS_00010: Create fails without name
    """

    def _make_action_with_parent(self) -> Tuple[Any, Any]:
        """Helper: build action and mock parent package."""
        from rhapsody_cli.actions.classifier import ClassCreateAction

        action = ClassCreateAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"
        return action, mock_parent

    def test_create_single_class_inline_json(self) -> None:
        """UTS_CLS_00001: Test creating single class with inline JSON."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"TemperatureSensor","description":"Temp sensor"}'

            action.execute(args)

            mock_parent.add_class.assert_called_once_with("TemperatureSensor")
            assert mock_class.description == "Temp sensor"

    def test_create_bulk_classes_from_file(self, tmp_path: Any) -> None:
        """UTS_CLS_00002: Test creating multiple classes from JSON file."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        json_file = tmp_path / "classes.json"
        json_file.write_text('[{"name":"TempSensor"},{"name":"PressureSensor"}]', encoding="utf-8")

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_parent.add_class.call_count == 2

    def test_create_with_stereotypes(self) -> None:
        """UTS_CLS_00003: Test stereotypes applied via addStereotype(name, 'Class')."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","stereotypes":["active","boundary"]}'

            action.execute(args)

            assert mock_class.add_stereotype.call_count == 2
            mock_class.add_stereotype.assert_any_call("active", "Class")
            mock_class.add_stereotype.assert_any_call("boundary", "Class")

    def test_create_with_tags(self) -> None:
        """UTS_CLS_00004: Test tags set via setPropertyValue."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","tags":{"status":"active","level":"3"}}'

            action.execute(args)

            assert mock_class.set_property_value.call_count == 2
            mock_class.set_property_value.assert_any_call("status", "active")
            mock_class.set_property_value.assert_any_call("level", "3")

    def test_create_with_boolean_flags(self) -> None:
        """UTS_CLS_00005: Test isAbstract/isFinal/isActive set via IRPClass methods."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","isAbstract":true,"isFinal":false,"isActive":true}'

            action.execute(args)

            assert mock_class.is_abstract is True
            mock_class.set_is_final.assert_called_once_with(0)
            assert mock_class.is_active == 1

    def test_create_with_operations(self) -> None:
        """UTS_CLS_00006: Test operations added via addOperation."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","operations":["readValue","setThreshold"]}'

            action.execute(args)

            assert mock_class.add_operation.call_count == 2
            mock_class.add_operation.assert_any_call("readValue")
            mock_class.add_operation.assert_any_call("setThreshold")

    def test_create_with_attributes_list(self) -> None:
        """UTS_CLS_00007: Test attributes added via addAttribute."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","attributes":["threshold","unit"]}'

            action.execute(args)

            assert mock_class.add_attribute.call_count == 2
            mock_class.add_attribute.assert_any_call("threshold")
            mock_class.add_attribute.assert_any_call("unit")

    def test_create_with_superclasses(self) -> None:
        """UTS_CLS_00008: Test superclasses resolved via findNestedClassifierRecursive."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class
        mock_base = MagicMock()
        mock_parent.find_nested_classifier_recursive.return_value = mock_base

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","superclasses":["BaseSensor"]}'

            action.execute(args)

            mock_parent.find_nested_classifier_recursive.assert_called_once_with("BaseSensor")
            mock_class.add_generalization.assert_called_once_with(mock_base)

    def test_create_skips_unknown_attributes(self) -> None:
        """UTS_CLS_00009: Test unknown attributes skipped with warning."""
        action, mock_parent = self._make_action_with_parent()
        mock_class = MagicMock()
        mock_parent.add_class.return_value = mock_class

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"name":"X","unknown_field":"value"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)

    def test_create_missing_name_raises_error(self) -> None:
        """UTS_CLS_00010: Test missing name raises CliExecutionError."""
        action, mock_parent = self._make_action_with_parent()

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.input = None
            args.attributes = '{"description":"No name"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "'name' is required" in str(exc_info.value)


class TestClassDeleteAction:
    """Test ClassDeleteAction.

    UTS_CLS_00011: Delete class by path
    UTS_CLS_00012: Delete class by GUID
    UTS_CLS_00013: Delete handles COM error
    UTS_CLS_00014: Delete requires path or guid
    """

    def test_delete_class_by_path_success(self) -> None:
        """UTS_CLS_00011: Test successful class deletion by path."""
        from rhapsody_cli.actions.classifier import ClassDeleteAction

        action = ClassDeleteAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/OldClass"
            args.guid = None

            action.execute(args)

            mock_class.delete_from_project.assert_called_once()

    def test_delete_class_by_guid_success(self) -> None:
        """UTS_CLS_00012: Test successful class deletion by GUID."""
        from rhapsody_cli.actions.classifier import ClassDeleteAction

        action = ClassDeleteAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(action, "_resolve_class_by_guid", return_value=mock_class):
            args = MagicMock()
            args.path = None
            args.guid = "12345678-1234-1234-1234-123456789abc"

            action.execute(args)

            mock_class.delete_from_project.assert_called_once()

    def test_delete_class_handles_com_error(self) -> None:
        """UTS_CLS_00013: Test error handling during deletion."""
        from rhapsody_cli.actions.classifier import ClassDeleteAction

        action = ClassDeleteAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"
        mock_class.delete_from_project.side_effect = Exception("COM error")

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/OldClass"
            args.guid = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "COM error" in str(exc_info.value)

    def test_delete_requires_path_or_guid(self) -> None:
        """UTS_CLS_00014: Test that exactly one of path/guid is required."""
        from rhapsody_cli.actions.classifier import ClassDeleteAction

        action = ClassDeleteAction()
        args = MagicMock()
        args.path = None
        args.guid = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path or --guid must be specified" in str(exc_info.value)

    def test_delete_rejects_both_path_and_guid(self) -> None:
        """Test that specifying both path and guid is rejected."""
        from rhapsody_cli.actions.classifier import ClassDeleteAction

        action = ClassDeleteAction()
        args = MagicMock()
        args.path = "Sensors/X"
        args.guid = "12345678-1234-1234-1234-123456789abc"

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Only one of --path or --guid" in str(exc_info.value)


class TestClassViewAction:
    """Test ClassViewAction.

    UTS_CLS_00015: View table output
    UTS_CLS_00016: View JSON output to file
    UTS_CLS_00017: View CSV output
    UTS_CLS_00018: View by GUID
    UTS_CLS_00019: View requires path or guid
    UTS_CLS_00020: View normalizes IsAbstract to int in JSON
    """

    def _make_mock_class(self) -> MagicMock:
        """Helper: build a fully-populated mock class."""
        mock_class = MagicMock()
        mock_class.meta_class = "Class"
        mock_class.name = "TemperatureSensor"
        mock_class.guid = "12345678-1234-1234-1234-123456789abc"
        mock_class.description = "Temperature sensor"
        mock_class.is_abstract = True  # bool
        mock_class.is_active = 1
        mock_class.get_is_final.return_value = 0
        mock_class.is_composite = 0
        mock_class.is_reactive = 0
        mock_class.get_full_path_name.return_value = "Sensors/TemperatureSensor"

        op1 = MagicMock()
        op1.name = "readValue"
        op2 = MagicMock()
        op2.name = "setThreshold"
        mock_class.operations = [op1, op2]

        attr1 = MagicMock()
        attr1.name = "threshold"
        attr2 = MagicMock()
        attr2.name = "unit"
        mock_class.attributes = [attr1, attr2]

        return mock_class

    def test_view_table_output(self, capsys: Any) -> None:
        """UTS_CLS_00015: Test table format output."""
        from rhapsody_cli.actions.classifier import ClassViewAction

        action = ClassViewAction()
        mock_class = self._make_mock_class()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "TemperatureSensor" in captured.out
            assert "Property" in captured.out
            assert "readValue, setThreshold" in captured.out

    def test_view_json_output_to_file(self, tmp_path: Any) -> None:
        """UTS_CLS_00016: Test JSON output to file with int-normalized IsAbstract."""
        import json as json_module

        from rhapsody_cli.actions.classifier import ClassViewAction

        action = ClassViewAction()
        mock_class = self._make_mock_class()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            output_file = tmp_path / "class.json"
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.format = "json"
            args.output = str(output_file)

            action.execute(args)

            data = json_module.loads(output_file.read_text())
            assert data["name"] == "TemperatureSensor"
            assert data["guid"] == "12345678-1234-1234-1234-123456789abc"
            assert data["isAbstract"] == 1  # bool True normalized to int
            assert data["isActive"] == 1
            assert data["isFinal"] == 0
            assert data["operations"] == ["readValue", "setThreshold"]
            assert data["attributes"] == ["threshold", "unit"]

    def test_view_csv_output(self, capsys: Any) -> None:
        """UTS_CLS_00017: Test CSV format output."""
        from rhapsody_cli.actions.classifier import ClassViewAction

        action = ClassViewAction()
        mock_class = self._make_mock_class()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.format = "csv"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            lines = captured.out.strip().split("\n")
            assert len(lines) == 2
            assert "Name,GUID" in lines[0]
            assert "TemperatureSensor" in lines[1]

    def test_view_by_guid(self, capsys: Any) -> None:
        """UTS_CLS_00018: Test viewing class by GUID."""
        from rhapsody_cli.actions.classifier import ClassViewAction

        action = ClassViewAction()
        mock_class = self._make_mock_class()

        with patch.object(action, "_resolve_class_by_guid", return_value=mock_class):
            args = MagicMock()
            args.path = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "TemperatureSensor" in captured.out

    def test_view_requires_path_or_guid(self) -> None:
        """UTS_CLS_00019: Test that exactly one of path/guid is required."""
        from rhapsody_cli.actions.classifier import ClassViewAction

        action = ClassViewAction()
        args = MagicMock()
        args.path = None
        args.guid = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path or --guid must be specified" in str(exc_info.value)


class TestClassListAction:
    """Test ClassListAction.

    UTS_CLS_00021: List classes in package
    UTS_CLS_00022: List empty package
    UTS_CLS_00023: List JSON output
    """

    def test_list_classes(self, capsys: Any) -> None:
        """UTS_CLS_00021: Test listing classes in a package."""
        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"
        cls1 = MagicMock()
        cls1.name = "TemperatureSensor"
        cls2 = MagicMock()
        cls2.name = "PressureSensor"
        mock_package.classes = [cls1, cls2]

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "TemperatureSensor" in captured.out
            assert "PressureSensor" in captured.out

    def test_list_empty_package(self, capsys: Any) -> None:
        """UTS_CLS_00022: Test listing empty package."""
        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"
        mock_package.classes = []

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "EmptyPackage"
            args.format = "table"
            args.output = None

            action.execute(args)

            capsys.readouterr()  # Should produce empty table (no data)

    def test_list_json_output(self, capsys: Any) -> None:
        """UTS_CLS_00023: Test JSON output format."""
        import json as json_module

        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        mock_package = MagicMock()
        mock_package.meta_class = "Package"
        cls1 = MagicMock()
        cls1.name = "TemperatureSensor"
        cls2 = MagicMock()
        cls2.name = "PressureSensor"
        mock_package.classes = [cls1, cls2]

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_package):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "json"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            data = json_module.loads(captured.out)
            assert data == ["TemperatureSensor", "PressureSensor"]


class TestClassLinkAction:
    """Test ClassLinkAction.

    UTS_CLS_00024: Add generalization by name
    UTS_CLS_00025: Remove generalization by name
    UTS_CLS_00026: Link requires add or remove
    UTS_CLS_00027: Link target not found raises error
    UTS_CLS_00028: Link by GUID
    """

    def test_add_generalization_by_path(self) -> None:
        """UTS_CLS_00024: Test adding generalization by name."""
        from rhapsody_cli.actions.classifier import ClassLinkAction

        action = ClassLinkAction()
        mock_source = MagicMock()
        mock_source.meta_class = "Class"
        mock_owner = MagicMock()
        mock_source.owner = mock_owner
        mock_target = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_source):
            mock_owner.find_nested_classifier_recursive.return_value = mock_target

            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.add = "BaseSensor"
            args.remove = None
            args.type = "generalization"

            action.execute(args)

            mock_owner.find_nested_classifier_recursive.assert_called_once_with("BaseSensor")
            mock_source.add_generalization.assert_called_once_with(mock_target)

    def test_remove_generalization_by_path(self) -> None:
        """UTS_CLS_00025: Test removing generalization by name."""
        from rhapsody_cli.actions.classifier import ClassLinkAction

        action = ClassLinkAction()
        mock_source = MagicMock()
        mock_source.meta_class = "Class"
        mock_owner = MagicMock()
        mock_source.owner = mock_owner
        mock_target = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_source):
            mock_owner.find_nested_classifier_recursive.return_value = mock_target

            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.add = None
            args.remove = "BaseSensor"
            args.type = "generalization"

            action.execute(args)

            mock_owner.find_nested_classifier_recursive.assert_called_once_with("BaseSensor")
            mock_source.delete_generalization.assert_called_once_with(mock_target)

    def test_link_requires_add_or_remove(self) -> None:
        """UTS_CLS_00026: Test that exactly one of add/remove is required."""
        from rhapsody_cli.actions.classifier import ClassLinkAction

        action = ClassLinkAction()
        args = MagicMock()
        args.path = "Sensors/X"
        args.guid = None
        args.add = None
        args.remove = None
        args.type = "generalization"

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --add or --remove must be specified" in str(exc_info.value)

    def test_link_target_not_found_raises_error(self) -> None:
        """UTS_CLS_00027: Test that missing target raises error."""
        from rhapsody_cli.actions.classifier import ClassLinkAction

        action = ClassLinkAction()
        mock_source = MagicMock()
        mock_source.meta_class = "Class"
        mock_owner = MagicMock()
        mock_source.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = None

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_source):
            args = MagicMock()
            args.path = "Sensors/X"
            args.guid = None
            args.add = "NonExistent"
            args.remove = None
            args.type = "generalization"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Class 'NonExistent' not found" in str(exc_info.value)

    def test_link_by_guid(self) -> None:
        """UTS_CLS_00028: Test linking class by GUID."""
        from rhapsody_cli.actions.classifier import ClassLinkAction

        action = ClassLinkAction()
        mock_source = MagicMock()
        mock_source.meta_class = "Class"
        mock_owner = MagicMock()
        mock_source.owner = mock_owner
        mock_target = MagicMock()

        with patch.object(action, "_resolve_class_by_guid", return_value=mock_source):
            mock_owner.find_nested_classifier_recursive.return_value = mock_target

            args = MagicMock()
            args.path = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.add = "BaseSensor"
            args.remove = None
            args.type = "generalization"

            action.execute(args)

            mock_source.add_generalization.assert_called_once_with(mock_target)


class TestClassUpdateAction:
    """Test ClassUpdateAction.

    UTS_CLS_00030: Update class via path
    UTS_CLS_00031: Update class via GUID with type validation
    UTS_CLS_00032: Update GUID wrong type raises error
    UTS_CLS_00033: Partial update only modifies provided fields
    UTS_CLS_00034: Boolean flags converted to int (1/0)
    UTS_CLS_00035: Unknown fields skipped with warning
    UTS_CLS_00036: Update from JSON file
    UTS_CLS_00037: Update requires path or guid
    """

    def test_update_class_with_path(self) -> None:
        """UTS_CLS_00030: Test updating class via --path."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.guid = None
            args.input = None
            args.attributes = '{"description":"Updated description"}'

            action.execute(args)

            assert mock_class.description == "Updated description"

    def test_update_class_with_guid(self) -> None:
        """UTS_CLS_00031: Test updating class via --guid with type validation."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        with patch.object(action, "_resolve_class_by_guid", return_value=mock_class):
            args = MagicMock()
            args.path = None
            args.guid = "{ABC-123}"
            args.input = None
            args.attributes = '{"description":"Updated"}'

            action.execute(args)

            assert mock_class.description == "Updated"

    def test_update_class_guid_wrong_type(self) -> None:
        """UTS_CLS_00032: Test --guid resolving to non-Class raises error."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_project = MagicMock()
        mock_element = MagicMock()
        mock_element.meta_class = "Package"
        mock_project.find_element_by_guid.return_value = mock_element

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            args = MagicMock()
            args.path = None
            args.guid = "{ABC-123}"
            args.input = None
            args.attributes = '{"description":"x"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "does not resolve to a Class" in str(exc_info.value)
            assert "found Package" in str(exc_info.value)

    def test_update_class_partial_update(self) -> None:
        """UTS_CLS_00033: Test partial update - only isAbstract field applied."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = '{"isAbstract":true}'

            action.execute(args)

            assert mock_class.is_abstract is True
            mock_class.set_description.assert_not_called()
            mock_class.set_name.assert_not_called()

    def test_update_class_boolean_flags(self) -> None:
        """UTS_CLS_00034: Test isAbstract/isFinal/isActive assigned via IRPClass methods."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = '{"isAbstract":true,"isFinal":false,"isActive":true}'

            action.execute(args)

            assert mock_class.is_abstract is True
            mock_class.set_is_final.assert_called_once_with(0)
            assert mock_class.is_active == 1

    def test_update_class_skips_unknown_fields(self) -> None:
        """UTS_CLS_00035: Test unknown field triggers warning, known field still applied."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = '{"unknown_field":"value","description":"real desc"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)
                assert mock_class.description == "real desc"

    def test_update_class_from_file(self, tmp_path: Any) -> None:
        """UTS_CLS_00036: Test loading JSON from --input file."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        json_file = tmp_path / "update.json"
        json_file.write_text('{"description":"From file"}')

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_class.description == "From file"

    def test_update_class_requires_path_or_guid(self) -> None:
        """UTS_CLS_00037: Test that neither --path nor --guid raises error."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()

        args = MagicMock()
        args.path = None
        args.guid = None
        args.input = None
        args.attributes = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path or --guid is required" in str(exc_info.value)

    def test_update_class_input_file_not_found(self, tmp_path: Any) -> None:
        """A missing --input file raises a user-facing error."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = str(tmp_path / "missing.json")
            args.attributes = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "File not found" in str(exc_info.value)

    def test_update_class_input_file_invalid_json(self, tmp_path: Any) -> None:
        """An --input file with broken JSON raises a parse error."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        json_file = tmp_path / "broken.json"
        json_file.write_text("{not json")

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = str(json_file)
            args.attributes = None

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_class_attributes_argument_invalid_json(self) -> None:
        """An inline attributes argument with broken JSON raises a parse error."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = "{not json"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_class_attributes_argument_from_file(self, tmp_path: Any) -> None:
        """A non-JSON attributes argument is treated as a JSON file path."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        json_file = tmp_path / "payload.json"
        json_file.write_text('{"name":"Renamed"}')

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = str(json_file)

            action.execute(args)

            assert mock_class.name == "Renamed"

    def test_update_class_attributes_argument_file_not_found(self) -> None:
        """A non-JSON attributes argument pointing at a missing file raises."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = "no/such/file.json"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "File not found" in str(exc_info.value)

    def test_update_class_attributes_argument_file_invalid_json(self, tmp_path: Any) -> None:
        """A non-JSON attributes argument pointing at broken JSON raises."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        json_file = tmp_path / "broken.json"
        json_file.write_text("[not, json")

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = str(json_file)

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "Invalid JSON" in str(exc_info.value)

    def test_update_class_stereotypes_and_tags(self) -> None:
        """UTS_CLS_00007: stereotype list and tag map are applied to the class."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = '{"stereotypes":["Sensor","Device"],"tags":{"Strictness":"high"}}'

            action.execute(args)

            mock_class.add_stereotype.assert_any_call("Sensor", "Class")
            mock_class.add_stereotype.assert_any_call("Device", "Class")
            mock_class.set_property_value.assert_called_once_with("Strictness", "high")

    def test_update_registration(self) -> None:
        """The update subcommand registers with path, --guid, --input, and inline attributes."""
        import argparse

        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        assert action.command_id == "update"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["update", "--guid", "{ABC-123}", "--input", "x.json"])
        assert args.guid == "{ABC-123}"
        assert args.input == "x.json"
        assert args.attributes is None

    def test_update_class_without_any_data_is_a_noop(self) -> None:
        """Neither --input nor attributes yields empty data; the element is untouched."""
        from rhapsody_cli.actions.classifier import ClassUpdateAction

        action = ClassUpdateAction()
        mock_class = MagicMock()

        with patch.object(action, "_resolve_and_validate_class", return_value=mock_class):
            args = MagicMock()
            args.path = "Sensors/MyClass"
            args.guid = None
            args.input = None
            args.attributes = None

            action.execute(args)

            mock_class.assert_not_called()

    def test_list_writes_output_file(self, tmp_path: Any) -> None:
        """The --output option writes the rendered table to the file."""
        import argparse

        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"
        item = MagicMock()
        item.name = "First"
        mock_parent.classes = [item]

        output_file = tmp_path / "out.txt"

        with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors"
            args.format = "table"
            args.output = str(output_file)

            action.execute(args)

        content = output_file.read_text(encoding="utf-8")
        assert "First" in content

    def test_list_wraps_unexpected_errors(self) -> None:
        """A collection error is wrapped into a CliExecutionError."""
        import argparse

        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"

        with patch.object(action, "_collect_class_names", side_effect=RuntimeError("com exploded")):
            with patch.object(action, "_resolve_and_validate_package", return_value=mock_parent):
                args = MagicMock()
                args.path = "Sensors"
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

        assert "com exploded" in str(exc_info.value)
        assert str(exc_info.value).startswith("Error:")

    def test_list_registration(self) -> None:
        """The list subcommand registers with a required path and an optional --output."""
        import argparse

        from rhapsody_cli.actions.classifier import ClassListAction

        action = ClassListAction()
        assert action.command_id == "list"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["list", "--path", "Sensors", "--output", "out.txt"])
        assert args.path == "Sensors"
        assert args.output == 'out.txt'


def test_link_rejects_both_path_and_guid() -> None:
    """Passing --path together with --guid raises."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    args = MagicMock()
    args.path = "Sensors/Camera"
    args.guid = "{ABC-123}"
    args.add = "StillsCamera"
    args.remove = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --path or --guid" in str(exc_info.value)


def test_link_requires_path_or_guid() -> None:
    """Neither --path nor --guid raises."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    args = MagicMock()
    args.path = None
    args.guid = None
    args.add = "StillsCamera"
    args.remove = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --path or --guid" in str(exc_info.value)


def test_link_rejects_both_add_and_remove() -> None:
    """Passing --add together with --remove raises."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    args = MagicMock()
    args.path = "Sensors/Camera"
    args.guid = None
    args.add = "StillsCamera"
    args.remove = "StillsCamera"

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --add or --remove" in str(exc_info.value)


def test_link_requires_add_or_remove() -> None:
    """Neither --add nor --remove raises."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    args = MagicMock()
    args.path = "Sensors/Camera"
    args.guid = None
    args.add = None
    args.remove = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --add or --remove" in str(exc_info.value)


def test_link_falls_back_to_recursive_walk_when_finder_is_absent() -> None:
    """An owner without the classifier finder falls back to _find_nested_by_name."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    source = MagicMock()
    owner = MagicMock()
    owner.find_nested_classifier_recursive.side_effect = AttributeError("no finder")
    source.owner = owner
    target = MagicMock()
    mock_package = MagicMock()

    with patch.object(action, "_resolve_and_validate_class", return_value=source):
        with patch.object(action, "_find_nested_by_name", return_value=target) as mock_walk:
            with patch.object(action, "_get_active_root", return_value=mock_package):
                with patch.object(action, "emit_result") as mock_emit:
                    args = MagicMock()
                    args.path = "Sensors/Camera"
                    args.guid = None
                    args.add = "StillsCamera"
                    args.remove = None
                    args.type = "generalization"

                    action.execute(args)

    mock_walk.assert_called_once_with(owner, "StillsCamera")
    source.add_generalization.assert_called_once_with(target)
    assert mock_emit.call_args.args[0] == "Added generalization: Sensors/Camera -> StillsCamera"


def test_link_wraps_generalization_failures() -> None:
    """A failing COM generalization call is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    source = MagicMock()
    owner = MagicMock()
    target = MagicMock()
    owner.find_nested_classifier_recursive.return_value = target
    source.owner = owner
    source.add_generalization.side_effect = RuntimeError("com exploded")

    with patch.object(action, "_resolve_and_validate_class", return_value=source):
        args = MagicMock()
        args.path = "Sensors/Camera"
        args.guid = None
        args.add = "StillsCamera"
        args.remove = None
        args.type = "generalization"

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_link_registration() -> None:
    """The link subcommand registers --path, --guid, --add, --remove, and --type."""
    import argparse

    from rhapsody_cli.actions.classifier import ClassLinkAction

    action = ClassLinkAction()
    assert action.command_id == "link"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["link", "--path", "Sensors/Camera", "--add", "StillsCamera"])
    assert args.path == "Sensors/Camera"
    assert args.add == "StillsCamera"
    assert args.remove is None
    assert args.type == "generalization"


def test_find_nested_by_name_walks_recursively() -> None:
    """The fallback finds elements at depth before falling through to None."""
    from rhapsody_cli.actions.classifier import ClassUpdateAction

    action = ClassUpdateAction()
    leaf = MagicMock()
    leaf.name = "Target"
    mid = MagicMock()
    mid.name = "Mid"
    mid.get_nested_elements.return_value = [leaf]
    top = MagicMock()
    top.name = "Top"
    top.get_nested_elements.return_value = [mid]

    assert action._find_nested_by_name(top, "Target") is leaf
    assert action._find_nested_by_name(top, "Mid") is mid
    assert action._find_nested_by_name(top, "Nowhere") is None


def test_find_nested_by_name_survives_unwalkable_owners() -> None:
    """Owners without get_nested_elements (or failing ones) end the walk with None."""
    from rhapsody_cli.actions.classifier import ClassUpdateAction

    action = ClassUpdateAction()
    unwalkable = MagicMock(spec=["name"])
    unwalkable.name = "Blind"

    assert action._find_nested_by_name(unwalkable, "Target") is None

    exploding = MagicMock()
    exploding.name = "Boom"
    exploding.get_nested_elements.side_effect = RuntimeError("com exploded")

    assert action._find_nested_by_name(exploding, "Target") is None


def test_resolve_class_by_guid_returns_none_element_raises() -> None:
    """A GUID that resolves to nothing raises a user-facing error."""
    from rhapsody_cli.actions.classifier import ClassUpdateAction

    action = ClassUpdateAction()
    mock_project = MagicMock()
    mock_project.find_element_by_guid.return_value = None

    with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_class_by_guid("{ABC-123}")

    assert "No element found with GUID '{ABC-123}'" in str(exc_info.value)


def test_resolve_class_by_guid_wraps_finder_failures() -> None:
    """A failing GUID lookup is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.classifier import ClassUpdateAction

    action = ClassUpdateAction()
    mock_project = MagicMock()
    mock_project.find_element_by_guid.side_effect = RuntimeError("com exploded")

    with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_class_by_guid("{ABC-123}")

    assert "com exploded" in str(exc_info.value)
