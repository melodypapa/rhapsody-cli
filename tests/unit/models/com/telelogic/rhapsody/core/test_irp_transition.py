"""Unit tests for the ``IRPTransition`` wrapper."""

from typing import TYPE_CHECKING, cast

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition
from tests.unit.models.fakes import make_fake_collection, make_fake_element

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex


class TestIRPTransition:
    """Unit tests for the ``IRPTransition`` COM bindings."""

    def test_is_model_element(self) -> None:
        fake = make_fake_element("Transition", properties={"name": "T1"})
        transition = IRPTransition(fake)
        assert isinstance(transition, IRPModelElement)
        assert transition.name == "T1"

    def test_is_registered(self) -> None:
        fake = make_fake_element("Transition", properties={"name": "T1"})
        wrapped = IRPModelElement.wrap(fake)
        assert isinstance(wrapped, IRPTransition)

    def test_is_overridden_reads_property(self) -> None:
        fake = make_fake_element("Transition", properties={"isOverridden": True})
        transition = IRPTransition(fake)
        assert transition.is_overridden == 1

    def test_its_label_reads_property(self) -> None:
        fake = make_fake_element("Transition", properties={"itsLabel": "e[g]/a"})
        transition = IRPTransition(fake)
        assert transition.its_label == "e[g]/a"

    def test_its_source_reads_property(self) -> None:
        fake = make_fake_element("Transition", properties={"itsSource": make_fake_element("StateVertex", properties={"name": "S1"})})
        transition = IRPTransition(fake)
        assert transition.its_source is not None
        assert transition.its_source.name == "S1"

    def test_its_source_writes_property(self) -> None:
        fake = make_fake_element("Transition")
        source = make_fake_element("StateVertex", properties={"name": "S1"})
        transition = IRPTransition(fake)
        transition.its_source = cast("IRPStateVertex", IRPModelElement(source))
        assert fake.itsSource == source

    def test_its_statechart_reads_property(self) -> None:
        fake = make_fake_element("Transition", properties={"itsStatechart": make_fake_element("Statechart", properties={"name": "SC1"})})
        transition = IRPTransition(fake)
        assert transition.its_statechart is not None
        assert transition.its_statechart.name == "SC1"

    def test_its_statechart_writes_property(self) -> None:
        fake = make_fake_element("Transition")
        statechart = make_fake_element("Statechart", properties={"name": "SC1"})
        transition = IRPTransition(fake)
        transition.its_statechart = cast("IRPStatechart", IRPModelElement(statechart))
        assert fake.itsStatechart == statechart

    def test_its_target_reads_property(self) -> None:
        fake = make_fake_element("Transition", properties={"itsTarget": make_fake_element("StateVertex", properties={"name": "S2"})})
        transition = IRPTransition(fake)
        assert transition.its_target is not None
        assert transition.its_target.name == "S2"

    def test_its_target_writes_property(self) -> None:
        fake = make_fake_element("Transition")
        target = make_fake_element("StateVertex", properties={"name": "S2"})
        transition = IRPTransition(fake)
        transition.its_target = cast("IRPStateVertex", IRPModelElement(target))
        assert fake.itsTarget == target

    def test_get_inherits_from_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        base = make_fake_element("Transition", properties={"name": "Base"})
        fake.getInheritsFrom.return_value = base
        transition = IRPTransition(fake)
        result = transition.get_inherits_from()
        assert result is not None
        assert result.name == "Base"
        fake.getInheritsFrom.assert_called_once_with()

    def test_get_its_action_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        action = make_fake_element("Action", properties={"name": "doIt"})
        fake.getItsAction.return_value = action
        transition = IRPTransition(fake)
        result = transition.get_its_action()
        assert result is not None
        assert result.name == "doIt"

    def test_get_its_guard_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        guard = make_fake_element("Guard", properties={"name": "G1"})
        fake.getItsGuard.return_value = guard
        transition = IRPTransition(fake)
        result = transition.get_its_guard()
        assert result is not None
        assert result.name == "G1"

    def test_get_its_trigger_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        trigger = make_fake_element("Trigger", properties={"name": "Trg1"})
        fake.getItsTrigger.return_value = trigger
        transition = IRPTransition(fake)
        result = transition.get_its_trigger()
        assert result is not None
        assert result.name == "Trg1"

    def test_get_of_state_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        state = make_fake_element("State", properties={"name": "S1"})
        fake.getOfState.return_value = state
        transition = IRPTransition(fake)
        result = transition.get_of_state()
        assert cast("IRPState", result).name == "S1"

    def test_is_default_transition_returns_int(self) -> None:
        fake = make_fake_element("Transition")
        fake.isDefaultTransition.return_value = True
        transition = IRPTransition(fake)
        assert transition.is_default_transition() == 1
        fake.isDefaultTransition.assert_called_once_with()

    def test_is_static_reaction_returns_int(self) -> None:
        fake = make_fake_element("Transition")
        fake.isStaticReaction.return_value = True
        transition = IRPTransition(fake)
        assert transition.is_static_reaction() == 1
        fake.isStaticReaction.assert_called_once_with()

    def test_its_compound_source_returns_collection(self) -> None:
        fake = make_fake_element("Transition")
        fake.itsCompoundSource.return_value = make_fake_collection([make_fake_element("StateVertex")])
        transition = IRPTransition(fake)
        assert isinstance(transition.its_compound_source(), IRPCollection)
        fake.itsCompoundSource.assert_called_once_with()

    def test_override_inheritance_is_java_api_not_implemented_stub(self) -> None:
        fake = make_fake_element("Transition")
        with pytest.raises(NotImplementedError, match="overrideInheritance: Java API reports 'Not implemented'"):
            IRPTransition(fake).override_inheritance()
        fake.overrideInheritance.assert_not_called()

    def test_reset_label_inheritance_wraps_result(self) -> None:
        fake = make_fake_element("Transition", properties={"name": "T1"})
        fake.resetLabelInheritance.return_value = fake
        transition = IRPTransition(fake)
        result = transition.reset_label_inheritance()
        assert result.name == "T1"
        fake.resetLabelInheritance.assert_called_once_with()

    def test_set_its_action_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        action = make_fake_element("Action", properties={"name": "doIt"})
        fake.setItsAction.return_value = action
        transition = IRPTransition(fake)
        result = transition.set_its_action("doIt()")
        assert result.name == "doIt"
        fake.setItsAction.assert_called_once_with("doIt()")

    def test_set_its_guard_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        guard = make_fake_element("Guard", properties={"name": "G1"})
        fake.setItsGuard.return_value = guard
        transition = IRPTransition(fake)
        result = transition.set_its_guard("x > 0")
        assert result.name == "G1"
        fake.setItsGuard.assert_called_once_with("x > 0")

    def test_set_its_label_calls_com_method(self) -> None:
        fake = make_fake_element("Transition")
        transition = IRPTransition(fake)
        transition.set_its_label("evt", "g", "act")
        fake.setItsLabel.assert_called_once_with("evt", "g", "act")

    def test_set_its_trigger_wraps_result(self) -> None:
        fake = make_fake_element("Transition")
        trigger = make_fake_element("Trigger", properties={"name": "Trg1"})
        fake.setItsTrigger.return_value = trigger
        transition = IRPTransition(fake)
        result = transition.set_its_trigger("evt")
        assert result.name == "Trg1"
        fake.setItsTrigger.assert_called_once_with("evt")

    def test_unoverride_inheritance_is_java_api_not_implemented_stub(self) -> None:
        fake = make_fake_element("Transition")
        with pytest.raises(NotImplementedError, match="unoverrideInheritance: Java API reports 'Not implemented'"):
            IRPTransition(fake).unoverride_inheritance()
        fake.unoverrideInheritance.assert_not_called()
