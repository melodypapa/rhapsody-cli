"""YAML schema constants for Rhapsody model exchange.

SWR_XCH_005: YAML Schema (version 3)
SWR_XCH_015: Diagram exchange order and graphical geometry

Version history:
  1 — original 14 metaclasses.
  2 — adds Actor, UseCase, Statechart, Requirement and Constraint.
  3 — every metaclass is exchanged: elements without a curated handler are
      written as name/type/children documents and re-created on import. Curated
      handlers also cover Tag, HyperLink, TableView, ObjectModelDiagram and
      SequenceDiagram with their type-specific fields.

The importer accepts every version in ``[MIN_SCHEMA_VERSION, SCHEMA_VERSION]``:
existing files stay importable, while an older CLI refuses a v3 file instead of
silently dropping the element types it does not know.
"""

from typing import Dict, FrozenSet


class ExchangeSchema:
    """Schema constants and type helpers shared by the exporter, importer and core helper."""

    # Current schema format version emitted by the exporter.
    SCHEMA_VERSION: int = 3

    # Oldest format version the importer still accepts.
    MIN_SCHEMA_VERSION: int = 1

    # Top-level document keys (kept as constants so importer/exporter stay in sync).
    VERSION_KEY: str = "version"
    PROJECT_KEY: str = "project"
    RHAPSODY_MODEL_KEY: str = "rhapsody-model"

    # Keys shared by every element document, curated or generic.
    NAME_KEY: str = "name"
    TYPE_KEY: str = "type"
    CHILDREN_KEY: str = "children"
    STEREOTYPES_KEY: str = "stereotypes"
    TAGS_KEY: str = "tags"
    DESCRIPTION_KEY: str = "description"

    # Diagram graphics keys (SWR_XCH_015).
    GRAPHICS_KEY: str = "graphics"
    GEOMETRY_KEY: str = "geometry"

    # Diagram metaclasses that carry diagram-specific fields in the curated handlers.
    CURATED_DIAGRAM_TYPES: FrozenSet[str] = frozenset({"ObjectModelDiagram", "SequenceDiagram"})

    # Element types with a curated exporter/importer that carries type-specific
    # fields. Every other ``type`` takes the generic path.
    CURATED_TYPES: FrozenSet[str] = frozenset(
        {
            "Package",
            "Class",
            "Operation",
            "Argument",
            "Attribute",
            "Type",
            "Object",
            "EnumerationLiteral",
            "Dependency",
            "Generalization",
            "Relation",
            "Port",
            "Event",
            "EventReception",
            "Actor",
            "UseCase",
            "Statechart",
            "Requirement",
            "Constraint",
            "Tag",
            "HyperLink",
            "TableView",
            "ObjectModelDiagram",
            "SequenceDiagram",
        }
    )

    # Real ``getMetaClass()`` strings — the wrapper-registry keys — that a curated
    # handler also covers, mapped to that handler's exchange type. Export writes the
    # real metaclass as ``type``; import normalizes the file's ``type`` through this
    # map before dispatch, so both directions share one dispatch key.
    EXCHANGE_TYPE_ALIASES: Dict[str, str] = {
        "Association": "Relation",
        "AssociationEnd": "Relation",
        "AssociationRole": "Relation",
        "Instance": "Object",
    }

    # Metaclass passed to ``addNewAggr`` where it differs from the exchange type.
    # ``Relation`` is a CLI-side name: Rhapsody owns associations under the
    # metaclass ``Association``.
    CREATION_META_CLASS: Dict[str, str] = {"Relation": "Association"}

    @staticmethod
    def normalize_type(element_type: str) -> str:
        """Map a document ``type`` or a live metaclass onto its exchange type.

        Args:
            element_type: A ``type`` value from a document, or the string reported
                by ``getMetaClass()``.

        Returns:
            The exchange type that dispatches to the curated handler, or
            ``element_type`` unchanged when it has no alias.
        """
        return ExchangeSchema.EXCHANGE_TYPE_ALIASES.get(element_type, element_type)

    @staticmethod
    def is_diagram_type(element_type: str) -> bool:
        """Return True for curated or generic Rhapsody diagram metaclasses.

        Helper classes such as ``DiagramView`` and ``DiagramElement`` are not
        diagrams; a bare ``Diagram`` is not a real metaclass either.
        """
        normalized = ExchangeSchema.normalize_type(element_type)
        if normalized in ExchangeSchema.CURATED_DIAGRAM_TYPES:
            return True
        return normalized.endswith("Diagram") and normalized not in ("Diagram", "DiagramView", "DiagramElement")
