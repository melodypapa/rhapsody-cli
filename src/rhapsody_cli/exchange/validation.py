"""Structural validation for exchange documents.

SWR_XCH_014: Generic Element Exchange — a malformed document is rejected
before any element is created, and ``--dry-run`` reports the element types at
every depth.
"""

from typing import Dict, List, cast

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.schema import ExchangeSchema


class ExchangeDocumentValidator:
    """Structural validation and element counting for exchange documents."""

    _TAG_VALUE_TYPES = (str, int, float, bool)

    @staticmethod
    def count_elements(spec: Dict[str, object]) -> int:
        """Return 1 plus the number of descendant ``children`` specs."""
        children = cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, []))
        return 1 + sum(ExchangeDocumentValidator.count_elements(child) for child in children)

    @staticmethod
    def validate_document(data: Dict[str, object]) -> Dict[str, int]:
        """Validate a parsed document and count its elements by ``type`` at every depth.

        Args:
            data: Parsed YAML/JSON mapping.

        Returns:
            ``elements_by_type`` counts over every element document, nested ones
            included.

        Raises:
            CliExecutionError: If the schema version is out of range or an element
                document is malformed (missing or non-string ``name``/``type``,
                ``children`` not a list of mappings, ``stereotypes`` not a list of
                strings, ``tags`` not a mapping with string keys and scalar values,
                ``description`` not a string).
        """
        version = data.get(ExchangeSchema.VERSION_KEY)
        if not isinstance(version, int) or not ExchangeSchema.MIN_SCHEMA_VERSION <= version <= ExchangeSchema.SCHEMA_VERSION:
            raise CliExecutionError(f"Unsupported schema version: {version} (expected {ExchangeSchema.MIN_SCHEMA_VERSION}-{ExchangeSchema.SCHEMA_VERSION})")
        specs = data.get(ExchangeSchema.RHAPSODY_MODEL_KEY, [])
        if not isinstance(specs, list):
            raise CliExecutionError(f"'{ExchangeSchema.RHAPSODY_MODEL_KEY}' must be a list, got {type(specs).__name__}")
        counts: Dict[str, int] = {}
        for index, spec in enumerate(specs):
            ExchangeDocumentValidator._validate_spec(cast(object, spec), f"{ExchangeSchema.RHAPSODY_MODEL_KEY}[{index}]", counts)
        return counts

    @staticmethod
    def _validate_spec(spec: object, path: str, counts: Dict[str, int]) -> None:
        """Validate one element document and, recursively, its ``children``."""
        if not isinstance(spec, dict):
            raise CliExecutionError(f"{path}: expected a mapping, got {type(spec).__name__}")
        document = cast(Dict[str, object], spec)
        name = document.get(ExchangeSchema.NAME_KEY)
        element_type = document.get(ExchangeSchema.TYPE_KEY)
        if not isinstance(name, str):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.NAME_KEY}' must be a string, got {name!r}")
        if not isinstance(element_type, str):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.TYPE_KEY}' must be a string, got {element_type!r}")
        counts[element_type] = counts.get(element_type, 0) + 1

        children = document.get(ExchangeSchema.CHILDREN_KEY, [])
        if not isinstance(children, list):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.CHILDREN_KEY}' must be a list, got {type(children).__name__}")
        for index, child in enumerate(children):
            ExchangeDocumentValidator._validate_spec(cast(object, child), f"{path}.{ExchangeSchema.CHILDREN_KEY}[{index}]", counts)

        stereotypes = document.get(ExchangeSchema.STEREOTYPES_KEY, [])
        if not isinstance(stereotypes, list) or not all(isinstance(item, str) for item in stereotypes):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.STEREOTYPES_KEY}' must be a list of strings")
        tags = document.get(ExchangeSchema.TAGS_KEY, {})
        if not isinstance(tags, dict) or not all(isinstance(key, str) and isinstance(value, ExchangeDocumentValidator._TAG_VALUE_TYPES) for key, value in tags.items()):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.TAGS_KEY}' must be a mapping of names to scalar values")
        description = document.get(ExchangeSchema.DESCRIPTION_KEY)
        if description is not None and not isinstance(description, str):
            raise CliExecutionError(f"{path}: '{ExchangeSchema.DESCRIPTION_KEY}' must be a string, got {description!r}")
