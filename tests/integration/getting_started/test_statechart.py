"""Integration: demo statechart reproduces PDF section 16 live."""

import pytest

from rhapsody_cli.actions.demo.statechart import StatechartDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_statechart_example(demo_app: RhapsodyApplication) -> None:
    summary = StatechartDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert summary["results"]["td_trigger_body"] == "touchdown"
    assert summary["results"]["td_source"] == "Thinking"
    assert summary["results"]["td_target"] == "Celebrating"
    assert summary["results"]["td_action_body"] == "raiseHands();"
    assert summary["results"]["calm_guard_body"] == "takingTranquilizers == true"
    assert int(summary["results"]["trigger_count"]) >= 3
    assert summary["results"]["its_class"] == "Coach"
