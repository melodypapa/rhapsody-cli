"""``rhapsody-cli demo set-tag`` — define a tag and write its value correctly.

A tag must be resolved on the element with ``get_tag`` before ``set_tag_value``
can write it. Assigning a bare tag name through ``set_property_value`` is not
the same operation and is rejected by Rhapsody.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag


class SetTagDemo:
    """Demonstrate the supported get_tag / set_tag_value write path."""

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("set-tag")

    @staticmethod
    def _add_local_tag(element: IRPClass, name: str) -> IRPTag:
        """Create a local tag definition on the element."""
        return cast(IRPTag, element.add_new_aggr("Tag", name))

    @staticmethod
    def _bare_property_write_is_rejected(element: IRPClass, name: str, value: str) -> bool:
        """Return whether writing a bare tag name as a property fails."""
        try:
            element.set_property_value(name, value)
        except (AttributeError, RhapsodyRuntimeException):
            return True
        return False

    def run(self) -> DemoSummary:
        """Define a Supplier tag, write its value, and read it back."""
        runner = self._runner
        runner.expect_steps(7)
        project = runner.open_project(self._app, "set-tag")
        try:
            package = cast(IRPPackage, runner.step("Add package TagPkg", lambda: project.add_package("TagPkg")))
            element = cast(IRPClass, runner.step("Add class Tagged", lambda: package.add_class("Tagged")))
            tag = cast(IRPTag, runner.step("Add local tag Supplier", lambda: self._add_local_tag(element, "Supplier")))
            runner.record("tag_name", tag.name)
            runner.record("value_before", tag.value)
            resolved = cast(IRPTag, runner.step("Resolve tag with get_tag", lambda: element.get_tag("Supplier")))
            runner.step("Write value with set_tag_value", lambda: element.set_tag_value(resolved, "NXP"))
            runner.record("value_after", element.get_tag("Supplier").value)
            rejected = runner.step(
                "Show bare set_property_value is rejected",
                lambda: self._bare_property_write_is_rejected(element, "Supplier", "BOSCH"),
            )
            runner.record("property_write_rejected", str(rejected))
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class SetTagDemoAction(SessionAwareAction):
    """Run the tag example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``set-tag``."""
        super().__init__("set-tag")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("set-tag", help="Define a tag and set its value")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(SetTagDemo(app, keep=args.keep).run(), self.output_format).print()
