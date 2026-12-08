"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPStatechartDiagram``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_node import IRPGraphNode
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart


class IRPStatechartDiagram(IRPDiagram):
    """Wraps ``IRPStatechartDiagram``: represents statecharts in a Rhapsody model."""

    # IRPStatechartDiagram method parity checklist:
    # [x] add_and_line                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] create_graphics                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_statechart                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_diagram methods (covered by irp_diagram checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPStatechartDiagram methods.

    def add_and_line(self, source_state: IRPGraphNode, x_start_position: int, y_start_position: int, x_end_position: int, y_end_position: int) -> IRPCollection:
        """Adds an And Line to the specified state.

        Args:
            source_state: The graphical element representing the state to which
                the And Line should be added.
            x_start_position: The x position at which the And Line should begin.
            y_start_position: The y position at which the And Line should begin.
            x_end_position: The x position at which the And Line should end.
            y_end_position: The y position at which the And Line should end.

        Returns:
            A collection of the new orthogonal states created.

        Reference:
            com.telelogic.rhapsody.core.IRPStatechartDiagram::addAndLine(
                com.telelogic.rhapsody.core.IRPGraphNode sourceState,
                int xStartPosition, int yStartPosition,
                int xEndPosition, int yEndPosition)
        """
        return IRPCollection(self.call_com(lambda: self._com.addAndLine(source_state._com, x_start_position, y_start_position, x_end_position, y_end_position)))

    def create_graphics(self) -> None:
        """Creates the graphical representation of the elements in the statechart.

        When you create a statechart with the API, the graphical representation
        is not created by default. This means that the first time you open the
        statechart in Rhapsody, you will be asked if the graphics should be
        created. You can create the graphical representation directly by calling
        createGraphics().

        Reference:
            com.telelogic.rhapsody.core.IRPStatechartDiagram::createGraphics()
        """
        self.call_com(lambda: self._com.createGraphics())

    def get_statechart(self) -> IRPStatechart:
        """Returns the statechart object underlying the statechart diagram.

        Returns:
            The IRPStatechart object underlying the statechart.

        Reference:
            com.telelogic.rhapsody.core.IRPStatechartDiagram::getStatechart()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart

        return cast(IRPStatechart, self.wrap_as(self.call_com(lambda: self._com.getStatechart()), "IRPStatechart"))


IRPModelElement.register_wrapper("StatechartDiagram", IRPStatechartDiagram)
