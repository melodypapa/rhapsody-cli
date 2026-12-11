"""Tests for CLI components."""

import logging
from typing import Iterator

import pytest

from rhapsody_cli.cli.formatters import OutputFormatter


@pytest.fixture(autouse=True)
def _reset_logger() -> Iterator[None]:
    """Reset the rhapsody_cli logger before and after each test."""
    logger = logging.getLogger("rhapsody_cli")
    logger.handlers.clear()
    logger.setLevel(logging.WARNING)
    yield
    logger.handlers.clear()
    logger.setLevel(logging.WARNING)


def test_formatter_table() -> None:
    """Test table formatter."""
    headers = ["Name", "Value"]
    rows = [["test1", "value1"], ["test2", "value2"]]
    output = OutputFormatter.table(headers, rows)
    assert "Name" in output
    assert "test1" in output
    assert "test2" in output


def test_formatter_json() -> None:
    """Test JSON formatter."""
    data = {"key": "value", "number": 42}
    output = OutputFormatter.json_format(data)
    assert '"key"' in output
    assert "value" in output


def test_formatter_plain() -> None:
    data = {
        "created": 1,
        "saved": False,
        "warnings": ["first warning", "second warning"],
        "unresolved": [{"name": "Missing"}],
    }

    output = OutputFormatter.plain_format(data)

    assert output == ("created: 1\n" "saved: false\n" "warnings:\n" "  - first warning\n" "  - second warning\n" "unresolved:\n" "  - name: Missing")


def test_formatter_csv() -> None:
    """Test CSV formatter."""
    headers = ["Name", "Type"]
    rows = [["MyClass", "Class"], ["MyPackage", "Package"]]
    output = OutputFormatter.csv_format(headers, rows)
    assert "Name,Type" in output or "Name, Type" in output
    assert "MyClass" in output


class TestPlainFormatShapes:
    """plain_format renders nested dicts, lists, and scalars."""

    def test_list_of_dicts(self) -> None:
        output = OutputFormatter.plain_format([{"name": "A", "count": 1}])
        assert "- name: A" in output
        assert "- count: 1" in output

    def test_nested_list_of_lists(self) -> None:
        output = OutputFormatter.plain_format([["a", "b"]])
        assert "a" in output and "b" in output

    def test_empty_list_renders_none_placeholder(self) -> None:
        assert OutputFormatter.plain_format([]).endswith("(none)")

    def test_scalar_payload(self) -> None:
        assert OutputFormatter.plain_format("just a string") == "just a string"

    def test_nested_dict_values_render_as_sub_blocks(self) -> None:
        output = OutputFormatter.plain_format({"outer": {"inner": 1}})
        assert "outer:" in output
        assert "inner: 1" in output


class TestFormatRouter:
    """format() dispatches to the matching renderer."""

    def test_json_route(self) -> None:
        assert OutputFormatter.format({"k": 1}, "json") == '{\n  "k": 1\n}'

    def test_plain_route(self) -> None:
        assert "k: 1" in OutputFormatter.format({"k": 1}, "plain")

    def test_csv_route_defaults_empty_headers(self) -> None:
        output = OutputFormatter.format(["a", "b"], "csv")
        assert output.splitlines()[0].strip() == "Name" or output.startswith("\r\n") or "," in output

    def test_csv_route_with_scalar_payload(self) -> None:
        output = OutputFormatter.format(5, "csv", headers=["Value"])
        assert "5" in output

    def test_table_route_is_default(self) -> None:
        output = OutputFormatter.format([["a"]], "table", headers=["Name"])
        assert "a" in output and "Name" in output

    def test_table_route_with_scalar_payload(self) -> None:
        output = OutputFormatter.format(7, "unknown-format", headers=["Value"])
        assert "7" in output
