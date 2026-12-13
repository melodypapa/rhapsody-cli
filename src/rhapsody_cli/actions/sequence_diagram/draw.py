"""`sequence-diagram draw` — build a whole sequence diagram from one plan document.

Sequence content lives on the diagram's logical collaboration:
``IRPSequenceDiagram`` owns almost nothing, so ``get_logical_collaboration()``
returns the ``IRPCollaboration`` whose ``add_classifier_role_by_name`` and
``add_message`` family create lifelines and ordered messages. Plan order is
message order, which makes the sequence numbering deterministic.
"""

from __future__ import annotations

import argparse
import json
from typing import Dict, List, Optional, cast

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction
from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.draw_plan import SEQUENCE_PLAN_SCHEMA, DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram


class SequenceDiagramDrawAction(SessionAwareAction, ElementManagementAction):
    """Action for ``rhapsody-cli sequence-diagram draw``."""

    def __init__(self) -> None:
        super().__init__(command_id="draw")

    def init_arguments(self, sub_parser: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        """Register the 'draw' subcommand and its arguments."""
        parser = sub_parser.add_parser(self.command_id, help="Draw a sequence diagram from a plan document (JSON/YAML)")
        parser.add_argument("--plan", default=None, help="Path to the plan document (.json or .yaml)")
        parser.add_argument("--path", default=None, help="Path to the owning package (e.g. Pkg)")
        parser.add_argument("--dry-run", action="store_true", help="Validate the plan and print what would be drawn, without COM")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")
        parser.add_argument("--print-schema", action="store_true", help="Print the plan JSON schema and exit (no session)")

    def execute(self, args: argparse.Namespace) -> None:
        """Draw the sequence diagram, validate offline under --dry-run, or print the schema."""
        if args.print_schema:
            print(json.dumps(SEQUENCE_PLAN_SCHEMA, indent=2))
            return
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError("A package path is required", exit_code=2, category="validation", hint="Select the owning package with --path, e.g. --path Pkg")
        if not args.plan:
            raise CliExecutionError("A plan document is required", exit_code=2, category="validation", hint="Pass --plan <file> (.json or .yaml), or run with --print-schema to inspect the contract")
        plan = DrawPlanDocument()
        document = plan.load(args.plan)
        errors = plan.validate_sequence(document)
        if errors:
            raise CliExecutionError("; ".join(errors), exit_code=2, category="validation", hint="Fix the plan document; see 'sequence-diagram draw --print-schema'")
        lifelines = cast(List[Dict[str, object]], document["lifelines"])
        messages = cast(List[Dict[str, object]], document["messages"])
        if args.dry_run:
            self._report({"planned": "draw_sequence", "plan": args.plan, "path": args.path, "lifelines": len(lifelines), "messages": len(messages)})
            return
        ActionSupport.confirm_or_dry_run(args, f"draw sequence diagram from {args.plan} in {args.path}")
        root = self._get_active_root()
        package = cast(IRPPackage, self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve package"))
        resolved = self._preflight(root, package, lifelines, messages)
        diagram, diagram_status = self._find_or_create_diagram(package, str(cast(Dict[str, object], document["diagram"])["name"]))
        collaboration = diagram.get_logical_collaboration()
        roles: dict[str, IRPClassifierRole] = {}
        classifiers: dict[str, IRPClassifier] = {}
        results: list[dict[str, object]] = []
        for index, spec in enumerate(lifelines):
            classifier = self._find_or_create_classifier(root, package, spec, resolved)
            name = str(spec["name"])
            roles[name] = collaboration.add_classifier_role_by_name(name, classifier.get_full_path_name())
            classifiers[name] = classifier
            results.append({"item": f"lifelines[{index}]:{name}", "status": "created" if spec.get("create", True) else "resolved", "path": classifier.get_full_path_name()})
        for index, message in enumerate(messages, start=1):
            self._add_message(collaboration, roles, classifiers, message, index)
            results.append({"item": f"messages[{index}]:{message.get('kind')}", "status": "created", "path": ""})
        payload: dict[str, object] = {
            "diagram": {"name": diagram.name, "path": diagram.get_full_path_name(), "status": diagram_status},
            "results": results,
            "summary": {"lifelines": len(roles), "messages": len(messages)},
        }
        self._report(payload)

    def _preflight(self, root: IRPModelElement, package: IRPPackage, lifelines: list[dict[str, object]], messages: list[dict[str, object]]) -> dict[str, IRPClassifier]:
        """Resolve every must-exist reference before any model mutation.

        Read-only pass: classifiers referenced by full ``::`` path or with
        ``create=false`` must resolve now, and ``create_operation=false``
        operations must already exist on their (resolvable) receiver. Any
        failure aborts the draw before the diagram is created.

        Returns:
            The resolved classifier per lifeline name (created-in-draw
            lifelines are absent).
        """
        errors: list[str] = []
        resolved: dict[str, IRPClassifier] = {}
        for index, spec in enumerate(lifelines):
            reference = str(spec["class"])
            if "::" not in reference and bool(spec.get("create", True)):
                continue  # will be created in the draw phase
            found = self._resolve_classifier(root, package, reference, bool(spec.get("is_actor", False)))
            if found is None:
                errors.append(f"lifelines[{index}]: classifier not found: {reference}")
            else:
                resolved[str(spec["name"])] = found
        for index, message in enumerate(messages, start=1):
            if str(message["kind"]) not in ("sync", "reply") or bool(message.get("create_operation", True)):
                continue
            receiver = resolved.get(str(message["to"]))
            operation_name = message.get("operation")
            if receiver is None:
                errors.append(f"messages[{index}]: create_operation=false requires an existing receiver class for operation {operation_name!r} ({message.get('to')})")
            elif receiver.find_nested_element(str(operation_name), "Operation") is None:
                errors.append(f"messages[{index}]: operation not found on {message.get('to')}: {operation_name}")
        if errors:
            raise CliExecutionError(
                "; ".join(errors),
                exit_code=2,
                category="validation",
                hint="Fix the plan references before drawing; '::' full paths reference existing elements and are never created",
            )
        return resolved

    def _resolve_classifier(self, root: IRPModelElement, package: IRPPackage, reference: str, is_actor: bool) -> IRPClassifier | None:
        """Resolve a lifeline classifier reference: a full ``::`` path from the project root, or a bare name in the package."""
        if "::" in reference:
            meta_class = "Actor" if is_actor else "Class"
            return cast(Optional[IRPClassifier], root.find_elements_by_full_name(reference, meta_class))
        if is_actor:
            return package.find_actor(reference)
        return package.find_class(reference)

    def _find_or_create_diagram(self, package: IRPPackage, name: str) -> tuple[IRPSequenceDiagram, str]:
        """Find an existing sequence diagram by name, or create one; returns (diagram, status)."""
        existing = package.find_nested_element(name, "SequenceDiagram")
        if existing is not None:
            return cast(IRPSequenceDiagram, existing), "resolved"
        return package.add_sequence_diagram(name), "created"

    def _find_or_create_classifier(self, root: IRPModelElement, package: IRPPackage, spec: dict[str, object], resolved: dict[str, IRPClassifier]) -> IRPClassifier:
        """Return the pre-flight-resolved classifier, or find-or-create the lifeline's backing class or actor."""
        name = str(spec["name"])
        if name in resolved:
            return resolved[name]
        classifier_name = str(spec["class"])
        should_create = bool(spec.get("create", True))
        if bool(spec.get("is_actor", False)):
            actor = package.find_actor(classifier_name)
            if actor is not None:
                return actor
            if not should_create:
                raise CliExecutionError(f"Actor not found: {classifier_name}", exit_code=2, category="validation", hint="Set lifeline.create=true or create the actor first")
            return package.add_actor(classifier_name)
        klass = package.find_class(classifier_name)
        if klass is not None:
            return klass
        if not should_create:
            raise CliExecutionError(f"Class not found: {classifier_name}", exit_code=2, category="validation", hint="Set lifeline.create=true or create the class first")
        return package.add_class(classifier_name)

    def _resolve_operation(self, receiver: IRPClassifier, message: dict[str, object], index: int) -> IRPInterfaceItem:
        """Find or create the message's operation on the receiver classifier."""
        operation_name = message.get("operation")
        if not operation_name:
            raise CliExecutionError(
                f"messages[{index}]: 'operation' is required for {message.get('kind')} messages",
                exit_code=2,
                category="validation",
                hint="Name the operation to resolve or create on the receiver",
            )
        existing = receiver.find_nested_element(str(operation_name), "Operation")
        if existing is not None:
            return cast(IRPInterfaceItem, existing)
        if bool(message.get("create_operation", True)):
            return cast(IRPInterfaceItem, receiver.add_operation(str(operation_name)))
        raise CliExecutionError(
            f"messages[{index}]: operation not found on receiver: {operation_name}",
            exit_code=2,
            category="validation",
            hint="Set create_operation=true or create the operation first",
        )

    def _add_message(self, collaboration: IRPCollaboration, roles: dict[str, IRPClassifierRole], classifiers: dict[str, IRPClassifier], message: dict[str, object], index: int) -> None:
        """Add one message in plan order; kind selects the collaboration member."""
        kind = str(message["kind"])
        sender = roles.get(str(message["from"])) if "from" in message else None
        receiver = roles.get(str(message["to"])) if "to" in message else None
        if kind == "sync":
            if sender is None or receiver is None:
                raise CliExecutionError(
                    f"messages[{index}]: unknown lifeline endpoint (from={message.get('from')!r}, to={message.get('to')!r})",
                    exit_code=2,
                    category="validation",
                    hint="Reference lifelines defined in the plan",
                )
            collaboration.add_message(self._resolve_operation(classifiers[str(message["to"])], message, index), str(message.get("args", "")), sender, receiver)
        elif kind == "reply":
            if sender is None or receiver is None:
                raise CliExecutionError(
                    f"messages[{index}]: unknown lifeline endpoint (from={message.get('from')!r}, to={message.get('to')!r})",
                    exit_code=2,
                    category="validation",
                    hint="Reference lifelines defined in the plan",
                )
            collaboration.add_reply_message(self._resolve_operation(classifiers[str(message["to"])], message, index), str(message.get("args", "")), sender, receiver)
        elif kind == "found":
            if receiver is None:
                raise CliExecutionError(f"messages[{index}]: unknown receiver lifeline: {message.get('to')}", exit_code=2, category="validation", hint="Reference a lifeline defined in the plan")
            collaboration.add_found_message(receiver)
        else:
            if sender is None:
                raise CliExecutionError(f"messages[{index}]: unknown sender lifeline: {message.get('from')}", exit_code=2, category="validation", hint="Reference a lifeline defined in the plan")
            collaboration.add_lost_message(sender)

    def _report(self, payload: dict[str, object]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
