"""``rhapsody-cli demo reports`` — PDF sections 17-21 (ExtractInfo).

Basic report (app.report), diagram exports (getPicture EMF, getPictureAs
JPG), and the ReporterPLUS generateReport step — skipped when no templates
are installed (true on machines without ReporterPLUS).
"""

import argparse
from typing import cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, cleanup_demo_project, find_reporterplus_template, open_demo_project, print_summary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class ReportsDemo:
    """PDF sections 17-21 example: reports and diagram picture export."""

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("reports")

    def _build_vehicles_model(self, vehicles: IRPPackage) -> IRPDiagram:
        """Build the Vehicles classes and the populated object model diagram."""
        car = vehicles.add_class("Car")
        jeep = vehicles.add_class("Jeep")
        convertible = vehicles.add_class("Convertible")
        cool_jeep = vehicles.add_class("CoolJeep")
        jeep.add_generalization(car)
        convertible.add_generalization(car)
        cool_jeep.add_generalization(jeep)
        omd = cast(IRPDiagram, vehicles.add_object_model_diagram("vehicle_omd"))
        relation_types = self._app.create_new_collection()
        relation_types.set_size(1)
        relation_types.set_string(1, "Inheritance")
        omd.populate_diagram(vehicles.classes, relation_types, "fromto")
        return omd

    def run(self) -> DemoSummary:
        """Run the PDF ExtractInfo example and return the summary."""
        app = self._app
        runner = self._runner
        runner.expect_steps(8)
        project = open_demo_project(app, runner, "reports")
        try:
            vehicles = cast(IRPPackage, runner.step("Add package Vehicles", lambda: project.add_package("Vehicles")))

            omd = cast(IRPDiagram, runner.step("Build Vehicles model + populated OMD (PDF: ExtractInfo setup)", lambda: self._build_vehicles_model(vehicles)))
            runner.step("Save project (PDF: prj.save)", lambda: project.save())

            project_directory = runner.project_directory
            if project_directory is None:
                raise RuntimeError("reports demo project directory was not initialized")
            out_dir = project_directory / "reports_and_pictures"
            out_dir.mkdir(parents=True, exist_ok=True)

            report_base = out_dir / "project_report"
            runner.step("app.report RTF (PDF: app.report)", lambda: app.report("RTF", str(report_base)))
            runner.record("rtf_written", report_base.with_suffix(".rtf").exists())

            emf_path = out_dir / "omd.emf"
            runner.step("getPicture EMF (PDF: vehicleOmd.getPicture)", lambda: omd.get_picture(str(emf_path)))
            runner.record("emf_written", emf_path.exists())

            jpg_path = out_dir / "omd.jpg"
            empty_map = app.create_new_collection()
            runner.step("getPictureAs JPG (PDF: vehicleOmd.getPictureAs)", lambda: omd.get_picture_as(str(jpg_path), "JPG", 0, empty_map))
            runner.record("jpg_written", jpg_path.exists())

            template = find_reporterplus_template()
            if template is None:
                runner.skip("ReporterPLUS generateReport", "no ReporterPLUS templates found (set RHAPSODY_REPORTERPLUS_TEMPLATES)")
            else:
                report_path = out_dir / "project_report_rep_plus"
                runner.step("generateReport via ReporterPLUS (PDF: prj.generateReport)", lambda: project.generate_report("", str(template), "html", str(report_path), 0, 1))
                runner.record("reporterplus_used", template)
            return runner.summary()
        finally:
            cleanup_demo_project(app, project, runner, self._keep)


class ReportsDemoAction(SessionAwareAction):
    """Run the PDF ExtractInfo example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``reports``."""
        super().__init__("reports")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("reports", help="PDF section 17: reports and diagram picture export")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project, report, and pictures")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        print_summary(ReportsDemo(app, keep=args.keep).run(), self.output_format)
