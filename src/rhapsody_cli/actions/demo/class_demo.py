"""``rhapsody-cli demo class-demo`` — PDF sections 22-39 (ClassDemo).

Covers classes, inheritance, attributes, and operations. Each PDF
``System.out.println`` checkpoint is captured in a structured demo summary.
"""

import argparse
from typing import Dict, List, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


def run(app: RhapsodyApplication, keep: bool = False) -> DemoSummary:
    """Run the PDF ClassDemo example and return the summary."""
    runner = DemoRunner("class-demo")
    runner.expect_steps(7)
    project = open_demo_project(app, runner, "class-demo")
    try:
        cameras = cast(IRPPackage, runner.step("Add package Cameras", lambda: project.add_package("Cameras")))

        def _classes() -> None:
            camera = cameras.add_class("Camera")
            stills = cameras.add_class("StillsCamera")
            video = cameras.add_class("VideoCamera")
            combo = cameras.add_class("ComboCamera")
            stills.add_generalization(camera)
            video.add_generalization(camera)
            combo.add_superclass(camera)

        runner.step("Create Camera/StillsCamera/VideoCamera/ComboCamera with inheritance (both API styles)", _classes)

        def _generalization_roundtrip() -> None:
            stills = cameras.find_class("StillsCamera")
            camera = cameras.find_class("Camera")
            runner.record("stills_base_count_initial", stills.generalizations.count)
            stills.delete_generalization(camera)
            runner.record("stills_base_count_after_delete", stills.generalizations.count)
            stills.add_generalization(camera)
            base_classes = stills.base_classifiers
            runner.record("stills_base_classes_restored", ",".join(cast(IRPClass, base_classes.get_item(index)).display_name for index in range(1, base_classes.count + 1)))
            video = cameras.find_class("VideoCamera")
            runner.record("video_base_name", cast(IRPGeneralization, video.generalizations.get_item(1)).base_class.display_name)
            video.delete_superclass(camera)
            runner.record("video_base_count_after_delete_superclass", video.generalizations.count)
            video.add_generalization(camera)
            derived = camera.derived_classifiers
            runner.record("derived_count", derived.count)
            runner.record("find_derived", camera.find_derived_classifier("StillsCamera").display_name)
            runner.record("find_base", stills.find_base_classifier("Camera").display_name)
            runner.record("find_generalization_base", stills.find_generalization("Camera").base_class.display_name)

        runner.step("Generalization round-trip: delete/add, base vs generalization views, find helpers", _generalization_roundtrip)

        def _attributes() -> None:
            camera = cameras.find_class("Camera")
            resolution = camera.add_attribute("maxResolution")
            camera.add_attribute("weight")
            camera.add_attribute("internalMemory")
            camera.add_attribute("color")
            runner.record("attribute_count", camera.attributes.count)
            camera.delete_attribute(camera.find_attribute("weight"))
            runner.record("attribute_count_after_delete", camera.attributes.count)
            runner.record("resolution_visibility_default", resolution.visibility)
            resolution.visibility = "private"
            runner.record("resolution_visibility_after", resolution.visibility)
            internal = camera.find_attribute("internalMemory")
            internal.is_constant = True
            internal.is_static = True
            runner.record("internal_is_constant", internal.is_constant)
            runner.record("internal_is_static", internal.is_static)
            color = camera.find_attribute("color")
            color.is_reference = True
            runner.record("color_is_reference", color.is_reference)
            stills = cameras.find_class("StillsCamera")
            stills.add_attribute("hasTimer")
            runner.record("stills_own_attributes", stills.attributes.count)
            runner.record("stills_attributes_including_bases", stills.get_attributes_including_bases().count)

        runner.step("Attributes: add/delete, visibility, constant/static/reference, including-bases", _attributes)

        def _operations() -> None:
            camera = cameras.find_class("Camera")
            take_picture = camera.add_operation("takePicture")
            set_resolution = camera.add_operation("setResolution")
            wind_film = camera.add_operation("windFilm")
            camera.add_triggered_operation("checkBatteryStrength")
            camera.add_destructor()
            camera.add_constructor("a, int, b, int")
            operations = camera.operations
            runner.record("operation_count", operations.count)
            kinds: Dict[str, str] = {}
            for index in range(1, operations.count + 1):
                operation = cast(IRPOperation, operations.get_item(index))
                if operation.is_trigger == 1:
                    kinds[operation.display_name] = "triggered"
                elif operation.is_dtor == 1:
                    kinds[operation.display_name] = "destructor"
                elif operation.is_ctor == 1:
                    kinds[operation.display_name] = "constructor"
            runner.record("operation_kinds", ",".join(f"{name}:{kind}" for name, kind in sorted(kinds.items())))
            set_resolution.is_final = True
            finals: List[str] = []
            for index in range(1, operations.count + 1):
                operation = cast(IRPOperation, operations.get_item(index))
                if operation.is_final == 1:
                    finals.append(operation.display_name)
            runner.record("final_operations", ",".join(finals))
            camera.delete_destructor()
            camera.delete_operation(wind_film)
            runner.record("operation_count_after_deletes", camera.operations.count)
            take_picture.body = "openShutter();\ncloseShutter();"
            runner.record("take_picture_body", take_picture.body)
            runner.record("take_picture_return_type", take_picture.returns.display_name)
            runner.record("set_resolution_visibility_default", set_resolution.visibility)
            set_resolution.visibility = "Private"
            runner.record("set_resolution_visibility_after", set_resolution.visibility)

        runner.step("Operations: add/triggered/ctor/dtor, final, delete, body, returns, visibility", _operations)

        def _diagram() -> None:
            diagram = cameras.add_object_model_diagram("Classes in Cameras package")
            relation_types = app.create_new_collection()
            relation_types.set_size(1)
            relation_types.set_string(1, "Inheritance")
            diagram.populate_diagram(cameras.classes, relation_types, "fromto")

        runner.step("Populate closing class diagram (PDF: ClassDemo closing snippet)", _diagram)
        return runner.summary()
    finally:
        cleanup_demo_project(app, project, runner, keep)


class ClassDemoDemoAction(SessionAwareAction):
    """Run the PDF ClassDemo example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``class-demo``."""
        super().__init__("class-demo")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("class-demo", help="PDF section 22: classes, attributes, operations walkthrough")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(run(app, keep=args.keep), self.output_format)
