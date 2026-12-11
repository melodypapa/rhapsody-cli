"""Structural validation for exchange documents.

SWR_XCH_014: Generic Element Exchange — a malformed document is rejected
before any element is created, and ``--dry-run`` reports the element types at
every depth.
"""

from typing import Dict, List, Optional, Tuple, cast

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.schema import ExchangeSchema
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class ExchangeDocumentValidator:
    """Structural validation and element counting for exchange documents."""

    _TAG_VALUE_TYPES = (str, int, float, bool)

    @staticmethod
    def count_elements(spec: Dict[str, object]) -> int:
        """Return 1 plus the number of descendant ``children`` specs."""
        children = cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, []))
        return 1 + sum(ExchangeDocumentValidator.count_elements(child) for child in children)

    @staticmethod
    def validate_document(
        data: Dict[str, object],
        *,
        text: str = "",
        source: str = "",
    ) -> Dict[str, int]:
        """Validate a parsed document and count its elements by ``type`` at every depth.

        Args:
            data: Parsed YAML/JSON mapping.
            text: Optional raw document text; its line numbers are used in errors.
            source: Document label used with ``text`` (e.g. the file path).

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
        source_lines = RhapsodyYaml.line_numbers(text) if text else None
        counts: Dict[str, int] = {}
        for index, spec in enumerate(specs):
            ExchangeDocumentValidator._validate_spec(cast(object, spec), f"{ExchangeSchema.RHAPSODY_MODEL_KEY}[{index}]", counts, source_lines, source)
        ExchangeDocumentValidator._validate_sibling_names([(f"{ExchangeSchema.RHAPSODY_MODEL_KEY}[{index}]", cast(Dict[str, object], spec)) for index, spec in enumerate(specs)], source_lines, source)
        return counts

    @staticmethod
    def _location(path: str, source_lines: Optional[Dict[str, int]], source: str) -> str:
        """Prefer ``source:line`` over the document path when line data is given."""
        line = source_lines.get(path) if source_lines else None
        if line is None:
            return path
        return f"{source}:{line}" if source else f"line {line}"

    @staticmethod
    def _validate_spec(spec: object, path: str, counts: Dict[str, int], source_lines: Optional[Dict[str, int]] = None, source: str = "") -> None:
        """Validate one element document and, recursively, its ``children``."""
        location = ExchangeDocumentValidator._location(path, source_lines, source)
        if not isinstance(spec, dict):
            raise CliExecutionError(f"{location}: expected a mapping, got {type(spec).__name__}")
        document = cast(Dict[str, object], spec)
        name = document.get(ExchangeSchema.NAME_KEY)
        element_type = document.get(ExchangeSchema.TYPE_KEY)
        if not isinstance(name, str):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.NAME_KEY}' must be a string, got {name!r}")
        if not isinstance(element_type, str):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.TYPE_KEY}' must be a string, got {element_type!r}")
        counts[element_type] = counts.get(element_type, 0) + 1

        children = document.get(ExchangeSchema.CHILDREN_KEY, [])
        if not isinstance(children, list):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.CHILDREN_KEY}' must be a list, got {type(children).__name__}")
        child_paths = [f"{path}.{ExchangeSchema.CHILDREN_KEY}[{index}]" for index in range(len(children))]
        for index, child in enumerate(children):
            ExchangeDocumentValidator._validate_spec(cast(object, child), child_paths[index], counts, source_lines, source)
        ExchangeDocumentValidator._validate_sibling_names([(child_paths[index], cast(Dict[str, object], child)) for index, child in enumerate(children)], source_lines, source)

        stereotypes = document.get(ExchangeSchema.STEREOTYPES_KEY, [])
        if not isinstance(stereotypes, list) or not all(isinstance(item, str) for item in stereotypes):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.STEREOTYPES_KEY}' must be a list of strings")
        tags = document.get(ExchangeSchema.TAGS_KEY, {})
        if not isinstance(tags, dict) or not all(isinstance(key, str) and isinstance(value, ExchangeDocumentValidator._TAG_VALUE_TYPES) for key, value in tags.items()):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.TAGS_KEY}' must be a mapping of names to scalar values")
        description = document.get(ExchangeSchema.DESCRIPTION_KEY)
        if description is not None and not isinstance(description, str):
            raise CliExecutionError(f"{location}: '{ExchangeSchema.DESCRIPTION_KEY}' must be a string, got {description!r}")

    @staticmethod
    def _validate_sibling_names(children: List[Tuple[str, Dict[str, object]]], source_lines: Optional[Dict[str, int]] = None, source: str = "") -> None:
        """Reject a Package whose name matches a sibling Class.

        Rhapsody refuses to create either metaclass after the other in one
        container (DISP_E_EXCEPTION / OLE_E_BLANK), which makes the importer
        skip the whole subtree silently. Same-name pairs such as Class/Type
        are legal in Rhapsody and are left alone.
        """
        seen: Dict[str, Tuple[str, str]] = {}
        for child_path, spec in children:
            name = cast(str, spec[ExchangeSchema.NAME_KEY])
            element_type = cast(str, spec[ExchangeSchema.TYPE_KEY])
            location = ExchangeDocumentValidator._location(child_path, source_lines, source)
            previous = seen.get(name)
            if previous is None:
                seen[name] = (element_type, location)
                continue
            previous_type, previous_location = previous
            if {element_type, previous_type} == {"Package", "Class"}:
                raise CliExecutionError(
                    f"{location}: name '{name}' ({element_type}) conflicts with sibling '{name}' ({previous_type}) at {previous_location}; "
                    "Rhapsody cannot create a Package and a Class with the same name in one container",
                    category="validation",
                    hint="Rename the Package or the Class in the exchange document, then retry the import.",
                )
