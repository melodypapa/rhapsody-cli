"""Integration: demo diagrams reproduces PDF section 12 live."""

import pytest

from rhapsody_cli.actions.demo.diagrams import DiagramsDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_diagrams_example(demo_app: RhapsodyApplication) -> None:
    summary = DiagramsDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert int(summary["results"]["scenario_a_diagram_elements"]) >= 3
    assert int(summary["results"]["scenario_b_diagram_elements"]) >= 4
