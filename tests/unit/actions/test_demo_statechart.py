"""Unit tests for the statechart demo action (PDF section 16)."""

import argparse
from typing import cast
from unittest.mock import MagicMock

import pytest

from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.actions.demo.statechart import StatechartDemoAction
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
    from rhapsody_cli.actions.demo.statechart import _touchdown_transition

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

    monkeypatch.setattr("rhapsody_cli.actions.demo.statechart._find_state", fake_find_state)

    result = _touchdown_transition(cast(IRPState, thinking), cast(IRPState, MagicMock()))

    assert result == (transition, trigger, action)
    thinking.add_transition.assert_called_once_with(target)
    transition.set_its_trigger.assert_called_once_with("touchdown")
    transition.set_its_action.assert_called_once_with("raiseHands();")
