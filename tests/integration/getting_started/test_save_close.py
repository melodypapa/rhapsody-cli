"""Integration: demo save-close reproduces PDF section 15 live."""

import shutil
from pathlib import Path

import pytest

from rhapsody_cli.actions.demo.save_close import SaveCloseDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_save_close_example(demo_app: RhapsodyApplication) -> None:
    summary = SaveCloseDemo(demo_app, keep=True).run()
    project_file = Path(summary["results"]["project_file"])
    try:
        assert summary["results"]["saved"] == "True"
        assert summary["results"]["closed"] == "True"
        assert project_file.exists()
    finally:
        shutil.rmtree(project_file.parent, ignore_errors=True)
