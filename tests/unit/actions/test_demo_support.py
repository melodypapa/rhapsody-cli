"""Unit tests for demo scaffolding: runner, project lifecycle, and discovery."""

import json
from pathlib import Path
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo.support import DemoEnvironment, DemoRunner, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


def test_runner_records_step_outcomes_and_results() -> None:
    runner = DemoRunner("unit")
    runner.expect_steps(2)

    value = runner.step("First step", lambda: "car")
    runner.record("first", value)
    runner.skip("Second step", "not available")

    summary = runner.summary()
    assert summary["name"] == "unit"
    assert summary["steps"] == ["OK   [1/2] First step"]
    assert summary["results"] == {"first": "car"}
    assert summary["skipped"] == ["SKIP [2/2] Second step: not available"]


def test_runner_skip_advances_the_step_number() -> None:
    runner = DemoRunner("unit")
    runner.expect_steps(3)

    runner.skip("Optional first step", "not installed")
    runner.step("Next available step", lambda: None)

    assert runner.summary()["skipped"] == ["SKIP [1/3] Optional first step: not installed"]
    assert runner.summary()["steps"] == ["OK   [2/3] Next available step"]


def test_runner_step_propagates_exceptions_without_recording_success() -> None:
    runner = DemoRunner("unit")

    def boom() -> object:
        raise RuntimeError("com broke")

    with pytest.raises(RuntimeError, match="com broke"):
        runner.step("Boom", boom)

    assert runner.summary()["steps"] == []


def test_demo_root_is_under_system_temp() -> None:
    assert DemoRunner.DEMO_ROOT.name == "rhapsody-cli-demo"
    assert Path(DemoRunner.DEMO_ROOT.anchor) != Path(".")


def test_open_and_cleanup_use_an_isolated_run_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    example_root = tmp_path / "model-elements"
    example_root.mkdir()
    sentinel = example_root / "do-not-delete.txt"
    sentinel.write_text("user data", encoding="utf-8")

    project = MagicMock()
    app = MagicMock()

    def create_project(directory: str, project_name: str) -> IRPProject:
        (Path(directory) / f"{project_name}.rpyx").touch()
        return cast(IRPProject, project)

    app.create_new_project.side_effect = create_project
    app.open_project.return_value = project
    runner = DemoRunner("model-elements")
    runner.expect_steps(1)

    opened = runner.open_project(cast(RhapsodyApplication, app), "model-elements")
    run_dir = runner.project_directory
    assert opened is project
    assert run_dir is not None
    assert run_dir.parent == example_root
    assert run_dir.exists()
    project_file = run_dir / "Demo_ModelElements.rpyx"
    app.open_project.assert_not_called()
    assert runner.summary()["results"]["project_file"] == str(project_file)
    app.save_all.assert_called_once()

    runner.cleanup(cast(RhapsodyApplication, app), opened, keep=False)

    assert not run_dir.exists()
    assert sentinel.read_text(encoding="utf-8") == "user data"
    project.close.assert_called_once()


def test_open_demo_project_sets_language_after_saving_existing_projects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    events: list[str] = []
    project = MagicMock()

    class FakeApplication:
        def __init__(self) -> None:
            self._language = "C++"

        @property
        def language(self) -> str:
            return self._language

        @language.setter
        def language(self, value: str) -> None:
            events.append(f"language:{value}")
            self._language = value

        def save_all(self) -> None:
            events.append("save")

        def create_new_project(self, project_location: str, project_name: str) -> IRPProject:
            events.append("create")
            (Path(project_location) / f"{project_name}.rpyx").touch()
            return cast(IRPProject, project)

    app = cast(RhapsodyApplication, FakeApplication())
    runner = DemoRunner("build-run")
    runner.expect_steps(2)

    runner.open_project(app, "build-run", language="Java")

    assert events == ["save", "language:Java", "create"]
    assert runner.summary()["steps"][0] == "OK   [1/2] Set application language to Java"


def test_cleanup_preserves_run_directory_when_close_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    app = MagicMock()
    project = MagicMock()
    project.close.side_effect = RuntimeError("close failed")
    runner = DemoRunner("unit")
    run_dir = tmp_path / "unit" / "run"
    run_dir.mkdir(parents=True)
    runner.set_project_directory(run_dir)

    with pytest.raises(RuntimeError, match="close failed"):
        runner.cleanup(cast(RhapsodyApplication, app), cast(IRPProject, project), keep=False)

    assert run_dir.exists()


def test_cleanup_skips_a_project_already_closed_by_the_demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    app = MagicMock()
    project = MagicMock()
    runner = DemoRunner("unit")
    run_dir = tmp_path / "unit" / "run"
    run_dir.mkdir(parents=True)
    runner.set_project_directory(run_dir)
    runner.mark_project_closed()

    runner.cleanup(cast(RhapsodyApplication, app), cast(IRPProject, project), keep=True)

    app.save_all.assert_not_called()
    project.close.assert_not_called()


def test_cleanup_reports_run_directory_removal_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    app = MagicMock()
    project = MagicMock()
    runner = DemoRunner("unit")
    run_dir = tmp_path / "unit" / "run"
    run_dir.mkdir(parents=True)
    runner.set_project_directory(run_dir)

    def fail_removal(path: Path) -> None:
        raise OSError("permission denied")

    monkeypatch.setattr("rhapsody_cli.actions.demo.support.shutil.rmtree", fail_removal)

    with pytest.raises(RuntimeError, match="failed to remove demo run directory"):
        runner.cleanup(cast(RhapsodyApplication, app), cast(IRPProject, project), keep=False)


def test_find_reporterplus_template_honors_env_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    template = tmp_path / "Rhapsody HTML Exporter.tpl"
    template.write_text("template", encoding="utf-8")
    monkeypatch.setenv("RHAPSODY_REPORTERPLUS_TEMPLATES", str(tmp_path))

    assert DemoEnvironment.find_reporterplus_template() == template


def test_find_java_toolchain_returns_none_without_jdk(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RHAPSODY_DEMO_JDK", str(tmp_path))

    assert DemoEnvironment.find_java_toolchain() is None


def test_find_java_toolchain_accepts_valid_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    java = tmp_path / "bin" / "java.exe"
    java.parent.mkdir()
    java.touch()
    monkeypatch.setenv("RHAPSODY_DEMO_JDK", str(tmp_path))

    assert DemoEnvironment.find_java_toolchain() == tmp_path


def test_print_summary_writes_steps_skips_and_results(capsys: pytest.CaptureFixture[str]) -> None:
    runner = DemoRunner("unit")
    runner.expect_steps(2)
    runner.step("Only step", lambda: None)
    runner.skip("Optional step", "not installed")
    runner.record("answer", 42)
    DemoSummaryPrinter(runner.summary()).print()

    out = capsys.readouterr().out
    assert "OK   [1/2] Only step" in out
    assert "SKIP [2/2] Optional step: not installed" in out
    assert "answer: 42" in out


def test_print_summary_json(capsys: pytest.CaptureFixture[str]) -> None:
    runner = DemoRunner("unit")
    runner.step("Only step", lambda: None)
    runner.record("answer", 42)
    DemoSummaryPrinter(runner.summary(), "json").print()

    payload = json.loads(capsys.readouterr().out)
    assert payload["name"] == "unit"
    assert payload["results"] == {"answer": "42"}


def test_print_summary_csv(capsys: pytest.CaptureFixture[str]) -> None:
    runner = DemoRunner("unit")
    runner.step("Only step", lambda: None)
    DemoSummaryPrinter(runner.summary(), "csv").print()

    out = capsys.readouterr().out
    assert "Field,Value" in out
    assert "name,unit" in out


def test_expect_steps_rejects_negative_totals() -> None:
    """A negative declared total is a caller bug."""
    runner = DemoRunner("support")
    with pytest.raises(ValueError, match="total steps cannot be negative"):
        runner.expect_steps(-1)


def test_cleanup_refuses_directories_outside_the_run_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A project directory outside DEMO_ROOT/<name> is never removed."""
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    runner = DemoRunner("support")
    runner.set_project_directory(tmp_path / "elsewhere" / "run")
    app = MagicMock()
    project = MagicMock()

    with pytest.raises(RuntimeError, match="refusing to remove demo directory outside"):
        runner.cleanup(app, project, keep=False)

    project.close.assert_called_once_with()
    assert not (tmp_path / "elsewhere").exists()


def test_find_reporterplus_template_returns_none_for_missing_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An override directory without the template yields None."""
    monkeypatch.setenv("RHAPSODY_REPORTERPLUS_TEMPLATES", str(tmp_path))
    assert DemoEnvironment.find_reporterplus_template() is None


def test_find_reporterplus_template_scans_glob_patterns(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Without an override, the Windows glob patterns decide; a hit returns the candidate."""
    monkeypatch.delenv("RHAPSODY_REPORTERPLUS_TEMPLATES", raising=False)
    monkeypatch.setattr("rhapsody_cli.actions.demo.support.glob.glob", lambda pattern: [str(tmp_path / "Rhapsody 10.0.3")])
    template = tmp_path / "Rhapsody 10.0.3" / "Rhapsody HTML Exporter.tpl"
    template.parent.mkdir()
    template.write_text("tpl", encoding="utf-8")

    assert DemoEnvironment.find_reporterplus_template() == template

    monkeypatch.setattr("rhapsody_cli.actions.demo.support.glob.glob", lambda pattern: [])
    assert DemoEnvironment.find_reporterplus_template() is None
