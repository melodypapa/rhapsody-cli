"""Unit tests for the statechart demo action (PDF section 16)."""

import argparse
import json
from pathlib import Path
from typing import Dict, cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.statechart import StatechartDemo, StatechartDemoAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState


def test_action_registration() -> None:
    action = StatechartDemoAction()
    assert action.command_id == "statechart"
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand")
    action.init_arguments(sub)
    assert parser.parse_args(["statechart"]).keep is False


def test_action_listed_in_demo_command() -> None:
    assert any(isinstance(action, StatechartDemoAction) for action in DEMO_ACTIONS)


def test_touchdown_transition_returns_created_transition_elements(monkeypatch: pytest.MonkeyPatch) -> None:
    transition = MagicMock()
    trigger = MagicMock()
    action = MagicMock()
    target = MagicMock()
    thinking = MagicMock()
    thinking.add_transition.return_value = transition
    transition.set_its_trigger.return_value = trigger
    transition.set_its_action.return_value = action

    def fake_find_state(root_state: IRPState, name: str) -> IRPState:
        return cast(IRPState, target)

    monkeypatch.setattr(StatechartDemo, "_find_state", staticmethod(fake_find_state))

    result = StatechartDemo._touchdown_transition(cast(IRPState, thinking), cast(IRPState, MagicMock()))

    assert result == (transition, trigger, action)
    thinking.add_transition.assert_called_once_with(target)
    transition.set_its_trigger.assert_called_once_with("touchdown")
    transition.set_its_action.assert_called_once_with("raiseHands();")


def _make_statechart_world() -> "dict[str, MagicMock]":
    """Build the FootballTeam package mock: three root states, transitions, guards, and chart collections."""
    project = MagicMock()
    football = MagicMock()
    coach = MagicMock()
    chart = MagicMock()
    root = MagicMock()
    thinking = MagicMock()
    screaming = MagicMock()
    celebrating = MagicMock()
    states = {"Thinking": thinking, "Screaming": screaming, "Celebrating": celebrating}
    thinking.name = "Thinking"
    screaming.name = "Screaming"
    celebrating.name = "Celebrating"

    sub_states = MagicMock()
    sub_states.count = 3
    sub_states.get_item.side_effect = lambda index: [thinking, screaming, celebrating][index - 1]
    root.get_sub_states.return_value = sub_states
    root.add_state.side_effect = lambda name: states[name]
    root.add_connector.return_value = MagicMock()
    root.add_termination_state.return_value = MagicMock()

    football.add_class.return_value = coach
    coach.add_statechart.return_value = chart
    chart.root_state = root
    chart.its_class.display_name = "Coach"
    triggers = MagicMock()
    triggers.count = 2
    trigger_one = MagicMock()
    trigger_one.display_name = "touchdown"
    trigger_two = MagicMock()
    trigger_two.display_name = "bad_call_by_referee"
    triggers.get_item.side_effect = lambda index: [trigger_one, trigger_two][index - 1]
    chart.get_all_triggers.return_value = triggers

    td_transition = MagicMock()
    td_transition.its_source.display_name = "Thinking"
    td_transition.its_target.display_name = "Celebrating"
    td_transition.set_its_trigger.return_value.body = "touchdown"
    td_transition.set_its_action.return_value.body = "raiseHands();"
    bad_call = MagicMock()
    game_over = MagicMock()
    game_over.set_its_trigger.return_value.body = "game_over"
    game_over.set_its_guard.return_value.body = "noPenalty == true"
    thinking.add_transition.side_effect = [td_transition, bad_call, game_over]

    connector = root.add_connector.return_value
    calm = MagicMock()
    calm.set_its_guard.return_value.body = "takingTranquilizers == true"
    not_calm = MagicMock()
    connector.add_transition.side_effect = [calm, not_calm]

    project.add_package.return_value = football
    return {
        "project": project,
        "football": football,
        "coach": coach,
        "chart": chart,
        "root": root,
        "thinking": thinking,
        "screaming": screaming,
        "celebrating": celebrating,
        "calm": calm,
        "not_calm": not_calm,
        "td_transition": td_transition,
        "game_over": game_over,
    }


def test_run_builds_coach_statechart_and_records_checkpoints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The full run drives all twelve steps and records the PDF dialog values."""
    world = _make_statechart_world()
    app = MagicMock()
    app.create_new_project.return_value = world["project"]
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    summary = StatechartDemo(cast(RhapsodyApplication, app)).run()

    assert len(summary["steps"]) == 12
    assert summary["results"]["celebrating_entry_action"] == "exchangeHighFives();"
    assert summary["results"]["celebrating_exit_action"] == "calmDown();"
    assert summary["results"]["td_trigger_body"] == "touchdown"
    assert summary["results"]["td_source"] == "Thinking"
    assert summary["results"]["td_target"] == "Celebrating"
    assert summary["results"]["td_action_body"] == "raiseHands();"
    assert summary["results"]["calm_guard_body"] == "takingTranquilizers == true"
    assert summary["results"]["its_class"] == "Coach"
    assert summary["results"]["trigger_count"] == "2"
    assert summary["results"]["trigger_names"] == "touchdown,bad_call_by_referee"
    world["chart"].create_graphics.assert_called_once_with()
    world["game_over"].set_its_guard.assert_called_once_with("noPenalty == true")


def test_run_reuses_trigger_and_guard_bodies_on_sibling_transitions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The termination-state loop copies the game_over trigger/guard bodies onto both siblings."""
    world = _make_statechart_world()
    app = MagicMock()
    app.create_new_project.return_value = world["project"]
    monkeypatch.setattr(DemoRunner, "DEMO_ROOT", tmp_path)
    monkeypatch.setattr(DemoRunner, "cleanup", MagicMock())

    StatechartDemo(cast(RhapsodyApplication, app)).run()

    term = world["root"].add_termination_state.return_value
    for sibling in (world["celebrating"], world["screaming"]):
        # Each sibling already holds its tm(...) timeout transition; the second call targets term.
        assert sibling.add_transition.call_count == 2
        assert sibling.add_transition.call_args_list[1].args[0] is term
        sibling.add_transition.return_value.set_its_trigger.assert_called_with("game_over")
        sibling.add_transition.return_value.set_its_guard.assert_called_with("noPenalty == true")


def test_find_state_raises_for_missing_state() -> None:
    """A name not among the root's direct children raises."""
    root = MagicMock()
    sub_states = MagicMock()
    sub_states.count = 0
    root.get_sub_states.return_value = sub_states

    with pytest.raises(RuntimeError, match="state 'Nope' not found under root"):
        StatechartDemo._find_state(cast(IRPState, root), "Nope")


def test_action_execute_connects_and_prints_summary(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """execute() validates the session, connects, runs the demo, and prints its summary."""
    app = MagicMock()
    summary: DemoSummary = {"name": "statechart", "steps": ["OK   [1/12] step"], "results": {"its_class": "Coach"}, "skipped": []}
    monkeypatch.setattr(RhapsodyApplication, "connect", lambda: app)
    monkeypatch.setattr(StatechartDemo, "run", lambda self: summary)
    monkeypatch.setattr(StatechartDemoAction, "validate_session", lambda self: None)

    action = StatechartDemoAction()
    action.output_format = "json"
    action.execute(argparse.Namespace(format="json", verbose=False, keep=False))

    payload = json.loads(capsys.readouterr().out)
    assert payload["results"] == {"its_class": "Coach"}
