"""Shared helpers for the ``rhapsody-cli demo`` example actions.

Each demo reproduces one runnable example from IBM's "Getting started with
the Rational Rhapsody API" tutorial using the Python wrappers. Every run gets
its own directory under the system temporary directory.
"""

import glob
import os
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, TypedDict
from uuid import uuid4

from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.cli.formatters import OutputFormatter
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


class DemoSummary(TypedDict):
    """Structured outcome of one demo run: steps, results, and skips."""

    name: str
    steps: List[str]
    results: Dict[str, str]
    skipped: List[str]


class DemoRunner:
    """Records one demo's step outcomes and renders the final summary."""

    DEMO_ROOT = Path(tempfile.gettempdir()) / "rhapsody-cli-demo"

    def __init__(self, name: str) -> None:
        """Start an empty run for the named example."""
        self._name = name
        self._total = 0
        self._done = 0
        self._steps: List[str] = []
        self._results: Dict[str, str] = {}
        self._skipped: List[str] = []
        self._project_directory: Optional[Path] = None
        self._project_closed = False

    @property
    def name(self) -> str:
        """Return this run's example name."""
        return self._name

    @property
    def project_directory(self) -> Optional[Path]:
        """Return this run's isolated project directory, if it has been opened."""
        return self._project_directory

    @property
    def project_closed(self) -> bool:
        """Return whether the run already closed its project."""
        return self._project_closed

    def set_project_directory(self, directory: Path) -> None:
        """Associate the isolated project directory with this run."""
        self._project_directory = directory

    def mark_project_closed(self) -> None:
        """Record that the demo closed its project explicitly."""
        self._project_closed = True

    def expect_steps(self, total: int) -> None:
        """Declare how many steps this demo will attempt."""
        if total < 0:
            raise ValueError("total steps cannot be negative")
        self._total = total

    def step(self, description: str, action: Callable[[], object]) -> object:
        """Run one step, record its OK line, and return the step's value.

        Exceptions from ``action`` propagate so the CLI and integration tests
        fail loudly on the first broken example.
        """
        value = action()
        self._done += 1
        self._steps.append(f"OK   [{self._done}/{self._total}] {description}")
        return value

    def skip(self, description: str, reason: str) -> None:
        """Record a step this environment cannot run and advance the counter."""
        self._done += 1
        self._skipped.append(f"SKIP [{self._done}/{self._total}] {description}: {reason}")

    def record(self, key: str, value: object) -> None:
        """Store one named result value for tests and the CLI printout."""
        self._results[key] = str(value)

    def summary(self) -> DemoSummary:
        """Return the accumulated summary."""
        return {"name": self._name, "steps": list(self._steps), "results": dict(self._results), "skipped": list(self._skipped)}

    @staticmethod
    def _set_application_language(app: RhapsodyApplication, language: str) -> None:
        """Set the application language through the IRPApplication.language setter."""
        app.language = language

    def open_project(self, app: RhapsodyApplication, example_name: str, language: Optional[str] = None) -> IRPProject:
        """Create and open an isolated throwaway project for this demo run.

        ``save_all()`` runs before switching projects to avoid Rhapsody's modal
        save prompt. If requested, set the application language after saving the
        current project and immediately before creating the new project. The unique
        run directory prevents collisions between concurrent invocations and
        ensures cleanup can remove only this run's data.
        """
        app.save_all()
        if language is not None:
            self.step(f"Set application language to {language}", lambda: self._set_application_language(app, language))
        example_root = DemoRunner.DEMO_ROOT / example_name
        example_root.mkdir(parents=True, exist_ok=True)
        work_dir = example_root / uuid4().hex
        work_dir.mkdir(exist_ok=False)
        self.set_project_directory(work_dir)

        project_name = "Demo_" + "".join(part.capitalize() for part in example_name.split("-"))
        project = app.create_new_project(str(work_dir), project_name)
        project_file = next((path for path in (work_dir / f"{project_name}.rpyx", work_dir / f"{project_name}.rpy") if path.is_file()), None)
        if project is None:
            project_file = project_file or work_dir / f"{project_name}.rpy"
            project = app.open_project(str(project_file))
        project.allow_auto_save(1)
        self.record("project_file", project_file or work_dir / f"{project_name}.rpyx")
        self.step(f"Create and open throwaway project {project_name}", lambda: project)
        return project

    def cleanup(self, app: RhapsodyApplication, project: IRPProject, keep: bool) -> None:
        """Close and (unless kept) delete only this run's throwaway project.

        The run directory is preserved if save or close fails. Cleanup never
        suppresses COM errors and never removes a shared example directory.
        """
        if not self.project_closed:
            app.save_all()
            project.close()
            self.mark_project_closed()

        run_directory = self.project_directory
        if keep or run_directory is None:
            return

        expected_parent = (DemoRunner.DEMO_ROOT / self.name).resolve()
        resolved_directory = run_directory.resolve()
        if resolved_directory.parent != expected_parent:
            raise RuntimeError(f"refusing to remove demo directory outside {expected_parent}")
        try:
            shutil.rmtree(resolved_directory)
        except OSError as exc:
            raise RuntimeError(f"failed to remove demo run directory {resolved_directory}") from exc


class DemoSummaryPrinter:
    """Prints a demo's steps, skips and results in the requested format."""

    def __init__(self, summary: DemoSummary, output_format: str = "table") -> None:
        """Store the summary and the output format to render."""
        self._summary = summary
        self._output_format = output_format

    def print(self) -> None:
        """Render the summary on stdout."""
        if self._output_format != "table":
            data: Dict[str, object] = dict(self._summary)
            if self._output_format == "json":
                print(OutputFormatter.json_format(data))
            else:
                print(OutputFormatter.csv_format(["Field", "Value"], [[key, str(value)] for key, value in data.items()]))
            return
        for line in self._summary["steps"]:
            print(line)
        for line in self._summary["skipped"]:
            print(line)
        for key, value in self._summary["results"].items():
            print(f"{key}: {value}")


class DemoEnvironment:
    """Locates optional external tooling used by the demo actions."""

    @staticmethod
    def find_reporterplus_template(template_name: str = "Rhapsody HTML Exporter.tpl") -> Optional[Path]:
        """Locate a ReporterPLUS template, or ``None`` when ReporterPLUS is absent.

        Honors ``RHAPSODY_REPORTERPLUS_TEMPLATES`` as the templates directory.
        """
        override = os.environ.get("RHAPSODY_REPORTERPLUS_TEMPLATES")
        if override:
            candidate = Path(override) / template_name
            return candidate if candidate.exists() else None
        patterns = [
            r"C:\Program Files\IBM\Rational\Rhapsody*\ReporterPLUS\Templates",
            r"C:\Program Files (x86)\IBM\Rational\Rhapsody*\ReporterPLUS\Templates",
            r"C:\LegacyApp\Rhapsody*\ReporterPLUS\Templates",
        ]
        for pattern in patterns:
            for directory in sorted(glob.glob(pattern)):
                candidate = Path(directory) / template_name
                if candidate.exists():
                    return candidate
        return None

    @staticmethod
    def find_java_toolchain() -> Optional[Path]:
        """Locate a JDK for the build/run demo, or ``None`` when no JDK is found.

        Honors ``RHAPSODY_DEMO_JDK`` as the JDK home directory.
        """
        override = os.environ.get("RHAPSODY_DEMO_JDK")
        patterns = (
            r"C:\LegacyApp\Rhapsody*\jdk",
            r"C:\Program Files\IBM\Rational\Rhapsody*\jdk",
            r"C:\Program Files (x86)\IBM\Rational\Rhapsody*\jdk",
        )
        candidates = [Path(override)] if override else [Path(found) for pattern in patterns for found in sorted(glob.glob(pattern))]
        for candidate in candidates:
            if (candidate / "bin" / "java.exe").exists():
                return candidate
        return None
