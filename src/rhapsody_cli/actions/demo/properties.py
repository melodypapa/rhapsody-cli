"""``rhapsody-cli demo properties`` — PDF section 9.

Read, override, and read explicitly the code-generation property used by the
tutorial. New projects may target C++ or Java, so both property namespaces
are checked.
"""

import argparse
from typing import List, Optional, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class PropertiesDemo:
    """PDF section 9 example: get/set model properties."""

    PROPERTY_CANDIDATES: List[str] = ["CPP_CG.Class.GenerateDestructor", "Java_CG.Class.GenerateDestructor"]

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("properties")

    @staticmethod
    def _usable_key(writer: IRPClass) -> Optional[str]:
        """Return the first property key the model answers, or ``None``."""
        for key in PropertiesDemo.PROPERTY_CANDIDATES:
            try:
                writer.get_property_value(key)
                return key
            except RhapsodyRuntimeException:
                continue
        return None

    def run(self) -> DemoSummary:
        """Run the PDF section 9 example and return the summary."""
        runner = self._runner
        runner.expect_steps(5)
        project = runner.open_project(self._app, "properties")
        try:
            greeter = cast(IRPPackage, runner.step("Add package GreeterPackage (PDF: prj.addPackage)", lambda: project.add_package("GreeterPackage")))
            writer = cast(IRPClass, runner.step("Add class TextWriter (PDF: packageToUse.addClass)", lambda: greeter.add_class("TextWriter")))

            key = self._usable_key(writer)
            if key is None:
                runner.skip("Property exercise", "no CPP_CG/Java_CG property available in this model")
                return runner.summary()

            initial = runner.step(f"Read default value of {key}", lambda: writer.get_property_value(key))
            runner.record("property_key", key)
            runner.record("initial_value", initial)
            runner.step("Set value to False (PDF: writerClass.setPropertyValue)", lambda: writer.set_property_value(key, "False"))
            runner.record("after_set", writer.get_property_value(key))
            runner.record("explicit_after_override", writer.get_property_value_explicit(key))
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class PropertiesDemoAction(SessionAwareAction):
    """Run the PDF section 9 example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``properties``."""
        super().__init__("properties")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("properties", help="PDF section 9: get/set model properties")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(PropertiesDemo(app, keep=args.keep).run(), self.output_format).print()
