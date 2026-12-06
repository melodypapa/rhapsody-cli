"""Integration tests for IRPInteractionOccurrence with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence import IRPInteractionOccurrence
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPInteractionOccurrenceIntegration:
    """Integration tests for IRPInteractionOccurrence with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _occurrence(self, pkg: IRPPackage) -> IRPInteractionOccurrence:
        diagram = pkg.add_collaboration_diagram(self._unique("OccurrenceDiagram"))
        collaboration = IRPCollaboration(diagram.get_logical_collaboration()._com)
        occurrence = collaboration.add_interaction_occurrence()
        assert isinstance(occurrence, IRPInteractionOccurrence)
        return occurrence

    def test_message_points(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("OccurrencePointsPkg"))
        try:
            occurrence = self._occurrence(pkg)

            assert occurrence.message_points.count == 0
        finally:
            pkg.delete_from_project()

    def test_reference_sequence_diagram(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("OccurrenceReferencePkg"))
        try:
            occurrence = self._occurrence(pkg)
            diagram = pkg.add_sequence_diagram(self._unique("ReferencedSequence"))

            occurrence.reference_sequence_diagram = diagram

            reference_sequence_diagram = occurrence.reference_sequence_diagram
            assert reference_sequence_diagram is not None
            assert reference_sequence_diagram.name == diagram.name
        finally:
            pkg.delete_from_project()
