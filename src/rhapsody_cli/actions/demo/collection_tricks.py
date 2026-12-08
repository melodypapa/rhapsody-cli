"""``rhapsody-cli demo collection-tricks`` — PDF sections 10-13.

Exercise collection mutation, 1-based indexing, and diagram population with
relation types.
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class CollectionTricksDemo:
    """PDF sections 10-13 example: full IRPCollection walkthrough."""

    @staticmethod
    def _populate_vehicle_model(project: IRPProject, vehicles: IRPPackage) -> None:
        """Create the vehicle classes, the Air_Vehicles sibling package, and one generalization."""
        for class_name in ("Car", "Jeep", "Convertible", "Bus", "Truck"):
            vehicles.add_class(class_name)
        air_vehicles = project.add_package("Air_Vehicles")
        air_vehicles.add_class("Helicopter")
        convertible = vehicles.find_class("Convertible")
        car = vehicles.find_class("Car")
        convertible.add_generalization(car)

    @staticmethod
    def _add_car_and_jeep(class_collection: IRPCollection, vehicles: IRPPackage) -> None:
        """Re-add Car and Jeep to the emptied collection."""
        class_collection.add_item(vehicles.find_class("Car"))
        class_collection.add_item(vehicles.find_class("Jeep"))

    @staticmethod
    def _extend_collection(class_collection: IRPCollection, vehicles: IRPPackage) -> None:
        """Grow the collection to five positions and fill slots 3-5 by index."""
        class_collection.set_size(5)
        class_collection.set_model_element(3, vehicles.find_class("Bus"))
        class_collection.set_model_element(4, vehicles.find_class("Convertible"))
        class_collection.set_model_element(5, vehicles.find_class("Truck"))

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("collection-tricks")

    def _build_relation_types(self) -> IRPCollection:
        """Build the Inheritance/Dependency relation-type collection for populateDiagram."""
        relation_types = self._app.create_new_collection()
        relation_types.set_size(2)
        relation_types.set_string(1, "Inheritance")
        relation_types.set_string(2, "Dependency")
        return relation_types

    def run(self) -> DemoSummary:
        """Run the PDF CollectionHandler example and return the summary."""
        runner = self._runner
        runner.expect_steps(11)
        project = runner.open_project(self._app, "collection-tricks")
        try:
            vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

            runner.step("Create vehicle classes and Convertible generalization", lambda: CollectionTricksDemo._populate_vehicle_model(project, vehicles))
            runner.step("Save project (PDF: prj.save)", lambda: project.save())

            class_collection = cast(IRPCollection, runner.step("Get Vehicles classes collection (PDF: vehiclePackage.getClasses)", lambda: vehicles.classes))
            names = [cast(IRPClass, class_collection.get_item(index)).display_name for index in range(1, class_collection.count + 1)]
            runner.record("initial_contents", ",".join(sorted(names)))
            runner.record("initial_count", class_collection.count)

            runner.step("Empty the collection (PDF: classCollection.empty)", lambda: class_collection.empty())
            runner.record("after_empty_count", class_collection.count)

            runner.step("addItem Car + Jeep", lambda: CollectionTricksDemo._add_car_and_jeep(class_collection, vehicles))
            runner.record("after_add_count", class_collection.count)
            runner.record("item_1", cast(IRPClass, class_collection.get_item(1)).display_name)
            runner.record("item_2", cast(IRPClass, class_collection.get_item(2)).display_name)

            runner.step("setSize(5) + setModelElement positions 3-5", lambda: CollectionTricksDemo._extend_collection(class_collection, vehicles))
            runner.record("after_extend_count", class_collection.count)
            position_names = [cast(IRPClass, class_collection.get_item(index)).display_name for index in range(1, class_collection.count + 1)]
            runner.record("position_names", ",".join(position_names))

            diagram = cast(IRPDiagram, runner.step("Add object model diagram (PDF: addObjectModelDiagram)", lambda: vehicles.add_object_model_diagram("Classes in Vehicles package")))

            relation_types = cast(IRPCollection, runner.step("createNewCollection + setString Inheritance/Dependency", lambda: self._build_relation_types()))
            runner.step("populateDiagram(classes, relations, fromto)", lambda: diagram.populate_diagram(vehicles.classes, relation_types, "fromto"))
            runner.record("diagram_elements", diagram.get_elements_in_diagram().count)
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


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
        DemoSummaryPrinter(CollectionTricksDemo(app, keep=args.keep).run(), self.output_format).print()
