"""End-to-end integration tests for `sequence-diagram draw` / `block-diagram draw` with a live Rhapsody instance.

These tests require a running Rhapsody instance. The ``test_project`` fixture
automatically creates and activates an isolated project, so no manually-opened
project is required. Failures must be diagnosed through the Python-Java bridge
(``tests/java_api_bridge.py``) before changing wrappers — see AGENTS.md.

Live-verify items carried from docs/superpowers/plans/2026-12-13-diagram-draw-commands.md:
    1. composition/aggregation diamond orientation (link_type1 vs link_type2 in RELATION_LINK_TYPES)
    2. ``set_type_declaration("int")`` primitive attribute typing
    3. ``add_classifier_role_by_name`` accepting ``get_full_path_name()`` output

Run (Windows + Rhapsody):
    pytest tests/integration/cli/test_diagram_draw_integration.py -v
"""

import json
import uuid
from pathlib import Path
from typing import List, cast

import pytest

from rhapsody_cli.cli.cli import build_registry, build_root_parser
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram


@pytest.mark.integration
class TestDiagramDrawIntegration:
    """End-to-end tests for the diagram draw commands with a live Rhapsody instance."""

    @pytest.fixture(autouse=True)
    def _use_test_project(self, test_project: IRPProject) -> None:
        """Ensure the isolated integration test_project is active for every test."""
        self.project = test_project

    @staticmethod
    def _run_command(argv: List[str]) -> None:
        """Run a CLI command end-to-end through the registry root parser."""
        parser = build_root_parser(build_registry())
        namespace = parser.parse_args(argv)
        namespace.entry.run(namespace)

    @staticmethod
    def _write_plan(tmp_path: Path, name: str, plan: object) -> str:
        """Write a JSON plan document and return its path."""
        plan_path = tmp_path / name
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        return str(plan_path)

    def test_sequence_draw_roundtrip(self, tmp_path: Path) -> None:
        """E2E: draw lifelines and ordered messages, verify them through the model API."""
        pkg_name = f"SeqDraw_{uuid.uuid4().hex[:8]}"
        self.project.add_package(pkg_name)
        try:
            plan = {
                "diagram": {"name": "LoginFlow"},
                "lifelines": [
                    {"name": "user", "class": "User", "is_actor": True},
                    {"name": "controller", "class": "Controller"},
                ],
                "messages": [
                    {"kind": "sync", "from": "user", "to": "controller", "operation": "login", "args": "user, pass"},
                    {"kind": "reply", "from": "controller", "to": "user", "operation": "login"},
                ],
            }
            self._run_command(["sequence-diagram", "draw", "--path", pkg_name, "--plan", self._write_plan(tmp_path, "seq.json", plan), "--yes", "--format", "json"])

            package = cast(IRPPackage, self.project.find_nested_element(pkg_name, "Package"))
            assert package is not None, f"Package '{pkg_name}' should exist"
            diagram = cast(IRPSequenceDiagram, package.find_nested_element("LoginFlow", "SequenceDiagram"))
            assert diagram is not None, "Sequence diagram should exist after draw"
            assert package.find_actor("User") is not None
            controller = package.find_class("Controller")
            assert controller is not None
            assert controller.find_nested_element("login", "Operation") is not None, "login operation should be created on the receiver"
            collaboration = diagram.get_logical_collaboration()
            assert collaboration.messages.count == 2, "both plan messages should exist in order"
        finally:
            stale = self.project.find_nested_element(pkg_name, "Package")
            if stale is not None:
                stale.delete_from_project()

    def test_block_draw_roundtrip(self, tmp_path: Path) -> None:
        """E2E: draw stereotyped blocks, relations and the populated diagram."""
        pkg_name = f"BddDraw_{uuid.uuid4().hex[:8]}"
        self.project.add_package(pkg_name)
        try:
            plan = {
                "diagram": {"name": "VehicleBDD"},
                "blocks": [
                    {"name": "Engine", "attributes": [{"name": "rpm", "type": "int"}], "operations": ["start"]},
                    {"name": "Pump"},
                ],
                "relations": [
                    {"kind": "generalization", "from": "Engine", "to": "Pump"},
                    {"kind": "composition", "from": "Engine", "to": "Pump", "role": "pump", "multiplicity": "1"},
                ],
                "layout": {"mode": "fromto", "relation_types": ["AllRelations"]},
            }
            self._run_command(["block-diagram", "draw", "--path", pkg_name, "--plan", self._write_plan(tmp_path, "bdd.json", plan), "--yes", "--format", "json"])

            package = cast(IRPPackage, self.project.find_nested_element(pkg_name, "Package"))
            assert package is not None, f"Package '{pkg_name}' should exist"
            diagram = cast(IRPObjectModelDiagram, package.find_nested_element("VehicleBDD", "ObjectModelDiagram"))
            assert diagram is not None, "Object-model diagram should exist after draw"
            engine = package.find_class("Engine")
            pump = package.find_class("Pump")
            assert engine is not None and pump is not None
            stereotype_names = [s.name for s in engine.stereotypes]
            assert "Block" in stereotype_names, "Engine should carry the Block stereotype"
            attribute = cast(IRPAttribute, engine.find_nested_element("rpm", "Attribute"))
            assert attribute is not None
            assert "int" in attribute.declaration, "set_type_declaration('int') should be reflected in the declaration"
            assert engine.find_nested_element("start", "Operation") is not None
            assert diagram.get_elements_in_diagram().count >= 2, "populated diagram should contain the blocks"
        finally:
            stale = self.project.find_nested_element(pkg_name, "Package")
            if stale is not None:
                stale.delete_from_project()

    def test_draw_resolves_existing_diagram_on_rerun(self, tmp_path: Path) -> None:
        """E2E: drawing twice with the same plan must not duplicate the diagram (find-or-create)."""
        pkg_name = f"DrawIdem_{uuid.uuid4().hex[:8]}"
        self.project.add_package(pkg_name)
        try:
            plan = {
                "diagram": {"name": "Flow"},
                "lifelines": [{"name": "user", "class": "User", "is_actor": True}],
                "messages": [{"kind": "found", "to": "user"}],
            }
            plan_path = self._write_plan(tmp_path, "seq.json", plan)
            argv = ["sequence-diagram", "draw", "--path", pkg_name, "--plan", plan_path, "--yes", "--format", "json"]
            self._run_command(argv)
            self._run_command(argv)

            package = cast(IRPPackage, self.project.find_nested_element(pkg_name, "Package"))
            assert package is not None
            diagrams = list(package.get_nested_elements_by_meta_class("SequenceDiagram", 0).to_list())
            assert len(diagrams) == 1, "rerun should resolve the existing diagram, not create a duplicate"
        finally:
            stale = self.project.find_nested_element(pkg_name, "Package")
            if stale is not None:
                stale.delete_from_project()
