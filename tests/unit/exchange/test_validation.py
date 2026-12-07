"""Tests for exchange.validation.

UTS_XCH_00093: validate_document counts element types at every depth
UTS_XCH_00094: validate_document rejects malformed documents before the model changes
"""

from typing import Dict

import pytest

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.validation import ExchangeDocumentValidator


def test_counts_types_at_every_depth() -> None:
    """UTS_XCH_00093: nested elements are counted, not only the top-level specs."""
    data = {
        "version": 3,
        "rhapsody-model": [
            {
                "name": "Pkg",
                "type": "Package",
                "children": [
                    {"name": "A", "type": "Class", "children": [{"name": "op", "type": "Operation"}]},
                    {"name": "B", "type": "Class"},
                ],
            },
            {"name": "Note", "type": "Comment"},
        ],
    }

    assert ExchangeDocumentValidator.validate_document(data) == {"Package": 1, "Class": 2, "Operation": 1, "Comment": 1}


@pytest.mark.parametrize("version", [1, 2, 3])
def test_accepts_every_supported_version(version: int) -> None:
    assert ExchangeDocumentValidator.validate_document({"version": version, "rhapsody-model": []}) == {}


def test_document_without_elements_counts_nothing() -> None:
    assert ExchangeDocumentValidator.validate_document({"version": 3}) == {}


@pytest.mark.parametrize("version", [0, 99, "3", None])
def test_rejects_out_of_range_version(version: object) -> None:
    """UTS_XCH_00094: the same message import_template always raised."""
    with pytest.raises(CliExecutionError, match="Unsupported schema version"):
        ExchangeDocumentValidator.validate_document({"version": version, "rhapsody-model": []})


@pytest.mark.parametrize(
    ("specs", "message"),
    [
        ("Pkg", "'rhapsody-model' must be a list, got str"),
        (["Pkg"], r"rhapsody-model\[0\]: expected a mapping, got str"),
        ([{"type": "Package"}], r"rhapsody-model\[0\]: 'name' must be a string, got None"),
        ([{"name": "Pkg"}], r"rhapsody-model\[0\]: 'type' must be a string, got None"),
        ([{"name": 1, "type": "Package"}], r"rhapsody-model\[0\]: 'name' must be a string, got 1"),
        ([{"name": "Pkg", "type": "Package", "children": "Class"}], r"rhapsody-model\[0\]: 'children' must be a list, got str"),
        ([{"name": "Pkg", "type": "Package", "stereotypes": "SwComponent"}], r"'stereotypes' must be a list of strings"),
        ([{"name": "Pkg", "type": "Package", "stereotypes": ["A", 2]}], r"'stereotypes' must be a list of strings"),
        ([{"name": "Pkg", "type": "Package", "tags": ["a"]}], r"'tags' must be a mapping of names to scalar values"),
        ([{"name": "Pkg", "type": "Package", "tags": {"a": ["x"]}}], r"'tags' must be a mapping of names to scalar values"),
        ([{"name": "Pkg", "type": "Package", "description": 42}], r"'description' must be a string, got 42"),
    ],
)
def test_rejects_malformed_common_fields(specs: object, message: str) -> None:
    """UTS_XCH_00094: every element document is checked, curated or generic alike."""
    with pytest.raises(CliExecutionError, match=message):
        ExchangeDocumentValidator.validate_document({"version": 3, "rhapsody-model": specs})


@pytest.mark.parametrize(
    "specs",
    [
        [{"name": "Pkg", "type": "Package", "stereotypes": [], "tags": {}, "children": []}],
        [{"name": "Pkg", "type": "Package", "tags": {"a": "b", "count": 3, "ratio": 1.5, "on": True}}],
        [{"name": "Pkg", "type": "Package", "description": None}],
    ],
)
def test_accepts_well_formed_common_fields(specs: object) -> None:
    """A null description means 'absent'; tag values may be YAML scalars (they are stringified)."""
    assert ExchangeDocumentValidator.validate_document({"version": 3, "rhapsody-model": specs})


def test_reports_the_path_of_a_malformed_nested_spec() -> None:
    """UTS_XCH_00094: the error names the offending document."""
    data = {
        "version": 3,
        "rhapsody-model": [
            {
                "name": "Pkg",
                "type": "Package",
                "children": [{"name": "A", "type": "Class"}, {"name": "B", "type": 7}],
            },
        ],
    }

    with pytest.raises(CliExecutionError, match=r"rhapsody-model\[0\]\.children\[1\]: 'type' must be a string, got 7"):
        ExchangeDocumentValidator.validate_document(data)


def test_count_elements_counts_the_whole_subtree() -> None:
    spec: Dict[str, object] = {"name": "Pkg", "type": "Package", "children": [{"name": "A", "type": "Class", "children": [{"name": "op", "type": "Operation"}]}]}

    assert ExchangeDocumentValidator.count_elements(spec) == 3
    assert ExchangeDocumentValidator.count_elements({"name": "op", "type": "Operation"}) == 1
