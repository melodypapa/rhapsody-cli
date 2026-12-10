"""Tests for attribute actions."""

from typing import Any, Tuple
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.abstract_action import ElementManagementAction
from rhapsody_cli.actions.attribute import AbstractAttributeAction
from rhapsody_cli.exceptions import CliExecutionError


class TestAbstractAttributeAction:
    """Test AbstractAttributeAction base class.

    SWR_ATTR_00006: Path and Name Validation
    SWR_ATTR_00009: Error Handling and Logging
    SWR_ATTR_00010: GUID Lookup Support
    """

    def test_resolve_classifier_success(self) -> None:
        """Test successful classifier resolution."""
        action = AbstractAttributeAction()
        mock_classifier = MagicMock()
        mock_classifier.meta_class = "Class"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_element",
                return_value=mock_classifier,
            ):
                result = action._resolve_classifier("Sensors/TemperatureSensor")
                assert result == mock_classifier

    def test_resolve_attribute_success(self) -> None:
        """Test successful attribute resolution by name within classifier."""
        action = AbstractAttributeAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()
        mock_classifier.find_attribute.return_value = mock_attr

        result = action._resolve_attribute(mock_classifier, "threshold")
        assert result == mock_attr
        mock_classifier.find_attribute.assert_called_once_with("threshold")

    def test_resolve_attribute_not_found(self) -> None:
        """Test that missing attribute raises CliExecutionError."""
        action = AbstractAttributeAction()
        mock_classifier = MagicMock()
        mock_classifier.find_attribute.return_value = None

        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_attribute(mock_classifier, "missingAttr")

        assert "Attribute 'missingAttr' not found" in str(exc_info.value)

    def test_resolve_attribute_by_guid_success(self) -> None:
        """Test successful attribute lookup by GUID."""
        action = AbstractAttributeAction()
        mock_attr = MagicMock()
        mock_attr.meta_class = "Attribute"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_attr

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            result = action._resolve_attribute_by_guid("12345678-1234-1234-1234-123456789abc")
            assert result == mock_attr
            mock_project.find_element_by_guid.assert_called_once_with("12345678-1234-1234-1234-123456789abc")

    def test_resolve_attribute_by_guid_not_found(self) -> None:
        """Test GUID lookup fails when element is None."""
        action = AbstractAttributeAction()
        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = None

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            with pytest.raises(CliExecutionError) as exc_info:
                action._resolve_attribute_by_guid("12345678-1234-1234-1234-123456789abc")

            assert "No element found with GUID" in str(exc_info.value)

    def test_resolve_attribute_by_guid_wrong_type(self) -> None:
        """Test GUID lookup fails for non-attribute element."""
        action = AbstractAttributeAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_class

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            with pytest.raises(CliExecutionError) as exc_info:
                action._resolve_attribute_by_guid("12345678-1234-1234-1234-123456789abc")

            assert "does not resolve to an Attribute" in str(exc_info.value)
            assert "found Class" in str(exc_info.value)


class TestAttributeCreateAction:
    """Test AttributeCreateAction.

    SWR_ATTR_00001: Attribute Create Command
    SWR_ATTR_00007: External JSON File Support
    SWR_ATTR_00011: Type Resolution
    SWR_ATTR_00012: IsStatic Flag Support
    SWR_ATTR_00013: Bulk Creation Support
    """

    def _make_action_with_classifier(self) -> Tuple[Any, Any]:
        """Helper: build action and mock parent classifier."""
        from rhapsody_cli.actions.attribute import AttributeCreateAction

        action = AttributeCreateAction()
        mock_classifier = MagicMock()
        return action, mock_classifier

    def test_create_single_attribute_inline_json(self) -> None:
        """UTS_ATTR_00001: Test creating single attribute with inline JSON."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_attr = MagicMock()
        mock_classifier.add_attribute.return_value = mock_attr

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"threshold","description":"Temperature threshold"}'

            action.execute(args)

            mock_classifier.add_attribute.assert_called_once_with("threshold")
            assert mock_attr.description == "Temperature threshold"

    def test_create_bulk_attributes_from_file(self, tmp_path: Any) -> None:
        """UTS_ATTR_00002: Test creating multiple attributes from JSON file."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_attr = MagicMock()
        mock_classifier.add_attribute.return_value = mock_attr

        json_file = tmp_path / "attributes.json"
        json_file.write_text('[{"name":"threshold"},{"name":"sampleRate"}]', encoding="utf-8")

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_classifier.add_attribute.call_count == 2

    def test_create_with_isstatic_flag(self) -> None:
        """UTS_ATTR_00003: Test isStatic set via setIsStatic(1/0)."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_attr = MagicMock()
        mock_classifier.add_attribute.return_value = mock_attr

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"X","isStatic":true}'

            action.execute(args)

            assert mock_attr.is_static is True

    def test_create_with_type_resolution(self) -> None:
        """UTS_ATTR_00004: Test type resolved via findNestedClassifierRecursive."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_attr = MagicMock()
        mock_classifier.add_attribute.return_value = mock_attr
        mock_owner = MagicMock()
        mock_type = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = mock_type

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"threshold","type":"Temperature"}'

            action.execute(args)

            mock_owner.find_nested_classifier_recursive.assert_called_once_with("Temperature")
            mock_attr.set_type.assert_called_once_with(mock_type)

    def test_create_skips_unknown_attributes(self) -> None:
        """UTS_ATTR_00005: Test unknown attributes skipped with warning."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_attr = MagicMock()
        mock_classifier.add_attribute.return_value = mock_attr

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"X","unknown_field":"value"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)

    def test_create_missing_name_raises_error(self) -> None:
        """UTS_ATTR_00006: Test missing name raises CliExecutionError."""
        action, mock_classifier = self._make_action_with_classifier()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"description":"No name"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "'name' is required" in str(exc_info.value)


class TestAttributeDeleteAction:
    """Test AttributeDeleteAction.

    SWR_ATTR_00002: Attribute Delete Command
    SWR_ATTR_00010: GUID Lookup Support
    """

    def test_delete_attribute_by_path_and_name(self) -> None:
        """UTS_ATTR_00007: Test successful attribute deletion by path + name."""
        from rhapsody_cli.actions.attribute import AttributeDeleteAction

        action = AttributeDeleteAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None

                action.execute(args)

                mock_classifier.delete_attribute.assert_called_once_with(mock_attr)

    def test_delete_attribute_by_guid(self) -> None:
        """UTS_ATTR_00008: Test successful attribute deletion by GUID."""
        from rhapsody_cli.actions.attribute import AttributeDeleteAction

        action = AttributeDeleteAction()
        mock_attr = MagicMock()
        mock_attr.meta_class = "Attribute"
        mock_owner = MagicMock()
        mock_attr.owner = mock_owner

        with patch.object(action, "_resolve_attribute_by_guid", return_value=mock_attr):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"

            action.execute(args)

            mock_owner.delete_attribute.assert_called_once_with(mock_attr)

    def test_delete_attribute_guid_wrong_type(self) -> None:
        """UTS_ATTR_00009: Test that wrong type via --guid raises error."""
        from rhapsody_cli.actions.attribute import AttributeDeleteAction

        action = AttributeDeleteAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_class

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "does not resolve to an Attribute" in str(exc_info.value)
            assert "found Class" in str(exc_info.value)

    def test_delete_requires_path_name_or_guid(self) -> None:
        """UTS_ATTR_00010: Test that either --path + --name or --guid is required."""
        from rhapsody_cli.actions.attribute import AttributeDeleteAction

        action = AttributeDeleteAction()
        args = MagicMock()
        args.path = None
        args.name = None
        args.guid = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path + --name or --guid must be specified" in str(exc_info.value)


class TestAttributeViewAction:
    """Test AttributeViewAction.

    SWR_ATTR_00003: Attribute View Command
    SWR_ATTR_00008: Multi-Format Output
    SWR_ATTR_00010: GUID Lookup Support
    """

    def _make_mock_attribute(self) -> MagicMock:
        """Helper: build a fully-populated mock attribute."""
        mock_attr = MagicMock()
        mock_attr.meta_class = "Attribute"
        mock_attr.name = "threshold"
        mock_attr.guid = "12345678-1234-1234-1234-123456789abc"
        mock_attr.description = "Temperature threshold"
        mock_attr.default_value = "25.0"
        mock_attr.multiplicity = "1"
        mock_attr.is_static = True
        mock_attr.visibility = "private"
        mock_attr.declaration = "float threshold = 25.0;"
        mock_attr.get_full_path_name.return_value = "Sensors/TemperatureSensor/threshold"

        mock_type = MagicMock()
        mock_type.name = "Temperature"
        mock_attr.type = mock_type
        mock_attr.get_type.assert_not_called()

        return mock_attr

    def test_view_table_output(self, capsys: Any) -> None:
        """UTS_ATTR_00011: Test table format output."""
        from rhapsody_cli.actions.attribute import AttributeViewAction

        action = AttributeViewAction()
        mock_attr = self._make_mock_attribute()

        with patch.object(action, "_resolve_classifier", return_value=MagicMock()):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.format = "table"
                args.output = None

                action.execute(args)

                captured = capsys.readouterr()
                assert "threshold" in captured.out
                assert "Property" in captured.out
                assert "Temperature" in captured.out

    def test_view_json_output_to_file(self, tmp_path: Any) -> None:
        """UTS_ATTR_00012: Test JSON output to file."""
        import json as json_module

        from rhapsody_cli.actions.attribute import AttributeViewAction

        action = AttributeViewAction()
        mock_attr = self._make_mock_attribute()

        with patch.object(action, "_resolve_classifier", return_value=MagicMock()):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                output_file = tmp_path / "attr.json"
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.format = "json"
                args.output = str(output_file)

                action.execute(args)

                data = json_module.loads(output_file.read_text())
                assert data["name"] == "threshold"
                assert data["guid"] == "12345678-1234-1234-1234-123456789abc"
                assert data["isStatic"] == 1  # bool True normalized to int
                assert data["type"] == "Temperature"
                assert data["visibility"] == "private"
                assert data["defaultValue"] == "25.0"
                assert data["multiplicity"] == "1"
                assert data["declaration"] == "float threshold = 25.0;"
                assert data["description"] == "Temperature threshold"
                assert data["metaClass"] == "Attribute"
                assert data["fullPath"] == "Sensors/TemperatureSensor/threshold"

    def test_view_csv_output(self, capsys: Any) -> None:
        """UTS_ATTR_00013: Test CSV format output."""
        from rhapsody_cli.actions.attribute import AttributeViewAction

        action = AttributeViewAction()
        mock_attr = self._make_mock_attribute()

        with patch.object(action, "_resolve_classifier", return_value=MagicMock()):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.format = "csv"
                args.output = None

                action.execute(args)

                captured = capsys.readouterr()
                lines = captured.out.strip().split("\n")
                assert len(lines) == 2
                assert "Name,GUID" in lines[0]
                assert "threshold" in lines[1]

    def test_view_by_guid(self, capsys: Any) -> None:
        """UTS_ATTR_00014: Test viewing attribute by GUID."""
        from rhapsody_cli.actions.attribute import AttributeViewAction

        action = AttributeViewAction()
        mock_attr = self._make_mock_attribute()

        with patch.object(action, "_resolve_attribute_by_guid", return_value=mock_attr):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "threshold" in captured.out


class TestAttributeListAction:
    """Test AttributeListAction.

    SWR_ATTR_00004: Attribute List Command
    SWR_ATTR_00008: Multi-Format Output
    """

    def test_list_attributes(self, capsys: Any) -> None:
        """UTS_ATTR_00015: Test listing attributes on a classifier."""
        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        mock_classifier = MagicMock()
        attr1 = MagicMock()
        attr1.name = "threshold"
        attr2 = MagicMock()
        attr2.name = "sampleRate"
        mock_classifier.attributes = [attr1, attr2]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "threshold" in captured.out
            assert "sampleRate" in captured.out

    def test_list_empty(self, capsys: Any) -> None:
        """UTS_ATTR_00016: Test listing classifier with no attributes."""
        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        mock_classifier = MagicMock()
        mock_classifier.attributes = []

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "table"
            args.output = None

            action.execute(args)

            capsys.readouterr()  # Should produce empty table (no data)

    def test_list_json_output(self, capsys: Any) -> None:
        """UTS_ATTR_00017: Test JSON output format."""
        import json as json_module

        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        mock_classifier = MagicMock()
        attr1 = MagicMock()
        attr1.name = "threshold"
        attr2 = MagicMock()
        attr2.name = "sampleRate"
        mock_classifier.attributes = [attr1, attr2]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "json"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            data = json_module.loads(captured.out)
            assert data == ["threshold", "sampleRate"]


class TestAttributeUpdateAction:
    """Test AttributeUpdateAction.

    SWR_ATTR_00005: Attribute Update Command
    SWR_ATTR_00010: GUID Lookup Support
    """

    def test_update_attribute_by_path_and_name(self) -> None:
        """UTS_ATTR_00018: Test updating attribute via --path + --name."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"defaultValue":"42.0"}'

                action.execute(args)

                assert mock_attr.default_value == "42.0"

    def test_update_attribute_by_guid(self) -> None:
        """UTS_ATTR_00019: Test updating attribute via --guid with type validation."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_attr = MagicMock()
        mock_attr.meta_class = "Attribute"

        with patch.object(action, "_resolve_attribute_by_guid", return_value=mock_attr):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.input = None
            args.attributes = '{"visibility":"public"}'

            action.execute(args)

            assert mock_attr.visibility == "public"

    def test_update_partial_update(self) -> None:
        """UTS_ATTR_00020: Test that partial update only modifies specified fields."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()
        mock_attr.default_value = "unchanged"

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"isStatic":true}'

                action.execute(args)

                assert mock_attr.is_static is True
                assert mock_attr.default_value == "unchanged"
                mock_attr.set_name.assert_not_called()

    def test_update_skips_unknown_fields(self) -> None:
        """UTS_ATTR_00021: Test that unknown fields are skipped with warning."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"defaultValue":"new default","unknown_field":"value"}'

                with patch.object(action.logger, "warning") as mock_warning:
                    action.execute(args)

                    assert mock_attr.default_value == "new default"
                    mock_warning.assert_called()
                    assert "unknown_field" in str(mock_warning.call_args)

    def test_update_rejects_both_selector_and_guid(self) -> None:
        """Specifying --path + --name together with --guid raises."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        args = MagicMock()
        args.path = "Sensors/TemperatureSensor"
        args.name = "threshold"
        args.guid = "12345678-1234-1234-1234-123456789abc"
        args.input = None
        args.attributes = '{"visibility":"public"}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Only one of --path + --name or --guid" in str(exc_info.value)

    def test_update_requires_selector(self) -> None:
        """Neither --path + --name nor --guid raises."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        args = MagicMock()
        args.path = None
        args.name = None
        args.guid = None
        args.input = None
        args.attributes = '{"visibility":"public"}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path + --name or --guid" in str(exc_info.value)

    def test_update_requires_input_data(self) -> None:
        """Neither --input nor inline attributes raises."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

                assert "Either --input or attributes argument" in str(exc_info.value)

    def test_update_name_multiplicity_declaration_and_description(self) -> None:
        """The scalar attribute fields are each applied."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"name":"limit","multiplicity":"1","declaration":"int limit;","description":"the limit"}'

                action.execute(args)

                assert mock_attr.name == "limit"
                assert mock_attr.multiplicity == "1"
                mock_attr.set_declaration.assert_called_once_with("int limit;")
                assert mock_attr.description == "the limit"

    def test_update_type_resolution_applies_target(self) -> None:
        """A resolvable 'type' name is looked up on the owner and set."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()
        mock_owner = MagicMock()
        mock_type = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = mock_type

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"type":"Temperature"}'

                action.execute(args)

                mock_owner.find_nested_classifier_recursive.assert_called_once_with("Temperature")
                mock_attr.set_type.assert_called_once_with(mock_type)

    def test_update_type_not_found_raises(self) -> None:
        """An unresolvable 'type' name raises a user-facing error."""
        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        mock_classifier = MagicMock()
        mock_attr = MagicMock()
        mock_owner = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = None

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_attribute", return_value=mock_attr):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "threshold"
                args.guid = None
                args.input = None
                args.attributes = '{"type":"Missing"}'

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

                assert "Type 'Missing' not found" in str(exc_info.value)

    def test_update_registration(self) -> None:
        """The update subcommand registers with path, --name, --guid, and data options."""
        import argparse

        from rhapsody_cli.actions.attribute import AttributeUpdateAction

        action = AttributeUpdateAction()
        assert action.command_id == "update"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["update", "--path", "Sensors/TemperatureSensor", "--name", "threshold"])
        assert args.path == "Sensors/TemperatureSensor"
        assert args.name == "threshold"
        assert args.guid is None

    def test_list_writes_output_file(self, tmp_path: Any) -> None:
        """The --output option writes the rendered table to the file."""
        import argparse

        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"
        item = MagicMock()
        item.name = "First"
        mock_parent.attributes = [item]

        output_file = tmp_path / "out.txt"

        with patch.object(action, "_resolve_classifier", return_value=mock_parent):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "table"
            args.output = str(output_file)

            action.execute(args)

        content = output_file.read_text(encoding="utf-8")
        assert "First" in content

    def test_list_wraps_unexpected_errors(self) -> None:
        """A collection error is wrapped into a CliExecutionError."""
        import argparse

        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"

        with patch.object(action, "_collect_attribute_names", side_effect=RuntimeError("com exploded")):
            with patch.object(action, "_resolve_classifier", return_value=mock_parent):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

        assert "com exploded" in str(exc_info.value)
        assert str(exc_info.value).startswith("Error:")

    def test_list_registration(self) -> None:
        """The list subcommand registers with a required path and an optional --output."""
        import argparse

        from rhapsody_cli.actions.attribute import AttributeListAction

        action = AttributeListAction()
        assert action.command_id == "list"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["list", "--path", "Sensors/TemperatureSensor"])
        assert args.path == "Sensors/TemperatureSensor"
        assert args.output is None

def test_view_attribute_rejects_both_selector_and_guid() -> None:
    """Specifying --path + --name together with --guid raises."""
    from rhapsody_cli.actions.attribute import AttributeViewAction

    action = AttributeViewAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.name = "attribute"
    args.guid = "12345678-1234-1234-1234-123456789abc"
    args.format = "table"
    args.output = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --path + --name or --guid" in str(exc_info.value)


def test_view_attribute_requires_selector() -> None:
    """Neither --path + --name nor --guid raises."""
    from rhapsody_cli.actions.attribute import AttributeViewAction

    action = AttributeViewAction()
    args = MagicMock()
    args.path = None
    args.name = None
    args.guid = None
    args.format = "table"
    args.output = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --path + --name or --guid" in str(exc_info.value)


def test_view_attribute_wraps_unexpected_errors() -> None:
    """A collection failure is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.attribute import AttributeViewAction

    action = AttributeViewAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_attribute", return_value=mock_element):
            with patch.object(action, "_collect_attribute_data", side_effect=RuntimeError("com exploded")):
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.name = "attribute"
                args.guid = None
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_view_attribute_reraises_cli_errors_unchanged() -> None:
    """A CliExecutionError from collection propagates without the generic wrapper."""
    from rhapsody_cli.actions.attribute import AttributeViewAction

    action = AttributeViewAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_attribute", return_value=mock_element):
            with patch.object(action, "_collect_attribute_data", side_effect=CliExecutionError("upstream problem")):
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.name = "attribute"
                args.guid = None
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

    assert str(exc_info.value) == "upstream problem"


def test_delete_attribute_rejects_both_selector_and_guid() -> None:
    """Specifying --path + --name together with --guid raises."""
    from rhapsody_cli.actions.attribute import AttributeDeleteAction

    action = AttributeDeleteAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.name = "attribute"
    args.guid = "12345678-1234-1234-1234-123456789abc"

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --path + --name or --guid" in str(exc_info.value)


def test_delete_attribute_wraps_deletion_failures() -> None:
    """A failing delete call is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.attribute import AttributeDeleteAction

    action = AttributeDeleteAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()
    mock_classifier.delete_attribute.side_effect = RuntimeError("com exploded")

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_attribute", return_value=mock_element):
            args = MagicMock()
            args.path = "Sensors/Temp"
            args.name = "attribute"
            args.guid = None
            args.dry_run = False
            args.yes = True

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_delete_attribute_registration() -> None:
    """The delete subcommand registers --path, --guid, --name, --dry-run, and --yes."""
    import argparse

    from rhapsody_cli.actions.attribute import AttributeDeleteAction

    action = AttributeDeleteAction()
    assert action.command_id == "delete"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["delete", "--path", "Sensors/Temp", "--name", "threshold", "--yes"])
    assert args.path == "Sensors/Temp"
    assert args.name == "threshold"
    assert args.yes is True
    assert args.dry_run is False

def test_create_attribute_registration() -> None:
    """The create subcommand registers its path, --input, and inline attributes."""
    import argparse

    from rhapsody_cli.actions.attribute import AttributeCreateAction

    action = AttributeCreateAction()
    assert action.command_id == "create"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["create", "--path", "Sensors/Temp", "--input", "items.json"])
    assert args.path == "Sensors/Temp"
    assert args.input == "items.json"
    assert args.attributes is None


def test_create_attribute_requires_input_data() -> None:
    """Neither --input nor inline attributes raises."""
    from rhapsody_cli.actions.attribute import AttributeCreateAction

    action = AttributeCreateAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.input = None
    args.attributes = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --input or attributes argument" in str(exc_info.value)


def test_create_attribute_bulk_partial_failure_reports_errors() -> None:
    """One failing item in a bulk payload lands in the errors list."""
    from rhapsody_cli.actions.attribute import AttributeCreateAction

    action = AttributeCreateAction()
    mock_classifier = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_create_single_attribute", side_effect=["first", RuntimeError("com exploded")]):
            with patch.object(action, "emit_result") as mock_emit:
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.input = None
                args.attributes = '[{"name":"a"},{"name":"b"}]'

                action.execute(args)

    message = mock_emit.call_args.args[0]
    assert message == "Created 1/2 attributes with 1 error(s)"
    assert mock_emit.call_args.args[1]["errors"] == ["b"]


def test_create_attribute_bulk_all_failures_raise() -> None:
    """A payload where every item fails raises an aggregate error."""
    from rhapsody_cli.actions.attribute import AttributeCreateAction

    action = AttributeCreateAction()
    mock_classifier = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_create_single_attribute", side_effect=RuntimeError("com exploded")):
            args = MagicMock()
            args.path = "Sensors/Temp"
            args.input = None
            args.attributes = '[{"name":"a"},{"name":"b"}]'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "Created 0/2 attributes; all failed" in str(exc_info.value)


def test_create_attribute_applies_scalar_fields() -> None:
    """The scalar attribute fields are applied to the created element."""
    from rhapsody_cli.actions.attribute import AttributeCreateAction

    action = AttributeCreateAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()
    mock_classifier.add_attribute.return_value = mock_element

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        args = MagicMock()
        args.path = "Sensors/Temp"
        args.input = None
        args.attributes = '{"name":"t","defaultValue":"42.0","multiplicity":"1","visibility":"public","declaration":"int t;","description":"temp"}'

        action.execute(args)

    assert mock_element.default_value == '42.0'
    assert mock_element.multiplicity == '1'
    assert mock_element.visibility == 'public'
    assert mock_element.description == 'temp'
    mock_element.set_declaration.assert_called_once_with('int t;')


def test_view_attribute_registration() -> None:
    """The view subcommand registers --path, --guid, --name, and --output."""
    import argparse

    from rhapsody_cli.actions.attribute import AttributeViewAction

    action = AttributeViewAction()
    assert action.command_id == "view"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["view", "--path", "Sensors/Temp", "--name", "threshold", "--output", "out.txt"])
    assert args.path == "Sensors/Temp"
    assert args.name == "threshold"
    assert args.output == "out.txt"
