"""Integration: demo command exposes its examples and runs through the CLI."""

import shutil
import subprocess

import pytest

from rhapsody_cli.application import RhapsodyApplication


def _cli_executable() -> str:
    executable = shutil.which("rhapsody-cli")
    if executable is None:
        raise RuntimeError("rhapsody-cli console script is not installed")
    return executable


@pytest.mark.integration
def test_demo_help_lists_examples() -> None:
    result = subprocess.run([_cli_executable(), "demo", "--help"], capture_output=True, text=True, check=True)
    examples = (
        "model-elements",
        "collections",
        "properties",
        "collection-tricks",
        "diagrams",
        "codegen",
        "build-run",
        "save-close",
        "statechart",
        "reports",
        "class-demo",
        "classifier",
        "set-tag",
    )
    for example in examples:
        assert example in result.stdout


@pytest.mark.integration
def test_demo_model_elements_via_cli(demo_app: RhapsodyApplication) -> None:
    result = subprocess.run([_cli_executable(), "demo", "model-elements"], capture_output=True, text=True, check=True)
    assert "OK  " in result.stdout
    assert "package_name: GreeterPackage" in result.stdout
