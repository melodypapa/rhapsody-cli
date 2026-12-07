"""``rhapsody-cli demo save-close`` — PDF section 15 (HelloWorldModel).

Covers project save and close after creating model elements.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class SaveCloseDemo:
    """PDF section 15 example: save and close a project."""

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("save-close")

    def _close_project(self, project: IRPProject) -> bool:
        """Close the project and mark the run closed (PDF: prj.close)."""
        project.close()
        self._runner.mark_project_closed()
        return True

    def run(self) -> DemoSummary:
        """Run the PDF section 15 example and return the summary."""
        runner = self._runner
        runner.expect_steps(5)
        project = open_demo_project(self._app, runner, "save-close")
        try:
            vehicles = cast(IRPPackage, runner.step("Add package Vehicles (PDF: prj.addPackage)", lambda: project.add_package("Vehicles")))
            runner.step("Add class Car (PDF: vehiclePackage.addClass)", lambda: vehicles.add_class("Car"))
            runner.step("Save project (PDF: prj.save)", lambda: project.save())
            runner.record("saved", True)

            runner.step("Close project (PDF: prj.close)", lambda: self._close_project(project))
            runner.record("closed", True)
            return runner.summary()
        finally:
            cleanup_demo_project(self._app, project, runner, self._keep)


class SaveCloseDemoAction(SessionAwareAction):
    """Run the PDF section 15 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``save-close``."""
        super().__init__("save-close")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("save-close", help="PDF section 15: save and close a project")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(SaveCloseDemo(app, keep=args.keep).run(), self.output_format)
