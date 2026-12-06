"""Unit tests for IRPGraphEdge."""

from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPGraphEdge
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow import IRPFlow
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_element


class TestIRPGraphEdge:
    def test_is_registered(self) -> None:
        fake = make_fake_element("GraphEdge", properties={"name": "edge1"})

        wrapped = IRPModelElement.wrap(fake)

        assert isinstance(wrapped, IRPGraphEdge)

    def test_is_graph_element(self) -> None:
        fake = make_fake_element("GraphEdge", properties={"name": "edge1"})

        assert isinstance(IRPGraphEdge(fake), IRPGraphElement)

    def test_source_reads_com_property(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.source = make_fake_element("GraphNode", properties={"name": "src"})

        edge = IRPGraphEdge(fake)

        assert edge.source.name == "src"
        fake.getSource.assert_not_called()

    def test_target_reads_com_property(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.target = make_fake_element("GraphNode", properties={"name": "tgt"})

        edge = IRPGraphEdge(fake)

        assert edge.target.name == "tgt"
        fake.getTarget.assert_not_called()

    def test_embed_flow_passes_com_object(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.embedFlow.return_value = fake
        flow = IRPFlow(make_fake_element("Flow", properties={"name": "flow1"}))

        result = IRPGraphEdge(fake).embed_flow(flow)

        fake.embedFlow.assert_called_once_with(flow._com)
        assert isinstance(result, IRPGraphEdge)

    def test_embed_new_flow_returns_edge(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.embedNewFlow.return_value = fake

        result = IRPGraphEdge(fake).embed_new_flow()

        fake.embedNewFlow.assert_called_once_with()
        assert isinstance(result, IRPGraphEdge)

    def test_get_containing_arrow_wraps_result(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.getContainingArrow.return_value = make_fake_element("GraphEdge", properties={"name": "arrow"})

        wrapped = IRPGraphEdge(fake).get_containing_arrow()

        assert wrapped is not None
        assert wrapped.name == "arrow"

    def test_get_containing_arrow_returns_none_for_uncontained_edge(self) -> None:
        fake = make_fake_element("GraphEdge")
        fake.getContainingArrow.return_value = None

        assert IRPGraphEdge(fake).get_containing_arrow() is None
