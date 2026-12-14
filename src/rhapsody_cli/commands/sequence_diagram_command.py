"""Sequence-diagram command group - dispatches to per-subcommand Action classes."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.sequence_diagram import SequenceDiagramDrawAction
from rhapsody_cli.commands.abstract_command import AbstractCommand


class SequenceDiagramCommand(AbstractCommand):
    """Sequence-diagram command group - handles sequence-diagram subcommands (draw)."""

    def get_actions(self) -> List[AbstractAction]:
        """Return the sequence-diagram subcommand actions."""
        return [SequenceDiagramDrawAction()]
