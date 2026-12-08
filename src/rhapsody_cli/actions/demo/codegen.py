"""``rhapsody-cli demo codegen`` — PDF sections 17-18.

Generate code for a selected subset, then generate for the active
configuration and report the resulting project file count.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class CodegenDemo:
    """PDF sections 17-18 example: generateElements and generate."""

    @staticmethod
    def _build_vehicle_model(vehicles: IRPPackage) -> None:
        """Create Car/Jeep/Convertible with two generalizations."""
        car = vehicles.add_class("Car")
        jeep = vehicles.add_class("Jeep")
        convertible = vehicles.add_class("Convertible")
        jeep.add_generalization(car)
        convertible.add_generalization(car)

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("codegen")

    def _selected_vehicles(self, vehicles: IRPPackage) -> IRPCollection:
        """Build the Car+Convertible selection collection (no Jeep)."""
        selection = self._app.create_new_collection()
        selection.add_item(vehicles.find_class("Car"))
        selection.add_item(vehicles.find_class("Convertible"))
        return selection

    def run(self) -> DemoSummary:
        """Run the PDF code-generation example and return the summary."""
        runner = self._runner
        runner.expect_steps(7)
        project = runner.open_project(self._app, "codegen")
        try:
            vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

            runner.step("Create Car/Jeep/Convertible with generalizations", lambda: CodegenDemo._build_vehicle_model(vehicles))

            selection = cast(IRPCollection, runner.step("Collection with Car + Convertible only (no Jeep)", lambda: self._selected_vehicles(vehicles)))
            runner.step("generateElements(selected) (PDF: app.generateElements)", lambda: self._app.generate_elements(selection))
            runner.step("generate() for the active configuration (PDF: app.generate)", lambda: self._app.generate())
            generated = cast(IRPCollection, runner.step("Collect generated files (PDF prose)", lambda: project.get_code_generated_files()))
            runner.record("generated_file_count", generated.count)
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class CodegenDemoAction(SessionAwareAction):
    """Run the PDF code-generation example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``codegen``."""
        super().__init__("codegen")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("codegen", help="PDF section 13: generateElements and generate")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project and generated code")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(CodegenDemo(app, keep=args.keep).run(), self.output_format).print()
