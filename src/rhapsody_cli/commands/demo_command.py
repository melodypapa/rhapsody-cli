"""Demo command group - runs the getting-started PDF examples live."""

import argparse
from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo import DEMO_ACTIONS
from rhapsody_cli.commands.abstract_command import AbstractCommand


class DemoCommand(AbstractCommand):
    """Demo command group - one subcommand per getting-started example."""

    def register(self, subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the demo group with a dedicated help string."""
        parser = subparsers.add_parser("demo", help="Run examples from IBM's Rhapsody API getting-started guide")
        actions = self.get_actions()
        self._sub_commands = {action.command_id: action for action in actions}
        sub_parsers = parser.add_subparsers(dest="subcommand", required=True, metavar="<example>")
        for action in actions:
            action.init_arguments(sub_parsers)

    def get_actions(self) -> List[AbstractAction]:
        """Return the demo example actions."""
        return list(DEMO_ACTIONS)
