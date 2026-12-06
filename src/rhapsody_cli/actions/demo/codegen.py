"""``rhapsody-cli demo codegen`` — PDF sections 17-18.

Generate code for a selected subset, then generate for the active
configuration and report the resulting project file count.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF code-generation example and return the summary."""
    runner = DemoRunner("codegen")
    runner.expect_steps(7)
    project = open_demo_project(app, runner, "codegen")
    try:
        vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

        def _build_model() -> None:
            car = vehicles.add_class("Car")
            jeep = vehicles.add_class("Jeep")
            convertible = vehicles.add_class("Convertible")
            jeep.add_generalization(car)
            convertible.add_generalization(car)

        runner.step("Create Car/Jeep/Convertible with generalizations", _build_model)

        def _selected() -> IRPCollection:
            selection = app.create_new_collection()
            selection.add_item(vehicles.find_class("Car"))
            selection.add_item(vehicles.find_class("Convertible"))
            return selection

        selection = cast(IRPCollection, runner.step("Collection with Car + Convertible only (no Jeep)", _selected))
        runner.step("generateElements(selected) (PDF: app.generateElements)", lambda: app.generate_elements(selection))
        runner.step("generate() for the active configuration (PDF: app.generate)", lambda: app.generate())
        generated = cast(IRPCollection, runner.step("Collect generated files (PDF prose)", lambda: project.get_code_generated_files()))
        runner.record("generated_file_count", generated.count)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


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
        print_summary(run(app, keep=args.keep), self.output_format)
