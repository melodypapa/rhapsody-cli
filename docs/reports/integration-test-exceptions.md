# Integration test exceptions by model class

_Generated 2026-12-04 from a live run of `tests/integration` (`python -m pytest tests/integration -rA --tb=short -q -o addopts=`); the tables cover the `tests/integration/models` subset._

Columns: **Outcome** = live pytest result; **Python exception** = the observed failure, or the stub exception asserted by a passing `pytest.raises` test (no exception escaped); COM failures surface as `RhapsodyRuntimeException` wrapping the pywin32 `com_error` HRESULT; **Java API evidence / audit reason** = recorded ledger/Java-bridge evidence for the member, or the audited no-test reason for members without a live case (`docs/reports/sync-todo/index.md`, `java_api_not_implemented`).

## Post-generation corrections (2026-12-04)

This is a historical snapshot. The rows below have since changed; the tables below are left intact as the record of that run.

- `IRPApplication.set_dm_property` (row 263): now raises `RhapsodyDeprecatedException` before COM dispatch, covered by `test_set_dm_property_is_deprecated_stub` (PR #252). The "no test / DeprecationWarning" row is stale.
- `IRPHyperlink.get_display_option` (row 1048) and `IRPState.create_nested_statechart` (rows 1852, 1868): now raise `RhapsodyDeprecatedException`; their tests were renamed to `test_get_display_option_is_deprecated_stub` and `test_create_nested_statechart_is_deprecated_stub`.
- `IRPProject.highlight_from_code` (row 1633): the only FAILED row. Its fixture asserted a wrapped element for a file with no Rhapsody code linkage; the test now asserts the documented `None` result. A live rerun is pending, so the outcome is not silently changed here.
- `IRPProject.cg_simplified_model_package` (row 1630): PASSED is a weak empty-state assertion (`is None`); the sync ledger still lists the getter as MISSING/blocked. Do not read this row as populated-value coverage.
- `IRPOperation.is_cg_derived / is_ctor / is_dtor / is_inline / is_trigger`: their "no test" rows are false negatives — they are already covered by `test_integer_flags`, which reaches them through a `getattr` loop the generator does not attribute. The same undercount applies to other rows whose members are exercised from parameterised tests or from another class's test module.
- 29 evidence cells are truncated at 300 characters by the generator and end mid-word (for example row 414 ends `"for all thr"`). Consult `docs/reports/sync-todo/index.md` for the full reasons.
- The header command runs all of `tests/integration`; only `tests/integration/models` contributes rows.

## Summary

- Model classes: 125; own API members: 1441
- Test outcomes: PASSED 962 / FAILED 1 / SKIPPED 43 / NOT RUN 0

|Class|Members|Tests|Pass|Fail|Skip|No test|
|---|---|---|---|---|---|---|
|[IRPAcceptEventAction](#irpaccepteventaction)|1|1|1|0|0|0|
|[IRPAcceptTimeEvent](#irpaccepttimeevent)|1|1|1|0|0|0|
|[IRPAction](#irpaction)|1|2|2|0|0|0|
|[IRPActionBlock](#irpactionblock)|0|0|0|0|0|0|
|[IRPActivityDiagram](#irpactivitydiagram)|2|2|2|0|0|0|
|[IRPActor](#irpactor)|3|3|3|0|0|0|
|[IRPAnnotation](#irpannotation)|7|7|7|0|0|0|
|[IRPApplication](#irpapplication)|192|97|97|0|0|81|
|[IRPArgument](#irpargument)|1|1|1|0|0|0|
|[IRPAsciiFile](#irpasciifile)|4|0|0|0|0|4|
|[IRPAssociationClass](#irpassociationclass)|3|1|1|0|0|0|
|[IRPAssociationRole](#irpassociationrole)|3|3|0|0|3|2|
|[IRPAttribute](#irpattribute)|6|6|6|0|0|0|
|[IRPAxViewCtrl](#irpaxviewctrl)|3|0|0|0|0|3|
|[IRPBaseExternalCodeGeneratorTool](#irpbaseexternalcodegeneratortool)|3|0|0|0|0|3|
|[IRPCallOperation](#irpcalloperation)|2|2|2|0|0|0|
|[IRPClass](#irpclass)|26|19|19|0|0|3|
|[IRPClassifier](#irpclassifier)|46|22|22|0|0|0|
|[IRPClassifierRole](#irpclassifierrole)|5|5|5|0|0|0|
|[IRPCodeGenSimplifiersRegistry](#irpcodegensimplifiersregistry)|2|2|2|0|0|0|
|[IRPCodeGenerator](#irpcodegenerator)|3|0|0|0|0|3|
|[IRPCodegen](#irpcodegen)|0|0|0|0|0|0|
|[IRPCollaboration](#irpcollaboration)|39|22|22|0|0|10|
|[IRPCollaborationDiagram](#irpcollaborationdiagram)|1|1|1|0|0|0|
|[IRPCollection](#irpcollection)|11|5|5|0|0|1|
|[IRPComment](#irpcomment)|0|1|1|0|0|0|
|[IRPComponent](#irpcomponent)|37|13|13|0|0|14|
|[IRPComponentDiagram](#irpcomponentdiagram)|0|1|1|0|0|0|
|[IRPComponentInstance](#irpcomponentinstance)|2|2|2|0|0|0|
|[IRPConditionMark](#irpconditionmark)|0|1|1|0|0|0|
|[IRPConfiguration](#irpconfiguration)|33|17|17|0|0|9|
|[IRPConnector](#irpconnector)|16|16|16|0|0|0|
|[IRPConstraint](#irpconstraint)|1|2|2|0|0|0|
|[IRPContextSpecification](#irpcontextspecification)|2|2|2|0|0|0|
|[IRPControlledFile](#irpcontrolledfile)|3|0|0|0|0|3|
|[IRPDependency](#irpdependency)|5|7|7|0|0|0|
|[IRPDeploymentDiagram](#irpdeploymentdiagram)|0|1|1|0|0|0|
|[IRPDestructionEvent](#irpdestructionevent)|0|1|1|0|0|0|
|[IRPDiagSynthApi](#irpdiagsynthapi)|8|0|0|0|0|8|
|[IRPDiagram](#irpdiagram)|33|21|21|0|0|2|
|[IRPEnumerationLiteral](#irpenumerationliteral)|1|1|1|0|0|0|
|[IRPEvent](#irpevent)|2|2|2|0|0|0|
|[IRPEventReception](#irpeventreception)|2|3|3|0|0|0|
|[IRPExecutionOccurrence](#irpexecutionoccurrence)|1|1|1|0|0|0|
|[IRPExternalCheckRegistry](#irpexternalcheckregistry)|3|2|2|0|0|0|
|[IRPExternalCodeGeneratorInvoker](#irpexternalcodegeneratorinvoker)|2|0|0|0|0|2|
|[IRPExternalIdeRegistry](#irpexternalideregistry)|4|0|0|0|0|4|
|[IRPExternalRoundtripInvoker](#irpexternalroundtripinvoker)|1|0|0|0|0|1|
|[IRPFile](#irpfile)|14|5|5|0|0|8|
|[IRPFileFragment](#irpfilefragment)|4|3|3|0|0|1|
|[IRPFlow](#irpflow)|14|9|9|0|0|0|
|[IRPFlowItem](#irpflowitem)|3|2|2|0|0|0|
|[IRPFlowchart](#irpflowchart)|12|11|11|0|0|1|
|[IRPGeneralization](#irpgeneralization)|5|4|4|0|0|0|
|[IRPGraphEdge](#irpgraphedge)|5|5|4|0|1|0|
|[IRPGraphElement](#irpgraphelement)|19|19|18|0|1|0|
|[IRPGraphNode](#irpgraphnode)|6|6|6|0|0|0|
|[IRPGraphicalProperty](#irpgraphicalproperty)|3|3|2|0|1|0|
|[IRPGuard](#irpguard)|1|1|1|0|0|0|
|[IRPHyperlink](#irphyperlink)|4|4|1|0|3|1|
|[IRPImageMap](#irpimagemap)|7|7|7|0|0|0|
|[IRPInstance](#irpinstance)|12|8|6|0|2|1|
|[IRPInstanceSlot](#irpinstanceslot)|4|4|4|0|0|0|
|[IRPInstanceSpecification](#irpinstancespecification)|5|5|5|0|0|0|
|[IRPInstanceValue](#irpinstancevalue)|1|1|1|0|0|0|
|[IRPIntegrator](#irpintegrator)|1|0|0|0|0|1|
|[IRPInteractionOccurrence](#irpinteractionoccurrence)|2|2|2|0|0|0|
|[IRPInteractionOperand](#irpinteractionoperand)|2|2|0|0|2|0|
|[IRPInteractionOperator](#irpinteractionoperator)|2|2|2|0|0|0|
|[IRPInterfaceItem](#irpinterfaceitem)|7|4|4|0|0|0|
|[IRPInternalOemPlugin](#irpinternaloemplugin)|14|0|0|0|0|14|
|[IRPJavaPlugins](#irpjavaplugins)|1|0|0|0|0|1|
|[IRPLink](#irplink)|15|15|11|0|4|0|
|[IRPLiteralSpecification](#irpliteralspecification)|1|1|1|0|0|0|
|[IRPMatrixLayout](#irpmatrixlayout)|14|14|14|0|0|0|
|[IRPMatrixView](#irpmatrixview)|17|17|13|0|4|0|
|[IRPMessage](#irpmessage)|26|26|17|0|9|0|
|[IRPMessagePoint](#irpmessagepoint)|5|5|5|0|0|0|
|[IRPModelElement](#irpmodelelement)|104|91|91|0|0|6|
|[IRPModule](#irpmodule)|0|1|1|0|0|0|
|[IRPNode](#irpnode)|5|4|4|0|0|0|
|[IRPObjectModelDiagram](#irpobjectmodeldiagram)|0|1|1|0|0|0|
|[IRPObjectNode](#irpobjectnode)|5|4|4|0|0|0|
|[IRPOperation](#irpoperation)|22|12|12|0|0|5|
|[IRPPackage](#irppackage)|99|98|98|0|0|1|
|[IRPPanelDiagram](#irppaneldiagram)|0|1|1|0|0|0|
|[IRPPin](#irppin)|3|1|1|0|0|3|
|[IRPPlugInWindow](#irppluginwindow)|9|5|5|0|0|2|
|[IRPPort](#irpport)|11|2|2|0|0|4|
|[IRPProfile](#irpprofile)|0|1|1|0|0|0|
|[IRPProgressBar](#irpprogressbar)|3|0|0|0|0|3|
|[IRPProject](#irpproject)|71|39|38|1|0|28|
|[IRPRelation](#irprelation)|22|18|18|0|0|1|
|[IRPRequirement](#irprequirement)|1|1|1|0|0|0|
|[IRPRhapsodyServer](#irprhapsodyserver)|5|0|0|0|0|5|
|[IRPRoundTrip](#irproundtrip)|2|0|0|0|0|2|
|[IRPSearchManager](#irpsearchmanager)|5|3|3|0|0|2|
|[IRPSearchQuery](#irpsearchquery)|56|15|15|0|0|39|
|[IRPSearchResult](#irpsearchresult)|5|0|0|0|0|5|
|[IRPSelection](#irpselection)|9|3|3|0|0|2|
|[IRPSendAction](#irpsendaction)|5|4|3|0|1|0|
|[IRPSequenceDiagram](#irpsequencediagram)|2|2|2|0|0|0|
|[IRPState](#irpstate)|43|37|37|0|0|0|
|[IRPStateVertex](#irpstatevertex)|6|7|7|0|0|0|
|[IRPStatechart](#irpstatechart)|32|31|30|0|1|0|
|[IRPStatechartDiagram](#irpstatechartdiagram)|3|3|3|0|0|0|
|[IRPStereotype](#irpstereotype)|5|5|5|0|0|0|
|[IRPStructureDiagram](#irpstructurediagram)|0|1|1|0|0|0|
|[IRPSwimlane](#irpswimlane)|4|3|3|0|0|1|
|[IRPSysmlPort](#irpsysmlport)|4|4|4|0|0|0|
|[IRPTableLayout](#irptablelayout)|50|28|20|0|8|0|
|[IRPTableView](#irptableview)|16|16|16|0|0|0|
|[IRPTag](#irptag)|6|6|6|0|0|0|
|[IRPTemplateInstantiation](#irptemplateinstantiation)|1|1|1|0|0|0|
|[IRPTemplateInstantiationParameter](#irptemplateinstantiationparameter)|2|2|2|0|0|0|
|[IRPTemplateParameter](#irptemplateparameter)|3|3|3|0|0|0|
|[IRPTimingDiagram](#irptimingdiagram)|1|1|1|0|0|0|
|[IRPTransition](#irptransition)|20|20|17|0|3|0|
|[IRPTrigger](#irptrigger)|4|4|4|0|0|0|
|[IRPType](#irptype)|28|12|12|0|0|0|
|[IRPUnit](#irpunit)|0|18|18|0|0|0|
|[IRPUseCase](#irpusecase)|15|9|9|0|0|1|
|[IRPUseCaseDiagram](#irpusecasediagram)|0|1|1|0|0|0|
|[IRPValueSpecification](#irpvaluespecification)|0|1|1|0|0|0|
|[IRPVariable](#irpvariable)|7|6|6|0|0|0|

## IRPAcceptEventAction

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`event`|`test_event`|PASSED|||

## IRPAcceptTimeEvent

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`duration_time`|`test_duration_time`|PASSED|||

## IRPAction

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`body`|`test_body`, `test_body_setter`|PASSED|||

## IRPActionBlock

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPActivityDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`decompose_swimlane`|`test_decompose_swimlane_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_flowchart`|`test_get_flowchart`|PASSED|||

## IRPActor

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_event_reception_with_event`|`test_add_event_reception_with_event`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`is_behavior_overriden`|`test_is_behavior_overriden`|PASSED|||
|`update_contained_diagrams_on_server`|`test_update_contained_diagrams_on_server_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPAnnotation

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_anchor`|`test_add_anchor_and_anchored_by_me`, `test_remove_anchor`, `test_anchored_by_me`|PASSED|||
|`anchored_by_me`|`test_add_anchor_and_anchored_by_me`, `test_remove_anchor`, `test_anchored_by_me`|PASSED|||
|`body`|`test_body`|PASSED|||
|`specification`|`test_specification`, `test_specification_rtf`, `test_is_specification_rtf`|PASSED|||
|`specification_rtf`|`test_specification_rtf`, `test_is_specification_rtf`|PASSED|||
|`is_specification_rtf`|`test_is_specification_rtf`|PASSED|||
|`remove_anchor`|`test_remove_anchor`|PASSED|||

## IRPApplication

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`open_project`|`test_open_project_returns_the_real_project`, `test_open_project_from_design_manager_is_deprecated_stub`, `test_open_project_from_design_manager_after_login_is_deprecated_stub`|PASSED|||
|`create_new_project`|`test_create_new_project_returns_the_created_project`|PASSED|||
|`active_project`|`test_active_project_returns_current_test_project`, `test_open_project_returns_the_real_project`, `test_create_new_project_returns_the_created_project`|PASSED|||
|`projects`|`test_projects_collection_contains_the_test_project`|PASSED|||
|`quit`|-|no test||audit: ends the shared Rhapsody process - live proof is the session teardown in tests/conftest.py|
|`is_hidden_ui`|`test_application_ui_is_hidden_by_default`, `test_hidden_ui_roundtrip_uses_real_state`, `test_bring_window_to_top_returns_none`, `test_build_entire_project`|PASSED|||
|`set_hidden_ui`|`test_hidden_ui_roundtrip_uses_real_state`, `test_bring_window_to_top_returns_none`, `test_build_entire_project`|PASSED|||
|`bring_window_to_top`|`test_bring_window_to_top_returns_none`|PASSED|||
|`save_all`|`test_create_new_project_returns_the_created_project`, `test_save_all_returns_none`|PASSED|||
|`version`|`test_version_matches_installed_version`, `test_version_number_long_is_non_empty`|PASSED|||
|`build_no`|`test_build_number_is_numeric`|PASSED|||
|`omroot`|`test_omroot_is_share_directory_under_application_root`, `test_user_omroot`|PASSED|||
|`create_new_collection`|`test_create_new_collection_returns_empty_live_collection`, `test_get_diagram_of_selected_element_returns_diagram_for_selected_graph_item`|PASSED|||
|`get_search_manager`|`test_support_accessors_return_live_objects`|PASSED|||
|`get_selection`|`test_support_accessors_return_live_objects`|PASSED|||
|`get_code_gen_simplifiers_registry`|`test_support_accessors_return_live_objects`|PASSED|||
|`get_diag_synth_api`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`get_external_checker_registry`|`test_support_accessors_return_live_objects`|PASSED|||
|`get_external_ide_registry`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`get_external_roundtrip_invoker`|`test_support_accessors_return_live_objects`|PASSED|||
|`get_ow_pane_mgr`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`generate`|`test_generate_elements_runs_on_real_collection`, `test_generate_entire_project_runs`, `test_generate`|PASSED|||
|`generate_elements`|`test_generate_elements_runs_on_real_collection`|PASSED|||
|`generate_entire_project`|`test_generate_entire_project_runs`|PASSED|||
|`regenerate`|`test_regenerate_runs`, `test_regenerate_entire_project`|PASSED|||
|`add_to_model`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`add_to_model_ex`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`set_log`|`test_set_log_creates_the_log_file`|PASSED|||
|`check_model`|`test_check_model_runs_on_test_project`, `test_save_check_model_result_is_documented_unavailable`|PASSED|||
|`add_profile_to_model`|`test_add_profile_to_model`|PASSED||Needs a real installed profile name on Windows; `"0"` is an unverified profile index and the model-level addition has no cleanup API. Evidence: `tests/integration/models/com/telelogic/rhapsody/core/test_irp_application.py::test_add_profile_to_model`.|
|`add_selected_to_favorites`|`test_add_selected_to_favorites`|PASSED|||
|`add_to_model_by_reference`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`add_to_model_from_url`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`add_units_to_model`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`allow_browser_refresh`|`test_allow_browser_refresh`|PASSED|||
|`allow_ge_refresh`|`test_allow_ge_refresh`|PASSED|||
|`allow_rmm_remote_oslc_links_load`|`test_allow_rmm_remote_oslc_links_load_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_application_connection_string`|`test_get_application_connection_string`|PASSED|||
|`get_application_name`|`test_get_application_name`|PASSED|||
|`application_root`|`test_application_root_is_the_install_directory`, `test_omroot_is_share_directory_under_application_root`, `test_executable_folder_is_the_install_directory`|PASSED|||
|`get_application_status`|`test_get_application_status`, `test_set_application_status`|PASSED|||
|`set_application_status`|`test_set_application_status`|PASSED|||
|`apply_new_terms_profile`|`test_apply_new_terms_profile`|PASSED|||
|`apply_window_layout`|`test_apply_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`arc_check_out`|-|no test||audit: requires a source-control / CM-archive integration|
|`build`|`test_build_number_is_numeric`, `test_build_entire_project`|PASSED|||
|`build_entire_project`|`test_build_entire_project`|PASSED|||
|`build_with_dependencies`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`can_redo`|`test_undo_and_redo_flags_are_boolean_values`|PASSED|||
|`can_undo`|`test_undo_and_redo_flags_are_boolean_values`|PASSED|||
|`check_in`|-|no test||audit: requires a source-control / CM-archive integration|
|`check_out`|-|no test||audit: requires a source-control / CM-archive integration|
|`clean`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`clear_output_window`|`test_clear_output_window`|PASSED|||
|`close_all_animated_sequence_diagrams`|`test_close_all_animated_sequence_diagrams`|PASSED|||
|`compare_sequence_diagram`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`set_component`|`test_set_component`|PASSED|||
|`set_configuration`|`test_set_configuration`|PASSED|||
|`connect_to_archive`|-|no test||audit: requires a source-control / CM-archive integration|
|`connect_to_imported_model`|`test_connect_to_imported_model_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`connect_to_target`|-|no test||audit: requires a target / deployment connection|
|`create_and_insert_project`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`create_domain_from_profile`|`test_create_domain_from_profile_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`create_embedded_web_view_window`|`test_create_embedded_web_view_window_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`create_progress_bar`|`test_create_progress_bar_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_dm_bool_property`|`test_get_dm_bool_property_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`set_dm_bool_property`|`test_set_dm_bool_property_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`get_dm_model_workspace_folder`|`test_get_dm_model_workspace_folder_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`get_dm_property`|`test_get_dm_property_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`set_dm_property`|-|no test||Java API probe on Rhapsody 10.0.3 (2026-12-04) returned `RhapsodyRuntimeException: Unspecified error`, not the exact `Rhapsody deprecated API` message. Keep the catalogued `setDMProperty` binding and `DeprecationWarning`; no successful live result is verified, so this member remains open.|
|`d_m_refresh_recursive`|`test_d_m_refresh_recursive_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`d_m_sync_and_refresh`|`test_d_m_sync_and_refresh_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`dbg_check_com_in`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`dbg_check_com_out`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`deferred_add_to_model`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`delete_project_from_list`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`delete_window_layout`|`test_delete_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_diagram_of_selected_element`|`test_get_diagram_of_selected_element_returns_diagram_for_selected_graph_item`|PASSED|||
|`disconnect_from_target`|-|no test||audit: requires a target / deployment connection|
|`download_to_target`|-|no test||audit: requires a target / deployment connection|
|`end_undo_transaction`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`enter_animation_command`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`error_message`|`test_error_message`, `test_get_error_message`|PASSED|||
|`get_error_message`|`test_get_error_message`|PASSED|||
|`get_executable_folder`|`test_executable_folder_is_the_install_directory`|PASSED|||
|`execute_command`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`execute_command_line`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`execute_transformation_sequence`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`expand_string_keywords`|`test_expand_string_keywords`|PASSED|||
|`export_window_layout`|`test_export_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`fixpack`|`test_fixpack`|PASSED|||
|`force_output2_console`|`test_force_output2_console`|PASSED|||
|`force_roundtrip`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`force_roundtrip_elements`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`generate_main_and_make_files`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`generate_with_dependencies`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`get_helper_status`|`test_get_helper_status_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_helper_status`|`test_set_helper_status_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`high_light_element`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`highlight_by_handle`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`import_classes`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`import_design_manager_model`|-|no test||audit: Design Manager / RMM feature (removed in Rhapsody 8.4) - no live server available|
|`import_sync_simulink_block2`|-|no test||audit: requires MATLAB with the Simulink-Rhapsody integration|
|`import_tlb`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`import_window_layout`|`test_import_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_ini_file_parameter_value`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`insert_project`|`test_insert_project_from_design_manager_is_deprecated_stub`|PASSED|||
|`insert_project_from_design_manager`|`test_insert_project_from_design_manager_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`interface_name`|`test_interface_name_is_irp_application`|PASSED|||
|`invoke_plugins_method`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`invoke_rpe`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`is_load_on_demand`|`test_environment_language_toolset_and_load_on_demand`|PASSED|||
|`is_rhapsody_cl`|`test_is_rhapsody_cl_flag_is_boolean_value`|PASSED|||
|`is_rhapsody_file_type`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`is_valid_web_view`|`test_is_valid_web_view_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`language`|`test_environment_language_toolset_and_load_on_demand`|PASSED|||
|`get_list_of_factory_properties`|`test_get_list_of_factory_properties`|PASSED|||
|`get_list_of_selected_elements`|`test_get_list_of_selected_elements`|PASSED|||
|`get_list_of_site_properties`|`test_get_list_of_site_properties`|PASSED|||
|`get_locale_name`|`test_locale_name_is_non_empty`|PASSED|||
|`log_root`|`test_log_root`|PASSED|||
|`login_to_design_manager_with_alias`|-|no test||audit: Design Manager / RMM feature (removed in Rhapsody 8.4) - no live server available|
|`login_to_design_manager_with_certificate`|-|no test||audit: Design Manager / RMM feature (removed in Rhapsody 8.4) - no live server available|
|`login_to_design_manager_with_username`|-|no test||audit: Design Manager / RMM feature (removed in Rhapsody 8.4) - no live server available|
|`make`|`test_make`|PASSED|||
|`merge_elements`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`get_model_element_from_source`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`new_project_on_design_manager`|`test_new_project_on_design_manager_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`notify_file_changed`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`open_active_x_view`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`open_advanced_search_and_replace_dialog`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`open_diagram_view`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`open_file_list`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`open_project_from_design_manager`|`test_open_project_from_design_manager_is_deprecated_stub`, `test_open_project_from_design_manager_after_login_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`open_project_from_design_manager_after_login`|`test_open_project_from_design_manager_after_login_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`open_project_from_url`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`open_project_with_last_session`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`open_project_without_sub_units`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`get_output_window_text`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`get_progress_bar`|`test_get_progress_bar_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`rebuild`|`test_rebuild_entire_project`|PASSED|||
|`rebuild_entire_project`|`test_rebuild_entire_project`|PASSED|||
|`rebuild_with_dependencies`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`redo`|`test_undo_and_redo_flags_are_boolean_values`|PASSED|||
|`refactor_selected_operation`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`refresh_all_views`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`regenerate_elements`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`regenerate_entire_project`|`test_regenerate_entire_project`|PASSED|||
|`regenerate_with_dependencies`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`register_com_client`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`remove_progress_bar`|`test_remove_progress_bar_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`rename_window_layout`|`test_rename_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`report`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`reset_window_layout`|`test_reset_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_rhapsody_handle_error_function`|`test_get_rhapsody_handle_error_function`|PASSED|||
|`get_rhapsody_handle_error_function_long`|`test_get_rhapsody_handle_error_function_long`|PASSED|||
|`rhp_checkin_license`|-|no test||audit: requires a license server checkout|
|`rhp_checkout_license`|-|no test||audit: requires a license server checkout|
|`roundtrip`|`test_hidden_ui_roundtrip_uses_real_state`|PASSED|||
|`roundtrip_elements`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`run_application`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`run_helper`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`run_helper_with_parameters`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`save_check_model_result`|`test_save_check_model_result_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`save_window_layout`|`test_save_window_layout_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`select_graph_elements`|`test_get_diagram_of_selected_element_returns_diagram_for_selected_graph_item`|PASSED|||
|`select_model_elements`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`get_selected_element`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`get_selected_graph_elements`|`test_get_diagram_of_selected_element_returns_diagram_for_selected_graph_item`|PASSED|||
|`serial_no`|`test_serial_number_is_non_empty`|PASSED|||
|`start_undo_transaction`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`sync_build`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`terminate_application`|-|no test||audit: ends the shared Rhapsody process - live proof is the session teardown in tests/conftest.py|
|`get_the_code_generator_interface`|`test_get_the_code_generator_interface`|PASSED|||
|`get_the_external_code_generator_invoker`|`test_get_the_external_code_generator_invoker`|PASSED|||
|`get_the_integrator_interface`|`test_get_the_integrator_interface`|PASSED|||
|`get_the_java_plugins_interface`|`test_get_the_java_plugins_interface`|PASSED|||
|`get_the_roundtrip_interface`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`tool_set`|`test_environment_language_toolset_and_load_on_demand`|PASSED|||
|`undo`|`test_undo_and_redo_flags_are_boolean_values`|PASSED|||
|`unload_from_target`|-|no test||audit: requires a target / deployment connection|
|`unregister_com_client`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`set_update_recent_file_list`|`test_set_update_recent_file_list`|PASSED|||
|`update_rmm_data_to_new_version`|-|no test||audit: Design Manager / RMM feature (removed in Rhapsody 8.4) - no live server available|
|`user_data_root`|`test_user_data_root`|PASSED|||
|`user_omroot`|`test_user_omroot`|PASSED|||
|`version_number_long`|`test_version_number_long_is_non_empty`|PASSED|||
|`get_web_view_url`|`test_get_web_view_url_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_web_view_url`|`test_set_web_view_url_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_window_layout_list`|`test_get_window_layout_list_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`write_to_output_window`|`test_write_to_output_window`|PASSED|||
|`get_plug_in_window`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|

## IRPArgument

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`argument_direction`|`test_argument_direction_is_readable`|PASSED|||

## IRPAsciiFile

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`close`|-|no test||2026-11-30: no COM or Java API obtains an ASCII-file instance. No live fixture exists; no integration coverage claimed.|
|`open`|-|no test||2026-11-30: no COM or Java API obtains an ASCII-file instance. No live fixture exists; no integration coverage claimed.|
|`write`|-|no test||2026-11-30: no COM or Java API obtains an ASCII-file instance. No live fixture exists; no integration coverage claimed.|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains an ASCII-file instance. No live fixture exists; no integration coverage claimed.|

## IRPAssociationClass

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`end1`|`test_owned_properties_via_wrapped_com_object`|PASSED|||
|`end2`|`test_owned_properties_via_wrapped_com_object`|PASSED|||
|`is_class`|`test_owned_properties_via_wrapped_com_object`|PASSED|||

## IRPAssociationRole

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_classifier_roles`|-|no test||User-approved live skips (2026-11-29): no COM or JavaDoc API creates an authentic `AssociationRole` element — `changeTo("AssociationRole")` fails with `-2147221494` for both Class and Object elements, and explicitly wrapping a real association faults with `-2147352573` (Member not found) for all thr|
|`get_formal_relations`|-|no test||User-approved live skips (2026-11-29): no COM or JavaDoc API creates an authentic `AssociationRole` element — `changeTo("AssociationRole")` fails with `-2147221494` for both Class and Object elements, and explicitly wrapping a real association faults with `-2147352573` (Member not found) for all thr|
|`role_type`|`test_role_type_is_user_approved_skip`|SKIPPED|User-approved 2026-11-29: no documented AssociationRole fixture. getRoleType is marked 'For internal use only' in JavaDoc; changeTo('AssociationRole') returns COM -2147221494. See P0 blocker ledger and issue #202.|User-approved live skips (2026-11-29): no COM or JavaDoc API creates an authentic `AssociationRole` element — `changeTo("AssociationRole")` fails with `-2147221494` for both Class and Object elements, and explicitly wrapping a real association faults with `-2147352573` (Member not found) for all thr|

## IRPAttribute

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_constant`|`test_is_constant_roundtrip`|PASSED|||
|`is_ordered`|`test_is_ordered_roundtrip`|PASSED|||
|`is_reference`|`test_is_reference_roundtrip`|PASSED|||
|`is_static`|`test_is_static_roundtrip`|PASSED|||
|`multiplicity`|`test_multiplicity_roundtrip`|PASSED|||
|`visibility`|`test_visibility_roundtrip`|PASSED|||

## IRPAxViewCtrl

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains an AX view controller. No live fixture exists; no integration coverage claimed.|
|`do_command`|-|no test||2026-11-30: no COM or Java API obtains an AX view controller. No live fixture exists; no integration coverage claimed.|
|`execute_command`|-|no test||2026-11-30: no COM or Java API obtains an AX view controller. No live fixture exists; no integration coverage claimed.|

## IRPBaseExternalCodeGeneratorTool

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`advance_code_gen_progress_bar`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`should_abort_code_generation`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`write_code_gen_message`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|

## IRPCallOperation

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`operation`|`test_operation`|PASSED|||
|`target`|`test_target`|PASSED|||

## IRPClass

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_superclass`|`test_class_inheritance`|PASSED|||
|`add_constructor`|`test_constructor_destructor`, `test_delete_constructor`|PASSED|||
|`add_destructor`|`test_constructor_destructor`, `test_delete_destructor`|PASSED|||
|`is_abstract`|`test_set_is_abstract_raises_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: The setter's `setIsAbstract` is absent from the catalog and listed in `documented_unavailable`; the `isAbstract` property accepts the write but never persists it (observed live).|
|`add_class`|`test_class_inheritance`, `test_constructor_destructor`, `test_set_is_abstract_raises_not_implemented`, `test_type_management`, `test_add_and_delete_reception`, `test_add_event_reception`, `test_add_event_reception_with_event`, `test_update_contained_diagrams_on_server_raises_not_implemented`, `test_add_triggered_operation`, `test_delete_nested_class`, `test_delete_constructor`, `test_delete_destructor`, `test_delete_event_reception`, `test_delete_type`, `test_active_flag_roundtrip`, `test_behavior_overriden_roundtrip`, `test_is_composite_readonly`, `test_is_reactive_readonly`, `test_get_is_final_returns_integer`|PASSED|||
|`add_event_reception`|`test_add_event_reception`, `test_add_event_reception_with_event`, `test_delete_event_reception`|PASSED|||
|`add_event_reception_with_event`|`test_add_event_reception_with_event`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`update_contained_diagrams_on_server`|`test_update_contained_diagrams_on_server_raises_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`add_link`|-|no test||Needs a real `IRPInstance` part and structure-diagram endpoints; class-as-part fixtures only produced exceptions.|
|`add_link_to_part_via_port`|-|no test||Needs a real `IRPInstance` part and structure-diagram endpoints; class-as-part fixtures only produced exceptions.|
|`add_reception`|`test_add_and_delete_reception`|PASSED|||
|`add_triggered_operation`|`test_add_triggered_operation`|PASSED|||
|`add_type`|`test_type_management`, `test_delete_type`|PASSED|||
|`delete_class`|`test_delete_nested_class`|PASSED|||
|`delete_constructor`|`test_delete_constructor`|PASSED|||
|`delete_destructor`|`test_delete_destructor`|PASSED|||
|`delete_event_reception`|`test_delete_event_reception`|PASSED|||
|`delete_reception`|`test_add_and_delete_reception`|PASSED|||
|`delete_superclass`|`test_class_inheritance`|PASSED|||
|`delete_type`|`test_delete_type`|PASSED|||
|`is_active`|`test_active_flag_roundtrip`|PASSED||Documented pywin32 aliases; getters are readable but no populated live fixture exists (setters are read-only or JavaDoc-unimplemented).|
|`is_behavior_overriden`|`test_behavior_overriden_roundtrip`|PASSED||Documented pywin32 aliases; getters are readable but no populated live fixture exists (setters are read-only or JavaDoc-unimplemented).|
|`is_composite`|`test_is_composite_readonly`|PASSED|||
|`get_is_final`|`test_get_is_final_returns_integer`|PASSED|||
|`set_is_final`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`is_reactive`|`test_is_reactive_readonly`|PASSED|||

## IRPClassifier

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_attribute`|`test_find_attribute_and_delete_attribute`, `test_generalization_hierarchy`|PASSED|||
|`add_operation`|`test_find_interface_item`, `test_delete_operation`, `test_get_interface_items`|PASSED|||
|`attributes`|`test_find_attribute_and_delete_attribute`|PASSED|||
|`operations`|`test_delete_operation`|PASSED|||
|`add_generalization`|`test_generalization_hierarchy`, `test_get_relations_including_bases`|PASSED|||
|`add_statechart`|`test_get_statechart`|PASSED|||
|`add_activity_diagram`|`test_add_activity_diagram_and_get_behavioral_diagrams`|PASSED|||
|`add_flow_items`|`test_add_flow_items_and_delete`|PASSED|||
|`add_flows`|`test_add_flows_and_delete`|PASSED|||
|`add_relation`|`test_add_relation_to_and_find_and_delete`, `test_add_relation_by_name`|PASSED|||
|`add_relation_to`|`test_add_relation_to_and_find_and_delete`|PASSED|||
|`add_unidirectional_relation`|`test_add_unidirectional_relation_to`, `test_add_unidirectional_relation_by_name`|PASSED|||
|`add_unidirectional_relation_to`|`test_add_unidirectional_relation_to`, `test_get_relations_including_bases`|PASSED|||
|`delete_attribute`|`test_find_attribute_and_delete_attribute`|PASSED|||
|`delete_flow_items`|`test_add_flow_items_and_delete`|PASSED|||
|`delete_flows`|`test_add_flows_and_delete`|PASSED|||
|`delete_generalization`|`test_generalization_hierarchy`|PASSED|||
|`delete_operation`|`test_delete_operation`|PASSED|||
|`delete_relation`|`test_add_relation_to_and_find_and_delete`|PASSED|||
|`find_attribute`|`test_find_attribute_and_delete_attribute`|PASSED|||
|`find_base_classifier`|`test_generalization_hierarchy`|PASSED|||
|`find_derived_classifier`|`test_generalization_hierarchy`|PASSED|||
|`find_generalization`|`test_generalization_hierarchy`|PASSED|||
|`find_interface_item`|`test_find_interface_item`|PASSED|||
|`find_nested_classifier`|`test_nested_classifiers_and_find`|PASSED|||
|`find_nested_classifier_recursive`|`test_nested_classifiers_and_find`|PASSED|||
|`find_relation`|`test_add_relation_to_and_find_and_delete`|PASSED|||
|`find_trigger`|`test_find_interface_item`|PASSED|||
|`activity_diagram`|`test_add_activity_diagram_and_get_behavioral_diagrams`|PASSED|||
|`get_attributes_including_bases`|`test_generalization_hierarchy`|PASSED|||
|`base_classifiers`|`test_generalization_hierarchy`|PASSED|||
|`behavioral_diagrams`|`test_add_activity_diagram_and_get_behavioral_diagrams`|PASSED|||
|`derived_classifiers`|`test_generalization_hierarchy`|PASSED|||
|`flow_items`|`test_add_flow_items_and_delete`|PASSED|||
|`flows`|`test_add_flows_and_delete`|PASSED|||
|`generalizations`|`test_generalization_hierarchy`|PASSED|||
|`interface_items`|`test_get_interface_items`|PASSED|||
|`get_interface_items_including_bases`|`test_get_interface_items`|PASSED|||
|`links`|`test_links`, `test_get_links_empty`|PASSED|||
|`nested_classifiers`|`test_nested_classifiers_and_find`|PASSED|||
|`ports`|`test_get_ports_returns_port_created_with_generic_factory`|PASSED|||
|`relations`|`test_add_relation_to_and_find_and_delete`, `test_add_relation_by_name`, `test_add_unidirectional_relation_to`, `test_add_unidirectional_relation_by_name`, `test_get_relations_including_bases`|PASSED|||
|`get_relations_including_bases`|`test_get_relations_including_bases`|PASSED|||
|`sequence_diagrams`|`test_sequence_diagrams`, `test_get_sequence_diagrams_empty`|PASSED|||
|`source_artifacts`|`test_source_artifacts`, `test_get_source_artifacts_empty`|PASSED|||
|`statechart`|`test_get_statechart`|PASSED|||

## IRPClassifierRole

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`formal_classifier`|`test_formal_classifier`, `test_role_type`|PASSED|||
|`formal_instance`|`test_formal_instance`|PASSED|||
|`referenced_sequence_diagram`|`test_referenced_sequence_diagram_unset_returns_none`|PASSED||JavaDoc exposes the getter/setter pair, but a real sequence diagram cannot be attached to a classifier role in the live project; only the documented empty state (`None`) is observable. The test `test_referenced_sequence_diagram_unset_returns_none` asserts that empty state; the exact COM binding is r|
|`role_type`|`test_role_type`|PASSED|||
|`get_referencing_classifier_roles_recursively`|`test_get_referencing_classifier_roles_recursively`|PASSED|||

## IRPCodeGenSimplifiersRegistry

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`notify_simplification_done`|`test_notify_simplification_done`|PASSED|||

## IRPCodeGenerator

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains a code-generator instance. No live fixture exists; no integration coverage claimed.|
|`get_code_annotations`|-|no test||2026-11-30: no COM or Java API obtains a code-generator instance. No live fixture exists; no integration coverage claimed.|
|`get_generated_file_names`|-|no test||2026-11-30: no COM or Java API obtains a code-generator instance. No live fixture exists; no integration coverage claimed.|

## IRPCodegen

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPCollaboration

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_action_block`|`test_add_action_block`|PASSED|||
|`add_cancelled_timeout`|`test_add_cancelled_timeout`|PASSED|||
|`add_classifier_role`|`test_classifier`, `test_messages`, `test_add_ctor_and_dtor`, `test_add_reply_message_and_timeout`|PASSED|||
|`add_classifier_role_by_name`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`add_classifier_role_for_instance`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`add_condition_mark`|`test_add_condition_mark`|PASSED|||
|`add_ctor`|`test_add_ctor_and_dtor`|PASSED|||
|`add_data_flow`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`add_destruction_event`|`test_add_destruction_event`|PASSED|||
|`add_dtor`|`test_add_ctor_and_dtor`|PASSED|||
|`add_duration_constraint`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`add_duration_observation`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`add_found_message`|`test_add_found_message`|PASSED|||
|`add_interaction_occurrence`|`test_interaction_occurrences`|PASSED|||
|`add_interaction_operator`|`test_interaction_operators`|PASSED|||
|`add_lost_message`|`test_add_lost_message`|PASSED|||
|`add_message`|`test_messages`|PASSED|||
|`add_reply_message`|`test_add_reply_message_and_timeout`|PASSED|||
|`add_state_invariant`|`test_add_state_invariant_with_time_constraint`, `test_add_time_observation`|PASSED|||
|`add_system_border`|`test_add_system_border`|PASSED|||
|`add_time_constraint`|`test_add_state_invariant_with_time_constraint`|PASSED|||
|`add_time_interval`|`test_add_time_interval`|PASSED|||
|`add_time_observation`|`test_add_time_observation`|PASSED|||
|`add_timeout`|`test_add_reply_message_and_timeout`|PASSED|||
|`generate_sequence`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`activation_condition`|`test_activation_condition`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`activation_mode`|`test_activation_mode`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`get_activator`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`associations`|`test_associations`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`classifier`|`test_classifier`, `test_add_system_border`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`get_concurrent_group`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`execution_occurrences`|`test_execution_occurrences`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`interaction_occurrences`|`test_interaction_occurrences`|PASSED|||
|`interaction_operators`|`test_interaction_operators`|PASSED|||
|`message_points`|`test_message_points`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`messages`|`test_messages`, `test_add_action_block`, `test_add_cancelled_timeout`, `test_add_condition_mark`, `test_add_destruction_event`, `test_add_found_message`, `test_add_lost_message`, `test_add_state_invariant_with_time_constraint`, `test_add_time_observation`, `test_add_time_interval`, `test_add_ctor_and_dtor`, `test_add_reply_message_and_timeout`|PASSED|||
|`mode`|`test_activation_mode`, `test_mode`|PASSED||No documented API populates this read-only property on a fresh collaboration; only the documented empty/default state is observable.|
|`get_predecessor`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|
|`get_successor`|-|no test||audit: needs an authentic ordered sequence-diagram fixture (message chains)|

## IRPCollaborationDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_logical_collaboration`|`test_get_logical_collaboration`|PASSED|||

## IRPCollection

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`count`|`test_create_new_collection_is_empty`, `test_collection_mutators_and_accessors`, `test_add_graphical_item_adds_real_graph_element`|PASSED|||
|`get_item`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`add_item`|`test_collection_mutators_and_accessors`|PASSED|||
|`add_graphical_item`|`test_add_graphical_item_adds_real_graph_element`|PASSED|||
|`to_list`|`test_to_list_raises_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_size`|`test_collection_mutators_and_accessors`|PASSED|||
|`remove`|`test_collection_mutators_and_accessors`|PASSED|||
|`set_string`|`test_collection_mutators_and_accessors`|PASSED|||
|`set_model_element`|`test_collection_mutators_and_accessors`|PASSED|||
|`empty`|`test_create_new_collection_is_empty`, `test_collection_mutators_and_accessors`|PASSED|||
|`set_integer`|`test_collection_mutators_and_accessors`|PASSED|||

## IRPComment

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPComponent

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`additional_sources`|`test_additional_sources`|PASSED|||
|`build_type`|`test_build_type`|PASSED|||
|`configurations`|`test_configurations`|PASSED|||
|`files`|`test_files`|PASSED|||
|`include_path`|`test_include_path`|PASSED|||
|`libraries`|`test_libraries`|PASSED|||
|`nested_components`|`test_nested_components`|PASSED|||
|`panel_diagrams`|`test_panel_diagrams_empty_state`|PASSED||No documented API attaches a panel diagram to a component; only the empty collection is observable.|
|`scope_by_selected_elements`|`test_scope_by_selected_elements`|PASSED|||
|`scope_elements`|`test_scope_elements`|PASSED|||
|`standard_headers`|`test_standard_headers`|PASSED|||
|`variation_points`|`test_variation_points_empty_state`|PASSED||No documented API creates a variation point on a component; only the empty collection is observable.|
|`add_configuration`|`test_configurations`|PASSED|||
|`add_file`|`test_files`|PASSED|||
|`add_folder`|`test_files`|PASSED|||
|`add_nested_component`|`test_nested_components`|PASSED|||
|`add_scope_element`|`test_scope_elements`|PASSED|||
|`add_scope_element_without_aggregates`|`test_scope_elements`|PASSED||2026-11-30 live probe: the catalog call returns void but does not change `getScopeElements()` (COM 0 -> 0, Java API 0 -> 0), while `addScopeElement` populates it. Server-side no-op, not a binding defect; exact catalog binding retained and tracked in issue #202.|
|`add_to_scope`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`all_elements_in_scope`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`delete_configuration`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`delete_file`|`test_files`|PASSED|||
|`find_configuration`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_config_by_dependency`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_file`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_file_name`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_model_element_file_name`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_package_file`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_possible_variants`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_scope_elements_by_category`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_variant`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`is_directory_per_model_component`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`remove_scope_element`|`test_scope_elements`|PASSED|||
|`set_variant`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`get_path`|`test_unavailable_members_raise_before_dispatch`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_path`|`test_unavailable_members_raise_before_dispatch`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`update_contained_diagrams_on_server`|`test_unavailable_members_raise_before_dispatch`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPComponentDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPComponentInstance

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`component_type`|`test_component_type`|PASSED|||
|`node`|`test_node`|PASSED|||

## IRPConditionMark

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPConfiguration

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_initial_instance`|`test_initial_instances`|PASSED|||
|`add_package_to_instrumentation_scope`|`test_instrumentation_scope`|PASSED|||
|`add_to_instrumentation_scope`|`test_instrumentation_scope`|PASSED||2026-11-30 live probe: the catalog call returns void but does not change `getInstrumentationScope()` (COM 0 -> 0, Java API 0 -> 0), while `addPackageToInstrumentationScope` populates it. Server-side no-op, not a binding defect; exact catalog binding retained and tracked in issue #202.|
|`delete_initial_instance`|`test_initial_instances`|PASSED|||
|`additional_sources`|`test_additional_sources`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`all_elements_in_instrumentation_scope`|`test_all_elements_in_instrumentation_scope`|PASSED|||
|`build_set`|`test_build_set`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`compiler_switches`|`test_compiler_switches`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`get_directory`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`get_executable_name`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`generate_code_for_actors`|`test_generate_code_for_actors`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`include_path`|`test_include_path`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`initial_instances`|`test_initial_instances`|PASSED|||
|`initialization_code`|`test_initialization_code`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`instrumentation_scope`|`test_all_elements_in_instrumentation_scope`, `test_instrumentation_scope`|PASSED|||
|`instrumentation_type`|`test_instrumentation_type`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`get_its_component`|-|no test||audit: needs a component-configuration fixture with code-generation settings|
|`libraries`|`test_libraries`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`link_switches`|`test_link_switches`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`get_main_name`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`get_makefile_name`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`get_path`|`test_unavailable_members_raise_before_dispatch`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_path`|`test_unavailable_members_raise_before_dispatch`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`scope_type`|`test_scope_type`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`standard_headers`|`test_standard_headers`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`statechart_implementation`|`test_statechart_implementation`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`get_target_name`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`time_model`|`test_time_model`|PASSED||No documented API populates this read-only configuration property on a fresh configuration; only the documented empty/default state is observable.|
|`needs_code_generation`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`remove_from_instrumentation_scope`|`test_instrumentation_scope`|PASSED|||
|`remove_package_from_instrumentation_scope`|`test_instrumentation_scope`|PASSED|||
|`set_directory`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`set_its_component`|-|no test||audit: needs a component-configuration fixture with code-generation settings|

## IRPConnector

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`connector_type`|`test_connector_type`|PASSED|||
|`create_default_transition`|`test_create_default_transition`|PASSED|||
|`get_derived_in_edges`|`test_get_derived_in_edges`|PASSED|||
|`get_derived_out_edge`|`test_get_derived_out_edge`|PASSED|||
|`get_its_swimlane`|`test_get_its_swimlane`, `test_set_its_swimlane`|PASSED|||
|`get_of_state`|`test_get_of_state`, `test_set_of_state`|PASSED|||
|`is_condition_connector`|`test_is_condition_connector`|PASSED|||
|`is_diagram_connector`|`test_is_diagram_connector`|PASSED|||
|`is_fork_connector`|`test_is_fork_connector`|PASSED|||
|`is_history_connector`|`test_is_history_connector`|PASSED|||
|`is_join_connector`|`test_is_join_connector`|PASSED|||
|`is_junction_connector`|`test_is_junction_connector`|PASSED|||
|`is_stub_connector`|`test_is_stub_connector`|PASSED|||
|`is_termination_connector`|`test_is_termination_connector`|PASSED|||
|`set_its_swimlane`|`test_get_its_swimlane`, `test_set_its_swimlane`|PASSED|||
|`set_of_state`|`test_get_of_state`, `test_set_of_state`|PASSED|||

## IRPConstraint

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`constraints_by_me`|`test_constraints_by_me`, `test_constraints_by_me_empty_state`|PASSED|||

## IRPContextSpecification

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`multiplicities`|`test_multiplicities`|PASSED|||
|`value`|`test_value_returns_populated_context_path`|PASSED|||

## IRPControlledFile

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`full_path_file_name`|-|no test||2026-11-30: no COM or Java API obtains a controlled-file instance. No live fixture exists; no integration coverage claimed.|
|`open`|-|no test||2026-11-30: no COM or Java API obtains a controlled-file instance. No live fixture exists; no integration coverage claimed.|
|`set_target`|-|no test||2026-11-30: no COM or Java API obtains a controlled-file instance. No live fixture exists; no integration coverage claimed.|

## IRPDependency

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`dependent`|`test_dependent`, `test_dependent_setter_replaces_the_client`, `test_set_owner_without_changing_dependent_moves_the_owner`|PASSED|||
|`depends_on`|`test_depends_on`, `test_depends_on_setter_replaces_the_supplier`|PASSED|||
|`is_need_to_migrate`|`test_is_need_to_migrate_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_link_type`|`test_set_link_type_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_owner_without_changing_dependent`|`test_set_owner_without_changing_dependent_moves_the_owner`|PASSED|||

## IRPDeploymentDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPDestructionEvent

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPDiagSynthApi

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`add_instance`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`add_synth_sd_to_model2`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`create_sd2`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`receive_message`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`remove_synth_sd_to_model2`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`s_d_add_condition_mark`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|
|`send_message`|-|no test||2026-11-30: `IRPApplication.getDiagSynthAPI(clientName)` is documented "for internal use" and faults with COM `E_FAIL` for every probed client name (empty, Rhapsody, DiagSynth, IntegrationClient, MSCTranslator). No live fixture exists; no integration coverage claimed.|

## IRPDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`close_diagram`|`test_open_close_and_is_open`|PASSED|||
|`add_text_box`|`test_add_text_box`|PASSED|||
|`get_custom_views`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_corresponding_graphic_elements`|`test_get_corresponding_graphic_elements`|PASSED|||
|`add_free_shape_by_type`|`test_add_free_shape_by_type`|PASSED|||
|`add_image`|`test_add_image`|PASSED|||
|`add_new_edge_by_type`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`add_new_edge_for_element`|`test_add_new_edge_for_element`|PASSED|||
|`add_new_node_by_type`|`test_add_new_node_by_type`, `test_get_picture_saves_emf_file`, `test_get_picture_as_saves_file_and_returns_names`, `test_get_picture_ex_saves_emf_file`, `test_graphical_elements`, `test_remove_graph_elements`, `test_get_pictures_with_image_map_creates_file`|PASSED|||
|`add_new_node_for_element`|`test_add_new_node_for_element_and_get_elements_in_diagram`, `test_add_new_edge_for_element`, `test_get_corresponding_graphic_elements`, `test_complete_relations`|PASSED|||
|`create_diagram_view`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_diagram_view_of`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_diagram_views`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`is_diagram_view`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`open_diagram_view`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`rearrange_ports`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_custom_views`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`update_view_on_server`|`test_diagram_view_and_custom_view_members_are_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`complete_relations`|`test_complete_relations`|PASSED|||
|`get_elements_in_diagram`|`test_add_new_node_for_element_and_get_elements_in_diagram`, `test_remove_graph_elements`, `test_populate_diagram`|PASSED|||
|`graphical_elements`|`test_add_text_box`, `test_add_image`, `test_add_free_shape_by_type`, `test_add_new_node_by_type`, `test_add_new_node_for_element_and_get_elements_in_diagram`, `test_add_new_edge_for_element`, `test_graphical_elements`, `test_graphical_elements_empty_state`, `test_remove_graph_elements`, `test_complete_relations`|PASSED|||
|`get_last_visualization_modified_time`|`test_get_last_visualization_modified_time`|PASSED|||
|`get_picture`|`test_get_picture_saves_emf_file`|PASSED|||
|`get_picture_as`|`test_get_picture_as_saves_file_and_returns_names`|PASSED|||
|`get_picture_as_divided_metafiles`|`test_get_picture_as_divided_metafiles_creates_file`|PASSED|||
|`get_picture_ex`|`test_get_picture_ex_saves_emf_file`|PASSED|||
|`get_pictures_with_image_map`|`test_get_pictures_with_image_map_creates_file`|PASSED|||
|`is_open`|`test_open_close_and_is_open`|PASSED|||
|`is_show_diagram_frame`|`test_show_diagram_frame_roundtrip`|PASSED|||
|`open_diagram`|`test_open_close_and_is_open`|PASSED|||
|`populate_diagram`|`test_populate_diagram`|PASSED|||
|`remove_graph_elements`|`test_remove_graph_elements`|PASSED|||
|`set_show_diagram_frame`|`test_show_diagram_frame_roundtrip`|PASSED|||

## IRPEnumerationLiteral

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`value`|`test_value`|PASSED|||

## IRPEvent

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`base_event`|`test_base_event`|PASSED|||
|`super_event`|`test_super_event`|PASSED|||

## IRPEventReception

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_event`|`test_get_event`, `test_get_event_returns_the_reception_event`, `test_set_event`|PASSED|||
|`set_event`|`test_get_event`, `test_set_event`|PASSED|||

## IRPExecutionOccurrence

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`message`|`test_message`|PASSED|||

## IRPExternalCheckRegistry

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`append_failed_elements_comments`|`test_failed_elements_comments`|PASSED|||
|`set_failed_elements_comments`|`test_failed_elements_comments`|PASSED|||

## IRPExternalCodeGeneratorInvoker

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`notify_generation_done`|-|no test||2026-11-30: abstract invoker is not registered on this build. No live fixture exists; no integration coverage claimed.|
|`interface_name`|-|no test||2026-11-30: abstract invoker is not registered on this build. No live fixture exists; no integration coverage claimed.|

## IRPExternalIdeRegistry

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: `IRPApplication.getExternalIDERegistry(clientID)` returns a wrapper with a null COM object for every probed client ID. No live fixture exists; no integration coverage claimed.|
|`progress_task_asynch_callback`|-|no test||2026-11-30: `IRPApplication.getExternalIDERegistry(clientID)` returns a wrapper with a null COM object for every probed client ID. No live fixture exists; no integration coverage claimed.|
|`progress_task_asynch_eliminate`|-|no test||2026-11-30: `IRPApplication.getExternalIDERegistry(clientID)` returns a wrapper with a null COM object for every probed client ID. No live fixture exists; no integration coverage claimed.|
|`send_ide_text_message`|-|no test||2026-11-30: `IRPApplication.getExternalIDERegistry(clientID)` returns a wrapper with a null COM object for every probed client ID. No live fixture exists; no integration coverage claimed.|

## IRPExternalRoundtripInvoker

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains an invoker instance. No live fixture exists; no integration coverage claimed.|

## IRPFile

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_element`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`add_model_element`|`test_elements`, `test_file_fragments`|PASSED|||
|`add_package_to_scope`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`add_text_element`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`add_to_scope`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`elements`|`test_elements`|PASSED|||
|`file_fragments`|`test_file_fragments`|PASSED|||
|`file_type`|`test_file_type`|PASSED|||
|`files`|-|no test||2026-11-30 live probe: a fresh component file exposes an empty `files` collection and no documented API nests a file inside another file (`IRPComponent.addFile` attaches files to a component, not to `IRPFile`). The exact catalog property binding is retained; the getter matrix row stays MISSING.|
|`get_imp_name`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`get_path`|`test_get_path`|PASSED|||
|`get_spec_name`|-|no test||audit: needs a generated-file / codegen scope fixture|
|`is_empty`|`test_is_empty`|PASSED|||
|`set_path`|-|no test||audit: needs a generated-file / codegen scope fixture|

## IRPFileFragment

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`fragment_element`|`test_fragment_element`|PASSED|||
|`fragment_text`|`test_fragment_text`|PASSED|||
|`fragment_type`|`test_fragment_type`|PASSED|||
|`move_fragment_in_owner`|-|no test||audit: needs a generated-file / codegen scope fixture|

## IRPFlow

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`conveyed`|`test_conveyed`, `test_remove_conveyed`|PASSED|||
|`direction`|`test_direction`|PASSED|||
|`end1`|`test_end1`, `test_end1_port`, `test_end1_sys_ml_port`|PASSED|||
|`end1_port`|`test_end1_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`end1_sys_ml_port`|`test_end1_sys_ml_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`end2`|`test_end2`, `test_end2_port`, `test_end2_sys_ml_port`|PASSED|||
|`end2_port`|`test_end2_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`end2_sys_ml_port`|`test_end2_sys_ml_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`add_conveyed`|`test_conveyed`, `test_remove_conveyed`|PASSED|||
|`remove_conveyed`|`test_remove_conveyed`|PASSED|||
|`set_end1_via_port`|`test_end1_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`set_end1_via_sys_ml_port`|`test_end1_sys_ml_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`set_end2_via_port`|`test_end2_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|
|`set_end2_via_sys_ml_port`|`test_end2_sys_ml_port`|PASSED||User-approved integration skips (2026-03-19, re-verified via Java API 2026-11-29): COM reports `-2147221494`; the Java API gives the precise cause — `RhapsodyRuntimeException: The specified port and object are incompatible.` Setting a port contract to a class is rejected (`Contract must be an interf|

## IRPFlowItem

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`represented`|`test_add_represented`, `test_remove_represented`|PASSED|||
|`add_represented`|`test_add_represented`, `test_remove_represented`|PASSED|||
|`remove_represented`|`test_remove_represented`|PASSED|||

## IRPFlowchart

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_analysis_only`|`test_is_analysis_only`|PASSED|||
|`its_owner`|`test_its_owner`|PASSED|||
|`swimlanes`|`test_swimlanes`|PASSED|||
|`add_accept_event_action`|`test_add_accept_event_action`|PASSED|||
|`add_accept_time_event`|`test_add_accept_time_event`|PASSED|||
|`add_activity_parameter`|-|no test||User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): `addActivityParameter(name)` returns `None` also through the Java API, and the flowchart diagram's element count stays at 0 after two calls — no pin is created despite an operation argument, `setItsOwner`, and an open diagram|
|`add_call_behavior`|`test_add_call_behavior`|PASSED|||
|`add_call_operation`|`test_add_call_operation`|PASSED|||
|`add_object_node`|`test_add_object_node`|PASSED|||
|`add_reference_activity`|`test_add_reference_activity`|PASSED|||
|`add_swimlane`|`test_swimlanes`, `test_add_swimlane`|PASSED|||
|`get_flowchart_diagram`|`test_get_flowchart_diagram`|PASSED|||

## IRPGeneralization

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`base_class`|`test_create_generalization`, `test_base_class_and_derived_class_identity`|PASSED|||
|`derived_class`|`test_base_class_and_derived_class_identity`|PASSED|||
|`extension_point`|`test_extension_point_is_empty_string_on_a_fresh_generalization`|PASSED||JavaDoc and COM both type the member as `String`; a fresh generalization reads `""`, and Rhapsody 10.03 rejects every string write with COM error `-2147221494`. The exact catalog property binding is retained; no populated value is obtainable, so the getter matrix row stays MISSING.|
|`is_virtual`|`test_visibility_and_is_virtual_round_trip`|PASSED|||
|`visibility`|`test_visibility_and_is_virtual_round_trip`|PASSED|||

## IRPGraphEdge

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`source`|`test_source`|PASSED|||
|`target`|`test_target`|PASSED|||
|`embed_flow`|`test_embed_flow_uses_the_given_flow`|SKIPPED|2026-11-30 live blocker: embedFlow faults with COM E_FAIL for a pre-built IRPFlow (embedNewFlow works); the Java API probe reproduces. Exact catalog binding retained; issue #202.|User-approved live skip (2026-11-30): `embedFlow` faults with COM `E_FAIL` for a pre-built `IRPFlow` while `embedNewFlow` works; the Java API probe reproduces. Exact catalog binding retained; tracked in issue #202.|
|`embed_new_flow`|`test_embed_new_flow_creates_a_flow_on_the_edge`|PASSED|||
|`get_containing_arrow`|`test_get_containing_arrow_of_top_level_edge_is_none`, `test_embed_new_flow_creates_a_flow_on_the_edge`, `test_embed_flow_uses_the_given_flow`|PASSED / SKIPPED|2026-11-30 live blocker: embedFlow faults with COM E_FAIL for a pre-built IRPFlow (embedNewFlow works); the Java API probe reproduces. Exact catalog binding retained; issue #202.||

## IRPGraphElement

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`associated_image`|`test_associated_image`|PASSED|||
|`graphical_parent`|`test_graphical_parent`|PASSED|||
|`image_layout`|`test_image_layout`|PASSED|||
|`interface_name`|`test_interface_name`|PASSED|||
|`model_object`|`test_model_object`, `test_apply_default_format`|PASSED|||
|`selected_image`|`test_selected_image`|PASSED|||
|`add_property`|`test_add_property`|PASSED|||
|`apply_default_format`|`test_apply_default_format`|PASSED|||
|`get_all_graphical_properties`|`test_get_all_graphical_properties`, `test_get_graphical_property`, `test_set_graphical_property`|PASSED|||
|`get_all_properties`|`test_get_all_properties`|PASSED|||
|`get_diagram`|`test_get_diagram`|PASSED|||
|`get_graphical_property`|`test_get_graphical_property`, `test_set_graphical_property`|PASSED|||
|`get_graphical_property_of_text`|`test_get_graphical_property_of_text`, `test_set_graphical_property_of_text`|PASSED|||
|`get_local_properties`|`test_get_local_properties`|PASSED|||
|`get_property_value`|`test_add_property`, `test_get_property_value`, `test_remove_property`, `test_set_property_value`|PASSED / SKIPPED|2026-12-04 live probe (COM + Java): addProperty/setPropertyValue/getPropertyValue succeed when the key uses the JavaDoc 'MetaClass.Subject.Name' format, so those three tests are unskipped. removeProperty itself succeeds, but the subsequent getPropertyValue fau||
|`remove_property`|`test_remove_property`|SKIPPED|2026-12-04 live probe (COM + Java): addProperty/setPropertyValue/getPropertyValue succeed when the key uses the JavaDoc 'MetaClass.Subject.Name' format, so those three tests are unskipped. removeProperty itself succeeds, but the subsequent getPropertyValue fau|User-approved live skip, re-probed 2026-12-04 with COM + Java: `addProperty`/`setPropertyValue`/`getPropertyValue` succeed when the key follows the JavaDoc `MetaClass.Subject.Name` format, so those three tests are now live-verified and unskipped. `removeProperty` itself succeeds, but the following `|
|`set_graphical_property`|`test_set_graphical_property`|PASSED|||
|`set_graphical_property_of_text`|`test_set_graphical_property_of_text`|PASSED|||
|`set_property_value`|`test_get_property_value`, `test_remove_property`, `test_set_property_value`|PASSED / SKIPPED|2026-12-04 live probe (COM + Java): addProperty/setPropertyValue/getPropertyValue succeed when the key uses the JavaDoc 'MetaClass.Subject.Name' format, so those three tests are unskipped. removeProperty itself succeeds, but the subsequent getPropertyValue fau||

## IRPGraphNode

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`bring_to_front`|`test_bring_to_front`|PASSED|||
|`is_panel_widget`|`test_is_panel_widget`|PASSED|||
|`panel_widget_instance_path`|`test_panel_widget_instance_path`|PASSED||No documented API creates a panel-widget graph node, so the instance path cannot be populated; only the empty path on a regular class node is observable.|
|`hide_all_ports`|`test_hide_all_ports`|PASSED|||
|`send_to_back`|`test_send_to_back`|PASSED|||
|`show_all_ports`|`test_show_all_ports`|PASSED|||

## IRPGraphicalProperty

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|SKIPPED|2026-11-30 live blocker: the live IRPGraphicalProperty dispatch exposes no interfaceName attribute (COM AttributeError); addProperty also rejects every property type, so no custom property supplies this member. Exact catalog binding retained; issue #202.|User-approved live skip (2026-11-30): the live `IRPGraphicalProperty` dispatch exposes no `interfaceName` attribute (COM `AttributeError`), and `addProperty` rejects every property type (COM + Java probes agree), so no custom property supplies this member. `key` and `value` are live-verified through|
|`key`|`test_key`, `test_value`|PASSED|||
|`value`|`test_value`|PASSED|||

## IRPGuard

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`body`|`test_body`|PASSED|||

## IRPHyperlink

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`url`|`test_url_is_user_approved_skip`|SKIPPED|User-approved 2026-11-29: no live HyperLink fixture. setDescriptionAndHyperlinks rejects RTF/collection with COM -2147024809; no COM hyperlink factory exists. See P0 blocker ledger and issue #202.|User-approved live skips (2026-11-29): no documented live API creates a `HyperLink` element — `setDescriptionAndHyperlinks` rejects the available collection/RTF combinations with `-2147024809`, `setDescriptionHTML` is a JavaDoc "Not implemented" stub, and the COM catalog exposes no hyperlink factory|
|`target`|`test_target_is_user_approved_skip`|SKIPPED|User-approved 2026-11-29: no live HyperLink fixture. setDescriptionAndHyperlinks rejects RTF/collection with COM -2147024809; no COM hyperlink factory exists. See P0 blocker ledger and issue #202.|User-approved live skips (2026-11-29): no documented live API creates a `HyperLink` element — `setDescriptionAndHyperlinks` rejects the available collection/RTF combinations with `-2147024809`, `setDescriptionHTML` is a JavaDoc "Not implemented" stub, and the COM catalog exposes no hyperlink factory|
|`get_display_option`|`test_get_display_option_warns_and_returns_void`|PASSED||User-approved live skips (2026-11-29): no documented live API creates a `HyperLink` element — `setDescriptionAndHyperlinks` rejects the available collection/RTF combinations with `-2147024809`, `setDescriptionHTML` is a JavaDoc "Not implemented" stub, and the COM catalog exposes no hyperlink factory|
|`set_display_option`|-|no test||User-approved live skips (2026-11-29): no documented live API creates a `HyperLink` element — `setDescriptionAndHyperlinks` rejects the available collection/RTF combinations with `-2147024809`, `setDescriptionHTML` is a JavaDoc "Not implemented" stub, and the COM catalog exposes no hyperlink factory|

## IRPImageMap

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`is_guid`|`test_is_guid`|PASSED|||
|`name`|`test_interface_name`, `test_name`, `test_picture_file_name`|PASSED|||
|`picture_file_name`|`test_picture_file_name`|PASSED|||
|`points`|`test_points`|PASSED|||
|`shape`|`test_shape`|PASSED|||
|`target`|`test_target`|PASSED|||

## IRPInstance

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_all_nested_elements`|`test_get_all_nested_elements_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_attribute_value`|`test_attribute_value_roundtrip`|PASSED|||
|`set_attribute_value`|`test_attribute_value_roundtrip`|PASSED|||
|`get_in_links`|`test_get_in_links_and_get_out_links`, `test_add_relation_to_the_whole`|PASSED / SKIPPED|Approved live blocker (#202): AddRelationToTheWhole returns None for a part object linked through a Composition association to a whole; the in-link fixture is verified.||
|`get_out_links`|`test_get_in_links_and_get_out_links`|PASSED|||
|`add_relation_to_the_whole`|`test_add_relation_to_the_whole`|SKIPPED|Approved live blocker (#202): AddRelationToTheWhole returns None for a part object linked through a Composition association to a whole; the in-link fixture is verified.|Previously user-approved live skips, re-probed 2026-11-29: `addRelationToTheWhole(name)` returns `None` even for a part object linked through a Composition association to a whole object (the part's incoming link is verified). Setting `instantiatedBy` to a same-class `void()` constructor succeeds wit|
|`instantiated_by`|`test_instantiated_by_roundtrip`|SKIPPED|Approved live blocker (#202): setInstantiatedBy accepts a same-class void() constructor on a typed object, but getter readback remains None.|Previously user-approved live skips, re-probed 2026-11-29: `addRelationToTheWhole(name)` returns `None` even for a part object linked through a Composition association to a whole object (the part's incoming link is verified). Setting `instantiatedBy` to a same-class `void()` constructor succeeds wit|
|`get_list_of_initializer_arguments`|`test_get_list_of_initializer_arguments`|PASSED|||
|`set_explicit`|`test_set_explicit_and_set_implicit`|PASSED|||
|`set_implicit`|`test_set_explicit_and_set_implicit`|PASSED|||
|`set_initializer_argument_value`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`update_contained_diagrams_on_server`|`test_update_contained_diagrams_on_server_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPInstanceSlot

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_element_value`|`test_add_element_value_appends_value`|PASSED|||
|`add_string_value`|`test_values_contains_new_string_value`, `test_add_string_value_returns_literal`|PASSED|||
|`slot_property`|`test_slot_property_returns_real_attribute`|PASSED|||
|`values`|`test_values_contains_new_string_value`, `test_add_element_value_appends_value`, `test_add_string_value_returns_literal`|PASSED|||

## IRPInstanceSpecification

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_instance_slot`|`test_add_instance_slot_stub`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`. Live probe: no pywin32 binding on package/object COM elements.|
|`classifier`|`test_classifier_returns_real_classifier`|PASSED|||
|`instance_slots`|`test_instance_slots_contains_real_slot`|PASSED|||
|`is_root_instance_specification`|`test_is_root_instance_specification_stub`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`. Live probe: no pywin32 binding on object COM elements.|
|`populate_slots`|`test_populate_slots_succeeds_on_real_specification`|PASSED|||

## IRPInstanceValue

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`value`|`test_value`|PASSED|||

## IRPIntegrator

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains an integrator instance. No live fixture exists; no integration coverage claimed.|

## IRPInteractionOccurrence

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`message_points`|`test_message_points`|PASSED|||
|`reference_sequence_diagram`|`test_reference_sequence_diagram`|PASSED|||

## IRPInteractionOperand

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`contained_messages`|`test_contained_messages`|SKIPPED|2026-11-30 live blocker: a fresh interaction operator has zero operands and no documented COM or Java API creates one programmatically (COM + Java probes agree). Exact catalog bindings retained; issue #202.|User-approved live skips (2026-11-30): a fresh interaction operator has zero operands and no documented COM or Java API creates one programmatically (COM + Java probes agree), so no operand fixture exists for these two cases. Exact catalog bindings retained; tracked in issue #202.|
|`interaction_constraint`|`test_interaction_constraint`|SKIPPED|2026-11-30 live blocker: a fresh interaction operator has zero operands and no documented COM or Java API creates one programmatically (COM + Java probes agree). Exact catalog bindings retained; issue #202.|User-approved live skips (2026-11-30): a fresh interaction operator has zero operands and no documented COM or Java API creates one programmatically (COM + Java probes agree), so no operand fixture exists for these two cases. Exact catalog bindings retained; tracked in issue #202.|

## IRPInteractionOperator

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interaction_operands`|`test_interaction_operands`|PASSED|||
|`interaction_type`|`test_interaction_type`|PASSED|||

## IRPInterfaceItem

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_argument`|`test_add_argument_and_get_arguments`, `test_add_argument_before_position`, `test_signature_methods`, `test_match_on_signature`|PASSED|||
|`add_argument_before_position`|`test_add_argument_before_position`|PASSED|||
|`arguments`|`test_add_argument_and_get_arguments`, `test_add_argument_before_position`|PASSED|||
|`signature`|`test_signature_methods`, `test_match_on_signature`|PASSED|||
|`get_signature_no_arg_names`|`test_signature_methods`|PASSED|||
|`get_signature_no_arg_types`|`test_signature_methods`|PASSED|||
|`match_on_signature`|`test_match_on_signature`|PASSED|||

## IRPInternalOemPlugin

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`active_project_about_to_change`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`active_project_has_changed`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`on_menu_item_select`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`on_menu_item_select_with_parameters`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhap_plugin_animation_stopped`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_animation_started`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_cleanup`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_do_command`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_final_cleanup`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_init`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_invoke_item`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_on_ide_build_done`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_plugin_set_application`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`rhp_saving_project`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|

## IRPJavaPlugins

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains a Java-plugins instance. No live fixture exists; no integration coverage claimed.|

## IRPLink

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`end1_multiplicity`|`test_end1_multiplicity`|SKIPPED|2026-11-30 live blocker: the end1Multiplicity setter faults with COM E_FAIL on an authentic link fixture; the Java API probe reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four setter properties fault with COM `E_FAIL` on authentic link fixtures; the Java API probe reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`end1_name`|`test_end1_name`|SKIPPED|2026-11-30 live blocker: the end1Name setter faults with COM E_FAIL on an authentic link fixture; the Java API probe reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four setter properties fault with COM `E_FAIL` on authentic link fixtures; the Java API probe reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`end2_multiplicity`|`test_end2_multiplicity`|SKIPPED|2026-11-30 live blocker: the end2Multiplicity setter faults with COM E_FAIL on an authentic link fixture; the Java API probe reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four setter properties fault with COM `E_FAIL` on authentic link fixtures; the Java API probe reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`end2_name`|`test_end2_name`|SKIPPED|2026-11-30 live blocker: the end2Name setter faults with COM E_FAIL on an authentic link fixture; the Java API probe reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four setter properties fault with COM `E_FAIL` on authentic link fixtures; the Java API probe reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`from_`|`test_from_`|PASSED|||
|`from_element`|`test_from_element`|PASSED|||
|`from_port`|`test_from_port`|PASSED|||
|`from_sys_ml_port`|`test_from_sys_ml_port`|PASSED|||
|`instantiates`|`test_instantiates`, `test_set_instantiates`|PASSED|||
|`other`|`test_other`|PASSED|||
|`to`|`test_to`, `test_to_element`, `test_to_port`, `test_to_sys_ml_port`|PASSED|||
|`to_element`|`test_to_element`|PASSED|||
|`to_port`|`test_to_port`|PASSED|||
|`to_sys_ml_port`|`test_to_sys_ml_port`|PASSED|||
|`set_instantiates`|`test_set_instantiates`|PASSED|||

## IRPLiteralSpecification

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`value`|`test_value`|PASSED|||

## IRPMatrixLayout

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_cell_element_types`|`test_get_cell_element_types`, `test_set_cell_element_types`|PASSED|||
|`get_from_element_types`|`test_get_from_element_types`, `test_set_from_element_types`|PASSED|||
|`get_from_element_types_query_to_use`|`test_get_from_element_types_query_to_use`, `test_set_from_element_types_query_to_use`|PASSED|||
|`get_from_element_types_use_query_or_elements_list`|`test_get_from_element_types_use_query_or_elements_list`, `test_set_from_element_types_use_query_or_elements_list`|PASSED|||
|`get_to_element_types`|`test_get_to_element_types`, `test_set_to_element_types`|PASSED|||
|`get_to_element_types_query_to_use`|`test_get_to_element_types_query_to_use`, `test_set_to_element_types_query_to_use`|PASSED|||
|`get_to_element_types_use_query_or_elements_list`|`test_get_to_element_types_use_query_or_elements_list`, `test_set_to_element_types_use_query_or_elements_list`|PASSED|||
|`set_cell_element_types`|`test_set_cell_element_types`|PASSED|||
|`set_from_element_types`|`test_set_from_element_types`|PASSED|||
|`set_from_element_types_query_to_use`|`test_set_from_element_types_query_to_use`|PASSED|||
|`set_from_element_types_use_query_or_elements_list`|`test_set_from_element_types_use_query_or_elements_list`|PASSED|||
|`set_to_element_types`|`test_set_to_element_types`|PASSED|||
|`set_to_element_types_query_to_use`|`test_set_to_element_types_query_to_use`|PASSED|||
|`set_to_element_types_use_query_or_elements_list`|`test_set_to_element_types_use_query_or_elements_list`|PASSED|||

## IRPMatrixView

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`include_descendants_from_scope`|`test_include_descendants_from_scope`, `test_open`|PASSED|||
|`include_descendants_to_scope`|`test_include_descendants_to_scope`|PASSED|||
|`get_cell_elements`|`test_get_cell_elements_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_cell_string`|`test_get_cell_string_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_column_count`|`test_get_column_count_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_content`|`test_get_content`|PASSED|||
|`get_from_scope`|`test_get_from_scope`, `test_set_from_scope`|SKIPPED|2026-11-30 live blocker: GetFromScope faults with COM E_FAIL even after a MatrixLayout is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four scope members fault with COM `E_FAIL` even after a `MatrixLayout` is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`get_html_content`|`test_get_html_content`|PASSED|||
|`get_image_collection`|`test_get_image_collection`|PASSED|||
|`get_its_matrix_layout`|`test_get_its_matrix_layout`, `test_set_its_matrix_layout`|PASSED|||
|`get_row_count`|`test_get_row_count_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_to_scope`|`test_get_to_scope`, `test_set_to_scope`|SKIPPED|2026-11-30 live blocker: GetToScope faults with COM E_FAIL even after a MatrixLayout is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four scope members fault with COM `E_FAIL` even after a `MatrixLayout` is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`set_from_scope`|`test_get_from_scope`, `test_set_from_scope`|SKIPPED|2026-11-30 live blocker: GetFromScope faults with COM E_FAIL even after a MatrixLayout is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four scope members fault with COM `E_FAIL` even after a `MatrixLayout` is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`set_its_matrix_layout`|`test_get_its_matrix_layout`, `test_set_its_matrix_layout`|PASSED|||
|`set_to_scope`|`test_get_to_scope`, `test_set_to_scope`|SKIPPED|2026-11-30 live blocker: GetToScope faults with COM E_FAIL even after a MatrixLayout is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all four scope members fault with COM `E_FAIL` even after a `MatrixLayout` is created and attached; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`update_view_on_server`|`test_update_view_on_server_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`open`|`test_open`|PASSED|||

## IRPMessage

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`actual_parameter_list`|`test_actual_parameter_list`, `test_set_actual_parameter_list`|PASSED|||
|`communication_connection`|`test_communication_connection`|PASSED|||
|`condition`|`test_condition`|SKIPPED|2026-11-30 live blocker: setting condition returns without error but the getter still reads '' on a fresh message; COM and Java API probes agree. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`duration_constraint`|`test_duration_constraint`|SKIPPED|2026-11-30 live blocker: durationConstraint faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`duration_observation`|`test_duration_observation`|SKIPPED|2026-11-30 live blocker: durationObservation faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`flow_port`|`test_flow_port`|PASSED|||
|`formal_interface_item`|`test_formal_interface_item`, `test_set_formal_interface_item`|PASSED / SKIPPED|2026-11-30 live blocker: setFormalInterfaceItem faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.||
|`formal_type`|`test_formal_type`|SKIPPED|2026-11-30 live blocker: formalType faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`invariant`|`test_invariant`|SKIPPED|2026-11-30 live blocker: invariant faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`message_type`|`test_message_type`|PASSED|||
|`port`|`test_flow_port`, `test_port`|PASSED|||
|`return_value`|`test_return_value`|PASSED|||
|`sequence_number`|`test_sequence_number`, `test_add_source_execution_occurrence`, `test_add_target_execution_occurrence`|PASSED|||
|`source`|`test_source`, `test_source_execution_occurrence`, `test_add_source_execution_occurrence`, `test_reroute`|PASSED|||
|`source_execution_occurrence`|`test_source_execution_occurrence`, `test_add_source_execution_occurrence`|PASSED|||
|`target`|`test_target`, `test_target_execution_occurrence`, `test_add_target_execution_occurrence`|PASSED|||
|`target_execution_occurrence`|`test_target_execution_occurrence`, `test_add_target_execution_occurrence`|PASSED|||
|`time_constraint`|`test_time_constraint`|SKIPPED|2026-11-30 live blocker: timeConstraint faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`time_observation`|`test_time_observation`|SKIPPED|2026-11-30 live blocker: timeObservation faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`timer_value`|`test_timer_value`|SKIPPED|2026-11-30 live blocker: timerValue faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|
|`add_source_execution_occurrence`|`test_source_execution_occurrence`, `test_add_source_execution_occurrence`|PASSED|||
|`add_target_execution_occurrence`|`test_target_execution_occurrence`, `test_add_target_execution_occurrence`|PASSED|||
|`get_signature`|`test_get_signature`|PASSED|||
|`reroute`|`test_reroute`|PASSED|||
|`set_actual_parameter_list`|`test_set_actual_parameter_list`|PASSED|||
|`set_formal_interface_item`|`test_set_formal_interface_item`|SKIPPED|2026-11-30 live blocker: setFormalInterfaceItem faults with COM E_FAIL on a fresh message; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): `condition` set returns without error but the getter stays `''`; the other eight fault with COM `E_FAIL` on a fresh message. All reproduced through COM and the Java API, and in a GUI-attached session. Exact catalog bindings retained; tracked in issue #202.|

## IRPMessagePoint

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_classifier_role`|`test_classifier_role`|PASSED|||
|`interaction_occurrence`|`test_interaction_occurrence`|PASSED|||
|`interaction_operator`|`test_interaction_operator`|PASSED|||
|`message`|`test_message`|PASSED|||
|`type`|`test_type`|PASSED|||

## IRPModelElement

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`name`|`test_get_name`, `test_set_name`, `test_add_dependency`, `test_add_association`, `test_add_stereotype_and_get_stereotypes`, `test_stereotype_property_reads_and_writes_applied_stereotype`, `test_remove_stereotype`, `test_add_specific_stereotype`, `test_get_all_tags`, `test_get_local_tags_returns_tag_created_on_element`, `test_set_tag_element_value`, `test_set_and_get_display_name_roundtrip`, `test_set_and_get_display_name_rtf_roundtrip`, `test_find_nested_element`, `test_find_nested_element_recursive`, `test_find_elements_by_full_name`, `test_get_full_path_name`, `test_get_full_path_name_in`, `test_get_project`, `test_set_owner`, `test_clone`, `test_become_template_instantiation_of`, `test_set_of_template`, `test_add_redefines_and_get_redefines`, `test_get_constraints_returns_constraint_created_on_element`, `test_get_interface_name`, `test_get_icon_file_name`, `test_get_overlay_icon_file_name`, `test_is_modified_after_set_name`, `test_get_is_show_display_name_roundtrip`, `test_error_message_empty_after_success`, `test_get_error_message_empty_after_success`, `test_get_annotations_returns_annotation_created_on_element`, `test_get_save_unit`, `test_get_main_diagram_and_set_main_diagram_roundtrip`|PASSED|||
|`meta_class`|`test_get_meta_class`, `test_add_dependency_to_and_get_dependencies`, `test_add_dependency`, `test_add_dependency_between`, `test_add_association`, `test_get_nested_elements_and_filter_by_meta_class`, `test_become_template_instantiation_of`, `test_get_ti`, `test_get_is_of_meta_class_class`, `test_get_user_defined_meta_class`|PASSED|||
|`guid`|`test_get_guid`, `test_clone`, `test_get_binary_id`|PASSED|||
|`add_association`|`test_get_association_classes`, `test_add_association`|PASSED|||
|`add_dependency`|`test_add_dependency_to_and_get_dependencies`, `test_add_dependency`, `test_add_dependency_between`|PASSED|||
|`add_dependency_between`|`test_add_dependency_between`|PASSED|||
|`add_dependency_to`|`test_add_dependency_to_and_get_dependencies`, `test_get_owned_dependencies`, `test_get_references`|PASSED|||
|`add_link_to_element`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`add_new_aggr`|`test_get_all_tags`, `test_get_local_tags_returns_tag_created_on_element`, `test_set_tag_value`, `test_set_tag_element_value`, `test_set_tag_context_value`, `test_become_template_instantiation_of`, `test_set_of_template`, `test_get_ti`, `test_set_ti`, `test_synchronize_template_instantiation`, `test_get_constraints_returns_constraint_created_on_element`, `test_get_annotations_returns_annotation_created_on_element`|PASSED|||
|`add_property`|`test_add_property_and_get_property_value`, `test_set_property_value_and_read_back`, `test_add_then_remove_property`, `test_get_property_value_explicit`, `test_get_property_value_conditional_explicit`|PASSED|||
|`add_redefines`|`test_add_redefines_and_get_redefines`|PASSED|||
|`add_remote_dependency_to`|`test_add_remote_dependency_to_and_get_remote_dependencies`|PASSED|||
|`add_specific_stereotype`|`test_add_specific_stereotype`|PASSED|||
|`add_stereotype`|`test_add_stereotype_and_get_stereotypes`, `test_stereotype_property_reads_and_writes_applied_stereotype`, `test_remove_stereotype`, `test_add_specific_stereotype`|PASSED|||
|`become_template_instantiation_of`|`test_become_template_instantiation_of`, `test_get_ti`, `test_set_ti`, `test_synchronize_template_instantiation`|PASSED|||
|`change_to`|`test_change_to`|PASSED|||
|`clone`|`test_clone`|PASSED|||
|`create_oslc_link`|-|no test||audit: requires an OSLC / ETM / EWM server|
|`delete_dependency`|`test_add_dependency_to_and_get_dependencies`, `test_add_dependency`, `test_add_dependency_between`, `test_get_owned_dependencies`, `test_get_references`|PASSED|||
|`delete_from_project`|`test_add_dependency_to_and_get_dependencies`, `test_add_dependency`, `test_add_dependency_between`, `test_get_owned_dependencies`, `test_add_remote_dependency_to_and_get_remote_dependencies`, `test_get_association_classes`, `test_get_references`, `test_add_association`, `test_add_stereotype_and_get_stereotypes`, `test_stereotype_property_reads_and_writes_applied_stereotype`, `test_remove_stereotype`, `test_add_specific_stereotype`, `test_get_all_tags`, `test_get_local_tags_returns_tag_created_on_element`, `test_get_tag`, `test_get_new_term_stereotype`, `test_set_tag_value`, `test_set_tag_element_value`, `test_set_tag_context_value`, `test_set_and_get_description_roundtrip`, `test_set_and_get_description_rtf_roundtrip`, `test_set_and_get_description_html`, `test_get_description_html_on_empty`, `test_set_and_get_display_name_roundtrip`, `test_set_and_get_display_name_rtf_roundtrip`, `test_add_property_and_get_property_value`, `test_set_property_value_and_read_back`, `test_add_then_remove_property`, `test_get_property_value_explicit`, `test_get_overridden_properties`, `test_get_overridden_properties_by_pattern`, `test_get_property_value_conditional`, `test_get_property_value_conditional_explicit`, `test_find_nested_element`, `test_find_nested_element_recursive`, `test_find_elements_by_full_name`, `test_get_nested_elements_recursive`, `test_get_full_path_name`, `test_get_full_path_name_in`, `test_get_project`, `test_set_owner`, `test_has_nested_elements`, `test_clone`, `test_change_to`, `test_is_a_template`, `test_get_of_template_on_plain_element`, `test_become_template_instantiation_of`, `test_set_of_template`, `test_get_template_parameters_on_plain_element`, `test_get_ti`, `test_set_ti`, `test_synchronize_template_instantiation`, `test_add_redefines_and_get_redefines`, `test_remove_redefines`, `test_get_constraints_returns_constraint_created_on_element`, `test_get_constraints_by_him_is_not_implemented`, `test_get_hyper_links_is_not_implemented`, `test_get_oslc_links_returns_empty_collection_for_plain_class`, `test_get_remote_uri_returns_empty_string`, `test_is_remote_returns_zero`, `test_get_rmm_url_returns_empty_string`, `test_get_requirement_traceability_handle_default`, `test_set_and_get_requirement_traceability_handle_roundtrip`, `test_get_binary_id`, `test_get_interface_name`, `test_get_is_of_meta_class_class`, `test_get_icon_file_name`, `test_get_overlay_icon_file_name`, `test_get_decoration_style_roundtrip`, `test_get_is_external`, `test_get_is_unresolved`, `test_get_user_defined_meta_class`, `test_is_modified_after_set_name`, `test_get_tool_tip_html`, `test_get_is_show_display_name_roundtrip`, `test_error_message_empty_after_success`, `test_get_error_message_empty_after_success`, `test_get_annotations_empty_for_plain_class`, `test_get_annotations_returns_annotation_created_on_element`, `test_get_controlled_files_empty`, `test_get_save_unit`, `test_get_main_diagram_and_set_main_diagram_roundtrip`, `test_has_panel_widget_returns_zero`, `test_locate_in_browser_returns_int`|PASSED|||
|`delete_oslc_link`|-|no test||audit: requires an OSLC / ETM / EWM server|
|`error_message`|`test_error_message_empty_after_success`, `test_get_error_message_empty_after_success`|PASSED|||
|`find_elements_by_full_name`|`test_find_elements_by_full_name`|PASSED|||
|`find_nested_element`|`test_find_nested_element`, `test_find_nested_element_recursive`|PASSED|||
|`find_nested_element_recursive`|`test_find_nested_element_recursive`|PASSED|||
|`all_tags`|`test_get_all_tags`|PASSED|||
|`annotations`|`test_get_annotations_empty_for_plain_class`, `test_get_annotations_returns_annotation_created_on_element`|PASSED|||
|`association_classes`|`test_get_association_classes`|PASSED|||
|`binary_id`|`test_get_binary_id`|PASSED|||
|`constraints`|`test_get_constraints_returns_constraint_created_on_element`, `test_get_constraints_by_him_is_not_implemented`|PASSED|||
|`constraints_by_him`|`test_get_constraints_by_him_is_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|runtime-stub: Java API documents it as internal-only; the user's explicit decision on 2026-11-24 keeps the stub before COM dispatch.|
|`controlled_files`|`test_get_controlled_files_empty`|PASSED|||
|`get_decoration_style`|`test_get_decoration_style_roundtrip`|PASSED|||
|`dependencies`|`test_add_dependency_to_and_get_dependencies`, `test_add_dependency`, `test_get_owned_dependencies`, `test_add_remote_dependency_to_and_get_remote_dependencies`|PASSED|||
|`description`|`test_set_and_get_description_roundtrip`, `test_set_and_get_description_rtf_roundtrip`, `test_set_and_get_description_html`, `test_get_description_html_on_empty`|PASSED|||
|`description_html`|`test_set_and_get_description_html`, `test_get_description_html_on_empty`|PASSED|||
|`description_plain_text`|`test_set_and_get_description_roundtrip`|PASSED|||
|`description_rtf`|`test_set_and_get_description_rtf_roundtrip`|PASSED|||
|`display_name`|`test_set_and_get_display_name_roundtrip`, `test_set_and_get_display_name_rtf_roundtrip`, `test_get_is_show_display_name_roundtrip`|PASSED|||
|`get_display_name_rtf`|`test_set_and_get_display_name_rtf_roundtrip`|PASSED|||
|`get_error_message`|`test_get_error_message_empty_after_success`|PASSED|||
|`get_full_path_name`|`test_get_full_path_name`|PASSED|||
|`get_full_path_name_in`|`test_get_full_path_name_in`|PASSED|||
|`hyper_links`|`test_get_hyper_links_is_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|runtime-stub: Live retrieval could not be established through the documented APIs; the user's explicit decision on 2026-11-24 keeps the stub before COM dispatch.|
|`get_icon_file_name`|`test_get_icon_file_name`|PASSED|||
|`interface_name`|`test_get_interface_name`|PASSED|||
|`is_external`|`test_get_is_external`|PASSED|||
|`get_is_of_meta_class`|`test_get_is_of_meta_class_class`|PASSED|||
|`is_show_display_name`|`test_get_is_show_display_name_roundtrip`|PASSED|||
|`is_unresolved`|`test_get_is_unresolved`|PASSED|||
|`local_tags`|`test_get_local_tags_returns_tag_created_on_element`|PASSED|||
|`main_diagram`|`test_get_main_diagram_and_set_main_diagram_roundtrip`|PASSED|||
|`get_nested_elements`|`test_get_nested_elements_and_filter_by_meta_class`|PASSED|||
|`get_nested_elements_by_meta_class`|`test_get_nested_elements_and_filter_by_meta_class`|PASSED|||
|`get_nested_elements_recursive`|`test_get_nested_elements_recursive`|PASSED|||
|`get_new_term_stereotype`|`test_get_new_term_stereotype`|PASSED|||
|`of_template`|`test_get_of_template_on_plain_element`, `test_become_template_instantiation_of`, `test_set_of_template`|PASSED|||
|`get_oslc_links`|`test_get_oslc_links_returns_empty_collection_for_plain_class`|PASSED|||
|`get_overlay_icon_file_name`|`test_get_overlay_icon_file_name`|PASSED|||
|`get_overridden_properties`|`test_get_overridden_properties`|PASSED|||
|`get_overridden_properties_by_pattern`|`test_get_overridden_properties_by_pattern`|PASSED|||
|`get_owned_dependencies`|`test_add_dependency_between`, `test_get_owned_dependencies`|PASSED|||
|`owner`|`test_set_owner`|PASSED|||
|`project`|`test_get_project`|PASSED|||
|`get_property_value`|`test_add_property_and_get_property_value`, `test_set_property_value_and_read_back`|PASSED|||
|`get_property_value_conditional`|`test_get_property_value_conditional`|PASSED|||
|`get_property_value_conditional_explicit`|`test_get_property_value_conditional_explicit`|PASSED|||
|`get_property_value_explicit`|`test_get_property_value_explicit`|PASSED|||
|`get_redefines`|`test_add_redefines_and_get_redefines`|PASSED|||
|`references`|`test_get_references`|PASSED|||
|`get_remote_dependencies`|`test_add_remote_dependency_to_and_get_remote_dependencies`|PASSED|||
|`get_remote_uri`|`test_get_remote_uri_returns_empty_string`|PASSED|||
|`requirement_traceability_handle`|`test_get_requirement_traceability_handle_default`, `test_set_and_get_requirement_traceability_handle_roundtrip`|PASSED|||
|`get_rmm_url`|`test_get_rmm_url_returns_empty_string`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_save_unit`|`test_get_save_unit`|PASSED|||
|`stereotype`|`test_add_stereotype_and_get_stereotypes`, `test_stereotype_property_reads_and_writes_applied_stereotype`, `test_remove_stereotype`, `test_add_specific_stereotype`, `test_get_new_term_stereotype`|PASSED|||
|`stereotypes`|`test_get_stereotypes_initially_empty`, `test_add_stereotype_and_get_stereotypes`, `test_remove_stereotype`, `test_add_specific_stereotype`|PASSED|||
|`get_tag`|`test_get_tag`, `test_set_tag_value`, `test_set_tag_element_value`, `test_set_tag_context_value`|PASSED|||
|`template_parameters`|`test_become_template_instantiation_of`, `test_get_template_parameters_on_plain_element`|PASSED|||
|`ti`|`test_become_template_instantiation_of`, `test_get_ti`, `test_set_ti`|PASSED|||
|`get_tool_tip_html`|`test_get_tool_tip_html`|PASSED|||
|`user_defined_meta_class`|`test_get_user_defined_meta_class`|PASSED|||
|`has_nested_elements`|`test_has_nested_elements`|PASSED|||
|`has_panel_widget`|`test_has_panel_widget_returns_zero`|PASSED|||
|`high_light_element`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`is_a_template`|`test_is_a_template`, `test_become_template_instantiation_of`, `test_set_of_template`|PASSED|||
|`is_description_rtf`|`test_set_and_get_description_rtf_roundtrip`|PASSED|||
|`is_display_name_rtf`|`test_set_and_get_display_name_rtf_roundtrip`|PASSED|||
|`is_modified`|`test_is_modified_after_set_name`|PASSED|||
|`is_remote`|`test_is_remote_returns_zero`|PASSED|||
|`locate_in_browser`|`test_locate_in_browser_returns_int`|PASSED|||
|`open_features_dialog`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`remove_property`|`test_set_property_value_and_read_back`, `test_add_then_remove_property`, `test_get_property_value_explicit`, `test_get_overridden_properties_by_pattern`, `test_get_property_value_conditional_explicit`|PASSED|||
|`remove_redefines`|`test_add_redefines_and_get_redefines`, `test_remove_redefines`|PASSED|||
|`remove_stereotype`|`test_remove_stereotype`, `test_add_specific_stereotype`|PASSED|||
|`set_decoration_style`|`test_get_decoration_style_roundtrip`|PASSED|||
|`set_description_and_hyperlinks`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`set_description_html`|`test_set_and_get_description_html`|PASSED|NotImplementedError (asserted; no exception escaped)|java-doc-unimplemented: JavaDoc: "Not implemented - should not be used."|
|`set_display_name_rtf`|`test_set_and_get_display_name_rtf_roundtrip`|PASSED|||
|`set_property_value`|`test_set_property_value_and_read_back`, `test_get_overridden_properties_by_pattern`|PASSED|||
|`set_tag_context_value`|`test_set_tag_context_value`|PASSED|||
|`set_tag_element_value`|`test_set_tag_element_value`|PASSED|||
|`set_tag_value`|`test_get_all_tags`, `test_get_local_tags_returns_tag_created_on_element`, `test_set_tag_value`|PASSED|||
|`synchronize_template_instantiation`|`test_synchronize_template_instantiation`|PASSED|||

## IRPModule

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPNode

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`cpu_type`|`test_cpu_type`|PASSED|||
|`component_instances`|`test_component_instances`|PASSED|||
|`add_component_instance`|`test_component_instances`, `test_find_component_instance`, `test_delete_component_instance`|PASSED|||
|`delete_component_instance`|`test_delete_component_instance`|PASSED|||
|`find_component_instance`|`test_find_component_instance`, `test_delete_component_instance`|PASSED|||

## IRPObjectModelDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPObjectNode

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`in_state`|`test_in_state`, `test_add_in_state`, `test_remove_in_state`|PASSED|||
|`in_state_list`|`test_add_in_state`, `test_remove_in_state`|PASSED|||
|`represents`|`test_represents`, `test_add_in_state`, `test_remove_in_state`|PASSED|||
|`add_in_state`|`test_add_in_state`, `test_remove_in_state`|PASSED|||
|`remove_in_state`|`test_remove_in_state`|PASSED|||

## IRPOperation

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`body`|`test_body`, `test_property_setters_round_trip`|PASSED|||
|`is_abstract`|`test_abstract_roundtrip`|PASSED|||
|`is_static`|`test_static_roundtrip`|PASSED|||
|`is_virtual`|`test_virtual_roundtrip`|PASSED|||
|`returns`|`test_returns_roundtrip`|PASSED|||
|`get_return_type_declaration`|`test_return_type_declaration`|PASSED|||
|`create_auto_flow_chart`|`test_flowchart_getters`|PASSED|||
|`set_return_type_declaration`|`test_return_type_declaration`|PASSED|||
|`delete_argument`|`test_delete_argument`|PASSED|||
|`delete_flowchart`|`test_flowchart_getters`|PASSED|||
|`flowchart`|`test_flowchart_getters`|PASSED|||
|`get_implementation_signature`|`test_implementation_signature`|PASSED|||
|`initializer`|`test_property_getters`|PASSED|||
|`is_cg_derived`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`is_const`|`test_property_setters_round_trip`|PASSED|||
|`is_ctor`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`is_dtor`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`is_final`|`test_property_setters_round_trip`|PASSED|||
|`is_inline`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`is_trigger`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`visibility`|`test_property_getters`, `test_property_setters_round_trip`|PASSED|||
|`update_contained_diagrams_on_server`|`test_property_setters_round_trip`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPPackage

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_class`|`test_add_class`, `test_get_classes`, `test_delete_class`, `test_find_class`, `test_add_global_object_from_real_class`, `test_get_global_objects`, `test_find_global_object`, `test_delete_global_object`, `test_get_nested_classifiers`, `test_get_links_returns_link_created_with_add_link`, `test_add_link_between_sysml_ports_returns_link_in_package`, `test_add_instance_specification`, `test_find_all_by_name_returns_matching_class`, `test_find_usage`, `test_get_all_nested_elements`|PASSED|||
|`add_nested_package`|`test_add_nested_package`, `test_get_nested_packages`, `test_delete_package_deletes_this_nested_package`|PASSED|||
|`add_actor`|`test_add_actor`, `test_get_actors`, `test_delete_actor`, `test_find_actor`|PASSED|||
|`add_global_function`|`test_add_global_function`, `test_find_global_function`, `test_get_global_functions`, `test_delete_global_function`|PASSED|||
|`add_flow_items`|`test_add_flow_items`, `test_delete_flow_items`, `test_get_flow_items`|PASSED|||
|`add_flows`|`test_add_flows`, `test_delete_flows`, `test_get_flows`|PASSED|||
|`packages`|`test_add_nested_package`, `test_get_nested_packages`, `test_delete_package_deletes_this_nested_package`|PASSED|||
|`classes`|`test_add_class`, `test_get_classes`|PASSED|||
|`actors`|`test_add_actor`, `test_get_actors`|PASSED|||
|`use_cases`|`test_get_use_cases`, `test_add_use_case`|PASSED|||
|`add_use_case`|`test_get_use_cases`, `test_add_use_case`, `test_add_use_case_diagram`, `test_delete_use_case`, `test_find_use_case`|PASSED|||
|`add_activity_diagram`|`test_add_activity_diagram`, `test_get_behavioral_diagrams`|PASSED|||
|`add_sequence_diagram`|`test_add_sequence_diagram`, `test_get_sequence_diagrams`, `test_delete_sequence_diagram_by_name`|PASSED|||
|`add_use_case_diagram`|`test_add_use_case_diagram`, `test_get_use_case_diagrams`, `test_delete_use_case_diagram_by_name`|PASSED|||
|`add_collaboration_diagram`|`test_add_collaboration_diagram`, `test_get_collaboration_diagrams`, `test_delete_collaboration_diagram_by_name`|PASSED|||
|`add_component_diagram`|`test_add_component_diagram`, `test_get_component_diagrams`, `test_delete_component_diagram_by_name`|PASSED|||
|`add_deployment_diagram`|`test_add_deployment_diagram`, `test_get_deployment_diagrams`, `test_delete_deployment_diagram_by_name`|PASSED|||
|`add_object_model_diagram`|`test_add_object_model_diagram`, `test_get_object_model_diagrams`, `test_delete_object_model_diagram_by_name`|PASSED|||
|`add_statechart`|`test_add_statechart`|PASSED|||
|`add_timing_diagram`|`test_add_timing_diagram`, `test_get_timing_diagrams`, `test_delete_timing_diagram_by_name`|PASSED|||
|`add_panel_diagram`|`test_add_panel_diagram`, `test_get_panel_diagrams`, `test_delete_panel_diagram_by_name`|PASSED|||
|`sequence_diagrams`|`test_add_sequence_diagram`, `test_get_sequence_diagrams`, `test_delete_sequence_diagram_by_name`|PASSED|||
|`use_case_diagrams`|`test_add_use_case_diagram`, `test_get_use_case_diagrams`, `test_delete_use_case_diagram_by_name`|PASSED|||
|`collaboration_diagrams`|`test_add_collaboration_diagram`, `test_get_collaboration_diagrams`, `test_delete_collaboration_diagram_by_name`|PASSED|||
|`component_diagrams`|`test_add_component_diagram`, `test_get_component_diagrams`, `test_delete_component_diagram_by_name`|PASSED|||
|`deployment_diagrams`|`test_add_deployment_diagram`, `test_get_deployment_diagrams`, `test_delete_deployment_diagram_by_name`|PASSED|||
|`object_model_diagrams`|`test_add_object_model_diagram`, `test_get_object_model_diagrams`, `test_delete_object_model_diagram_by_name`|PASSED|||
|`timing_diagrams`|`test_add_timing_diagram`, `test_get_timing_diagrams`, `test_delete_timing_diagram_by_name`|PASSED|||
|`panel_diagrams`|`test_add_panel_diagram`, `test_get_panel_diagrams`, `test_delete_panel_diagram_by_name`|PASSED|||
|`delete_sequence_diagram`|`test_delete_sequence_diagram_by_name`|PASSED|||
|`delete_use_case_diagram`|`test_delete_use_case_diagram_by_name`|PASSED|||
|`delete_collaboration_diagram`|`test_delete_collaboration_diagram_by_name`|PASSED|||
|`delete_component_diagram`|`test_delete_component_diagram_by_name`|PASSED|||
|`delete_deployment_diagram`|`test_delete_deployment_diagram_by_name`|PASSED|||
|`delete_object_model_diagram`|`test_delete_object_model_diagram_by_name`|PASSED|||
|`delete_timing_diagram`|`test_delete_timing_diagram_by_name`|PASSED|||
|`delete_panel_diagram`|`test_delete_panel_diagram_by_name`|PASSED|||
|`delete_class`|`test_delete_class`|PASSED|||
|`delete_actor`|`test_delete_actor`|PASSED|||
|`delete_use_case`|`test_delete_use_case_diagram_by_name`, `test_delete_use_case`|PASSED|||
|`delete_flow_items`|`test_delete_flow_items`|PASSED|||
|`delete_flows`|`test_delete_flows`|PASSED|||
|`delete_package`|`test_delete_package_deletes_this_nested_package`|PASSED|||
|`find_class`|`test_find_class`|PASSED|||
|`find_actor`|`test_find_actor`|PASSED|||
|`find_use_case`|`test_find_use_case`|PASSED|||
|`add_event`|`test_add_event`, `test_get_events`, `test_find_event`, `test_delete_event`, `test_get_events_base_id`|PASSED|||
|`events`|`test_add_event`, `test_get_events`, `test_re_calculate_events_base_id`, `test_get_events_base_id`|PASSED|||
|`flow_items`|`test_add_flow_items`, `test_delete_flow_items`, `test_get_flow_items`|PASSED|||
|`flows`|`test_add_flows`, `test_delete_flows`, `test_get_flows`|PASSED|||
|`find_event`|`test_find_event`|PASSED|||
|`delete_event`|`test_delete_event`|PASSED|||
|`add_node`|`test_add_node`, `test_get_nodes`, `test_find_node`, `test_delete_node_by_name`|PASSED|||
|`nodes`|`test_add_node`, `test_get_nodes`, `test_delete_node_by_name`|PASSED|||
|`find_node`|`test_find_node`, `test_delete_node_by_name`|PASSED|||
|`delete_node`|`test_delete_node_by_name`|PASSED|||
|`add_module`|`test_add_module`, `test_get_modules`|PASSED|||
|`modules`|`test_add_module`, `test_get_modules`|PASSED|||
|`add_type`|`test_add_type`, `test_get_types`, `test_find_type`, `test_delete_type`|PASSED|||
|`types`|`test_add_type`, `test_get_types`|PASSED|||
|`find_type`|`test_find_type`|PASSED|||
|`delete_type`|`test_delete_type`|PASSED|||
|`find_global_function`|`test_find_global_function`|PASSED|||
|`global_functions`|`test_add_global_function`, `test_get_global_functions`|PASSED|||
|`delete_global_function`|`test_delete_global_function`|PASSED|||
|`add_global_object`|`test_add_global_object_from_real_class`, `test_get_global_objects`, `test_find_global_object`, `test_delete_global_object`, `test_get_links_returns_link_created_with_add_link`, `test_add_link_between_sysml_ports_returns_link_in_package`|PASSED|||
|`global_objects`|`test_add_global_object_from_real_class`, `test_get_global_objects`|PASSED|||
|`find_global_object`|`test_find_global_object`, `test_delete_global_object`|PASSED|||
|`delete_global_object`|`test_delete_global_object`|PASSED|||
|`add_global_variable`|`test_add_global_variable`, `test_get_global_variables`, `test_find_global_variable`, `test_delete_global_variable`|PASSED|||
|`global_variables`|`test_add_global_variable`, `test_get_global_variables`|PASSED|||
|`find_global_variable`|`test_find_global_variable`|PASSED|||
|`delete_global_variable`|`test_delete_global_variable`|PASSED|||
|`nested_classifiers`|`test_get_nested_classifiers`|PASSED|||
|`nested_components`|`test_get_nested_components_returns_component_created_with_generic_factory`|PASSED|||
|`add_instance_specification`|`test_add_instance_specification`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`instance_specifications`|`test_get_instance_specifications_returns_created_instance_specification`, `test_get_root_instance_specifications`|PASSED|||
|`add_link`|`test_get_links_returns_link_created_with_add_link`, `test_add_link_between_sysml_ports_returns_link_in_package`|PASSED|||
|`links`|`test_get_links_returns_link_created_with_add_link`, `test_add_link_between_sysml_ports_returns_link_in_package`|PASSED|||
|`find_all_by_name`|`test_find_all_by_name_returns_matching_class`|PASSED|||
|`behavioral_diagrams`|`test_add_activity_diagram`, `test_add_statechart`, `test_get_behavioral_diagrams`|PASSED|||
|`source_artifacts`|`test_get_source_artifacts_returns_file_created_with_generic_factory`|PASSED|||
|`find_usage`|`test_find_usage`|PASSED|||
|`get_remote_requirements_populate_mode`|-|no test||A local live probe set the documented mode to `"None"` but the getter returned `""`; a valid populated value requires a Design Manager/remote requirements server.|
|`get_root_instance_specifications`|`test_get_root_instance_specifications`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`login_to_remote_artifact_server`|`test_login_to_remote_artifact_server`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`populate_remote_requirements`|`test_populate_remote_requirements`|PASSED|||
|`re_calculate_events_base_id`|`test_re_calculate_events_base_id`, `test_get_events_base_id`|PASSED|||
|`set_remote_requirements_populate_mode`|`test_set_remote_requirements_populate_mode`|PASSED|||
|`update_contained_diagrams_on_server`|`test_update_contained_diagrams_on_server`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`add_implicit_object`|`test_add_implicit_object`|PASSED|||
|`add_link_between_sysml_ports`|`test_add_link_between_sysml_ports_returns_link_in_package`|PASSED|||
|`get_all_nested_elements`|`test_add_implicit_object`, `test_get_all_nested_elements`|PASSED|||
|`events_base_id`|`test_re_calculate_events_base_id`, `test_get_events_base_id`|PASSED|||
|`get_namespace`|`test_get_namespace`|PASSED|||
|`saved_in_seperate_directory`|`test_get_saved_in_separate_directory`, `test_set_saved_in_separate_directory`|PASSED|||
|`user_defined_stereotypes`|`test_get_user_defined_stereotypes_returns_stereotype_created_with_generic_factory`|PASSED|||
|`update_contained_matrices_on_server`|`test_update_contained_matrices_on_server`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`update_contained_tables_on_server`|`test_update_contained_tables_on_server`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPPanelDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPPin

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_parameter`|-|no test||No documented API creates a `Pin`: the documented `IRPFlowchart.addActivityParameter` factory returns `None` (same root cause as the existing IRPFlowchart blocker), so no live pin exists to read or write; the exact catalog property bindings are retained.|
|`pin_direction`|-|no test||No documented API creates a `Pin`: the documented `IRPFlowchart.addActivityParameter` factory returns `None` (same root cause as the existing IRPFlowchart blocker), so no live pin exists to read or write; the exact catalog property bindings are retained.|
|`pin_type`|-|no test||No documented API creates a `Pin`: the documented `IRPFlowchart.addActivityParameter` factory returns `None` (same root cause as the existing IRPFlowchart blocker), so no live pin exists to read or write; the exact catalog property bindings are retained.|

## IRPPlugInWindow

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`destroy_window`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`get_docking`|`test_docking`|PASSED|||
|`get_pos_string`|`test_pos_string`|PASSED|||
|`get_window_handle`|`test_window_handle`|PASSED|||
|`set_docking`|`test_docking`|PASSED||2026-11-30 live: both setters execute without error but the getters keep their server-managed values (`-1` and `DM-1;X..;Y..;W..;H..;`). Exact catalog bindings retained; live tests assert the observed contracts.|
|`set_pos_string`|`test_pos_string`|PASSED||2026-11-30 live: both setters execute without error but the getters keep their server-managed values (`-1` and `DM-1;X..;Y..;W..;H..;`). Exact catalog bindings retained; live tests assert the observed contracts.|
|`set_title`|`test_set_title`|PASSED|||
|`show_window`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|

## IRPPort

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_behavioral`|`test_port_state_and_contract`|PASSED|||
|`is_reversed`|`test_port_state_and_contract`|PASSED|||
|`port_contract`|`test_port_state_and_contract`|PASSED|||
|`provided_interfaces`|`test_provided_and_required_interfaces`|PASSED||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`add_provided_interface`|-|no test||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`remove_provided_interface`|-|no test||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`required_interfaces`|`test_provided_and_required_interfaces`|PASSED||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`add_required_interface`|-|no test||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`remove_required_interface`|-|no test||The `IRPPort` dispatch is now correctly cast; `is_behavioral`, `is_reversed`, and `port_contract` round-trip live. This Rhapsody build rejects the four interface mutators with `E_FAIL` for Class and Interface arguments, so the collection getters remain only empty-state verified. No supported live fi|
|`get_contract`|`test_port_state_and_contract`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_contract`|`test_port_state_and_contract`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPProfile

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPProgressBar

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: `IRPProject.getNewProgressBar()` faults with COM `E_FAIL` on this build, so no live progress bar can be created. No integration coverage claimed.|
|`reset`|-|no test||2026-11-30: `IRPProject.getNewProgressBar()` faults with COM `E_FAIL` on this build, so no live progress bar can be created. No integration coverage claimed.|
|`tick`|-|no test||2026-11-30: `IRPProject.getNewProgressBar()` faults with COM `E_FAIL` on this build, so no live progress bar can be created. No integration coverage claimed.|

## IRPProject

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_package`|`test_add_package_to_project`, `test_all_stereotypes`, `test_find_element_by_binary_id_finds_created_class`, `test_add_package`, `test_find_element_by_guid`, `test_add_custom_view_on_browser`, `test_add_custom_view_on_diagram`|PASSED|||
|`close`|-|no test||audit: destroys the session-shared project mid-run - needs an isolated application instance|
|`become_active_project`|-|no test||audit: mutates application-global workspace state - needs an isolated application instance|
|`find_component`|`test_find_component`, `test_delete_component`|PASSED|||
|`components`|`test_create_component_in_project`, `test_components`, `test_add_component`, `test_delete_component`|PASSED|||
|`find_element_by_guid`|`test_find_element_by_guid`|PASSED|||
|`add_component`|`test_create_component_in_project`, `test_find_component`, `test_components`, `test_add_component`, `test_delete_component`|PASSED|||
|`delete_component`|`test_delete_component`|PASSED|||
|`active_configuration`|-|no test||The wrapper now follows pywin32's string setter signatures. This Rhapsody build still faults on getter/setter calls (HRESULT `0x80040005`/`0x80040006`) even with valid names; no successful live value or safe round-trip is available.|
|`set_active_configuration`|-|no test||The wrapper now follows pywin32's string setter signatures. This Rhapsody build still faults on getter/setter calls (HRESULT `0x80040005`/`0x80040006`) even with valid names; no successful live value or safe round-trip is available.|
|`active_component`|-|no test||The wrapper now follows pywin32's string setter signatures. This Rhapsody build still faults on getter/setter calls (HRESULT `0x80040005`/`0x80040006`) even with valid names; no successful live value or safe round-trip is available.|
|`set_active_component`|-|no test||The wrapper now follows pywin32's string setter signatures. This Rhapsody build still faults on getter/setter calls (HRESULT `0x80040005`/`0x80040006`) even with valid names; no successful live value or safe round-trip is available.|
|`all_stereotypes`|`test_all_stereotypes`|PASSED|||
|`get_new_collaboration`|`test_get_new_collaboration`|PASSED|||
|`add_profile`|`test_add_profile`, `test_profiles`|PASSED|||
|`profiles`|`test_add_profile`, `test_profiles`|PASSED|||
|`save`|`test_save_as_and_prev_version_on_scratch_project`, `test_save_returns_none`, `test_allow_auto_save`|PASSED|||
|`save_as`|`test_save_as_and_prev_version_on_scratch_project`|PASSED|||
|`find_element_by_binary_id`|`test_find_element_by_binary_id_finds_created_class`|PASSED|||
|`find_element_by_file_name`|-|no test||Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup).|
|`get_code_generated_files`|-|no test||Requires a real code-generation run; no safe fixture in the shared project.|
|`allow_auto_save`|`test_allow_auto_save`|PASSED|||
|`allow_non_unique_names`|`test_allow_non_unique_names`|PASSED|||
|`cg_simplified_model_package`|`test_cg_simplified_model_package`|PASSED||The live project returns `None`; JavaDoc and COM expose no setter/factory to establish a populated simplified-model package. Keep the empty-state case weak and the getter row open.|
|`locate_in_ide`|-|no test||Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup).|
|`is_modified_recursive`|-|no test||Needs a controlled modify/save transition on the session-shared project.|
|`highlight_from_code`|`test_highlight_from_code`|FAILED|assert False \| +  where False = isinstance(None, IRPModelElement)||
|`gateway_export_to_xml`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`gateway_export_to_xml2`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`generate_report`|-|no test||audit: requires the code-generation / build toolchain (or Gateway / Reporter setup)|
|`add_custom_view_on_browser`|`test_add_custom_view_on_browser`|PASSED|||
|`add_custom_view_on_diagram`|`test_add_custom_view_on_diagram`|PASSED|||
|`apply_browser_custom_views_on_diagrams`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`get_active_custom_views_on_browser`|`test_add_custom_view_on_browser`|PASSED|||
|`get_active_custom_views_on_diagram`|`test_add_custom_view_on_diagram`|PASSED|||
|`remove_custom_view_on_browser`|`test_add_custom_view_on_browser`|PASSED|||
|`remove_custom_view_on_diagram`|`test_add_custom_view_on_diagram`|PASSED|||
|`close_csv_file`|`test_open_csv_file`|PASSED||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`open_csv_file`|`test_open_csv_file`|PASSED|||
|`reload_csv_file`|`test_open_csv_file`|PASSED||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`apply_roundtrip_diff_merge`|-|no test||Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup).|
|`enable_rhapsody_model_manager`|`test_enable_rhapsody_model_manager`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`find_elements_with_oslc_link`|-|no test||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`get_remote_resource_packages`|-|no test||Require a remote resource/management server.|
|`get_roundtrip_shadow_model`|-|no test||Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup).|
|`is_actively_managed`|-|no test||Require a remote resource/management server.|
|`is_resolve_on_demand`|`test_is_resolve_on_demand`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`migrate_design_manager_links`|`test_migrate_design_manager_links`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`move_to_design_manager`|`test_move_to_design_manager_is_deprecated_stub`, `test_move_to_design_manager_after_login_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`move_to_design_manager_after_login`|`test_move_to_design_manager_after_login_is_deprecated_stub`|PASSED|RhapsodyDeprecatedException (asserted; no exception escaped)|java-api-deprecated: Java API probe on Rhapsody 10.0.3 (2026-12-04): exact message `RhapsodyRuntimeException: Rhapsody deprecated API`. Feature removed in release 8.4.|
|`import_package_from_rose`|-|no test||External Rose fixture required; JavaDoc marks both unsupported since Rhapsody 8.1.4.|
|`import_project_from_rose`|-|no test||External Rose fixture required; JavaDoc marks both unsupported since Rhapsody 8.1.4.|
|`check_events_base_ids_solve_collisions`|`test_check_events_base_ids_solve_collisions_completes`|PASSED|||
|`recalculate_events_base_ids`|`test_recalculate_events_base_ids`|PASSED|||
|`add_spell_checker_result`|-|no test||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`clean_unresolved_elements`|-|no test||Binding now matches COM, but no safe live fixture (known file name, UI focus, shadow model, or destructive cleanup).|
|`end_transaction_of_no_cg_interest`|`test_end_transaction_of_no_cg_interest`|PASSED|||
|`default_directory_scheme`|`test_default_directory_scheme_roundtrip`|PASSED|||
|`get_new_progress_bar`|-|no test||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`get_notify_plugin_on_elements_changed`|`test_get_notify_plugin_on_elements_changed`|PASSED|||
|`get_requirements_by_id`|-|no test||Binding now matches COM; still needs a CSV/OSLC/requirement/progress fixture or a meaningful assertion for a void result.|
|`remove`|-|no test||audit: destroys the session-shared project mid-run - needs an isolated application instance|
|`save_as_prev_version`|`test_save_as_and_prev_version_on_scratch_project`|PASSED|||
|`set_resolve_on_demand`|`test_set_resolve_on_demand`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_global_configuration`|`test_set_global_configuration`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_notify_plugin_on_elements_changed`|`test_get_notify_plugin_on_elements_changed`, `test_set_notify_plugin_on_elements_changed`|PASSED|||
|`set_object_explicit`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`set_object_implicit`|-|no test||audit: fixture gap - no live case yet, not ledger-blocked|
|`use_unique_stereotype_and_ref_cache`|`test_use_unique_stereotype_and_ref_cache_write_only_setter`|PASSED|||
|`set_wait_dialog_watchdog_value`|`test_set_wait_dialog_watchdog_value`|PASSED|||
|`start_transaction_of_no_cg_interest`|`test_start_transaction_of_no_cg_interest`|PASSED|||

## IRPRelation

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_qualifier`|`test_add_qualifier_is_listed_by_get_qualifiers_and_removed`, `test_qualifier_returns_name_of_attached_qualifier_element`|PASSED|||
|`get_association_class`|`test_get_association_class_returns_the_linked_association_class`|PASSED|||
|`inverse`|`test_inverse`, `test_set_inverse_updates_the_inverse_role_name`, `test_get_association_class_returns_the_linked_association_class`|PASSED|||
|`is_navigable`|`test_is_navigable`|PASSED|||
|`is_symmetric`|`test_is_symmetric`|PASSED|||
|`multiplicity`|`test_multiplicity`|PASSED|||
|`object_as_object_type`|-|no test||No documented fixture creates a relation whose end is an object type: `IRPClassifier.addRelationTo` requires `IRPClassifier` endpoints, and a live class-to-class association returns `None` from `ObjectAsObjectType`. The exact catalog property binding is retained; the populated getter remains unresol|
|`of_class`|`test_of_class`, `test_inverse`|PASSED|||
|`other_class`|`test_other_class`|PASSED|||
|`qualifier`|`test_add_qualifier_is_listed_by_get_qualifiers_and_removed`, `test_qualifier_returns_name_of_attached_qualifier_element`, `test_qualifier_type_round_trips_through_the_setter`|PASSED|||
|`get_qualifiers`|`test_add_qualifier_is_listed_by_get_qualifiers_and_removed`|PASSED|||
|`get_qualifier_type`|`test_qualifier_type_round_trips_through_the_setter`|PASSED|||
|`relation_label`|`test_relation_label`|PASSED|||
|`relation_link_name`|`test_relation_link_name`|PASSED|||
|`relation_role_name`|`test_relation_role_name`, `test_inverse`, `test_set_inverse_updates_the_inverse_role_name`|PASSED|||
|`relation_type`|`test_relation_type`|PASSED|||
|`visibility`|`test_visibility`|PASSED|||
|`is_typeless_object`|`test_is_typeless_object_is_false_for_a_typed_association_end`|PASSED|||
|`make_unidirect`|`test_make_unidirect_returns_none`|PASSED|||
|`remove_qualifier`|`test_add_qualifier_is_listed_by_get_qualifiers_and_removed`|PASSED|||
|`set_inverse`|`test_set_inverse_updates_the_inverse_role_name`|PASSED|||
|`set_qualifier_type`|`test_qualifier_type_round_trips_through_the_setter`|PASSED|||

## IRPRequirement

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`requirement_id`|`test_requirement_id_roundtrip`|PASSED|||

## IRPRhapsodyServer

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed.|
|`get_application`|-|no test||2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed.|
|`get_hidden_application`|-|no test||2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed.|
|`get_uninitialized_application`|-|no test||2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed.|
|`initialize_application`|-|no test||2026-11-30: no COM or Java API obtains an `IRPRhapsodyServer` instance. No live fixture exists; no integration coverage claimed.|

## IRPRoundTrip

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`roundtrip_file`|-|no test||2026-11-30: no COM or Java API obtains a round-trip instance. No live fixture exists; no integration coverage claimed.|
|`interface_name`|-|no test||2026-11-30: no COM or Java API obtains a round-trip instance. No live fixture exists; no integration coverage claimed.|

## IRPSearchManager

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`create_search_query`|`test_create_search_query`, `test_search`|PASSED|||
|`search`|`test_create_search_query`, `test_search`|PASSED|||
|`search_and_show_results`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`search_async`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|

## IRPSearchQuery

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`add_diagram_to_views_list`|`test_add_diagram_to_views_list`|PASSED|||
|`add_filter_element_type`|`test_add_filter_element_type`|PASSED|||
|`add_filter_search_in_field`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`add_filter_stereotype`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`add_filter_sub_query`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`add_matrix_to_views_list`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`add_search_scope`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`add_table_to_views_list`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_element_types`|`test_add_filter_element_type`|PASSED|||
|`get_filter_reference_include_referenced_elements_in_search_results`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_name_of_referenced_elements`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_number_of_references`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_quantity_operator`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_relation_kind`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_stereotype_of_referenced_elements`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_reference_type_of_referenced_elements`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_search_in_fields`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_stereotypes`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_sub_queries`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_sub_query_use_with_not_operator`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_tag_find_as`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_tag_match_case`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_tag_match_whole_word`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_tag_name`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_filter_tag_value`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_search_scope_elements`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_view`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`get_view_count`|`test_add_diagram_to_views_list`|PASSED|||
|`load_from_query`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_element_types`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_references`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_search_in_fields`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_stereotypes`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_sub_queries`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_sub_query`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_filter_tag`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_search_scope_element`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`remove_view`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`reset_search_scope`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`save_as_query`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`set_filter_reference`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`set_filter_tag`|-|no test||audit: search subsystem - IRPSearchManager.search() returns no results for fresh elements (IRPSearchResult P0 row)|
|`filter_sub_queries_operator`|`test_filter_sub_queries_operator`|PASSED|||
|`filter_tag_local_only`|`test_filter_tag_local_only`|PASSED|||
|`filter_units_only`|`test_filter_units_only`|PASSED|||
|`filter_unresolved_kind`|`test_filter_unresolved_kind`|PASSED|||
|`include_descendants`|`test_include_descendants`|PASSED|||
|`match_case`|`test_match_case`|PASSED|||
|`match_specified_criteria`|`test_match_specified_criteria`|PASSED|||
|`match_whole_word`|`test_match_whole_word`|PASSED|||
|`search_find_as_option`|`test_search_find_as_option`|PASSED|||
|`search_scope_object`|-|no test||2026-11-30 live probe: the deprecated scope-object property rejects an `IRPModelElement` with `TypeError` and both int/str with COM `Type mismatch`; no value type is accepted. The exact catalog property binding is retained; no populated live fixture exists, so the getter matrix row stays MISSING.|
|`search_text`|`test_search_text`|PASSED|||
|`view_include_model_elements`|`test_view_include_model_elements`|PASSED|||
|`views_to_search`|`test_views_to_search`|PASSED|||

## IRPSearchResult

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|-|no test||2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed.|
|`matched_field`|-|no test||2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed.|
|`matched_fields`|-|no test||2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed.|
|`matched_object`|-|no test||2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed.|
|`name`|-|no test||2026-11-30: no reliable live fixture — `IRPSearchManager.search()` returns no results for freshly created elements on this build, so the getter contract cannot be exercised against a real result. Exact catalog bindings retained; no integration coverage claimed.|

## IRPSelection

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`interface_name`|`test_interface_name`|PASSED|||
|`can_copy`|`test_can_flags`|PASSED|||
|`can_cut`|`test_can_flags`|PASSED|||
|`can_delete`|`test_can_flags`|PASSED|||
|`can_paste`|`test_can_flags`|PASSED|||
|`copy_selected`|`test_copy_and_paste_selected`|PASSED|||
|`cut_selected`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`delete_selected`|-|no test||audit: drives interactive GUI / IDE / selection / undo state that cannot be automated safely headless|
|`paste_selected`|`test_copy_and_paste_selected`|PASSED|||

## IRPSendAction

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`arg_vals`|`test_add_argument_value`|PASSED|||
|`event`|`test_event`, `test_invoked_operation`, `test_add_argument_value`|PASSED / SKIPPED|Approved live blocker (#202): after a valid EventState, event, matching target object, and class-owned operation are set, invokedOperation readback remains None.||
|`invoked_operation`|`test_invoked_operation`|SKIPPED|Approved live blocker (#202): after a valid EventState, event, matching target object, and class-owned operation are set, invokedOperation readback remains None.|User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): with a real `EventState` send action, event, object target, and class-owned operation, the Java `setInvokedOperation` call succeeds but `getInvokedOperation` still returns `None`. The exact property binding is retained; track|
|`target`|`test_invoked_operation`, `test_target`|SKIPPED / PASSED|Approved live blocker (#202): after a valid EventState, event, matching target object, and class-owned operation are set, invokedOperation readback remains None.||
|`add_argument_value`|`test_add_argument_value`|PASSED|||

## IRPSequenceDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`get_logical_collaboration`|`test_get_logical_collaboration`|PASSED|||
|`get_related_use_cases`|`test_get_related_use_cases_returns_collection`|PASSED|||

## IRPState

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_activity_final`|`test_add_activity_final`|PASSED|||
|`add_connector`|`test_add_connector`, `test_delete_connector`|PASSED|||
|`add_internal_transition`|`test_add_internal_transition`, `test_delete_internal_transition`|PASSED|||
|`add_state`|`test_add_state`, `test_create_default_transition`, `test_create_nested_statechart`, `test_create_sub_statechart_is_documented_unavailable`, `test_get_full_name_in_statechart`, `test_get_logical_states_contains_grandchild`, `test_get_send_action`, `test_get_sub_states`, `test_boolean_state_queries`, `test_default_transition`, `test_is_overridden`, `test_its_swimlane`, `test_nested_statechart`, `test_state_type`, `test_sub_state_vertices`|PASSED|||
|`add_static_reaction`|`test_add_static_reaction`, `test_delete_static_reaction`, `test_get_static_reactions`|PASSED|||
|`add_termination_state`|`test_add_termination_state`|PASSED|||
|`create_default_transition`|`test_create_default_transition`, `test_default_transition`|PASSED|||
|`create_nested_statechart`|`test_create_nested_statechart`, `test_nested_statechart`|PASSED|||
|`create_sub_statechart`|`test_create_sub_statechart_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`delete_connector`|`test_delete_connector`|PASSED|||
|`delete_internal_transition`|`test_delete_internal_transition`|PASSED|||
|`delete_static_reaction`|`test_delete_static_reaction`|PASSED|||
|`default_transition`|`test_create_default_transition`, `test_default_transition`|PASSED|||
|`entry_action`|`test_get_the_entry_action`, `test_entry_action`|PASSED|||
|`exit_action`|`test_get_the_exit_action`, `test_exit_action`, `test_reset_entry_and_exit_action_inheritance`|PASSED|||
|`get_full_name_in_statechart`|`test_get_full_name_in_statechart`|PASSED|||
|`get_inherits_from`|`test_get_inherits_from_returns_base_state`|PASSED|||
|`get_internal_transitions`|`test_add_internal_transition`, `test_delete_internal_transition`, `test_set_internal_transition`|PASSED|||
|`is_overridden`|`test_is_overridden`, `test_override_and_unoverride_inheritance`|PASSED|||
|`is_reference_activity`|`test_is_reference_activity`|PASSED|||
|`its_statechart`|`test_its_statechart`|PASSED|||
|`its_swimlane`|`test_its_swimlane`|PASSED|||
|`get_logical_states`|`test_get_logical_states_contains_grandchild`|PASSED|||
|`nested_statechart`|`test_create_nested_statechart`, `test_nested_statechart`|PASSED|||
|`reference_to_activity`|`test_reference_to_activity`, `test_reference_to_activity_setter`|PASSED|||
|`get_send_action`|`test_get_send_action`|PASSED|||
|`state_type`|`test_get_send_action`, `test_state_type`|PASSED|||
|`get_static_reactions`|`test_add_static_reaction`, `test_delete_static_reaction`, `test_get_static_reactions`, `test_set_static_reaction`|PASSED|||
|`sub_state_vertices`|`test_add_activity_final`, `test_add_connector`, `test_add_termination_state`, `test_delete_connector`, `test_sub_state_vertices`|PASSED|||
|`get_sub_states`|`test_add_state`, `test_get_sub_states`|PASSED|||
|`get_the_entry_action`|`test_get_the_entry_action`|PASSED|||
|`get_the_exit_action`|`test_get_the_exit_action`|PASSED|||
|`is_and`|`test_boolean_state_queries`|PASSED|||
|`is_compound`|`test_boolean_state_queries`|PASSED|||
|`is_leaf`|`test_boolean_state_queries`|PASSED|||
|`is_root`|`test_boolean_state_queries`|PASSED|||
|`is_send_action_state`|`test_get_send_action`, `test_boolean_state_queries`|PASSED|||
|`override_inheritance`|`test_override_and_unoverride_inheritance`|PASSED|NotImplementedError (asserted; no exception escaped)|java-api-not-implemented: Live probe (2026-12-01): COM E_NOTIMPL on an inherited state and Java `RhapsodyRuntimeException: Not implemented` agree; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|
|`reset_entry_action_inheritance`|`test_reset_entry_and_exit_action_inheritance`|PASSED|||
|`reset_exit_action_inheritance`|`test_reset_entry_and_exit_action_inheritance`|PASSED|||
|`set_internal_transition`|`test_set_internal_transition`|PASSED|||
|`set_static_reaction`|`test_set_static_reaction`|PASSED|||
|`unoverride_inheritance`|`test_override_and_unoverride_inheritance`|PASSED|NotImplementedError (asserted; no exception escaped)|java-api-not-implemented: Live probe (2026-12-01): COM E_NOTIMPL on an inherited state and Java `RhapsodyRuntimeException: Not implemented` agree; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|

## IRPStateVertex

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_flow`|`test_add_flow_creates_outgoing_flow`|PASSED|||
|`add_transition`|`test_add_transition_creates_outgoing_transition`, `test_delete_transition_removes_outgoing_transition`, `test_get_in_transitions_contains_created_transition`, `test_get_out_transitions_contains_created_transition`|PASSED|||
|`delete_transition`|`test_delete_transition_removes_outgoing_transition`|PASSED|||
|`get_in_transitions`|`test_add_transition_creates_outgoing_transition`, `test_get_in_transitions_contains_created_transition`|PASSED|||
|`get_out_transitions`|`test_add_transition_creates_outgoing_transition`, `test_add_flow_creates_outgoing_flow`, `test_delete_transition_removes_outgoing_transition`, `test_get_out_transitions_contains_created_transition`|PASSED|||
|`parent`|`test_parent`, `test_parent_setter_moves_state`|PASSED|||

## IRPStatechart

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_free_shape_by_type`|`test_add_free_shape_by_type`|PASSED|||
|`add_image`|`test_add_image`|PASSED|||
|`add_new_accept_event_action`|`test_add_new_accept_event_action_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`add_new_accept_time_event`|`test_add_new_accept_time_event_is_documented_unavailable`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`add_new_edge_by_type`|`test_add_new_edge_by_type_is_user_approved_skip`|SKIPPED|User-approved 2026-11-29: AddNewEdgeByType returns COM -2147221498 for the real-node 'anchor' case; probes found the same for all four JavaDoc metaTypes. See P0 blocker ledger and issue #202.|User-approved live skip (2026-11-29): `AddNewEdgeByType` returns COM `-2147221498` for a real-node `anchor` test; probes found the same for all four JavaDoc metaTypes. Binding matches the catalog; tracked in issue #202. `open_diagram_view` is not a live blocker: JavaDoc scopes it to internal Rhapsod|
|`add_new_edge_for_element`|`test_add_new_edge_for_element`|PASSED|||
|`add_new_node_by_type`|`test_add_new_node_by_type_and_get_elements_in_diagram`, `test_graphical_elements`|PASSED|||
|`add_new_node_for_element`|`test_add_new_edge_for_element`, `test_add_new_node_for_element`, `test_elements_in_diagram_contains_created_state`, `test_add_new_edge_by_type_is_user_approved_skip`|PASSED / SKIPPED|User-approved 2026-11-29: AddNewEdgeByType returns COM -2147221498 for the real-node 'anchor' case; probes found the same for all four JavaDoc metaTypes. See P0 blocker ledger and issue #202.||
|`add_text_box`|`test_add_text_box`|PASSED|||
|`open_diagram_view`|`test_open_diagram_view_is_not_supported_outside_eclipse`|PASSED|NotImplementedError (asserted; no exception escaped)|runtime-stub: The pywin32 catalog exposes `OpenDiagramView`, but the documented call is scoped to the Rhapsody-Eclipse host and is ineffective in standalone automation; the wrapper raises before COM dispatch (group row decision recorded 2026-11-29).|
|`close_diagram`|`test_close_diagram`|PASSED|||
|`create_graphics`|`test_create_graphics`, `test_get_inherits_from_returns_base_statechart`|PASSED|||
|`delete_state`|`test_delete_state`|PASSED|||
|`find_trigger`|`test_find_trigger_with_attached_event_reception`|PASSED|||
|`get_all_triggers`|`test_all_triggers_contains_transition_trigger`|PASSED|||
|`get_elements_in_diagram`|`test_add_new_node_by_type_and_get_elements_in_diagram`, `test_add_new_node_for_element`, `test_elements_in_diagram_contains_created_state`, `test_populate_diagram_adds_selected_model_element`|PASSED|||
|`graphical_elements`|`test_add_free_shape_by_type`, `test_add_image`, `test_add_new_edge_for_element`, `test_add_new_node_by_type_and_get_elements_in_diagram`, `test_add_new_node_for_element`, `test_add_text_box`, `test_graphical_elements`, `test_add_new_edge_by_type_is_user_approved_skip`|PASSED / SKIPPED|User-approved 2026-11-29: AddNewEdgeByType returns COM -2147221498 for the real-node 'anchor' case; probes found the same for all four JavaDoc metaTypes. See P0 blocker ledger and issue #202.||
|`get_inherits_from`|`test_get_inherits_from_returns_base_statechart`|PASSED|||
|`is_main_behavior`|`test_is_main_behavior`, `test_set_as_main_behavior_and_show_diagram_frame`|PASSED|||
|`is_overridden`|`test_is_overridden`|PASSED|||
|`its_class`|`test_its_class`|PASSED|||
|`get_picture`|`test_get_picture_saves_statechart_file`|PASSED|||
|`get_picture_as`|`test_get_picture_as_saves_requested_format`|PASSED|||
|`get_picture_as_divided_metafiles`|`test_get_picture_as_divided_metafiles_creates_file`|PASSED|||
|`get_pictures_with_image_map`|`test_get_pictures_with_image_map_creates_file`|PASSED|||
|`root_state`|`test_add_new_edge_for_element`, `test_add_new_node_for_element`, `test_add_new_accept_event_action_is_documented_unavailable`, `test_add_new_accept_time_event_is_documented_unavailable`, `test_delete_state`, `test_find_trigger_with_attached_event_reception`, `test_all_triggers_contains_transition_trigger`, `test_elements_in_diagram_contains_created_state`, `test_root_state`, `test_populate_diagram_adds_selected_model_element`, `test_add_new_edge_by_type_is_user_approved_skip`|PASSED / SKIPPED|User-approved 2026-11-29: AddNewEdgeByType returns COM -2147221498 for the real-node 'anchor' case; probes found the same for all four JavaDoc metaTypes. See P0 blocker ledger and issue #202.||
|`get_statechart_diagram`|`test_close_diagram`, `test_create_graphics`, `test_statechart_diagram_returns_diagram_for_statechart`|PASSED|||
|`override_inheritance`|`test_override_inheritance_is_java_api_not_implemented_stub`|PASSED|NotImplementedError (asserted; no exception escaped)|java-api-not-implemented: Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `overrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|
|`populate_diagram`|`test_populate_diagram_adds_selected_model_element`|PASSED|||
|`set_as_main_behavior`|`test_is_main_behavior`, `test_get_inherits_from_returns_base_statechart`, `test_set_as_main_behavior_and_show_diagram_frame`|PASSED|||
|`set_show_diagram_frame`|`test_set_as_main_behavior_and_show_diagram_frame`|PASSED|||
|`unoverride_inheritance`|`test_unoverride_inheritance_is_java_api_not_implemented_stub`|PASSED|NotImplementedError (asserted; no exception escaped)|java-api-not-implemented: Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `unoverrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|

## IRPStatechartDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_and_line`|`test_add_and_line`|PASSED|||
|`create_graphics`|`test_create_graphics`, `test_add_and_line`|PASSED|||
|`get_statechart`|`test_get_statechart`, `test_create_graphics`|PASSED|||

## IRPStereotype

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_meta_class`|`test_add_meta_class`, `test_of_meta_class`, `test_remove_meta_class`|PASSED|||
|`icon`|`test_icon_empty_for_stereotype_without_custom_icon`|PASSED||No documented API attaches or edits a stereotype icon; the getter returns the image path declared by the stereotype definition file, so no populated live fixture exists.|
|`is_new_term`|`test_is_new_term`|PASSED|||
|`of_meta_class`|`test_of_meta_class`|PASSED|||
|`remove_meta_class`|`test_remove_meta_class`|PASSED|||

## IRPStructureDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPSwimlane

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`contents`|-|no test||User-approved live skip (2026-03-19, re-verified via Java API 2026-11-29): the Java `setItsSwimlane` / `getItsSwimlane` round-trip succeeds on a real root-state connector, but `lane.getContents().getCount()` remains 0. The populated getter remains unresolved and tracked in issue #202.|
|`represents`|`test_represents`|PASSED|||
|`swimlanes`|`test_swimlanes`|PASSED|||
|`add_swimlane`|`test_swimlanes`, `test_add_swimlane`|PASSED|||

## IRPSysmlPort

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_reversed`|`test_is_reversed`|PASSED|||
|`port_direction`|`test_port_direction`|PASSED|||
|`type`|`test_port_direction`, `test_type`|PASSED|||
|`add_link`|`test_add_link`|PASSED|||

## IRPTableLayout

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`column_count`|`test_column_count`, `test_add_column`, `test_remove_column`|PASSED|||
|`add_column`|`test_add_column`, `test_add_column_ex`, `test_remove_column`|PASSED|||
|`add_column_ex`|`test_add_column_ex`|PASSED|||
|`get_collapse_first_column`|`test_collapse_first_column`|PASSED|||
|`get_column_context`|`test_column_context`|PASSED|||
|`get_column_default_width`|`test_column_default_width`|PASSED|||
|`get_column_implementation_allow_new`|`test_column_implementation_allow_new`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_allow_select`|`test_column_implementation_allow_select`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_cell_type`|`test_column_implementation_cell_type`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_display_property`|`test_column_implementation_display_property`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_getter_code`|`test_column_implementation_getter_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_imports`|`test_column_implementation_imports`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_picker_code`|`test_column_implementation_picker_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_implementation_setter_code`|`test_column_implementation_setter_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`get_column_name`|`test_column_name`|PASSED|||
|`get_column_property`|`test_column_property`|PASSED|||
|`get_column_type`|`test_column_type`|PASSED|||
|`get_columns`|`test_get_columns`|PASSED|||
|`get_element_types`|`test_element_types`|PASSED|||
|`get_from_element_types`|`test_from_element_types`|PASSED|||
|`get_from_element_types_query_to_use`|`test_from_element_types_query_to_use`|PASSED|||
|`get_from_element_types_use_query_or_elements_list`|`test_from_element_types_use_query_or_elements_list`|PASSED|||
|`get_relation_table`|`test_relation_table`|PASSED|||
|`get_result_list`|`test_get_result_list`|PASSED|||
|`get_to_element_types`|`test_to_element_types`|PASSED|||
|`get_to_element_types_query_to_use`|`test_to_element_types_query_to_use`|PASSED|||
|`get_to_element_types_use_query_or_elements_list`|`test_to_element_types_use_query_or_elements_list`|PASSED|||
|`remove_column`|`test_remove_column`|PASSED|||
|`set_collapse_first_column`|`test_collapse_first_column`|PASSED|||
|`set_column_context`|`test_column_context`|PASSED|||
|`set_column_default_width`|`test_column_default_width`|PASSED|||
|`set_column_implementation_allow_new`|`test_column_implementation_allow_new`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_allow_select`|`test_column_implementation_allow_select`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_cell_type`|`test_column_implementation_allow_new`, `test_column_implementation_allow_select`, `test_column_implementation_cell_type`, `test_column_implementation_display_property`, `test_column_implementation_getter_code`, `test_column_implementation_imports`, `test_column_implementation_picker_code`, `test_column_implementation_setter_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_display_property`|`test_column_implementation_display_property`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_getter_code`|`test_column_implementation_getter_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_imports`|`test_column_implementation_imports`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_picker_code`|`test_column_implementation_picker_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_implementation_setter_code`|`test_column_implementation_setter_code`|SKIPPED|2026-11-30 live blocker: SetColumnImplementationCellType faults with COM E_FAIL for the JavaDoc-documented 'Model element' value; COM and Java API probes agree, GUI-attached session and save/reopen reproduce. Exact catalog binding retained; issue #202.||
|`set_column_name`|`test_column_name`|PASSED|||
|`set_column_property`|`test_column_property`|PASSED|||
|`set_column_type`|`test_column_type`|PASSED|||
|`set_element_types`|`test_element_types`|PASSED|||
|`set_from_element_types`|`test_from_element_types`|PASSED|||
|`set_from_element_types_query_to_use`|`test_from_element_types_query_to_use`|PASSED|||
|`set_from_element_types_use_query_or_elements_list`|`test_from_element_types_use_query_or_elements_list`|PASSED|||
|`set_relation_table`|`test_from_element_types`, `test_from_element_types_use_query_or_elements_list`, `test_relation_table`, `test_to_element_types`, `test_to_element_types_use_query_or_elements_list`|PASSED|||
|`set_to_element_types`|`test_to_element_types`|PASSED|||
|`set_to_element_types_query_to_use`|`test_to_element_types_query_to_use`|PASSED|||
|`set_to_element_types_use_query_or_elements_list`|`test_to_element_types_use_query_or_elements_list`|PASSED|||

## IRPTableView

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`include_descendants`|`test_include_descendants`, `test_open`|PASSED|||
|`get_cell_elements`|`test_get_cell_elements_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_cell_string`|`test_get_cell_string_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_column_count`|`test_get_column_count_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_content`|`test_get_content`|PASSED|||
|`get_html_content`|`test_get_html_content`|PASSED|||
|`get_image_collection`|`test_get_image_collection`|PASSED|||
|`get_its_table_layout`|`test_get_its_table_layout`, `test_set_its_table_layout`|PASSED|||
|`get_row_count`|`test_get_row_count_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`get_scope`|`test_get_scope`, `test_set_scope`|PASSED|||
|`get_use_owner_scope`|`test_get_use_owner_scope_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`set_its_table_layout`|`test_get_its_table_layout`, `test_set_its_table_layout`|PASSED|||
|`set_scope`|`test_set_scope`|PASSED|||
|`set_use_owner_scope`|`test_set_use_owner_scope_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`update_view_on_server`|`test_update_view_on_server_is_not_exposed`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`open`|`test_open`|PASSED|||

## IRPTag

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`base`|`test_base`|PASSED|||
|`from_profile`|`test_from_profile`|PASSED|||
|`multiplicity`|`test_multiplicity`|PASSED|||
|`set_tag_context_value`|`test_set_tag_context_value`|PASSED|||
|`tag_meta_class`|`test_tag_meta_class`|PASSED|||
|`value`|`test_value`, `test_set_tag_context_value`|PASSED|||

## IRPTemplateInstantiation

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`template_instantiation_parameters`|`test_get_template_instantiation_parameters`|PASSED|||

## IRPTemplateInstantiationParameter

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`arg_value`|`test_arg_value`|PASSED|||
|`type`|`test_type`|PASSED|||

## IRPTemplateParameter

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`parameter_kind`|`test_parameter_kind`, `test_set_class_type`|PASSED|||
|`representative`|`test_representative`|PASSED|||
|`set_class_type`|`test_parameter_kind`, `test_set_class_type`|PASSED|||

## IRPTimingDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_elaborated`|`test_is_elaborated`|PASSED|||

## IRPTransition

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`is_overridden`|`test_is_overridden`|PASSED|||
|`its_label`|`test_its_label`, `test_set_its_label`|PASSED|||
|`its_source`|`test_its_source`|PASSED|||
|`its_statechart`|`test_its_statechart`|PASSED|||
|`its_target`|`test_its_target`|PASSED|||
|`get_inherits_from`|`test_get_inherits_from`|PASSED|||
|`get_its_action`|`test_get_its_action`|PASSED|||
|`get_its_guard`|`test_get_its_guard`|PASSED|||
|`get_its_trigger`|`test_get_its_trigger`|PASSED|||
|`get_of_state`|`test_get_of_state`|PASSED|||
|`is_default_transition`|`test_is_default_transition`|PASSED|||
|`is_static_reaction`|`test_is_static_reaction`|PASSED|||
|`its_compound_source`|`test_its_compound_source`|PASSED|||
|`override_inheritance`|`test_override_inheritance`|SKIPPED|2026-11-30 live blocker: overrideInheritance faults with COM E_UNEXPECTED on a real transition; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|java-api-not-implemented: Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `overrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|
|`reset_label_inheritance`|`test_reset_label_inheritance`|SKIPPED|2026-11-30 live blocker: resetLabelInheritance faults with COM E_UNEXPECTED on a real transition; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|User-approved live skips (2026-11-30): all three inheritance methods fault with COM `E_UNEXPECTED` on a real transition; COM and Java API probes agree and a GUI-attached session reproduces. Exact catalog bindings retained; tracked in issue #202.|
|`set_its_action`|`test_get_its_action`, `test_set_its_action`|PASSED|||
|`set_its_guard`|`test_get_its_guard`, `test_set_its_guard`|PASSED|||
|`set_its_label`|`test_its_label`, `test_set_its_label`|PASSED|||
|`set_its_trigger`|`test_get_its_trigger`, `test_set_its_trigger`|PASSED|||
|`unoverride_inheritance`|`test_unoverride_inheritance`|SKIPPED|2026-11-30 live blocker: unoverrideInheritance faults with COM E_UNEXPECTED on a real transition; COM and Java API probes agree, GUI-attached session reproduces. Exact catalog binding retained; issue #202.|java-api-not-implemented: Java API probe (JPype bridge) reports `RhapsodyRuntimeException: Not implemented` for `unoverrideInheritance` on Rhapsody 10.03; recorded in `java_api_not_implemented`, report status `JAVA_API_NOT_IMPLEMENTED`, asserted in unit and integration layers.|

## IRPTrigger

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`body`|`test_body`|PASSED|||
|`get_its_operation`|`test_get_its_operation`|PASSED|||
|`is_operation`|`test_is_operation`|PASSED|||
|`is_timeout`|`test_is_timeout`|PASSED|||

## IRPType

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_enumeration_literal`|`test_get_enumeration_literals`, `test_delete_enumeration_literal`|PASSED|||
|`delete_enumeration_literal`|`test_delete_enumeration_literal`|PASSED|||
|`declaration`|`test_declaration_roundtrip`|PASSED|||
|`enumeration_literals`|`test_get_enumeration_literals`, `test_delete_enumeration_literal`|PASSED|||
|`is_predefined`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_typedef`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_typedef_constant_roundtrip`, `test_is_typedef_ordered_roundtrip`, `test_is_typedef_reference_roundtrip`|PASSED|||
|`is_typedef_constant`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_typedef_constant_roundtrip`|PASSED|||
|`is_typedef_ordered`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_typedef_ordered_roundtrip`|PASSED|||
|`is_typedef_reference`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_typedef_reference_roundtrip`|PASSED|||
|`kind`|`test_kind_roundtrip`, `test_get_enumeration_literals`, `test_delete_enumeration_literal`, `test_is_enum_is_distinct_from_enumeration_kind`|PASSED|||
|`typedef_base_type`|`test_get_typedef_base_type`|PASSED|||
|`typedef_multiplicity`|`test_get_typedef_multiplicity`, `test_set_typedef_multiplicity`|PASSED|||
|`is_array`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_enum`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_enum_is_distinct_from_enumeration_kind`|PASSED|||
|`is_equal_to`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_implicit`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_kind_enumeration`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`, `test_is_enum_is_distinct_from_enumeration_kind`|PASSED|||
|`is_kind_language`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_kind_struct`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_kind_typedef`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_kind_union`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_pointer`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_pointer_to_pointer`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_reference`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_reference_to_pointer`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_struct`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_template`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||
|`is_union`|`test_is_predicates_and_flags_read_as_ints_on_plain_type`|PASSED|||

## IRPUnit

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPUseCase

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_extension_point`|`test_extension_point_add_get_delete`|PASSED|||
|`extension_points`|`test_extension_point_add_get_delete`|PASSED|||
|`entry_points`|-|no test||No documented add API in the COM surface; only an empty-state result is observable.|
|`describing_diagrams`|`test_describing_diagram_add_get_delete`|PASSED|||
|`add_describing_diagram`|`test_describing_diagram_add_get_delete`|PASSED|||
|`add_event_reception_with_event`|`test_add_event_reception_with_event`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|
|`delete_describing_diagram`|`test_describing_diagram_add_get_delete`|PASSED|||
|`delete_entry_point`|`test_delete_entry_point`|PASSED|||
|`delete_extension_point`|`test_extension_point_add_get_delete`, `test_delete_extension_point`|PASSED|||
|`find_entry_point`|`test_find_entry_point_uses_real_generalization`|PASSED|||
|`find_extension_point`|`test_find_extension_point_uses_real_generalization`|PASSED|||
|`get_describing_diagram`|`test_describing_diagram_add_get_delete`|PASSED|||
|`is_behavior_overriden`|`test_set_is_behavior_overriden_raises_not_implemented`|PASSED||Runtime stub (user approved 2026-11-25): setter faults live; see the NotImplementedError evidence ledger.|
|`set_is_behavior_overriden`|`test_set_is_behavior_overriden_raises_not_implemented`|PASSED|NotImplementedError (asserted; no exception escaped)|runtime-stub: `setIsBehaviorOverriden` is absent from the catalog; the `isBehaviorOverriden` property is readable, but writes do not work for use cases (the IRPActor/IRPClass setters do); observed live; user approved on 2026-11-25.|
|`update_contained_diagrams_on_server`|`test_update_contained_diagrams_on_server`|PASSED|NotImplementedError (asserted; no exception escaped)|not-exposed: Absent from the catalog; listed in `documented_unavailable`.|

## IRPUseCaseDiagram

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPValueSpecification

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|

## IRPVariable

|Python member|Test(s)|Outcome|Python exception / skip reason|Java API evidence / audit reason|
|---|---|---|---|---|
|`add_element_default_value`|`test_add_element_default_value`|PASSED|||
|`add_string_default_value`|`test_value_specifications`|PASSED|||
|`declaration`|`test_declaration`, `test_set_type_declaration`|PASSED|||
|`default_value`|`test_default_value`, `test_add_element_default_value`|PASSED|||
|`type`|`test_type`, `test_set_type_declaration`|PASSED|||
|`value_specifications`|`test_value_specifications`, `test_add_element_default_value`|PASSED|||
|`set_type_declaration`|`test_set_type_declaration`|PASSED|||
