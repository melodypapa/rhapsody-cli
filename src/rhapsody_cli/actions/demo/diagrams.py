"""``rhapsody-cli demo diagrams`` — PDF section 12.

Reproduce both ``populateDiagram`` snippets. The second scenario adds a
further derived class to demonstrate what ``fromto`` includes automatically.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class DiagramsDemo:
    """PDF section 12 example: add diagrams and populateDiagram."""

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("diagrams")

    def _inheritance_types(self) -> IRPCollection:
        """Build the one-entry relation-type collection (PDF: app.createNewCollection)."""
        relation_types = self._app.create_new_collection()
        relation_types.set_size(1)
        relation_types.set_string(1, "Inheritance")
        return relation_types

    def _populate_scenario_a(self, vehicles: IRPPackage) -> IRPDiagram:
        """PDF scenario A: three classes, two generalizations, populated fromto."""
        car = vehicles.add_class("Car")
        jeep = vehicles.add_class("Jeep")
        convertible = vehicles.add_class("Convertible")
        jeep.add_generalization(car)
        convertible.add_generalization(car)
        diagram = vehicles.add_object_model_diagram("vehicle_omd")
        diagram.populate_diagram(vehicles.classes, self._inheritance_types(), "fromto")
        return diagram

    def _populate_scenario_b(self, vehicles: IRPPackage) -> IRPDiagram:
        """PDF scenario B: a further derived class shows what fromto includes automatically."""
        cool_jeep = vehicles.add_class("CoolJeep")
        jeep = vehicles.find_class("Jeep")
        cool_jeep.add_generalization(jeep)
        diagram = vehicles.add_object_model_diagram("vehicle_omd_b")
        diagram.populate_diagram(vehicles.classes, self._inheritance_types(), "fromto")
        return diagram

    def run(self) -> DemoSummary:
        """Run both PDF populateDiagram snippets and return the summary."""
        runner = self._runner
        runner.expect_steps(4)
        project = open_demo_project(self._app, runner, "diagrams")
        try:
            vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

            diagram_a = cast(IRPDiagram, runner.step("Scenario A: Car + Jeep + Convertible, populate fromto", lambda: self._populate_scenario_a(vehicles)))
            runner.record("scenario_a_diagram_elements", diagram_a.get_elements_in_diagram().count)

            diagram_b = cast(IRPDiagram, runner.step("Scenario B: + CoolJeep generalizes Jeep, populate fromto", lambda: self._populate_scenario_b(vehicles)))
            runner.record("scenario_b_diagram_elements", diagram_b.get_elements_in_diagram().count)
            runner.record("scenario_b_graphical_elements", diagram_b.graphical_elements.count)
            return runner.summary()
        finally:
            cleanup_demo_project(self._app, project, runner, self._keep)


class DiagramsDemoAction(SessionAwareAction):
    """Run the PDF populateDiagram snippets against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``diagrams``."""
        super().__init__("diagrams")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("diagrams", help="PDF section 12: add diagrams and populateDiagram")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(DiagramsDemo(app, keep=args.keep).run(), self.output_format)
