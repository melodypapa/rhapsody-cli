"""``rhapsody-cli demo collections`` — PDF section 7.

Walk the recursive model collection and map each metaclass to its Java
interface name, the tutorial's first ``IRPCollection`` example.
"""

import argparse
from typing import Dict, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class CollectionsDemo:
    """PDF section 7 example: iterate a recursive collection."""

    @staticmethod
    def _walk_meta_classes(project: IRPProject) -> Dict[str, str]:
        """Walk the recursive collection and map each metaclass to its interface name."""
        meta_map: Dict[str, str] = {}
        elements = project.get_nested_elements_recursive()
        for index in range(1, elements.count + 1):
            element = cast(IRPModelElement, elements.get_item(index))
            meta_map[element.meta_class] = element.interface_name
        return meta_map

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("collections")

    def run(self) -> DemoSummary:
        """Run the PDF section 7 example and return the summary."""
        runner = self._runner
        runner.expect_steps(3)
        project = runner.open_project(self._app, "collections")
        try:
            runner.step("Add package GreeterPackage so the model is not empty", lambda: project.add_package("GreeterPackage"))

            meta_map = cast(Dict[str, str], runner.step("Walk get_nested_elements_recursive (PDF: prj.getNestedElementsRecursive)", lambda: CollectionsDemo._walk_meta_classes(project)))
            runner.record("meta_class_count", len(meta_map))
            runner.record("has_package_meta_class", "Package" in meta_map)
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class CollectionsDemoAction(SessionAwareAction):
    """Run the PDF section 7 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``collections``."""
        super().__init__("collections")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("collections", help="PDF section 7: iterate a recursive collection")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(CollectionsDemo(app, keep=args.keep).run(), self.output_format).print()
