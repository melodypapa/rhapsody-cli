"""Integration tests for IRPGraphEdge with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow import IRPFlow
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_edge import IRPGraphEdge
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPGraphEdgeIntegration:
    """Integration tests for IRPGraphEdge with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _association_edge(self, pkg: IRPPackage) -> tuple[IRPGraphEdge, tuple[IRPClass, IRPClass]]:
        """Create an object-model diagram edge that represents a class association."""
        diagram = IRPDiagram(pkg.add_object_model_diagram(self._unique("EdgeDiagram"))._com)
        source = pkg.add_class(self._unique("EdgeSource"))
        target = pkg.add_class(self._unique("EdgeTarget"))
        relation = source.add_relation_to(target, "source", "Association", "1", "target", "Association", "1", "")
        source_node = diagram.add_new_node_for_element(source, 20, 20, 80, 50)
        target_node = diagram.add_new_node_for_element(target, 200, 20, 80, 50)
        edge = diagram.add_new_edge_for_element(relation, source_node, 60, 45, target_node, 200, 45)
        assert isinstance(edge, IRPGraphEdge)
        return edge, (source, target)

    def test_source(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("EdgeSourcePkg"))
        try:
            edge, (source, _target) = self._association_edge(pkg)

            source_end = edge.source

            # JavaDoc: getSource() returns the IRPGraphElement (the source
            # node), whose model object is the source classifier.
            assert isinstance(source_end, IRPGraphElement)
            assert source_end.model_object == source
        finally:
            pkg.delete_from_project()

    def test_target(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("EdgeTargetPkg"))
        try:
            edge, (_source, target) = self._association_edge(pkg)

            target_end = edge.target

            assert isinstance(target_end, IRPGraphElement)
            assert target_end.model_object == target
        finally:
            pkg.delete_from_project()

    def test_get_containing_arrow_of_top_level_edge_is_none(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("EdgeArrowPkg"))
        try:
            edge, _ = self._association_edge(pkg)

            # A top-level arrow is not contained by any other graph edge; only
            # embedded flow edges report their containing arrow (live COM:
            # getContainingArrow returns None here).
            assert edge.get_containing_arrow() is None
        finally:
            pkg.delete_from_project()

    def test_embed_new_flow_creates_a_flow_on_the_edge(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("EdgeNewFlowPkg"))
        try:
            edge, _ = self._association_edge(pkg)

            embedded = edge.embed_new_flow()

            # JavaDoc: embedNewFlow() returns a NEW IRPGraphEdge for the
            # embedded flow, contained by the arrow it was embedded into.
            assert isinstance(embedded, IRPGraphEdge)
            assert embedded != edge
            assert embedded.get_containing_arrow() == edge
            assert isinstance(embedded.model_object, IRPFlow)
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: embedFlow faults with COM E_FAIL for a pre-built " "IRPFlow (embedNewFlow works); the Java API probe reproduces. Exact catalog " "binding retained; issue #202."
        )
    )
    def test_embed_flow_uses_the_given_flow(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("EdgeFlowPkg"))
        try:
            edge, (source, _target) = self._association_edge(pkg)
            flow = source.add_flows(self._unique("EdgeFlow"))
            flow.end1 = source
            flow.end2 = _target

            embedded = edge.embed_flow(flow)

            assert isinstance(embedded, IRPGraphEdge)
            assert embedded != edge
            assert embedded.get_containing_arrow() == edge
            assert embedded.model_object == flow
        finally:
            pkg.delete_from_project()
