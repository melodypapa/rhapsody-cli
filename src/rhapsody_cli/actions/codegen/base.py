"""Common behavior for codegen command actions (rule: base.py defines the command's shared methods)."""

from __future__ import annotations

from rhapsody_cli.actions.abstract_action import ElementManagementAction, SessionAwareAction


class AbstractCodegenAction(SessionAwareAction, ElementManagementAction):
    """Base class for codegen actions with shared result reporting."""

