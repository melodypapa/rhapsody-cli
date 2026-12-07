"""Integration: demo build-run reproduces PDF sections 14-19 live (Java target)."""

import pytest

from rhapsody_cli.actions.demo.build_run import BuildRunDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_build_run_example(demo_app: RhapsodyApplication) -> None:
    summary = BuildRunDemo(demo_app, keep=False).run()
    if summary["skipped"]:
        pytest.skip("; ".join(summary["skipped"]))
    assert summary["results"]["ran"] == "True"
