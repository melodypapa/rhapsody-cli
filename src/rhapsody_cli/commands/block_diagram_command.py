"""Block-diagram command group - dispatches to per-subcommand Action classes."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.block_diagram import BlockDiagramDrawAction
from rhapsody_cli.commands.abstract_command import AbstractCommand


class BlockDiagramCommand(AbstractCommand):
    """Block-diagram command group - handles block-diagram subcommands (draw)."""

    def get_actions(self) -> List[AbstractAction]:
        """Return the block-diagram subcommand actions."""
        return [BlockDiagramDrawAction()]
