"""`block-diagram draw` — build a SysML block diagram from one plan document.

A block is a class carrying the ``Block`` stereotype
(``add_stereotype("Block", "Class")`` applies the existing profile
stereotype or creates-and-applies when the project has none). Relations map
to verified classifier members: ``add_generalization``, ``add_relation_to``
(Association/Composition/Aggregation link types) and ``add_dependency_to``.
Default layout is ``populate_diagram`` so Rhapsody places the nodes; the
plan describes topology, not pixels.
"""

from __future__ import annotations

from typing import Dict, List, Optional, cast

from rhapsody_cli.actions.abstract_action import PlanDrawAction
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.draw_plan import BLOCK_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage

#: relation kind -> (link_type for the end near ``to``, link_type for the end near ``from``).
RELATION_LINK_TYPES: dict[str, tuple[str, str]] = {
    "association": ("Association", "Association"),
    "composition": ("Association", "Composition"),
    "aggregation": ("Association", "Aggregation"),
}


class BlockDiagramDrawAction(PlanDrawAction):
    """Action for ``rhapsody-cli block-diagram draw``."""

    COMMAND_NAME = "block-diagram"
    PLANNED = "draw_block"
    DRAW_LABEL = "block diagram"
    PACKAGE_EXAMPLE = "Blocks"
    PLAN_SCHEMA = BLOCK_PLAN_SCHEMA

    def _validate_plan(self, plan: DrawPlanDocument, document: dict[str, object]) -> list[str]:
        """Run the block plan's offline structural validation."""
        return plan.validate_block(document)

    def _plan_counts(self, document: dict[str, object]) -> dict[str, object]:
        """Return the block and relation counts of the dry-run payload."""
        blocks = cast(List[Dict[str, object]], document["blocks"])
        relations = cast(List[Dict[str, object]], document.get("relations", []))
        return {"blocks": len(blocks), "relations": len(relations)}

    def _draw(self, root: IRPModelElement, package: IRPPackage, document: dict[str, object]) -> None:
        """Pre-flight, then create the diagram, blocks, relations, and layout."""
        blocks = cast(List[Dict[str, object]], document["blocks"])
        relations = cast(List[Dict[str, object]], document.get("relations", []))
        layout = document.get("layout")
        resolved = self._preflight(root, package, blocks)
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        results: list[dict[str, object]] = []
        block_classes: dict[str, IRPClass] = {}
        for index, spec in enumerate(blocks):
            block = self._find_or_create_block(root, package, spec, resolved)
            name = str(spec["name"])
            block_classes[name] = block
            results.append({"item": f"blocks[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": block.get_full_path_name()})
            self._add_block_members(block, spec)
        for index, relation in enumerate(relations, start=1):
            self._add_relation(block_classes, relation, index)
            results.append({"item": f"relations[{index}]:{relation.get('kind')}", "status": "created", "path": ""})
        if layout is not None:
            self._populate(diagram, list(block_classes.values()), cast(Dict[str, object], layout))
        payload: dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"blocks": len(block_classes), "relations": len(relations), "populated": layout is not None},
        }
        self._report(payload)

    def _preflight(self, root: IRPModelElement, package: IRPPackage, blocks: list[dict[str, object]]) -> dict[str, IRPClass]:
        """Resolve every must-exist block reference before any model mutation.

        Read-only pass: blocks referenced by a full ``::`` path or with
        ``create=false`` must resolve now; any failure aborts the draw before
        the diagram is created. Blocks that will be created are absent from
        the returned map.
        """
        errors: list[str] = []
        resolved: dict[str, IRPClass] = {}
        for index, spec in enumerate(blocks):
            name = str(spec["name"])
            if "::" not in name and bool(spec.get("create", True)):
                continue  # will be created in the draw phase
            found = self._resolve_block(root, package, name)
            if found is None:
                errors.append(f"blocks[{index}]: block not found: {name}")
            else:
                resolved[name] = found
        if errors:
            raise CliExecutionError(
                "; ".join(errors),
                exit_code=2,
                category="validation",
                hint="Fix the plan references before drawing; '::' full paths reference existing elements and are never created",
            )
        return resolved

    def _resolve_block(self, root: IRPModelElement, package: IRPPackage, name: str) -> IRPClass | None:
        """Resolve a block reference: a full ``::`` path from the project root, or a bare name in the package."""
        if "::" in name:
            return cast(Optional[IRPClass], root.find_elements_by_full_name(name, "Class"))
        return package.find_class(name)

    def _find_or_create_diagram(self, package: IRPPackage, name: str) -> tuple[IRPObjectModelDiagram, str]:
        """Find an existing object-model diagram by name, or create one; returns (diagram, status)."""
        existing = package.find_nested_element(name, "ObjectModelDiagram")
        if existing is not None:
            return cast(IRPObjectModelDiagram, existing), "resolved"
        return package.add_object_model_diagram(name), "created"

    def _find_or_create_block(self, root: IRPModelElement, package: IRPPackage, spec: dict[str, object], resolved: dict[str, IRPClass]) -> IRPClass:
        """Return the pre-flight-resolved block, or find-or-create the block's class with the Block stereotype."""
        name = str(spec["name"])
        if name in resolved:
            return resolved[name]
        existing = package.find_class(name)
        if existing is not None:
            return existing
        if not bool(spec.get("create", True)):
            raise CliExecutionError(f"Block not found: {name}", exit_code=2, category="validation", hint="Set block.create=true or create the class first")
        block = package.add_class(name)
        block.add_stereotype("Block", "Class")
        return block

    def _add_block_members(self, block: IRPClass, spec: dict[str, object]) -> None:
        """Add the block's attributes (typed) and operations."""
        attributes = cast(List[Dict[str, object]], spec.get("attributes", []))
        for attribute_spec in attributes:
            attribute = block.add_attribute(str(attribute_spec["name"]))
            attribute_type = attribute_spec.get("type")
            if attribute_type:
                attribute.set_type_declaration(str(attribute_type))
        for operation_name in cast(List[str], spec.get("operations", [])):
            if block.find_nested_element(operation_name, "Operation") is None:
                block.add_operation(operation_name)

    def _add_relation(self, block_classes: dict[str, IRPClass], relation: dict[str, object], index: int) -> None:
        """Add one relation; kind selects the classifier member."""
        kind = str(relation["kind"])
        source = block_classes.get(str(relation["from"]))
        target = block_classes.get(str(relation["to"]))
        if source is None or target is None:
            raise CliExecutionError(
                f"relations[{index}]: unknown block endpoint (from={relation.get('from')!r}, to={relation.get('to')!r})",
                exit_code=2,
                category="validation",
                hint="Reference blocks defined in the plan",
            )
        if kind == "generalization":
            source.add_generalization(target)
        elif kind == "dependency":
            source.add_dependency_to(target)
        else:
            link_type_to, link_type_from = RELATION_LINK_TYPES[kind]
            source.add_relation_to(
                target,
                str(relation.get("role", "")),
                link_type_to,
                str(relation.get("multiplicity", "1")),
                str(relation.get("role2", "")),
                link_type_from,
                str(relation.get("multiplicity2", "1")),
                "",
            )

    def _populate(self, diagram: IRPObjectModelDiagram, block_list: list[IRPClass], layout: dict[str, object]) -> None:
        """Populate the diagram with the blocks and requested relation types."""
        app = self._connect_app()
        classes = app.create_new_collection()
        classes.set_size(len(block_list))
        for index, block in enumerate(block_list, start=1):
            classes.set_model_element(index, block)
        relation_types = app.create_new_collection()
        type_names = cast(List[str], layout.get("relation_types", ["AllRelations"]))
        relation_types.set_size(len(type_names))
        for index, type_name in enumerate(type_names, start=1):
            relation_types.set_string(index, type_name)
        diagram.populate_diagram(classes, relation_types, str(layout.get("mode", "fromto")))
