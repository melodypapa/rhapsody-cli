"""Integration: demo reports reproduces PDF section 17 live."""

import pytest

from rhapsody_cli.actions.demo.reports import run
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_reports_example(demo_app: RhapsodyApplication) -> None:
    summary = run(demo_app, keep=False)
    assert summary["results"]["rtf_written"] == "True"
    assert summary["results"]["emf_written"] == "True"
    assert summary["results"]["jpg_written"] == "True"
    reporterplus_steps = [line for line in summary["skipped"] if "ReporterPLUS" in line]
    if reporterplus_steps:
        pytest.skip(reporterplus_steps[0])
