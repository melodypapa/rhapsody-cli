"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPGraphEdge``."""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow import IRPFlow


class IRPGraphEdge(IRPGraphElement):
    """Wraps ``IRPGraphEdge``: a graphical edge between two graph elements.

    The pywin32 binding exposes the JavaDoc ``getSource`` / ``getTarget``
    accessors as the read-only ``source`` / ``target`` properties.
    """

    # IRPGraphEdge method parity checklist:
    # [x] source                        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphElement]
    # [x] target                        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphElement]
    # [x] embed_flow                    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphEdge]
    # [x] embed_new_flow                [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphEdge]
    # [x] get_containing_arrow          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_graph_element methods (covered by irp_graph_element checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPGraphEdge methods.

    @property
    def source(self) -> IRPGraphElement:
        """Returns the source graph element of this graph edge.

        Returns:
            The source graph element of this graph edge.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphEdge::getSource()
        """
        return cast(IRPGraphElement, self.wrap(self.get_com_property(self._com, "source")))

    @property
    def target(self) -> IRPGraphElement:
        """Returns the target graph element of this graph edge.

        Returns:
            The target graph element of this graph edge.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphEdge::getTarget()
        """
        return cast(IRPGraphElement, self.wrap(self.get_com_property(self._com, "target")))

    def embed_flow(self, flow: IRPFlow) -> IRPGraphEdge:
        """Embeds the specified flow in this graph edge.

        Args:
            flow: The flow to embed in this graph edge.

        Returns:
            The graph edge.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphEdge::embedFlow(com.telelogic.rhapsody.core.IRPFlow flow)
        """
        return cast(IRPGraphEdge, self.wrap(self.call_com(lambda: self._com.embedFlow(flow._com))))

    def embed_new_flow(self) -> IRPGraphEdge:
        """Embeds a new flow in this graph edge.

        Returns:
            The graph edge.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphEdge::embedNewFlow()
        """
        return cast(IRPGraphEdge, self.wrap(self.call_com(lambda: self._com.embedNewFlow())))

    def get_containing_arrow(self) -> IRPGraphEdge | None:
        """Returns the containing arrow of this graph edge, if one exists.

        Returns:
            The containing arrow, or ``None`` for a top-level graph edge.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphEdge::getContainingArrow()
        """
        return cast(Optional[IRPGraphEdge], self.wrap(self.call_com(lambda: self._com.getContainingArrow())))


IRPModelElement.register_wrapper("GraphEdge", IRPGraphEdge)
