"""Tests for exchange.schema constants.

UTS_XCH_00001: Schema version constant sanity
UTS_XCH_00092: Metaclass aliases normalize onto the curated exchange types
"""

import pytest

from rhapsody_cli.exchange.schema import (
    CREATION_META_CLASS,
    CURATED_TYPES,
    EXCHANGE_TYPE_ALIASES,
    MIN_SCHEMA_VERSION,
    PROJECT_KEY,
    RHAPSODY_MODEL_KEY,
    SCHEMA_VERSION,
    VERSION_KEY,
    ExchangeSchema,
)


@pytest.mark.parametrize("element_type", ["ObjectModelDiagram", "SequenceDiagram", "ActivityDiagram", "StatechartDiagram"])
def test_is_diagram_type_accepts_diagram_metaclasses(element_type: str) -> None:
    """SWR_XCH_015: curated and generic diagram types are detected."""
    assert ExchangeSchema.is_diagram_type(element_type) is True


@pytest.mark.parametrize("element_type", ["Class", "Package", "Diagram", "DiagramView", "DiagramElement"])
def test_is_diagram_type_rejects_non_diagrams(element_type: str) -> None:
    """SWR_XCH_015: plain elements and diagram helper classes are not diagrams."""
    assert ExchangeSchema.is_diagram_type(element_type) is False


def test_schema_version_is_three() -> None:
    """UTS_XCH_00001: v3 exchanges every metaclass (generic path)."""
    assert SCHEMA_VERSION == 3


def test_min_schema_version_stays_one() -> None:
    """Older v1/v2 files remain importable."""
    assert MIN_SCHEMA_VERSION == 1


def test_schema_version_is_int() -> None:
    """UTS_XCH_00001: SCHEMA_VERSION must be an int (not str) for clean comparison."""
    assert isinstance(SCHEMA_VERSION, int)


def test_rhapsody_model_key_constant() -> None:
    """UTS_XCH_00001: rhapsody-model key constant matches YAML schema."""
    assert RHAPSODY_MODEL_KEY == "rhapsody-model"


def test_version_key_constant() -> None:
    """UTS_XCH_00001: version key constant matches YAML schema."""
    assert VERSION_KEY == "version"


def test_project_key_constant() -> None:
    """UTS_XCH_00001: project key constant matches YAML schema."""
    assert PROJECT_KEY == "project"


@pytest.mark.parametrize(
    ("element_type", "expected"),
    [
        ("Association", "Relation"),
        ("AssociationEnd", "Relation"),
        ("Instance", "Object"),
        ("Relation", "Relation"),
        ("Class", "Class"),
        ("Comment", "Comment"),
    ],
)
def test_normalize_exchange_type(element_type: str, expected: str) -> None:
    """UTS_XCH_00092: a live metaclass and the legacy name reach the same handler."""
    assert ExchangeSchema.normalize_type(element_type) == expected


def test_every_alias_target_is_curated() -> None:
    """UTS_XCH_00092: an alias pointing at a generic type would bypass its handler."""
    assert set(EXCHANGE_TYPE_ALIASES.values()) <= CURATED_TYPES


def test_relation_is_created_under_the_rhapsody_metaclass() -> None:
    """UTS_XCH_00092: 'Relation' is a CLI-side name; addNewAggr takes 'Association'."""
    assert CREATION_META_CLASS == {"Relation": "Association"}


def test_curated_types_cover_all_hand_coded_handlers() -> None:
    """UTS_XCH_00092: every other type takes the generic path."""
    assert len(CURATED_TYPES) == 24
    assert {"Tag", "HyperLink", "TableView", "ObjectModelDiagram", "SequenceDiagram"} <= CURATED_TYPES
