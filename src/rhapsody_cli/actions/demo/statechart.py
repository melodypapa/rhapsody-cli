"""``rhapsody-cli demo statechart`` — PDF section 16 (StatechartDesigner).

Builds the football-coach statechart: three states, entry/exit actions,
default transition, event/timer triggers, condition connector with guards,
termination state, and graphics. The PDF's closing JOptionPane dialog is
replaced by recorded results — no GUI dialog is required.
"""

import argparse
from typing import Tuple, cast

from rhapsody_cli.actions.abstract_action import SessionAwareAction
from rhapsody_cli.actions.demo.support import DemoRunner, DemoSummary, DemoSummaryPrinter
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action import IRPAction
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_guard import IRPGuard
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger import IRPTrigger


class StatechartDemo:
    """PDF section 16 example: build the coach statechart."""

    @staticmethod
    def _create_coach_states(root: IRPState) -> IRPState:
        """Create the three coach states with entry/exit actions and the default transition."""
        thinking = root.add_state("Thinking")
        root.add_state("Screaming")
        celebrating = root.add_state("Celebrating")
        celebrating.entry_action = "exchangeHighFives();"
        celebrating.exit_action = "calmDown();"
        thinking.create_default_transition(root)
        return thinking

    @staticmethod
    def _build_condition_branch(root: IRPState, coach: IRPClass, thinking: IRPState) -> Tuple[IRPTransition, IRPGuard]:
        """Build the condition connector, its branches, and the guard attribute."""
        connector = root.add_connector("Condition")
        bad_call = thinking.add_transition(connector)
        bad_call.set_its_trigger("bad_call_by_referee")
        taking_tranquilizers = coach.add_attribute("isTakingTranquilizers")
        taking_tranquilizers.set_type_declaration("RhpBoolean")
        taking_tranquilizers.default_value = "true"
        calm = connector.add_transition(StatechartDemo._find_state(root, "Thinking"))
        calm_guard = calm.set_its_guard("takingTranquilizers == true")
        not_calm = connector.add_transition(StatechartDemo._find_state(root, "Screaming"))
        not_calm.set_its_guard("else")
        not_calm.set_its_action("throwDownHeadset();")
        return calm, calm_guard

    @staticmethod
    def _add_timeout_transitions(root: IRPState, thinking: IRPState) -> None:
        """Add the tm(10000)/tm(20000) timeout transitions back to Thinking."""
        screaming = StatechartDemo._find_state(root, "Screaming")
        celebrating = StatechartDemo._find_state(root, "Celebrating")
        screaming.add_transition(thinking).set_its_trigger("tm(10000)")
        celebrating.add_transition(thinking).set_its_trigger("tm(20000)")

    @staticmethod
    def _add_termination_transitions(root: IRPState, thinking: IRPState) -> IRPState:
        """Add the termination state and reuse its trigger/guard on sibling transitions."""
        term = root.add_termination_state()
        game_over = thinking.add_transition(term)
        trigger = game_over.set_its_trigger("game_over")
        guard = game_over.set_its_guard("noPenalty == true")
        for source in (StatechartDemo._find_state(root, "Celebrating"), StatechartDemo._find_state(root, "Screaming")):
            transition = source.add_transition(term)
            transition.set_its_trigger(trigger.body)
            transition.set_its_guard(guard.body)
        return term

    @staticmethod
    def _find_state(root: IRPState, name: str) -> IRPState:
        """Find a direct child state of the root by name."""
        for index in range(1, root.get_sub_states().count + 1):
            state = cast(IRPState, root.get_sub_states().get_item(index))
            if state.name == name:
                return state
        raise RuntimeError(f"state {name!r} not found under root")

    @staticmethod
    def _touchdown_transition(thinking: IRPState, root: IRPState) -> Tuple[IRPTransition, IRPTrigger, IRPAction]:
        """Create the Thinking -> Celebrating transition and retain its typed elements."""
        transition = thinking.add_transition(StatechartDemo._find_state(root, "Celebrating"))
        trigger = transition.set_its_trigger("touchdown")
        action = transition.set_its_action("raiseHands();")
        return transition, trigger, action

    def __init__(self, app: RhapsodyApplication, keep: bool = False) -> None:
        """Hold the connected application and the run's keep flag."""
        self._app = app
        self._keep = keep
        self._runner = DemoRunner("statechart")

    def _extract_statechart_info(self, root: IRPState, chart: IRPStatechart) -> None:
        """Record the info the PDF's JOptionPane dialog used to display."""
        self._runner.record("its_class", chart.its_class.display_name)
        triggers = chart.get_all_triggers()
        self._runner.record("trigger_count", triggers.count)
        trigger_names = [cast(IRPTrigger, triggers.get_item(index)).display_name for index in range(1, triggers.count + 1)]
        self._runner.record("trigger_names", ",".join(trigger_names))
        self._runner.record("celebrating_exit_action", StatechartDemo._find_state(root, "Celebrating").exit_action)

    def run(self) -> DemoSummary:
        """Run the PDF StatechartDesigner example and return the summary."""
        runner = self._runner
        runner.expect_steps(12)
        project = runner.open_project(self._app, "statechart")
        try:
            football = cast(IRPPackage, runner.step("Add package FootballTeam", lambda: project.add_package("FootballTeam")))
            coach = cast(IRPClass, runner.step("Add class Coach", lambda: football.add_class("Coach")))
            chart = cast(IRPStatechart, runner.step("Add statechart to Coach (PDF: coach.addStatechart)", lambda: coach.add_statechart()))
            root = cast(IRPState, runner.step("Get root state (PDF: coachChart.getRootState)", lambda: chart.root_state))

            thinking = cast(IRPState, runner.step("Add Thinking/Screaming/Celebrating + entry/exit actions + default transition", lambda: StatechartDemo._create_coach_states(root)))
            runner.record("celebrating_entry_action", StatechartDemo._find_state(root, "Celebrating").entry_action)

            td_transition, td_trigger, td_action = cast(
                Tuple[IRPTransition, IRPTrigger, IRPAction],
                runner.step("Thinking->Celebrating on 'touchdown' with action (PDF: addTransition + setItsTrigger/setItsAction)", lambda: StatechartDemo._touchdown_transition(thinking, root)),
            )
            runner.record("td_trigger_body", td_trigger.body)
            runner.record("td_source", cast(IRPStateVertex, td_transition.its_source).display_name)
            runner.record("td_target", cast(IRPStateVertex, td_transition.its_target).display_name)
            runner.record("td_action_body", td_action.body)

            calm, calm_guard = cast(
                Tuple[IRPTransition, IRPGuard],
                runner.step("Condition connector: bad_call branch with guards (PDF: addConnector + addTransition)", lambda: StatechartDemo._build_condition_branch(root, coach, thinking)),
            )
            runner.record("calm_guard_body", calm_guard.body)

            runner.step("Timeout transitions tm(10000)/tm(20000)", lambda: StatechartDemo._add_timeout_transitions(root, thinking))

            runner.step("Termination state + three game_over transitions reusing trigger/guard bodies", lambda: StatechartDemo._add_termination_transitions(root, thinking))
            runner.step("createGraphics (PDF: coachChart.createGraphics)", lambda: chart.create_graphics())

            runner.step("Extract info the JOptionPane dialog used to display", lambda: self._extract_statechart_info(root, chart))
            return runner.summary()
        finally:
            runner.cleanup(self._app, project, self._keep)


class StatechartDemoAction(SessionAwareAction):
    """Run the PDF StatechartDesigner example against a throwaway project."""

    def __init__(self) -> None:
        """Name the subcommand ``statechart``."""
        super().__init__("statechart")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the subcommand and its ``--keep`` flag."""
        parser = sub_parser.add_parser("statechart", help="PDF section 16: build the coach statechart")
        parser.add_argument("--keep", action="store_true", help="Keep the throwaway project files")

    def execute(self, args: argparse.Namespace) -> None:
        """Check the session, connect, run the example, and print its summary."""
        self.validate_session()
        app = RhapsodyApplication.connect()
        DemoSummaryPrinter(StatechartDemo(app, keep=args.keep).run(), self.output_format).print()
