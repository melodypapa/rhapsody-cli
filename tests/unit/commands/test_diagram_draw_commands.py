"""Diagram-draw command groups dispatch to their draw actions."""

from rhapsody_cli.actions.block_diagram.draw import BlockDiagramDrawAction
from rhapsody_cli.actions.sequence_diagram.draw import SequenceDiagramDrawAction
from rhapsody_cli.commands.block_diagram_command import BlockDiagramCommand
from rhapsody_cli.commands.sequence_diagram_command import SequenceDiagramCommand


def test_sequence_diagram_group_dispatches_to_draw() -> None:
    actions = SequenceDiagramCommand().get_actions()
    assert len(actions) == 1
    assert isinstance(actions[0], SequenceDiagramDrawAction)
    assert actions[0].command_id == "draw"


def test_block_diagram_group_dispatches_to_draw() -> None:
    actions = BlockDiagramCommand().get_actions()
    assert len(actions) == 1
    assert isinstance(actions[0], BlockDiagramDrawAction)
    assert actions[0].command_id == "draw"
