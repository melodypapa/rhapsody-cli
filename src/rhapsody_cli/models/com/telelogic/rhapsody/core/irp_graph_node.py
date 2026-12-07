"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPGraphNode``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPGraphNode(IRPGraphElement):
    """Wraps ``IRPGraphNode``: a graphical node in a diagram.

    The pywin32 binding exposes the JavaDoc ``getIsPanelWidget`` getter and the
    ``getPanelWidgetInstancePath`` / ``setPanelWidgetInstancePath`` accessors as
    COM properties, so the Python surface uses ``@property`` accessors.
    """

    # IRPGraphNode method parity checklist:
    # [x] bring_to_front                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_panel_widget               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] panel_widget_instance_path    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] hide_all_ports                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] send_to_back                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] show_all_ports                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_graph_element methods (covered by irp_graph_element checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPGraphNode methods.

    def bring_to_front(self) -> None:
        """Brings this graph node to the front.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::bringToFront()
        """
        self.call_com(lambda: self._com.bringToFront())

    @property
    def is_panel_widget(self) -> int:
        """Returns whether this graph node is a panel widget.

        Returns:
            1 if this graph node is a panel widget, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::getIsPanelWidget()
        """
        return int(self.get_com_property(self._com, "isPanelWidget"))

    @property
    def panel_widget_instance_path(self) -> IRPCollection:
        """Returns the panel widget instance path of this graph node.

        Returns:
            The panel widget instance path.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::getPanelWidgetInstancePath()
        """
        return IRPCollection(self.get_com_property(self._com, "panelWidgetInstancePath"))

    @panel_widget_instance_path.setter
    def panel_widget_instance_path(self, panel_widget_instance_path: IRPCollection) -> None:
        """Specifies the panel widget instance path of this graph node.

        Args:
            panel_widget_instance_path: The panel widget instance path to set.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::setPanelWidgetInstancePath(com.telelogic.rhapsody.core.IRPCollection panelWidgetInstancePath)
        """
        self.set_com_property(self._com, "panelWidgetInstancePath", panel_widget_instance_path._com)

    def hide_all_ports(self) -> None:
        """Hides all ports of this graph node.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::hideAllPorts()
        """
        self.call_com(lambda: self._com.hideAllPorts())

    def send_to_back(self) -> None:
        """Sends this graph node to the back.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::sendToBack()
        """
        self.call_com(lambda: self._com.sendToBack())

    def show_all_ports(self) -> None:
        """Shows all ports of this graph node.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphNode::showAllPorts()
        """
        self.call_com(lambda: self._com.showAllPorts())


IRPModelElement.register_wrapper("GraphNode", IRPGraphNode)
