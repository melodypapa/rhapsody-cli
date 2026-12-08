"""``rhapsody-cli demo build-run`` — PDF sections 14-19.

Generates, builds, and runs the HelloWorld model. Explicitly targets Java
because new projects can default to C++; skips cleanly when no JDK is available.
"""

import argparse
from pathlib import Path
from typing import List, Optional, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoEnvironment, DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component import IRPComponent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration import IRPConfiguration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class BuildRunDemo:
    """PDF sections 14-19 example: generate, build, run the application."""

    @staticmethod
    def _project_file(project: IRPProject) -> str:
        """Return the saved project file path from its Rhapsody unit properties."""
        return str(Path(project.current_directory) / project.filename)

    @staticmethod
    def _restore_open_projects(app: RhapsodyApplication, project_files: List[str], active_project_file: Optional[str], language: str) -> None:
        """Reopen the user's saved projects and restore the active project and language."""
        app.language = language
        open_projects = cast(List[IRPProject], list(app.projects))
        projects_by_file = {BuildRunDemo._project_file(project): project for project in open_projects}
        active_project: Optional[IRPProject] = None
        for project_file in project_files:
            project = projects_by_file.get(project_file)
            if project is None:
                project = app.open_project(project_file)
                projects_by_file[project_file] = project
            if project_file == active_project_file:
                active_project = project
        if active_project is not None:
            active_project.become_active_project()

    @staticmethod
    def _add_display_text_operation(writer: IRPClass) -> IRPOperation:
        """Add the displayText operation with the tutorial's print body."""
        operation = writer.add_operation("displayText")
        operation.body = 'System.out.println("Hello World from Rational Rhapsody");'
        return operation

    @staticmethod
    def _set_initialization_code(configuration: IRPConfiguration) -> None:
        """Set the configuration's initialization code (initializationCode property)."""
        configuration.initialization_code = "p_Writer.displayText();"

    @staticmethod
    def _set_build_type(component: IRPComponent) -> None:
        """Set the component build type to executable (buildType property)."""
        component.build_type = "executable"

    @staticmethod
    def _set_build_set(configuration: IRPConfiguration) -> None:
        """Set the configuration build set to debug (buildSet property)."""
        configuration.build_set = "debug"

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("build-run")

    def run(self) -> DemoSummary:
        """Run the PDF build/run example and return the summary."""
        app = self._app
        runner = self._runner
        previous_language = app.language
        previous_projects = cast(List[IRPProject], list(app.projects))
        previous_active_project = app.active_project()
        project_files: List[str] = []
        active_project_file = BuildRunDemo._project_file(previous_active_project) if previous_active_project is not None else None
        project: Optional[IRPProject] = None
        runner.expect_steps(16)
        try:
            app.save_all()
            for previous_project in previous_projects:
                project_file = BuildRunDemo._project_file(previous_project)
                if project_file not in project_files:
                    project_files.append(project_file)
            if active_project_file is not None and active_project_file not in project_files:
                project_files.append(active_project_file)
                if previous_active_project is not None:
                    previous_projects.append(previous_active_project)
            for previous_project in previous_projects:
                previous_project.close()

            project = runner.open_project(app, "build-run", language="Java")
            if DemoEnvironment.find_java_toolchain() is None:
                runner.skip("Build and run", "no JDK found (set RHAPSODY_DEMO_JDK)")
                return runner.summary()

            hello = cast(IRPPackage, runner.step("Add package HelloWorld", lambda: project.add_package("HelloWorld")))
            writer = cast(IRPClass, runner.step("Add class Writer", lambda: hello.add_class("Writer")))

            runner.step("Add displayText operation with a print body", lambda: BuildRunDemo._add_display_text_operation(writer))
            configuration = cast(IRPConfiguration, runner.step("Get active configuration", lambda: project.active_configuration))
            runner.step("addInitialInstance(Writer) (PDF: activeCfg.addInitialInstance)", lambda: configuration.add_initial_instance(writer))

            runner.step("setInitializationCode p_Writer.displayText()", lambda: BuildRunDemo._set_initialization_code(configuration))
            component = cast(IRPComponent, runner.step("Get active component", lambda: project.active_component))

            runner.step("setBuildType executable (PDF: IRPComponent.setBuildType)", lambda: BuildRunDemo._set_build_type(component))

            runner.step("setBuildSet debug (PDF: IRPConfiguration.setBuildSet)", lambda: BuildRunDemo._set_build_set(configuration))
            runner.step("Save project and subunits before generation", lambda: project.save())
            runner.step("generate()", lambda: app.generate())
            runner.step("build()", lambda: app.build())
            runner.step("runApplication()", lambda: app.run_application())
            runner.step("terminateApplication()", lambda: app.terminate_application())
            runner.record("ran", True)
            return runner.summary()
        finally:
            try:
                if project is not None:
                    runner.cleanup(app, project, self._keep)
            finally:
                BuildRunDemo._restore_open_projects(app, project_files, active_project_file, previous_language)


class BuildRunDemoAction(SessionAwareAction):
    """Run the PDF build/run example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``build-run``."""
        super().__init__("build-run")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("build-run", help="PDF section 14: generate, build, run the application")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project and build output")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(BuildRunDemo(app, keep=args.keep).run(), self.output_format).print()
