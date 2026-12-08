"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPConnector``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition


class IRPConnector(IRPStateVertex):
    """Wraps ``IRPConnector``: a connector element in a statechart.

    Includes condition connectors, history connectors, join sync bar
    connectors, and fork sync bar connectors. pywin32 exposes the JavaDoc
    ``getConnectorType`` getter as a read-only COM property, so the Python
    surface uses ``connector_type`` as a ``@property``.
    """

    # IRPConnector method parity checklist:
    # [x] connector_type                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] create_default_transition     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] get_derived_in_edges          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_derived_out_edge          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTransition]
    # [x] get_its_swimlane              [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSwimlane]
    # [x] get_of_state                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPState]
    # [x] is_condition_connector        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_diagram_connector          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_fork_connector             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_history_connector          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_join_connector             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_junction_connector         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_stub_connector             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_termination_connector      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_its_swimlane              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_of_state                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_state_vertex methods (covered by irp_state_vertex checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPConnector methods.

    @property
    def connector_type(self) -> str:
        """Returns the type of the connector.

        Returns:
            The type of the connector: Condition, Diagram, EnterExit, Fork,
            History, Join, Junction, Termination, InPin, OutPin, or InOutPin.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::getConnectorType()
        """
        return str(self.get_com_property(self._com, "connectorType"))

    def create_default_transition(self, from_: IRPState) -> IRPTransition:
        """Creates a default transition leading to this connector, within the state specified.

        Args:
            from_: The state for which the default transition should be created.

        Returns:
            The default transition that was created.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::createDefaultTransition(com.telelogic.rhapsody.core.IRPState from)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.createDefaultTransition(from_._com))))

    def get_derived_in_edges(self) -> IRPCollection:
        """Returns a collection of the transitions coming into the connector.

        Returns:
            The transitions coming into the connector (a collection of
            IRPTransition elements).

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::getDerivedInEdges()
        """
        return IRPCollection(self.call_com(lambda: self._com.getDerivedInEdges()))

    def get_derived_out_edge(self) -> IRPTransition:
        """Returns the transition exiting the connector.

        Returns:
            The transition exiting the connector.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::getDerivedOutEdge()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition

        return cast(IRPTransition, self.wrap(self.call_com(lambda: self._com.getDerivedOutEdge())))

    def get_its_swimlane(self) -> IRPSwimlane:
        """For connectors in a swimlane, returns the swimlane that contains the connector.

        Returns:
            The swimlane that contains the connector.

        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::getItsSwimlane()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane

        return cast(IRPSwimlane, self.wrap(self.call_com(lambda: self._com.getItsSwimlane())))

    def get_of_state(self) -> IRPState:
        """For history connectors, returns the state that the history connector belongs to.

        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState

        Returns:
            The state that this history connector belongs to.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::getOfState()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState

        return cast(IRPState, self.wrap(self.call_com(lambda: self._com.getOfState())))

    def is_condition_connector(self) -> int:
        """Checks whether the connector is a condition connector.

        Returns:
            1 if the connector is a condition connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isConditionConnector()
        """
        return int(self.call_com(lambda: self._com.isConditionConnector()))

    def is_diagram_connector(self) -> int:
        """Checks whether the connector is a diagram connector.

        Returns:
            1 if the connector is a diagram connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isDiagramConnector()
        """
        return int(self.call_com(lambda: self._com.isDiagramConnector()))

    def is_fork_connector(self) -> int:
        """Checks whether the connector is a fork sync bar connector.

        Returns:
            1 if the connector is a fork sync bar connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isForkConnector()
        """
        return int(self.call_com(lambda: self._com.isForkConnector()))

    def is_history_connector(self) -> int:
        """Checks whether the connector is a history connector.

        Returns:
            1 if the connector is a history connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isHistoryConnector()
        """
        return int(self.call_com(lambda: self._com.isHistoryConnector()))

    def is_join_connector(self) -> int:
        """Checks whether the connector is a join sync bar connector.

        Returns:
            1 if the connector is a join sync bar connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isJoinConnector()
        """
        return int(self.call_com(lambda: self._com.isJoinConnector()))

    def is_junction_connector(self) -> int:
        """Checks whether the connector is a junction connector.

        Returns:
            1 if the connector is a junction connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isJunctionConnector()
        """
        return int(self.call_com(lambda: self._com.isJunctionConnector()))

    def is_stub_connector(self) -> int:
        """Checks whether the connector is an EnterExit point.

        Returns:
            1 if the connector is an EnterExit point, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isStubConnector()
        """
        return int(self.call_com(lambda: self._com.isStubConnector()))

    def is_termination_connector(self) -> int:
        """Checks whether the connector is a termination connector.

        Returns:
            1 if the connector is a termination connector, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::isTerminationConnector()
        """
        return int(self.call_com(lambda: self._com.isTerminationConnector()))

    def set_its_swimlane(self, p_val: IRPSwimlane) -> None:
        """Specifies the swimlane that should contain this connector.

        Args:
            p_val: The swimlane that should contain this connector.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::setItsSwimlane(com.telelogic.rhapsody.core.IRPSwimlane pVal)
        """
        self.call_com(lambda: self._com.setItsSwimlane(p_val._com))

    def set_of_state(self, of_state: IRPState) -> None:
        """For history connectors, specifies the state for which the connector should maintain historical state information.

        Args:
            of_state: The state for which the connector should maintain
                historical state information.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPConnector::setOfState(com.telelogic.rhapsody.core.IRPState OfState)
        """
        self.call_com(lambda: self._com.setOfState(of_state._com))


IRPModelElement.register_wrapper("Connector", IRPConnector)
