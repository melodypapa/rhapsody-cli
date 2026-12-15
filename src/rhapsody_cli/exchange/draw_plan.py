"""Draw-plan documents for ``sequence-diagram draw`` and ``block-diagram draw``.

A draw plan is one JSON or YAML document describing a whole diagram, so an
agent issues a single command instead of dozens of granular calls.
``RhapsodyYaml`` infers the format from the file extension (JSON for agents,
YAML for humans). This module owns loading and offline structural
validation; the two draw actions own the COM mapping.

Shared document contracts live in ``exchange/`` (the ``yaml_utils`` layer),
so no command package depends on another command's package.
"""

from __future__ import annotations

from typing import TypedDict

from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml


class DiagramRef(TypedDict, total=False):
    """Find-or-create reference to the target diagram inside the root package."""

    name: str
    create: bool


class AttributeSpec(TypedDict):
    """One block attribute and its type declaration."""

    name: str
    type: str


class BlockSpec(TypedDict, total=False):
    """One SysML block (a ``Block``-stereotyped class) to find-or-create."""

    name: str
    create: bool
    attributes: list[AttributeSpec]
    operations: list[str]


class LayoutSpec(TypedDict, total=False):
    """``populate_diagram`` settings; an absent layout skips population."""

    mode: str
    relation_types: list[str]


LifelineSpec = TypedDict("LifelineSpec", {"name": str, "class": str, "is_actor": bool, "create": bool}, total=False)
MessageSpec = TypedDict("MessageSpec", {"kind": str, "from": str, "to": str, "operation": str, "args": str, "create_operation": bool}, total=False)
RelationSpec = TypedDict("RelationSpec", {"kind": str, "from": str, "to": str, "role": str, "role2": str, "multiplicity": str, "multiplicity2": str}, total=False)

SEQUENCE_PLAN_SCHEMA: dict[str, object] = {
    "type": "object",
    "required": ["diagram", "lifelines", "messages"],
    "properties": {
        "diagram": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "create": {"type": "boolean", "default": True}}},
        "lifelines": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "class"],
                "properties": {
                    "name": {"type": "string"},
                    "class": {"type": "string", "description": "bare name (resolved/created in the --path package) or full :: path to an existing classifier (create must be false)"},
                    "is_actor": {"type": "boolean", "default": False},
                    "create": {"type": "boolean", "default": True},
                },
            },
        },
        "messages": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["kind"],
                "properties": {
                    "kind": {"enum": ["sync", "reply", "found", "lost"]},
                    "from": {"type": "string", "description": "lifeline name; required for sync/reply/lost"},
                    "to": {"type": "string", "description": "lifeline name; required for sync/reply/found"},
                    "operation": {"type": "string", "description": "operation resolved or created on the receiver; required for sync/reply"},
                    "args": {"type": "string", "default": ""},
                    "create_operation": {"type": "boolean", "default": True},
                },
            },
        },
    },
}

BLOCK_PLAN_SCHEMA: dict[str, object] = {
    "type": "object",
    "required": ["diagram", "blocks"],
    "properties": {
        "diagram": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "create": {"type": "boolean", "default": True}}},
        "blocks": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name"],
                "properties": {
                    "name": {"type": "string", "description": "bare name (resolved/created in the --path package) or full :: path to an existing block (create must be false)"},
                    "create": {"type": "boolean", "default": True},
                    "attributes": {"type": "array", "items": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}, "type": {"type": "string"}}}},
                    "operations": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        "relations": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["kind", "from", "to"],
                "properties": {
                    "kind": {"enum": ["generalization", "association", "composition", "aggregation", "dependency"]},
                    "from": {"type": "string"},
                    "to": {"type": "string"},
                    "role": {"type": "string", "default": ""},
                    "role2": {"type": "string", "default": ""},
                    "multiplicity": {"type": "string", "default": "1"},
                    "multiplicity2": {"type": "string", "default": "1"},
                },
            },
        },
        "layout": {
            "type": "object",
            "properties": {"mode": {"enum": ["among", "from", "to", "fromto"], "default": "fromto"}, "relation_types": {"type": "array", "items": {"type": "string"}, "default": ["AllRelations"]}},
        },
    },
}


class DrawPlanDocument:
    """Loads and structurally validates sequence/block draw-plan documents.

    Stateless with respect to COM: validation runs offline so ``--dry-run``
    needs no Rhapsody session.
    """

    MESSAGE_KINDS = ("sync", "reply", "found", "lost")
    RELATION_KINDS = ("generalization", "association", "composition", "aggregation", "dependency")
    POPULATE_MODES = ("among", "from", "to", "fromto")

    def __init__(self, reader: RhapsodyYaml | None = None) -> None:
        self._reader = reader if reader is not None else RhapsodyYaml()

    def load(self, path: str) -> dict[str, object]:
        """Read a JSON or YAML plan document; every load failure is a validation error.

        The exchange layer raises with its own default exit code, so this
        re-raises as exit 2 / ``validation`` to keep the draw commands'
        agent-facing contract uniform.
        """
        try:
            document = self._reader.read(path)
        except CliExecutionError as error:
            raise CliExecutionError(str(error), exit_code=2, category="validation", hint="The plan must be a readable JSON or YAML object (.json or .yaml)") from error
        if not isinstance(document, dict):
            raise CliExecutionError(
                f"Plan document must be a mapping: {path}",
                exit_code=2,
                category="validation",
                hint="The top level must be an object with 'diagram', 'lifelines'/'blocks' and 'messages'/'relations'",
            )
        return document

    @staticmethod
    def validate_sequence(document: dict[str, object]) -> list[str]:
        """Return every structural error; an empty list means the plan is valid."""
        errors: list[str] = []
        diagram = document.get("diagram")
        if not isinstance(diagram, dict) or not diagram.get("name"):
            errors.append("'diagram.name' is required")
        lifelines = document.get("lifelines")
        if not isinstance(lifelines, list) or not lifelines:
            errors.append("'lifelines' must be a non-empty list")
            lifelines = []
        names: list[str] = []
        for index, line in enumerate(lifelines):
            if not isinstance(line, dict) or not line.get("name"):
                errors.append(f"lifelines[{index}].name is required")
                continue
            name = str(line["name"])
            if name in names:
                errors.append(f"duplicate lifeline name: {name}")
            names.append(name)
            if "::" in str(line.get("class", "")) and bool(line.get("create", True)):
                errors.append(f"lifelines[{index}]: full-path reference {line.get('class')!r} must set create=false (full paths are never created)")
        messages = document.get("messages")
        if not isinstance(messages, list):
            errors.append("'messages' must be a list")
            messages = []
        for index, message in enumerate(messages):
            errors.extend(DrawPlanDocument._validate_message(index, message if isinstance(message, dict) else {}, names))
        return errors

    @staticmethod
    def validate_block(document: dict[str, object]) -> list[str]:
        """Return every structural error; an empty list means the plan is valid."""
        errors: list[str] = []
        diagram = document.get("diagram")
        if not isinstance(diagram, dict) or not diagram.get("name"):
            errors.append("'diagram.name' is required")
        blocks = document.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            errors.append("'blocks' must be a non-empty list")
            blocks = []
        names: list[str] = []
        for index, block in enumerate(blocks):
            if not isinstance(block, dict) or not block.get("name"):
                errors.append(f"blocks[{index}].name is required")
                continue
            name = str(block["name"])
            if name in names:
                errors.append(f"duplicate block name: {name}")
            names.append(name)
            if "::" in name and bool(block.get("create", True)):
                errors.append(f"blocks[{index}]: full-path reference {name!r} must set create=false (full paths are never created)")
        relations = document.get("relations")
        if not isinstance(relations, list):
            errors.append("'relations' must be a list")
            relations = []
        for index, relation in enumerate(relations):
            errors.extend(DrawPlanDocument._validate_relation(index, relation if isinstance(relation, dict) else {}, names))
        errors.extend(DrawPlanDocument._validate_layout(document.get("layout")))
        return errors

    @staticmethod
    def _validate_message(index: int, message: dict[str, object], names: list[str]) -> list[str]:
        errors: list[str] = []
        kind = str(message.get("kind", ""))
        if kind not in DrawPlanDocument.MESSAGE_KINDS:
            errors.append(f"messages[{index}].kind must be one of {', '.join(DrawPlanDocument.MESSAGE_KINDS)} (got {kind!r})")
            return errors
        needs_from = kind in ("sync", "reply", "lost")
        needs_to = kind in ("sync", "reply", "found")
        if needs_from and str(message.get("from", "")) not in names:
            errors.append(f"messages[{index}].from must reference a lifeline (got {message.get('from')!r})")
        if needs_to and str(message.get("to", "")) not in names:
            errors.append(f"messages[{index}].to must reference a lifeline (got {message.get('to')!r})")
        if kind in ("sync", "reply") and not message.get("operation"):
            errors.append(f"messages[{index}].operation is required for {kind} messages")
        return errors

    @staticmethod
    def _validate_relation(index: int, relation: dict[str, object], names: list[str]) -> list[str]:
        errors: list[str] = []
        kind = str(relation.get("kind", ""))
        if kind not in DrawPlanDocument.RELATION_KINDS:
            errors.append(f"relations[{index}].kind must be one of {', '.join(DrawPlanDocument.RELATION_KINDS)} (got {kind!r})")
        for endpoint in ("from", "to"):
            if str(relation.get(endpoint, "")) not in names:
                errors.append(f"relations[{index}].{endpoint} must reference a block (got {relation.get(endpoint)!r})")
        return errors

    @staticmethod
    def _validate_layout(layout: object) -> list[str]:
        if layout is None:
            return []
        if not isinstance(layout, dict):
            return ["'layout' must be an object or null"]
        errors: list[str] = []
        mode = layout.get("mode", "fromto")
        if mode not in DrawPlanDocument.POPULATE_MODES:
            errors.append(f"layout.mode must be one of {', '.join(DrawPlanDocument.POPULATE_MODES)} (got {mode!r})")
        relation_types = layout.get("relation_types", ["AllRelations"])
        if not isinstance(relation_types, list) or not all(isinstance(item, str) for item in relation_types):
            errors.append("layout.relation_types must be a list of strings")
        return errors
