"""``rhapsody-cli demo classifier`` — Object classifier vs composition target.

Rhapsody fixes an Object's ``ofClass`` from its owning Class at creation. The
Java tool sets ``setOtherClass`` for composition parts; this demo shows that
Py wrapper's ``other_class`` reference can be set to the target Class while
``of_class`` stays owner-typed.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class ClassifierDemo:
    """Demonstrate the writable composition target of an Object."""

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("classifier")

    @staticmethod
    def _class_name(classifier: object) -> str:
        """Return a classifier's name, or ``unset`` when there is none."""
        if classifier is None:
            return "unset"
        return str(cast(IRPClass, classifier).name)

    @staticmethod
    def _set_other_class(obj: IRPInstance, target: IRPClass) -> None:
        """Write the composition target reference."""
        obj.other_class = target

    def run(self) -> DemoSummary:
        """Create an Owner Object and point its other-class reference at Target."""
        runner = self._runner
        runner.expect_steps(6)
        project = runner.open_project(self._app, "classifier")
        try:
            package = cast(IRPPackage, runner.step("Add package ClassifierPkg", lambda: project.add_package("ClassifierPkg")))
            owner = cast(IRPClass, runner.step("Add class Owner", lambda: package.add_class("Owner")))
            target = cast(IRPClass, runner.step("Add class Target", lambda: package.add_class("Target")))
            obj = cast(IRPInstance, runner.step("Add Object compositionObject under Owner", lambda: owner.add_new_aggr("Object", "compositionObject")))

            runner.record("of_class", self._class_name(obj.of_class))
            runner.record("other_class_before", self._class_name(obj.other_class))
            runner.step("Set other_class to Target (Java setOtherClass)", lambda: self._set_other_class(obj, target))
            runner.record("other_class_after", self._class_name(obj.other_class))
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class ClassifierDemoAction(SessionAwareAction):
    """Run the classifier example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``classifier``."""
        super().__init__("classifier")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("classifier", help="Object classifier and composition target")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(ClassifierDemo(app, keep=args.keep).run(), self.output_format).print()
