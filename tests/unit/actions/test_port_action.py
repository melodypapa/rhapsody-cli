"""Tests for port actions."""

from typing import Any, Tuple
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.abstract_action import ElementManagementAction
from rhapsody_cli.exceptions import CliExecutionError


class TestAbstractPortAction:
    """Test AbstractPortAction base class.

    SWR_PORT_00006: Path and Name Validation
    SWR_PORT_00009: Error Handling and Logging
    SWR_PORT_00010: GUID Lookup Support
    """

    def test_resolve_classifier_success(self) -> None:
        """Test successful classifier resolution."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_classifier = MagicMock()
        mock_classifier.meta_class = "Class"

        with patch.object(ElementManagementAction, "_get_active_root", return_value=MagicMock()):
            with patch(
                "rhapsody_cli.actions.abstract_action.PathResolver.resolve_element",
                return_value=mock_classifier,
            ):
                result = action._resolve_classifier("Sensors/TemperatureSensor")
                assert result == mock_classifier

    def test_resolve_port_success(self) -> None:
        """Test successful port resolution by iterating getPorts() and matching name."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_classifier = MagicMock()

        # Create mock ports
        port1 = MagicMock()
        port1.name = "inputPort"
        port2 = MagicMock()
        port2.name = "outputPort"
        mock_classifier.ports = [port1, port2]

        result = action._resolve_port(mock_classifier, "outputPort")
        assert result == port2

    def test_resolve_port_not_found(self) -> None:
        """Test that missing port raises CliExecutionError."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_classifier = MagicMock()

        # Create mock ports without matching name
        port1 = MagicMock()
        port1.name = "inputPort"
        mock_classifier.ports = [port1]

        with pytest.raises(CliExecutionError) as exc_info:
            action._resolve_port(mock_classifier, "missingPort")

        assert "Port 'missingPort' not found" in str(exc_info.value)

    def test_resolve_port_by_guid_success(self) -> None:
        """Test successful port lookup by GUID."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_port = MagicMock()
        mock_port.meta_class = "Port"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_port

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            result = action._resolve_port_by_guid("12345678-1234-1234-1234-123456789abc")
            assert result == mock_port
            mock_project.find_element_by_guid.assert_called_once_with("12345678-1234-1234-1234-123456789abc")

    def test_resolve_port_by_guid_not_found(self) -> None:
        """Test GUID lookup fails when element is None."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = None

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            with pytest.raises(CliExecutionError) as exc_info:
                action._resolve_port_by_guid("12345678-1234-1234-1234-123456789abc")

            assert "No element found with GUID" in str(exc_info.value)

    def test_resolve_port_by_guid_wrong_type(self) -> None:
        """Test GUID lookup fails for non-Port element."""
        from rhapsody_cli.actions.port import AbstractPortAction

        action = AbstractPortAction()
        mock_class = MagicMock()
        mock_class.meta_class = "Class"

        mock_project = MagicMock()
        mock_project.find_element_by_guid.return_value = mock_class

        with patch.object(ElementManagementAction, "_get_active_project", return_value=mock_project):
            with pytest.raises(CliExecutionError) as exc_info:
                action._resolve_port_by_guid("12345678-1234-1234-1234-123456789abc")

            assert "does not resolve to a Port" in str(exc_info.value)
            assert "found Class" in str(exc_info.value)


class TestPortCreateAction:
    """Test PortCreateAction.

    SWR_PORT_00001: Port Create Command
    SWR_PORT_00007: External JSON File Support
    SWR_PORT_00011: PortContract Resolution
    SWR_PORT_00012: IsBehavioral and IsReversed Support
    SWR_PORT_00013: Bulk Creation Support
    """

    def _make_action_with_classifier(self) -> Tuple[Any, Any]:
        """Helper: build action and mock parent classifier."""
        from rhapsody_cli.actions.port import PortCreateAction

        action = PortCreateAction()
        mock_classifier = MagicMock()
        return action, mock_classifier

    def test_create_single_port_inline_json(self) -> None:
        """UTS_PORT_00001: Test creating single port with inline JSON."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_port = MagicMock()
        mock_classifier.add_new_aggr.return_value = mock_port

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"clientPort","description":"Client interface"}'

            action.execute(args)

            mock_classifier.add_new_aggr.assert_called_once_with("Port", "clientPort")
            assert mock_port.description == "Client interface"

    def test_create_bulk_ports_from_file(self, tmp_path: Any) -> None:
        """UTS_PORT_00002: Test creating multiple ports from JSON file."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_port = MagicMock()
        mock_classifier.add_new_aggr.return_value = mock_port

        json_file = tmp_path / "ports.json"
        json_file.write_text('[{"name":"inputPort"},{"name":"outputPort"}]', encoding="utf-8")

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = str(json_file)
            args.attributes = None

            action.execute(args)

            assert mock_classifier.add_new_aggr.call_count == 2

    def test_create_with_boolean_flags(self) -> None:
        """UTS_PORT_00003: Test isBehavioral/isReversed set via setIsX(0/1)."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_port = MagicMock()
        mock_classifier.add_new_aggr.return_value = mock_port

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"clientPort","isBehavioral":1,"isReversed":0}'

            action.execute(args)

            assert mock_port.is_behavioral == 1
            assert mock_port.is_reversed == 0

    def test_create_with_port_contract(self) -> None:
        """UTS_PORT_00004: Test portContract resolved via findNestedClassifierRecursive."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_port = MagicMock()
        mock_classifier.add_new_aggr.return_value = mock_port
        mock_owner = MagicMock()
        mock_contract = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = mock_contract

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"clientPort","portContract":"IClient"}'

            action.execute(args)

            mock_owner.find_nested_classifier_recursive.assert_called_once_with("IClient")
            assert mock_port.port_contract is mock_contract

    def test_create_skips_unknown_attributes(self) -> None:
        """UTS_PORT_00005: Test unknown attributes skipped with warning."""
        action, mock_classifier = self._make_action_with_classifier()
        mock_port = MagicMock()
        mock_classifier.add_new_aggr.return_value = mock_port

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"name":"clientPort","unknown_field":"value"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                mock_warning.assert_called_once()
                assert "unknown_field" in str(mock_warning.call_args)

    def test_create_missing_name_raises_error(self) -> None:
        """UTS_PORT_00006: Test missing name raises CliExecutionError."""
        action, mock_classifier = self._make_action_with_classifier()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.input = None
            args.attributes = '{"description":"No name"}'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

            assert "'name' is required" in str(exc_info.value)


class TestPortDeleteAction:
    """Test PortDeleteAction.

    SWR_PORT_00002: Port Delete Command
    SWR_PORT_00010: GUID Lookup Support
    """

    def test_delete_port_by_path_and_name(self) -> None:
        """UTS_PORT_00007: Test successful port deletion by path + name using deleteFromProject."""
        from rhapsody_cli.actions.port import PortDeleteAction

        action = PortDeleteAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()

        # Setup getPorts to return the mock port
        mock_port.name = "clientPort"
        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None

            action.execute(args)

            mock_port.delete_from_project.assert_called_once()

    def test_delete_port_by_guid(self) -> None:
        """UTS_PORT_00008: Test successful port deletion by GUID."""
        from rhapsody_cli.actions.port import PortDeleteAction

        action = PortDeleteAction()
        mock_port = MagicMock()
        mock_port.meta_class = "Port"

        with patch.object(action, "_resolve_port_by_guid", return_value=mock_port):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"

            action.execute(args)

            mock_port.delete_from_project.assert_called_once()

    def test_delete_port_guid_wrong_type(self) -> None:
        """UTS_PORT_00009: Test that wrong type via --guid raises error."""
        from rhapsody_cli.actions.port import PortDeleteAction

        action = PortDeleteAction()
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

            assert "does not resolve to a Port" in str(exc_info.value)
            assert "found Class" in str(exc_info.value)

    def test_delete_requires_path_name_or_guid(self) -> None:
        """UTS_PORT_00010: Test that either --path + --name or --guid is required."""
        from rhapsody_cli.actions.port import PortDeleteAction

        action = PortDeleteAction()
        args = MagicMock()
        args.path = None
        args.name = None
        args.guid = None

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path + --name or --guid must be specified" in str(exc_info.value)


class TestPortViewAction:
    """Test PortViewAction.

    SWR_PORT_00003: Port View Command
    SWR_PORT_00008: Multi-Format Output
    SWR_PORT_00010: GUID Lookup Support
    """

    def _make_mock_port(self) -> MagicMock:
        """Helper: build a fully-populated mock port with 8 fields."""
        mock_port = MagicMock()
        mock_port.meta_class = "Port"
        mock_port.name = "clientPort"
        mock_port.guid = "12345678-1234-1234-1234-123456789abc"
        mock_port.description = "Client interface port"
        mock_port.is_behavioral = 1
        mock_port.is_reversed = 0
        mock_port.get_full_path_name.return_value = "Sensors/TemperatureSensor/clientPort"

        mock_contract = MagicMock()
        mock_contract.name = "IClient"
        mock_port.port_contract = mock_contract

        return mock_port

    def test_view_table_output(self, capsys: Any) -> None:
        """UTS_PORT_00011: Test table format output with 8 fields."""
        from rhapsody_cli.actions.port import PortViewAction

        action = PortViewAction()
        mock_port = self._make_mock_port()
        mock_classifier = MagicMock()

        mock_port.name = "clientPort"
        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "clientPort" in captured.out
            assert "Property" in captured.out
            assert "IClient" in captured.out

    def test_view_json_output_to_file(self, tmp_path: Any) -> None:
        """UTS_PORT_00012: Test JSON output to file with 8 keys."""
        import json as json_module

        from rhapsody_cli.actions.port import PortViewAction

        action = PortViewAction()
        mock_port = self._make_mock_port()
        mock_classifier = MagicMock()

        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            output_file = tmp_path / "port.json"
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.format = "json"
            args.output = str(output_file)

            action.execute(args)

            data = json_module.loads(output_file.read_text())
            assert data["name"] == "clientPort"
            assert data["guid"] == "12345678-1234-1234-1234-123456789abc"
            assert data["isBehavioral"] == 1
            assert data["isReversed"] == 0
            assert data["portContract"] == "IClient"
            assert data["description"] == "Client interface port"
            assert data["metaClass"] == "Port"
            assert data["fullPath"] == "Sensors/TemperatureSensor/clientPort"

    def test_view_csv_output(self, capsys: Any) -> None:
        """UTS_PORT_00013: Test CSV format output with 8 columns."""
        from rhapsody_cli.actions.port import PortViewAction

        action = PortViewAction()
        mock_port = self._make_mock_port()
        mock_classifier = MagicMock()

        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.format = "csv"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            lines = captured.out.strip().split("\n")
            assert len(lines) == 2
            assert "Name,GUID" in lines[0]
            assert "clientPort" in lines[1]

    def test_view_by_guid(self, capsys: Any) -> None:
        """UTS_PORT_00014: Test viewing port by GUID."""
        from rhapsody_cli.actions.port import PortViewAction

        action = PortViewAction()
        mock_port = self._make_mock_port()

        with patch.object(action, "_resolve_port_by_guid", return_value=mock_port):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "clientPort" in captured.out


class TestPortListAction:
    """Test PortListAction.

    SWR_PORT_00004: Port List Command
    SWR_PORT_00008: Multi-Format Output
    """

    def test_list_ports(self, capsys: Any) -> None:
        """UTS_PORT_00015: Test listing ports on a classifier."""
        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        mock_classifier = MagicMock()
        port1 = MagicMock()
        port1.name = "inputPort"
        port2 = MagicMock()
        port2.name = "outputPort"
        mock_classifier.ports = [port1, port2]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "table"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            assert "inputPort" in captured.out
            assert "outputPort" in captured.out

    def test_list_empty(self, capsys: Any) -> None:
        """UTS_PORT_00016: Test listing classifier with no ports."""
        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        mock_classifier = MagicMock()
        mock_classifier.ports = []

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "table"
            args.output = None

            action.execute(args)

            capsys.readouterr()  # Should produce empty table (no data)

    def test_list_json_output(self, capsys: Any) -> None:
        """UTS_PORT_00017: Test JSON output format."""
        import json as json_module

        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        mock_classifier = MagicMock()
        port1 = MagicMock()
        port1.name = "inputPort"
        port2 = MagicMock()
        port2.name = "outputPort"
        mock_classifier.ports = [port1, port2]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.format = "json"
            args.output = None

            action.execute(args)

            captured = capsys.readouterr()
            data = json_module.loads(captured.out)
            assert data == ["inputPort", "outputPort"]


class TestPortUpdateAction:
    """Test PortUpdateAction.

    SWR_PORT_00005: Port Update Command
    SWR_PORT_00010: GUID Lookup Support
    """

    def test_update_port_by_path_and_name(self) -> None:
        """UTS_PORT_00018: Test updating port via --path + --name."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()
        mock_port.name = "clientPort"
        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.input = None
            args.attributes = '{"isBehavioral":1}'

            action.execute(args)

            assert mock_port.is_behavioral == 1

    def test_update_port_by_guid(self) -> None:
        """UTS_PORT_00019: Test updating port via --guid with type validation."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_port = MagicMock()
        mock_port.meta_class = "Port"

        with patch.object(action, "_resolve_port_by_guid", return_value=mock_port):
            args = MagicMock()
            args.path = None
            args.name = None
            args.guid = "12345678-1234-1234-1234-123456789abc"
            args.input = None
            args.attributes = '{"isReversed":1}'

            action.execute(args)

            assert mock_port.is_reversed == 1

    def test_update_partial_update(self) -> None:
        """UTS_PORT_00020: Test that partial update only modifies specified fields."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()
        mock_port.name = "clientPort"
        mock_port.is_reversed = 0
        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.input = None
            args.attributes = '{"isBehavioral":1}'

            action.execute(args)

            assert mock_port.is_behavioral == 1
            assert mock_port.is_reversed == 0
            assert mock_port.name == "clientPort"

    def test_update_skips_unknown_fields(self) -> None:
        """UTS_PORT_00021: Test that unknown fields are skipped with warning."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()
        mock_port.name = "clientPort"
        mock_classifier.ports = [mock_port]

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            args = MagicMock()
            args.path = "Sensors/TemperatureSensor"
            args.name = "clientPort"
            args.guid = None
            args.input = None
            args.attributes = '{"isBehavioral":1,"unknown_field":"value"}'

            with patch.object(action.logger, "warning") as mock_warning:
                action.execute(args)

                assert mock_port.is_behavioral == 1
                mock_warning.assert_called()
                assert "unknown_field" in str(mock_warning.call_args)

    def test_update_rejects_both_selector_and_guid(self) -> None:
        """Specifying --path + --name together with --guid raises."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        args = MagicMock()
        args.path = "Sensors/TemperatureSensor"
        args.name = "bus"
        args.guid = "12345678-1234-1234-1234-123456789abc"
        args.input = None
        args.attributes = '{"isBehavioral":true}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Only one of --path + --name or --guid" in str(exc_info.value)

    def test_update_requires_selector(self) -> None:
        """Neither --path + --name nor --guid raises."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        args = MagicMock()
        args.path = None
        args.name = None
        args.guid = None
        args.input = None
        args.attributes = '{"isBehavioral":true}'

        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

        assert "Either --path + --name or --guid" in str(exc_info.value)

    def test_update_requires_input_data(self) -> None:
        """Neither --input nor inline attributes raises."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_port", return_value=mock_port):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "bus"
                args.guid = None
                args.input = None
                args.attributes = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

                assert "Either --input or attributes argument" in str(exc_info.value)

    def test_update_is_reversed_flag(self) -> None:
        """The isReversed flag is coerced to an int."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_port", return_value=mock_port):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "bus"
                args.guid = None
                args.input = None
                args.attributes = '{"isReversed":true}'

                action.execute(args)

                assert mock_port.is_reversed == 1

    def test_update_port_contract_resolution_applies_target(self) -> None:
        """A resolvable portContract name is looked up on the owner and set."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()
        mock_owner = MagicMock()
        mock_contract = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = mock_contract

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_port", return_value=mock_port):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "bus"
                args.guid = None
                args.input = None
                args.attributes = '{"portContract":"IBus"}'

                action.execute(args)

                mock_owner.find_nested_classifier_recursive.assert_called_once_with("IBus")
                assert mock_port.port_contract is mock_contract

    def test_update_port_contract_not_found_raises(self) -> None:
        """An unresolvable portContract name raises a user-facing error."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()
        mock_owner = MagicMock()
        mock_classifier.owner = mock_owner
        mock_owner.find_nested_classifier_recursive.return_value = None

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_port", return_value=mock_port):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "bus"
                args.guid = None
                args.input = None
                args.attributes = '{"portContract":"Missing"}'

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

                assert "PortContract 'Missing' not found" in str(exc_info.value)

    def test_update_registration(self) -> None:
        """The update subcommand registers with path, --name, --guid, and data options."""
        import argparse

        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        assert action.command_id == "update"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["update", "--path", "Sensors/TemperatureSensor", "--name", "bus"])
        assert args.path == "Sensors/TemperatureSensor"
        assert args.name == "bus"
        assert args.guid is None

    def test_update_name_and_description(self) -> None:
        """The scalar port fields are applied."""
        from rhapsody_cli.actions.port import PortUpdateAction

        action = PortUpdateAction()
        mock_classifier = MagicMock()
        mock_port = MagicMock()

        with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
            with patch.object(action, "_resolve_port", return_value=mock_port):
                args = MagicMock()
                args.path = "Sensors/TemperatureSensor"
                args.name = "bus"
                args.guid = None
                args.input = None
                args.attributes = '{"name":"can_bus","description":"the CAN bus"}'

                action.execute(args)

                assert mock_port.name == "can_bus"
                assert mock_port.description == "the CAN bus"

    def test_list_writes_output_file(self, tmp_path: Any) -> None:
        """The --output option writes the rendered table to the file."""
        import argparse

        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"
        item = MagicMock()
        item.name = "First"
        mock_parent.ports = [item]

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

        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        mock_parent = MagicMock()
        mock_parent.meta_class = "Package"

        with patch.object(action, "_collect_port_names", side_effect=RuntimeError("com exploded")):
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

        from rhapsody_cli.actions.port import PortListAction

        action = PortListAction()
        assert action.command_id == "list"
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="subcommand")
        action.init_arguments(sub)
        args = parser.parse_args(["list", "--path", "Sensors/TemperatureSensor"])
        assert args.path == "Sensors/TemperatureSensor"
        assert args.output is None

def test_view_port_rejects_both_selector_and_guid() -> None:
    """Specifying --path + --name together with --guid raises."""
    from rhapsody_cli.actions.port import PortViewAction

    action = PortViewAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.name = "port"
    args.guid = "12345678-1234-1234-1234-123456789abc"
    args.format = "table"
    args.output = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --path + --name or --guid" in str(exc_info.value)


def test_view_port_requires_selector() -> None:
    """Neither --path + --name nor --guid raises."""
    from rhapsody_cli.actions.port import PortViewAction

    action = PortViewAction()
    args = MagicMock()
    args.path = None
    args.name = None
    args.guid = None
    args.format = "table"
    args.output = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --path + --name or --guid" in str(exc_info.value)


def test_view_port_wraps_unexpected_errors() -> None:
    """A collection failure is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.port import PortViewAction

    action = PortViewAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_port", return_value=mock_element):
            with patch.object(action, "_collect_port_data", side_effect=RuntimeError("com exploded")):
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.name = "port"
                args.guid = None
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_view_port_reraises_cli_errors_unchanged() -> None:
    """A CliExecutionError from collection propagates without the generic wrapper."""
    from rhapsody_cli.actions.port import PortViewAction

    action = PortViewAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_port", return_value=mock_element):
            with patch.object(action, "_collect_port_data", side_effect=CliExecutionError("upstream problem")):
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.name = "port"
                args.guid = None
                args.format = "table"
                args.output = None

                with pytest.raises(CliExecutionError) as exc_info:
                    action.execute(args)

    assert str(exc_info.value) == "upstream problem"


def test_delete_port_rejects_both_selector_and_guid() -> None:
    """Specifying --path + --name together with --guid raises."""
    from rhapsody_cli.actions.port import PortDeleteAction

    action = PortDeleteAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.name = "port"
    args.guid = "12345678-1234-1234-1234-123456789abc"

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Only one of --path + --name or --guid" in str(exc_info.value)


def test_delete_port_wraps_deletion_failures() -> None:
    """A failing delete call is wrapped into a CliExecutionError."""
    from rhapsody_cli.actions.port import PortDeleteAction

    action = PortDeleteAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()
    mock_element.delete_from_project.side_effect = RuntimeError("com exploded")

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_resolve_port", return_value=mock_element):
            args = MagicMock()
            args.path = "Sensors/Temp"
            args.name = "port"
            args.guid = None
            args.dry_run = False
            args.yes = True

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "com exploded" in str(exc_info.value)


def test_delete_port_registration() -> None:
    """The delete subcommand registers --path, --guid, --name, --dry-run, and --yes."""
    import argparse

    from rhapsody_cli.actions.port import PortDeleteAction

    action = PortDeleteAction()
    assert action.command_id == "delete"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["delete", "--path", "Sensors/Temp", "--name", "bus", "--yes"])
    assert args.path == "Sensors/Temp"
    assert args.name == "bus"
    assert args.yes is True

def test_create_port_registration() -> None:
    """The create subcommand registers its path, --input, and inline attributes."""
    import argparse

    from rhapsody_cli.actions.port import PortCreateAction

    action = PortCreateAction()
    assert action.command_id == "create"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["create", "--path", "Sensors/Temp", "--input", "items.json"])
    assert args.path == "Sensors/Temp"
    assert args.input == "items.json"
    assert args.attributes is None


def test_create_port_requires_input_data() -> None:
    """Neither --input nor inline attributes raises."""
    from rhapsody_cli.actions.port import PortCreateAction

    action = PortCreateAction()
    args = MagicMock()
    args.path = "Sensors/Temp"
    args.input = None
    args.attributes = None

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "Either --input or attributes argument" in str(exc_info.value)


def test_create_port_bulk_partial_failure_reports_errors() -> None:
    """One failing item in a bulk payload lands in the errors list."""
    from rhapsody_cli.actions.port import PortCreateAction

    action = PortCreateAction()
    mock_classifier = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_create_single_port", side_effect=["first", RuntimeError("com exploded")]):
            with patch.object(action, "emit_result") as mock_emit:
                args = MagicMock()
                args.path = "Sensors/Temp"
                args.input = None
                args.attributes = '[{"name":"a"},{"name":"b"}]'

                action.execute(args)

    message = mock_emit.call_args.args[0]
    assert message == "Created 1/2 ports with 1 error(s)"
    assert mock_emit.call_args.args[1]["errors"] == ["b"]


def test_create_port_bulk_all_failures_raise() -> None:
    """A payload where every item fails raises an aggregate error."""
    from rhapsody_cli.actions.port import PortCreateAction

    action = PortCreateAction()
    mock_classifier = MagicMock()

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        with patch.object(action, "_create_single_port", side_effect=RuntimeError("com exploded")):
            args = MagicMock()
            args.path = "Sensors/Temp"
            args.input = None
            args.attributes = '[{"name":"a"},{"name":"b"}]'

            with pytest.raises(CliExecutionError) as exc_info:
                action.execute(args)

    assert "Created 0/2 ports; all failed" in str(exc_info.value)


def test_create_port_applies_scalar_fields() -> None:
    """The scalar attribute fields are applied to the created element."""
    from rhapsody_cli.actions.port import PortCreateAction

    action = PortCreateAction()
    mock_classifier = MagicMock()
    mock_element = MagicMock()
    mock_classifier.add_new_aggr.return_value = mock_element

    with patch.object(action, "_resolve_classifier", return_value=mock_classifier):
        args = MagicMock()
        args.path = "Sensors/Temp"
        args.input = None
        args.attributes = '{"name":"bus","description":"a port","isBehavioral":true}'

        action.execute(args)

    mock_classifier.add_new_aggr.assert_called_once_with("Port", "bus")
    assert mock_element.description == "a port"
    assert mock_element.is_behavioral == 1


def test_view_port_registration() -> None:
    """The view subcommand registers --path, --guid, --name, and --output."""
    import argparse

    from rhapsody_cli.actions.port import PortViewAction

    action = PortViewAction()
    assert action.command_id == "view"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    args = parser.parse_args(["view", "--path", "Sensors/Temp", "--name", "bus"])
    assert args.path == "Sensors/Temp"
    assert args.name == "bus"
    assert args.output is None
