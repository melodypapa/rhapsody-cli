"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPActivityDiagram``."""

from __future__ import annotations

from typing import TYPE_CHECKING

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart_diagram import IRPStatechartDiagram

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flowchart import IRPFlowchart
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement


class IRPActivityDiagram(IRPStatechartDiagram):
    """Wraps ``IRPActivityDiagram``: represents activity diagrams in Rhapsody models."""

    # IRPActivityDiagram method parity checklist:
    # [x] decompose_swimlane            [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] get_flowchart                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_statechart_diagram methods (covered by irp_statechart_diagram checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPActivityDiagram methods.

    def decompose_swimlane(self, graph_swimlane: IRPGraphElement) -> IRPCollection:
        """Decomposes the specified swimlane into two swimlanes.

        Args:
            graph_swimlane: The graphic element representing the swimlane to
                decompose.

        Returns:
            The graphic elements representing the two new swimlanes.

        Raises:
            NotImplementedError: ``decomposeSwimlane`` is absent from the
                registered pywin32 interface.

        Reference:
            com.telelogic.rhapsody.core.IRPActivityDiagram::decomposeSwimlane(com.telelogic.rhapsody.core.IRPGraphElement graphSwimlane)
        """
        raise NotImplementedError("decomposeSwimlane is not exposed by the registered pywin32 interface.")

    def get_flowchart(self) -> IRPFlowchart:
        """Returns the flowchart object underlying the activity diagram.

        Returns:
            The IRPFlowchart object underlying the activity diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPActivityDiagram::getFlowchart()
        """
        result = self.call_com(lambda: self._com.getFlowchart())
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flowchart import IRPFlowchart

        return IRPFlowchart(result)


IRPModelElement.register_wrapper("ActivityDiagram", IRPActivityDiagram)
