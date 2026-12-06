"""``rhapsody-cli demo collection-tricks`` — PDF sections 10-13.

Exercise collection mutation, 1-based indexing, and diagram population with
relation types.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF CollectionHandler example and return the summary."""
    runner = DemoRunner("collection-tricks")
    runner.expect_steps(11)
    project = open_demo_project(app, runner, "collection-tricks")
    try:
        vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

        def _populate_model() -> None:
            for class_name in ("Car", "Jeep", "Convertible", "Bus", "Truck"):
                vehicles.add_class(class_name)
            air_vehicles = project.add_package("Air_Vehicles")
            air_vehicles.add_class("Helicopter")
            convertible = vehicles.find_class("Convertible")
            car = vehicles.find_class("Car")
            convertible.add_generalization(car)

        runner.step("Create vehicle classes and Convertible generalization", _populate_model)
        runner.step("Save project (PDF: prj.save)", lambda: project.save())

        class_collection = cast(IRPCollection, runner.step("Get Vehicles classes collection (PDF: vehiclePackage.getClasses)", lambda: vehicles.classes))
        names = [cast(IRPClass, class_collection.get_item(index)).display_name for index in range(1, class_collection.count + 1)]
        runner.record("initial_contents", ",".join(sorted(names)))
        runner.record("initial_count", class_collection.count)

        runner.step("Empty the collection (PDF: classCollection.empty)", lambda: class_collection.empty())
        runner.record("after_empty_count", class_collection.count)

        def _add_two() -> None:
            class_collection.add_item(vehicles.find_class("Car"))
            class_collection.add_item(vehicles.find_class("Jeep"))

        runner.step("addItem Car + Jeep", _add_two)
        runner.record("after_add_count", class_collection.count)
        runner.record("item_1", cast(IRPClass, class_collection.get_item(1)).display_name)
        runner.record("item_2", cast(IRPClass, class_collection.get_item(2)).display_name)

        def _extend() -> None:
            class_collection.set_size(5)
            class_collection.set_model_element(3, vehicles.find_class("Bus"))
            class_collection.set_model_element(4, vehicles.find_class("Convertible"))
            class_collection.set_model_element(5, vehicles.find_class("Truck"))

        runner.step("setSize(5) + setModelElement positions 3-5", _extend)
        runner.record("after_extend_count", class_collection.count)
        position_names = [cast(IRPClass, class_collection.get_item(index)).display_name for index in range(1, class_collection.count + 1)]
        runner.record("position_names", ",".join(position_names))

        diagram = cast(IRPDiagram, runner.step("Add object model diagram (PDF: addObjectModelDiagram)", lambda: vehicles.add_object_model_diagram("Classes in Vehicles package")))

        def _relation_types() -> IRPCollection:
            relation_types = app.create_new_collection()
            relation_types.set_size(2)
            relation_types.set_string(1, "Inheritance")
            relation_types.set_string(2, "Dependency")
            return relation_types

        relation_types = cast(IRPCollection, runner.step("createNewCollection + setString Inheritance/Dependency", _relation_types))
        runner.step("populateDiagram(classes, relations, fromto)", lambda: diagram.populate_diagram(vehicles.classes, relation_types, "fromto"))
        runner.record("diagram_elements", diagram.get_elements_in_diagram().count)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


class CollectionTricksDemoAction(SessionAwareAction):
    """Run the PDF CollectionHandler example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``collection-tricks``."""
        super().__init__("collection-tricks")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("collection-tricks", help="PDF sections 10-13: full IRPCollection walkthrough")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep), self.output_format)
