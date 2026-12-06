"""Tests for extension-driven exchange document formats (YAML and JSON)."""

import json
from pathlib import Path

import pytest

from rhapsody_cli.exceptions import CliExecutionError

SAMPLE = {
    "version": 2,
    "project": "Demo",
    "rhapsody-model": [{"type": "Package", "name": "Vehicles", "children": [{"type": "Class", "name": "Car"}]}],
}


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
def test_format_for_path(filename: str, expected: str) -> None:
    from rhapsody_cli.exchange.document import format_for_path

    assert format_for_path(filename) == expected


def test_json_round_trip(tmp_path: Path) -> None:
    from rhapsody_cli.exchange.document import read_document, write_document

    path = tmp_path / "model.json"
    write_document(str(path), SAMPLE)
    assert json.loads(path.read_text(encoding="utf-8")) == SAMPLE
    assert read_document(str(path)) == SAMPLE


def test_yaml_round_trip(tmp_path: Path) -> None:
    from rhapsody_cli.exchange.document import read_document, write_document

    path = tmp_path / "model.yaml"
    write_document(str(path), SAMPLE)
    assert read_document(str(path)) == SAMPLE


def test_forced_format_overrides_extension(tmp_path: Path) -> None:
    from rhapsody_cli.exchange.document import read_document, write_document

    path = tmp_path / "document.dat"
    write_document(str(path), SAMPLE, document_format="json")
    assert read_document(str(path), document_format="json") == SAMPLE


def test_invalid_json_raises_cli_error(tmp_path: Path) -> None:
    from rhapsody_cli.exchange.document import read_document

    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(CliExecutionError, match="Invalid JSON"):
        read_document(str(path))


def test_non_mapping_json_raises_cli_error(tmp_path: Path) -> None:
    from rhapsody_cli.exchange.document import read_document

    path = tmp_path / "list.json"
    path.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(CliExecutionError, match="Expected JSON mapping"):
        read_document(str(path))


def test_parse_and_serialize_text() -> None:
    from rhapsody_cli.exchange.document import parse_document, serialize_document

    text = serialize_document(SAMPLE, "json")
    assert parse_document(text, "json", "<test>") == SAMPLE
    yaml_text = serialize_document(SAMPLE, "yaml")
    assert parse_document(yaml_text, "yaml", "<test>") == SAMPLE
