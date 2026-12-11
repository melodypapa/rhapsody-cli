"""Tests for RhapsodyYaml file I/O.

UTS_XCH_00002: RhapsodyYaml.read happy path
UTS_XCH_00003: RhapsodyYaml.read missing file
UTS_XCH_00004: RhapsodyYaml.read invalid YAML
UTS_XCH_00005: RhapsodyYaml.read non-mapping top level
UTS_XCH_00006: RhapsodyYaml.write happy path
UTS_XCH_00007: RhapsodyYaml.write failure
UTS_XCH_00008: RhapsodyYaml round-trip
"""

import json
from pathlib import Path
from typing import Any

import pytest

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

SAMPLE = {
    "version": 2,
    "project": "Demo",
    "rhapsody-model": [{"type": "Package", "name": "Vehicles", "children": [{"type": "Class", "name": "Car"}]}],
}


class TestRhapsodyYamlRead:
    """UTS_XCH_00002-00005: RhapsodyYaml.read behavior."""

    def test_read_returns_parsed_dict(self, tmp_path: Any) -> None:
        """UTS_XCH_00002: read() returns the parsed YAML mapping."""
        yaml_file = tmp_path / "model.yaml"
        yaml_file.write_text("version: 1\nproject: MyProject\n", encoding="utf-8")

        result = RhapsodyYaml().read(str(yaml_file))

        assert result == {"version": 1, "project": "MyProject"}

    def test_read_missing_file_raises_cli_execution_error(self, tmp_path: Any) -> None:
        """UTS_XCH_00003: read() raises CliExecutionError for missing file."""
        missing = tmp_path / "nonexistent.yaml"

        with pytest.raises(CliExecutionError) as exc_info:
            RhapsodyYaml().read(str(missing))

        assert "not found" in str(exc_info.value).lower()

    def test_read_invalid_yaml_raises_cli_execution_error(self, tmp_path: Any) -> None:
        """UTS_XCH_00004: read() raises CliExecutionError for malformed YAML."""
        yaml_file = tmp_path / "bad.yaml"
        yaml_file.write_text("version: 1\n  bad: : : indent\n", encoding="utf-8")

        with pytest.raises(CliExecutionError) as exc_info:
            RhapsodyYaml().read(str(yaml_file))

        assert "invalid yaml" in str(exc_info.value).lower()

    def test_read_non_mapping_top_level_raises_cli_execution_error(self, tmp_path: Any) -> None:
        """UTS_XCH_00005: read() raises CliExecutionError when top level is a list/scalar."""
        yaml_file = tmp_path / "list.yaml"
        yaml_file.write_text("- item1\n- item2\n", encoding="utf-8")

        with pytest.raises(CliExecutionError) as exc_info:
            RhapsodyYaml().read(str(yaml_file))

        assert "mapping" in str(exc_info.value).lower()


class TestRhapsodyYamlWrite:
    """UTS_XCH_00006-00007: RhapsodyYaml.write behavior."""

    def test_write_creates_file_with_yaml_content(self, tmp_path: Any) -> None:
        """UTS_XCH_00006: write() serializes dict to YAML file."""
        yaml_file = tmp_path / "out.yaml"
        data = {"version": 1, "project": "MyProject", "items": ["a", "b"]}

        RhapsodyYaml().write(str(yaml_file), data)

        assert yaml_file.exists()
        content = yaml_file.read_text(encoding="utf-8")
        assert "version: 1" in content
        assert "MyProject" in content

    def test_write_failure_raises_cli_execution_error(self, tmp_path: Any) -> None:
        """UTS_XCH_00007: write() raises CliExecutionError on OS error (e.g. directory missing)."""
        missing_dir = tmp_path / "nonexistent_dir" / "out.yaml"

        with pytest.raises(CliExecutionError) as exc_info:
            RhapsodyYaml().write(str(missing_dir), {"version": 1})

        assert "failed to write" in str(exc_info.value).lower()


class TestRhapsodyYamlRoundTrip:
    """UTS_XCH_00008: round-trip write -> read preserves data."""

    def test_round_trip_preserves_data(self, tmp_path: Any) -> None:
        """UTS_XCH_00008: data written then read back equals original."""
        yaml_file = tmp_path / "round.yaml"
        data = {
            "version": 1,
            "project": "MyProject",
            "rhapsody-model": [
                {"name": "Pkg1", "type": "Package", "children": []},
                {"name": "MyClass", "type": "Class"},
            ],
        }

        yaml_io = RhapsodyYaml()
        yaml_io.write(str(yaml_file), data)
        result = yaml_io.read(str(yaml_file))

        assert result == data


class TestAtomicWrite:
    """Task 10b: write serializes in memory then atomically replaces."""

    def test_write_failure_leaves_previous_file_intact(self, tmp_path: Path) -> None:
        from unittest.mock import patch

        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        target = tmp_path / "out.yaml"
        target.write_text("previous: content", encoding="utf-8")

        with patch("rhapsody_cli.exchange.yaml_utils.os.replace", side_effect=OSError("disk full")):
            with pytest.raises(CliExecutionError, match="Failed to write"):
                RhapsodyYaml().write(str(target), {"name": "new"})

        assert target.read_text() == "previous: content"

    def test_no_temp_file_left_behind(self, tmp_path: Path) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        target = tmp_path / "out.yaml"
        RhapsodyYaml().write(str(target), {"name": "new"})
        leftovers = [p.name for p in tmp_path.iterdir() if p.name.startswith("out.yaml")]
        assert leftovers == ["out.yaml"]  # no .tmp sibling remains


class TestStdinStdoutHelpers:
    """Task 11b: dumps/loads back the ``--file -`` pipe support."""

    def test_dumps_and_loads_round_trip(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        yaml_io = RhapsodyYaml()
        text = yaml_io.dumps({"version": 2, "rhapsody-model": []})

        assert yaml_io.loads(text) == {"version": 2, "rhapsody-model": []}

    def test_loads_rejects_non_mapping(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        with pytest.raises(CliExecutionError, match="Expected YAML mapping"):
            RhapsodyYaml().loads("- just\n- a list\n")

    def test_loads_rejects_invalid_yaml(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        with pytest.raises(CliExecutionError, match="Invalid YAML"):
            RhapsodyYaml().loads("bad: : : indent")


class TestNormalizeFormat:
    """UTS_XCH_00106: RhapsodyYaml.normalize_format validates the explicit --file-format value."""

    def test_valid_formats_pass_through(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        assert RhapsodyYaml.normalize_format("yaml") == "yaml"
        assert RhapsodyYaml.normalize_format("json") == "json"

    def test_anything_else_is_none(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        assert RhapsodyYaml.normalize_format(None) is None
        assert RhapsodyYaml.normalize_format("xml") is None
        assert RhapsodyYaml.normalize_format("") is None


class TestFormatForPath:
    """RhapsodyYaml.format_for_path selects JSON from the extension."""

    @pytest.mark.parametrize(
        ("filename", "expected"),
        [
            ("model.yaml", "yaml"),
            ("model.yml", "yaml"),
            ("model.json", "json"),
            ("model.JSON", "json"),
            ("model", "yaml"),
            ("model.rpyx", "yaml"),
        ],
    )
    def test_extension_selects_the_format(self, filename: str, expected: str) -> None:
        assert RhapsodyYaml.format_for_path(filename) == expected


class TestJsonDocuments:
    """JSON is selected by the extension or by an explicit document_format."""

    def test_json_round_trip(self, tmp_path: Path) -> None:
        path = tmp_path / "model.json"
        yaml_io = RhapsodyYaml()
        yaml_io.write(str(path), SAMPLE)

        assert json.loads(path.read_text(encoding="utf-8")) == SAMPLE
        assert yaml_io.read(str(path)) == SAMPLE

    def test_forced_format_overrides_extension(self, tmp_path: Path) -> None:
        path = tmp_path / "document.dat"
        yaml_io = RhapsodyYaml()
        yaml_io.write(str(path), SAMPLE, document_format="json")

        assert yaml_io.read(str(path), document_format="json") == SAMPLE

    def test_invalid_json_raises_cli_error(self, tmp_path: Path) -> None:
        path = tmp_path / "broken.json"
        path.write_text("{not json", encoding="utf-8")

        with pytest.raises(CliExecutionError, match="Invalid JSON"):
            RhapsodyYaml().read(str(path))

    def test_non_mapping_json_raises_cli_error(self, tmp_path: Path) -> None:
        path = tmp_path / "list.json"
        path.write_text("[1, 2]", encoding="utf-8")

        with pytest.raises(CliExecutionError, match="Expected JSON mapping"):
            RhapsodyYaml().read(str(path))


class TestRhapsodyYamlLineNumbers:
    """Source line numbers let validation errors point at the document line."""

    TEXT = """{
  "version": 3,
  "rhapsody-model": [
    {
      "name": "HAL",
      "type": "Package",
      "children": [
        {"name": "HAL", "type": "Class"},
        {"name": "HAL", "type": "Package"}
      ]
    }
  ]
}"""

    def test_maps_element_paths_to_name_lines(self) -> None:
        lines = RhapsodyYaml.line_numbers(self.TEXT)

        assert lines["rhapsody-model[0]"] == 5
        assert lines["rhapsody-model[0].children[0]"] == 8
        assert lines["rhapsody-model[0].children[1]"] == 9

    def test_works_for_yaml_documents(self) -> None:
        text = "version: 3\nrhapsody-model:\n  - name: Pkg\n    type: Package\n    children:\n      - name: A\n        type: Class\n"

        lines = RhapsodyYaml.line_numbers(text)

        assert lines["rhapsody-model[0]"] == 3
        assert lines["rhapsody-model[0].children[0]"] == 6

    def test_returns_empty_map_for_unparseable_text(self) -> None:
        assert RhapsodyYaml.line_numbers("{not json") == {}
