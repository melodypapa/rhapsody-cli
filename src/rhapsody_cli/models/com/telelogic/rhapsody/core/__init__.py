"""Wrappers for Java package ``com.telelogic.rhapsody.core``.

Exports are resolved lazily: eagerly importing ``IRPClass`` here created a cycle
because its wrapper imports classifiers that in turn import this package.
"""

from importlib import import_module
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.ir_pow_pane_mgr import IRPowPaneMgr
    from rhapsody_cli.models.com.telelogic.rhapsody.core.ir_pow_text_listener import IRPowTextListener
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_accept_event_action import IRPAcceptEventAction
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action_block import IRPActionBlock
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_activity_diagram import IRPActivityDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_actor import IRPActor
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_annotation import IRPAnnotation
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application import IRPApplication
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_ascii_file import IRPASCIIFile
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_class import IRPAssociationClass
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_role import IRPAssociationRole
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_ax_view_ctrl import IRPAXViewCtrl
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_base_external_code_generator_tool import IRPBaseExternalCodeGeneratorTool
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_code_gen_simplifiers_registry import IRPCodeGenSimplifiersRegistry
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_code_generator import IRPCodeGenerator
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration_diagram import IRPCollaborationDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_comment import IRPComment
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component import IRPComponent
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component_diagram import IRPComponentDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component_instance import IRPComponentInstance
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_condition_mark import IRPConditionMark
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration import IRPConfiguration
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector import IRPConnector
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_constraint import IRPConstraint
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_controlled_file import IRPControlledFile
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_deployment_diagram import IRPDeploymentDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_destruction_event import IRPDestructionEvent
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diag_synth_api import IRPDiagSynthAPI
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_enumeration_literal import IRPEnumerationLiteral
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence import IRPExecutionOccurrence
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_check_registry import IRPExternalCheckRegistry
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_code_generator_invoker import IRPExternalCodeGeneratorInvoker
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_ide_registry import IRPExternalIDERegistry
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_roundtrip_invoker import IRPExternalRoundtripInvoker
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_file import IRPFile
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_file_fragment import IRPFileFragment
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow import IRPFlow
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow_item import IRPFlowItem
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flowchart import IRPFlowchart
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_edge import IRPGraphEdge
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_node import IRPGraphNode
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_guard import IRPGuard
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_image_map import IRPImageMap
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot import IRPInstanceSlot
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_specification import IRPInstanceSpecification
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_value import IRPInstanceValue
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_integrator import IRPIntegrator
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence import IRPInteractionOccurrence
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operand import IRPInteractionOperand
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator import IRPInteractionOperator
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_internal_oem_plugin import IRPInternalOEMPlugin
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_java_plugins import IRPJavaPlugins
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_link import IRPLink
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_literal_specification import IRPLiteralSpecification
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout import IRPMatrixLayout
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_view import IRPMatrixView
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message_point import IRPMessagePoint
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_module import IRPModule
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_node import IRPNode
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_panel_diagram import IRPPanelDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_pin import IRPPin
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_plug_in_window import IRPPlugInWindow
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_profile import IRPProfile
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_progress_bar import IRPProgressBar
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_rhapsody_server import IRPRhapsodyServer
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_round_trip import IRPRoundTrip
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_manager import IRPSearchManager
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_query import IRPSearchQuery
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_result import IRPSearchResult
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_selection import IRPSelection
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state import IRPState
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex import IRPStateVertex
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart_diagram import IRPStatechartDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_stereotype import IRPStereotype
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_structure_diagram import IRPStructureDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane import IRPSwimlane
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_instantiation import IRPTemplateInstantiation
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_instantiation_parameter import IRPTemplateInstantiationParameter
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_parameter import IRPTemplateParameter
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_timing_diagram import IRPTimingDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition import IRPTransition
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger import IRPTrigger
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import AddToModelMode, IRPUnit
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_use_case import IRPUseCase
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_use_case_diagram import IRPUseCaseDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_value_specification import IRPValueSpecification
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_variable import IRPVariable
_EXPORT_MODULES = {
    "IRPASCIIFile": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_ascii_file",
    "AddToModelMode": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit",
    "IRPAXViewCtrl": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_ax_view_ctrl",
    "IRPAcceptEventAction": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_accept_event_action",
    "IRPAcceptTimeEvent": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_accept_time_event",
    "IRPAction": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action",
    "IRPActionBlock": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_action_block",
    "IRPActivityDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_activity_diagram",
    "IRPActor": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_actor",
    "IRPAnnotation": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_annotation",
    "IRPApplication": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_application",
    "IRPArgument": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument",
    "IRPAssociationClass": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_class",
    "IRPAssociationRole": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_role",
    "IRPAttribute": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute",
    "IRPBaseExternalCodeGeneratorTool": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_base_external_code_generator_tool",
    "IRPCallOperation": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_call_operation",
    "IRPClass": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class",
    "IRPClassifier": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier",
    "IRPClassifierRole": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role",
    "IRPCodeGenSimplifiersRegistry": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_code_gen_simplifiers_registry",
    "IRPCodeGenerator": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_code_generator",
    "IRPCollaboration": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration",
    "IRPCollaborationDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration_diagram",
    "IRPCollection": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection",
    "IRPComment": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_comment",
    "IRPComponent": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component",
    "IRPComponentDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component_diagram",
    "IRPComponentInstance": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_component_instance",
    "IRPConditionMark": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_condition_mark",
    "IRPConfiguration": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration",
    "IRPConnector": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector",
    "IRPConstraint": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_constraint",
    "IRPContextSpecification": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_context_specification",
    "IRPControlledFile": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_controlled_file",
    "IRPDependency": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency",
    "IRPDeploymentDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_deployment_diagram",
    "IRPDestructionEvent": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_destruction_event",
    "IRPDiagSynthAPI": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diag_synth_api",
    "IRPDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram",
    "IRPEnumerationLiteral": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_enumeration_literal",
    "IRPEvent": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event",
    "IRPEventReception": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception",
    "IRPExecutionOccurrence": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_execution_occurrence",
    "IRPExternalCheckRegistry": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_check_registry",
    "IRPExternalCodeGeneratorInvoker": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_code_generator_invoker",
    "IRPExternalIDERegistry": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_ide_registry",
    "IRPExternalRoundtripInvoker": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_external_roundtrip_invoker",
    "IRPFile": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_file",
    "IRPFileFragment": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_file_fragment",
    "IRPFlow": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow",
    "IRPFlowItem": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flow_item",
    "IRPFlowchart": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_flowchart",
    "IRPGeneralization": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization",
    "IRPGraphEdge": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_edge",
    "IRPGraphElement": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element",
    "IRPGraphNode": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_node",
    "IRPGraphicalProperty": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property",
    "IRPGuard": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_guard",
    "IRPHyperLink": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink",
    "IRPImageMap": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_image_map",
    "IRPInstance": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance",
    "IRPInstanceSlot": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot",
    "IRPInstanceSpecification": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_specification",
    "IRPInstanceValue": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_value",
    "IRPIntegrator": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_integrator",
    "IRPInteractionOccurrence": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence",
    "IRPInteractionOperand": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operand",
    "IRPInteractionOperator": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator",
    "IRPInterfaceItem": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item",
    "IRPInternalOEMPlugin": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_internal_oem_plugin",
    "IRPJavaPlugins": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_java_plugins",
    "IRPLink": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_link",
    "IRPLiteralSpecification": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_literal_specification",
    "IRPMatrixLayout": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_layout",
    "IRPMatrixView": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_view",
    "IRPMessage": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message",
    "IRPMessagePoint": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message_point",
    "IRPModelElement": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element",
    "IRPModule": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_module",
    "IRPNode": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_node",
    "IRPObjectModelDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram",
    "IRPObjectNode": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_node",
    "IRPOperation": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation",
    "IRPPackage": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package",
    "IRPPanelDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_panel_diagram",
    "IRPPin": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_pin",
    "IRPPlugInWindow": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_plug_in_window",
    "IRPPort": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port",
    "IRPProfile": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_profile",
    "IRPProgressBar": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_progress_bar",
    "IRPProject": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project",
    "IRPRelation": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation",
    "IRPRequirement": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement",
    "IRPRhapsodyServer": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_rhapsody_server",
    "IRPRoundTrip": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_round_trip",
    "IRPSearchManager": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_manager",
    "IRPSearchQuery": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_query",
    "IRPSearchResult": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_result",
    "IRPSelection": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_selection",
    "IRPSendAction": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_send_action",
    "IRPSequenceDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram",
    "IRPState": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state",
    "IRPStateVertex": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_state_vertex",
    "IRPStatechart": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart",
    "IRPStatechartDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart_diagram",
    "IRPStereotype": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_stereotype",
    "IRPStructureDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_structure_diagram",
    "IRPSwimlane": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_swimlane",
    "IRPSysMLPort": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port",
    "IRPTableLayout": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout",
    "IRPTableView": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view",
    "IRPTag": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag",
    "IRPTemplateInstantiation": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_instantiation",
    "IRPTemplateInstantiationParameter": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_instantiation_parameter",
    "IRPTemplateParameter": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_template_parameter",
    "IRPTimingDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_timing_diagram",
    "IRPTransition": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_transition",
    "IRPTrigger": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_trigger",
    "IRPType": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type",
    "IRPUnit": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit",
    "IRPUseCase": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_use_case",
    "IRPUseCaseDiagram": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_use_case_diagram",
    "IRPValueSpecification": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_value_specification",
    "IRPVariable": "rhapsody_cli.models.com.telelogic.rhapsody.core.irp_variable",
    "IRPowListListener": "rhapsody_cli.models.com.telelogic.rhapsody.core.ir_pow_list_listener",
    "IRPowPaneMgr": "rhapsody_cli.models.com.telelogic.rhapsody.core.ir_pow_pane_mgr",
    "IRPowTextListener": "rhapsody_cli.models.com.telelogic.rhapsody.core.ir_pow_text_listener",
}

__all__ = [
    "IRPASCIIFile",
    "AddToModelMode",
    "IRPAXViewCtrl",
    "IRPAcceptEventAction",
    "IRPAcceptTimeEvent",
    "IRPAction",
    "IRPActionBlock",
    "IRPActivityDiagram",
    "IRPActor",
    "IRPAnnotation",
    "IRPApplication",
    "IRPArgument",
    "IRPAssociationClass",
    "IRPAssociationRole",
    "IRPAttribute",
    "IRPBaseExternalCodeGeneratorTool",
    "IRPCallOperation",
    "IRPClass",
    "IRPClassifier",
    "IRPClassifierRole",
    "IRPCodeGenSimplifiersRegistry",
    "IRPCodeGenerator",
    "IRPCollaboration",
    "IRPCollaborationDiagram",
    "IRPCollection",
    "IRPComment",
    "IRPComponent",
    "IRPComponentDiagram",
    "IRPComponentInstance",
    "IRPConditionMark",
    "IRPConfiguration",
    "IRPConnector",
    "IRPConstraint",
    "IRPContextSpecification",
    "IRPControlledFile",
    "IRPDependency",
    "IRPDeploymentDiagram",
    "IRPDestructionEvent",
    "IRPDiagSynthAPI",
    "IRPDiagram",
    "IRPEnumerationLiteral",
    "IRPEvent",
    "IRPEventReception",
    "IRPExecutionOccurrence",
    "IRPExternalCheckRegistry",
    "IRPExternalCodeGeneratorInvoker",
    "IRPExternalIDERegistry",
    "IRPExternalRoundtripInvoker",
    "IRPFile",
    "IRPFileFragment",
    "IRPFlow",
    "IRPFlowItem",
    "IRPFlowchart",
    "IRPGeneralization",
    "IRPGraphEdge",
    "IRPGraphElement",
    "IRPGraphNode",
    "IRPGraphicalProperty",
    "IRPGuard",
    "IRPHyperLink",
    "IRPImageMap",
    "IRPInstance",
    "IRPInstanceSlot",
    "IRPInstanceSpecification",
    "IRPInstanceValue",
    "IRPIntegrator",
    "IRPInteractionOccurrence",
    "IRPInteractionOperand",
    "IRPInteractionOperator",
    "IRPInterfaceItem",
    "IRPInternalOEMPlugin",
    "IRPJavaPlugins",
    "IRPLink",
    "IRPLiteralSpecification",
    "IRPMatrixLayout",
    "IRPMatrixView",
    "IRPMessage",
    "IRPMessagePoint",
    "IRPModelElement",
    "IRPModule",
    "IRPNode",
    "IRPObjectModelDiagram",
    "IRPObjectNode",
    "IRPOperation",
    "IRPPackage",
    "IRPPanelDiagram",
    "IRPPin",
    "IRPPlugInWindow",
    "IRPPort",
    "IRPProfile",
    "IRPProgressBar",
    "IRPProject",
    "IRPRelation",
    "IRPRequirement",
    "IRPRhapsodyServer",
    "IRPRoundTrip",
    "IRPSearchManager",
    "IRPSearchQuery",
    "IRPSearchResult",
    "IRPSelection",
    "IRPSendAction",
    "IRPSequenceDiagram",
    "IRPState",
    "IRPStateVertex",
    "IRPStatechart",
    "IRPStatechartDiagram",
    "IRPStereotype",
    "IRPStructureDiagram",
    "IRPSwimlane",
    "IRPSysMLPort",
    "IRPTableLayout",
    "IRPTableView",
    "IRPTag",
    "IRPTemplateInstantiation",
    "IRPTemplateInstantiationParameter",
    "IRPTemplateParameter",
    "IRPTimingDiagram",
    "IRPTransition",
    "IRPTrigger",
    "IRPType",
    "IRPUnit",
    "IRPUseCase",
    "IRPUseCaseDiagram",
    "IRPValueSpecification",
    "IRPVariable",
    "IRPowListListener",
    "IRPowPaneMgr",
    "IRPowTextListener",
]


def __getattr__(name: str) -> object:
    module_name = _EXPORT_MODULES.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    # Waiver (AGENTS.md forbidden-list): module-`__getattr__` lazy import
    # machinery resolves the wrapper symbol from its generated module by name —
    # the name only exists as the lookup key, not as a static attribute.
    value = cast(object, getattr(import_module(module_name), name))
    globals()[name] = value
    return value
