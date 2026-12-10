"""`codegen generate|build|clean` — thin dispatch over IRPApplication (Task 8).

Wrappers verified: generate (:372), generate_entire_project (:398),
generate_elements(elements) (:384), build (:715), build_entire_project
(:726), clean (:811). `--dry-run` prints the planned call without invoking
COM. build/clean have no element-level equivalent → validation error on
`--scope element`.
"""

import argparse
import json
from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.codegen.build import CodegenBuildAction
from rhapsody_cli.actions.codegen.clean import CodegenCleanAction
from rhapsody_cli.actions.codegen.generate import CodegenGenerateAction
from rhapsody_cli.cli.cli import build_registry, build_root_parser
from rhapsody_cli.exceptions import CliExecutionError


def test_generate_default_runs_generate_entire_project() -> None:
    action = CodegenGenerateAction()
    app = MagicMock()
    args = MagicMock(scope=None, dry_run=False, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.generate_entire_project.assert_called_once_with()


def test_generate_scope_element_uses_generate_elements() -> None:
    action = CodegenGenerateAction()
    app = MagicMock()
    args = MagicMock(scope="Pkg/Class", dry_run=False, format="json")
    elements = MagicMock()

    with patch.object(action, "_connect_app", return_value=app):
        with patch.object(action, "_resolve_container_or_element", return_value=elements):
            action.execute(args)

    collection = app.generate_elements.call_args.args[0]
    collection.add_item.assert_called_once_with(elements)


def test_generate_dry_run_prints_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    action = CodegenGenerateAction()
    app = MagicMock()
    args = MagicMock(scope=None, dry_run=True, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.generate_entire_project.assert_not_called()
    import json as _json

    assert _json.loads(capsys.readouterr().out)["planned"] == "generate_entire_project()"


def test_build_default_runs_build_entire_project() -> None:
    action = CodegenBuildAction()
    app = MagicMock()
    args = MagicMock(scope=None, dry_run=False, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.build_entire_project.assert_called_once_with()


def test_build_scope_element_is_rejected() -> None:
    action = CodegenBuildAction()
    args = MagicMock(scope="Pkg/Class", dry_run=False, format="json")

    with patch.object(action, "_connect_app", return_value=MagicMock()):
        with pytest.raises(CliExecutionError) as exc_info:
            action.execute(args)

    assert exc_info.value.exit_code == 2
    assert exc_info.value.category == "validation"


def test_clean_runs_clean() -> None:
    action = CodegenCleanAction()
    app = MagicMock()
    args = MagicMock(scope=None, dry_run=False, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.clean.assert_called_once_with()


def test_build_dry_run_prints_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    action = CodegenBuildAction()
    app = MagicMock()
    args = MagicMock(scope=None, dry_run=True, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.build_entire_project.assert_not_called()
    import json as _json

    assert _json.loads(capsys.readouterr().out)["planned"] == "build_entire_project()"


def test_root_parser_accepts_dry_run_for_every_codegen_subcommand() -> None:
    parser = build_root_parser(build_registry())

    for subcommand in ("generate", "build", "clean"):
        namespace = parser.parse_args(["codegen", subcommand, "--dry-run"])
        assert namespace.dry_run is True


def test_clean_rejects_scope_option() -> None:
    """`codegen clean --scope` is rejected with a validation hint."""
    import argparse

    from rhapsody_cli.actions.codegen import CodegenCleanAction
    from rhapsody_cli.exceptions import CliExecutionError

    action = CodegenCleanAction()
    args = argparse.Namespace(scope="element", dry_run=False, format="table")

    with pytest.raises(CliExecutionError) as exc_info:
        action.execute(args)

    assert "codegen clean supports --scope project only" in str(exc_info.value)
    assert "Omit --scope." in str(exc_info.value.hint)


def test_clean_dry_run_prints_the_plan_without_com(capsys: pytest.CaptureFixture) -> None:
    """--dry-run prints the planned COM call and never connects."""
    import argparse

    from rhapsody_cli.actions.codegen import CodegenCleanAction

    action = CodegenCleanAction()
    app = MagicMock()
    args = argparse.Namespace(scope=None, dry_run=True, format="json")

    with patch.object(action, "_connect_app", return_value=app):
        action.execute(args)

    app.clean.assert_not_called()
    payload = json.loads(capsys.readouterr().out)
    assert payload == {"planned": "clean()"}
