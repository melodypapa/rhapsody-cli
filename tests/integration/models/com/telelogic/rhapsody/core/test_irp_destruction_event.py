"""Integration tests for IRPDestructionEvent with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_destruction_event import IRPDestructionEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPDestructionEventIntegration:
    """Integration tests for IRPDestructionEvent with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def test_add_destruction_event_wraps_as_destruction_event(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("DestructionPkg"))
        try:
            diagram = pkg.add_collaboration_diagram(self._unique("DestructionDiagram"))
            collaboration = diagram.get_logical_collaboration()

            lifeline_class = pkg.add_class(self._unique("DestructionSender"))
            lifeline = collaboration.add_classifier_role(self._unique("DestructionLifeline"), lifeline_class)

            event = collaboration.add_destruction_event(lifeline)

            assert isinstance(event, IRPDestructionEvent)
        finally:
            pkg.delete_from_project()
