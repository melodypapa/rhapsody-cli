"""``rhapsody-cli demo class-demo`` — PDF sections 22-39 (ClassDemo).

Covers classes, inheritance, attributes, and operations. Each PDF
``System.out.println`` checkpoint is captured in a structured demo summary.
"""

import argparse
from typing import Dict, List, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class ClassDemo:
    """PDF sections 22-39 example: classes, attributes, operations."""

    @staticmethod
    def _create_camera_inheritance(cameras: IRPPackage) -> None:
        """Create the four camera classes and wire both inheritance API styles."""
        camera = cameras.add_class("Camera")
        stills = cameras.add_class("StillsCamera")
        video = cameras.add_class("VideoCamera")
        combo = cameras.add_class("ComboCamera")
        stills.add_generalization(camera)
        video.add_generalization(camera)
        combo.add_superclass(camera)

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("class-demo")

    def _exercise_generalization_roundtrip(self, cameras: IRPPackage) -> None:
        """Delete/add generalizations and record the base vs derived views."""
        stills = cameras.find_class("StillsCamera")
        camera = cameras.find_class("Camera")
        self._runner.record("stills_base_count_initial", stills.generalizations.count)
        stills.delete_generalization(camera)
        self._runner.record("stills_base_count_after_delete", stills.generalizations.count)
        stills.add_generalization(camera)
        base_classes = stills.base_classifiers
        self._runner.record("stills_base_classes_restored", ",".join(cast(IRPClass, base_classes.get_item(index)).display_name for index in range(1, base_classes.count + 1)))
        video = cameras.find_class("VideoCamera")
        self._runner.record("video_base_name", cast(IRPGeneralization, video.generalizations.get_item(1)).base_class.display_name)
        video.delete_superclass(camera)
        self._runner.record("video_base_count_after_delete_superclass", video.generalizations.count)
        video.add_generalization(camera)
        derived = camera.derived_classifiers
        self._runner.record("derived_count", derived.count)
        self._runner.record("find_derived", camera.find_derived_classifier("StillsCamera").display_name)
        self._runner.record("find_base", stills.find_base_classifier("Camera").display_name)
        self._runner.record("find_generalization_base", stills.find_generalization("Camera").base_class.display_name)

    def _exercise_attributes(self, cameras: IRPPackage) -> None:
        """Add/delete attributes and exercise visibility/constant/static/reference."""
        camera = cameras.find_class("Camera")
        resolution = camera.add_attribute("maxResolution")
        camera.add_attribute("weight")
        camera.add_attribute("internalMemory")
        camera.add_attribute("color")
        self._runner.record("attribute_count", camera.attributes.count)
        camera.delete_attribute(camera.find_attribute("weight"))
        self._runner.record("attribute_count_after_delete", camera.attributes.count)
        self._runner.record("resolution_visibility_default", resolution.visibility)
        resolution.visibility = "private"
        self._runner.record("resolution_visibility_after", resolution.visibility)
        internal = camera.find_attribute("internalMemory")
        internal.is_constant = True
        internal.is_static = True
        self._runner.record("internal_is_constant", internal.is_constant)
        self._runner.record("internal_is_static", internal.is_static)
        color = camera.find_attribute("color")
        color.is_reference = True
        self._runner.record("color_is_reference", color.is_reference)
        stills = cameras.find_class("StillsCamera")
        stills.add_attribute("hasTimer")
        self._runner.record("stills_own_attributes", stills.attributes.count)
        self._runner.record("stills_attributes_including_bases", stills.get_attributes_including_bases().count)

    def _exercise_operations(self, cameras: IRPPackage) -> None:
        """Add/delete operations and exercise trigger/ctor/dtor/final/body/returns."""
        camera = cameras.find_class("Camera")
        take_picture = camera.add_operation("takePicture")
        set_resolution = camera.add_operation("setResolution")
        wind_film = camera.add_operation("windFilm")
        camera.add_triggered_operation("checkBatteryStrength")
        camera.add_destructor()
        camera.add_constructor("a, int, b, int")
        operations = camera.operations
        self._runner.record("operation_count", operations.count)
        kinds: Dict[str, str] = {}
        for index in range(1, operations.count + 1):
            operation = cast(IRPOperation, operations.get_item(index))
            if operation.is_trigger == 1:
                kinds[operation.display_name] = "triggered"
            elif operation.is_dtor == 1:
                kinds[operation.display_name] = "destructor"
            elif operation.is_ctor == 1:
                kinds[operation.display_name] = "constructor"
        self._runner.record("operation_kinds", ",".join(f"{name}:{kind}" for name, kind in sorted(kinds.items())))
        set_resolution.is_final = True
        finals: List[str] = []
        for index in range(1, operations.count + 1):
            operation = cast(IRPOperation, operations.get_item(index))
            if operation.is_final == 1:
                finals.append(operation.display_name)
        self._runner.record("final_operations", ",".join(finals))
        camera.delete_destructor()
        camera.delete_operation(wind_film)
        self._runner.record("operation_count_after_deletes", camera.operations.count)
        take_picture.body = "openShutter();\ncloseShutter();"
        self._runner.record("take_picture_body", take_picture.body)
        self._runner.record("take_picture_return_type", take_picture.returns.display_name)
        self._runner.record("set_resolution_visibility_default", set_resolution.visibility)
        set_resolution.visibility = "Private"
        self._runner.record("set_resolution_visibility_after", set_resolution.visibility)

    def _populate_class_diagram(self, cameras: IRPPackage) -> None:
        """Populate the closing class diagram with inheritance relations."""
        diagram = cameras.add_object_model_diagram("Classes in Cameras package")
        relation_types = self._app.create_new_collection()
        relation_types.set_size(1)
        relation_types.set_string(1, "Inheritance")
        diagram.populate_diagram(cameras.classes, relation_types, "fromto")

    def run(self) -> DemoSummary:
        """Run the PDF ClassDemo example and return the summary."""
        runner = self._runner
        runner.expect_steps(7)
        project = runner.open_project(self._app, "class-demo")
        try:
            cameras = cast(IRPPackage, runner.step("Add package Cameras", lambda: project.add_package("Cameras")))

            runner.step(
                "Create Camera/StillsCamera/VideoCamera/ComboCamera with inheritance (both API styles)",
                lambda: ClassDemo._create_camera_inheritance(cameras),
            )

            runner.step(
                "Generalization round-trip: delete/add, base vs generalization views, find helpers",
                lambda: self._exercise_generalization_roundtrip(cameras),
            )

            runner.step(
                "Attributes: add/delete, visibility, constant/static/reference, including-bases",
                lambda: self._exercise_attributes(cameras),
            )

            runner.step(
                "Operations: add/triggered/ctor/dtor, final, delete, body, returns, visibility",
                lambda: self._exercise_operations(cameras),
            )

            runner.step("Populate closing class diagram (PDF: ClassDemo closing snippet)", lambda: self._populate_class_diagram(cameras))
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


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
        DemoSummaryPrinter(ClassDemo(app, keep=args.keep).run(), self.output_format).print()
