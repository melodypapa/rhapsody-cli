"""Common behavior for codegen command actions (rule: base.py defines the command's shared methods)."""

from __future__ import annotations

from typing import Any

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction


class AbstractCodegenAction(SessionAwareAction, ElementManagementAction):
    """Base class for codegen actions with shared result reporting."""

    def _report(self, payload: dict[str, Any]) -> None:
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])
