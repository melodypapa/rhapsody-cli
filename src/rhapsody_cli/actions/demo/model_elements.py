"""``rhapsody-cli demo model-elements`` — PDF sections 3-6.

Covers project setup, package creation and lookup, specific element adders,
and the generic ``add_new_aggr`` method.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF sections 3-6 example and return the summary."""
    runner = DemoRunner("model-elements")
    runner.expect_steps(6)
    project = open_demo_project(app, runner, "model-elements")
    try:
        greeter = cast(IRPPackage, runner.step("Add package GreeterPackage (PDF: prj.addPackage)", lambda: project.add_package("GreeterPackage")))
        runner.record("package_name", greeter.name)

        found = cast(IRPModelElement, runner.step("Find GreeterPackage with find_nested_element (PDF: prj.findNestedElement)", lambda: project.find_nested_element("GreeterPackage", "Package")))
        if found is None:
            raise RuntimeError("find_nested_element returned None for GreeterPackage")
        runner.record("found_meta_class", found.meta_class)

        recursive = runner.step("Find GreeterPackage with find_nested_element_recursive", lambda: project.find_nested_element_recursive("GreeterPackage", "Package"))
        runner.record("recursive_found", recursive is not None)

        writer = cast(IRPClass, runner.step("Add class TextWriter (PDF: packageToUse.addClass)", lambda: greeter.add_class("TextWriter")))
        runner.record("writer_class", writer.name)

        composer_element = cast(IRPModelElement, runner.step("Add class TextComposer via add_new_aggr (PDF: pkg.addNewAggr)", lambda: greeter.add_new_aggr("Class", "TextComposer")))
        composer = IRPClass(composer_element._com)
        runner.record("add_new_aggr_meta_class", composer.meta_class)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


class ModelElementsDemoAction(SessionAwareAction):
    """Run the PDF sections 3-6 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``model-elements``."""
        super().__init__("model-elements")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("model-elements", help="PDF sections 3-6: project, package, find, add elements")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project under %TEMP%\\rhapsody-cli-demo\\model-elements")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep), self.output_format)
