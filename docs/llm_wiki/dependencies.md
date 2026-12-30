# Dependencies

Internal module dependency graph and external package reconciliation.

## Module graph

This is the full coupling graph, including type dependencies. Runtime startup cycles and explicit type dependencies are distinguished below.

<!-- Collapsed to top-level packages; the full module list is in the Fan-in / Fan-out table below. -->
```mermaid
flowchart TD
    n0["backend"]
    n1["examples"]
    n2["frontend"]
    n3["scripts"]
    n3 --> n0
```

## Cycles

*No runtime import cycles detected.*

> These additional coupling groups include deferred, `TYPE_CHECKING`, or erased TypeScript imports. Startup cycles, including any smaller cycles within these groups, are listed above.

- [admin_read](modules/admin_read.md) ⇄ [app_authority](modules/app_authority.md) ⇄ [commands](modules/commands.md) ⇄ [config](modules/config.md) ⇄ [app_database](modules/app_database.md) ⇄ [demo_mode](modules/demo_mode.md) ⇄ [http_authority](modules/http_authority.md) ⇄ [app_maintenance](modules/app_maintenance.md) ⇄ [models_agent](modules/models_agent.md) ⇄ [models_autonomy](modules/models_autonomy.md) ⇄ [models_calendar](modules/models_calendar.md) ⇄ [models_capacity](modules/models_capacity.md) ⇄ [models_delivery_dependency](modules/models_delivery_dependency.md) ⇄ [delivery_observation](modules/delivery_observation.md) ⇄ [models_discussion](modules/models_discussion.md) ⇄ [models_execution_usage](modules/models_execution_usage.md) ⇄ [models_external_link](modules/models_external_link.md) ⇄ [models_github](modules/models_github.md) ⇄ [models_identity](modules/models_identity.md) ⇄ [models_iteration](modules/models_iteration.md) ⇄ [models_label](modules/models_label.md) ⇄ [models_maintenance](modules/models_maintenance.md) ⇄ [models_model_card](modules/models_model_card.md) ⇄ [models_operating_teams](modules/models_operating_teams.md) ⇄ [models_outbound_webhook](modules/models_outbound_webhook.md) ⇄ [models_plan_share](modules/models_plan_share.md) ⇄ [models_pm](modules/models_pm.md) ⇄ [models_project](modules/models_project.md) ⇄ [recovery](modules/recovery.md) ⇄ [models_release](modules/models_release.md) ⇄ [models_request_source](modules/models_request_source.md) ⇄ [models_routing_calibration](modules/models_routing_calibration.md) ⇄ [models_routing_qualification](modules/models_routing_qualification.md) ⇄ [models_saved_view](modules/models_saved_view.md) ⇄ [models_supplier_quota](modules/models_supplier_quota.md) ⇄ [models_system_settings](modules/models_system_settings.md) ⇄ [models_task](modules/models_task.md) ⇄ [task_acceptance](modules/task_acceptance.md) ⇄ [models_task_approval](modules/models_task_approval.md) ⇄ [models_task_brief](modules/models_task_brief.md) ⇄ [task_merge_approval](modules/task_merge_approval.md) ⇄ [models_task_postponement](modules/models_task_postponement.md) ⇄ [models_task_replacement](modules/models_task_replacement.md) ⇄ [task_status_log](modules/task_status_log.md) ⇄ [team_member](modules/team_member.md) ⇄ [models_template](modules/models_template.md) ⇄ [models_triage](modules/models_triage.md) ⇄ [user_session](modules/user_session.md) ⇄ [mutation_versions](modules/mutation_versions.md) ⇄ [observability](modules/observability.md) ⇄ [app_project_access](modules/app_project_access.md) ⇄ [export](modules/export.md) ⇄ [snapshots](modules/snapshots.md) ⇄ [schemas_agent](modules/schemas_agent.md) ⇄ [agent_run_read](modules/agent_run_read.md) ⇄ [schemas_delivery_time](modules/schemas_delivery_time.md) ⇄ [schemas_external_link](modules/schemas_external_link.md) ⇄ [schemas_gantt](modules/schemas_gantt.md) ⇄ [schemas_llm](modules/schemas_llm.md) ⇄ [schemas_outbound_webhook](modules/schemas_outbound_webhook.md) ⇄ [schemas_request_source](modules/schemas_request_source.md) ⇄ [schemas_task](modules/schemas_task.md) ⇄ [schemas_task_brief](modules/schemas_task_brief.md) ⇄ [schemas_task_postponement](modules/schemas_task_postponement.md) ⇄ [schemas_template](modules/schemas_template.md) ⇄ [schemas_triage](modules/schemas_triage.md) ⇄ [security](modules/security.md) ⇄ [accepted_prerequisites](modules/accepted_prerequisites.md) ⇄ [admin_elevation](modules/admin_elevation.md) ⇄ [admin_key_usage](modules/admin_key_usage.md) ⇄ [agent_definition_gaps](modules/agent_definition_gaps.md) ⇄ [agent_dispatchability](modules/agent_dispatchability.md) ⇄ [agent_model_catalog_service](modules/agent_model_catalog_service.md) ⇄ [agent_planning_service](modules/agent_planning_service.md) ⇄ [agent_profile_catalog_service](modules/agent_profile_catalog_service.md) ⇄ [agent_readiness](modules/agent_readiness.md) ⇄ [agent_routing_observability](modules/agent_routing_observability.md) ⇄ [agent_routing_rollout](modules/agent_routing_rollout.md) ⇄ [agent_routing_service](modules/agent_routing_service.md) ⇄ [agent_run_read_service](modules/agent_run_read_service.md) ⇄ [agent_service](modules/agent_service.md) ⇄ [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) ⇄ [agent_team_setup_service](modules/agent_team_setup_service.md) ⇄ [agent_work_service](modules/agent_work_service.md) ⇄ [allocation_removal](modules/allocation_removal.md) ⇄ [backlog_snapshot_service](modules/backlog_snapshot_service.md) ⇄ [calendar_rules](modules/calendar_rules.md) ⇄ [calendar_service](modules/calendar_service.md) ⇄ [capacity_adjustments](modules/capacity_adjustments.md) ⇄ [capacity_service](modules/capacity_service.md) ⇄ [capacity_transfers](modules/capacity_transfers.md) ⇄ [delivery_dependency_service](modules/delivery_dependency_service.md) ⇄ [services_delivery_evidence](modules/services_delivery_evidence.md) ⇄ [delivery_merge_gate](modules/delivery_merge_gate.md) ⇄ [delivery_metrics_service](modules/delivery_metrics_service.md) ⇄ [delivery_time_github](modules/delivery_time_github.md) ⇄ [delivery_time_service](modules/delivery_time_service.md) ⇄ [dependency_order](modules/dependency_order.md) ⇄ [discussion_service](modules/discussion_service.md) ⇄ [email_settings_service](modules/email_settings_service.md) ⇄ [execution_planning_window](modules/execution_planning_window.md) ⇄ [execution_reconciliation](modules/execution_reconciliation.md) ⇄ [execution_usage_service](modules/execution_usage_service.md) ⇄ [external_link_service](modules/external_link_service.md) ⇄ [github_reconciliation_service](modules/github_reconciliation_service.md) ⇄ [github_status_automation_service](modules/github_status_automation_service.md) ⇄ [github_status_service](modules/github_status_service.md) ⇄ [hierarchy_repair_service](modules/hierarchy_repair_service.md) ⇄ [identity_service](modules/identity_service.md) ⇄ [import_planning_service](modules/import_planning_service.md) ⇄ [import_review_service](modules/import_review_service.md) ⇄ [iteration_service](modules/iteration_service.md) ⇄ [label_service](modules/label_service.md) ⇄ [language_service](modules/language_service.md) ⇄ [live_attempt](modules/live_attempt.md) ⇄ [llm_service](modules/llm_service.md) ⇄ [maintenance_window_service](modules/maintenance_window_service.md) ⇄ [manual_provenance_service](modules/manual_provenance_service.md) ⇄ [merge_approval_service](modules/merge_approval_service.md) ⇄ [services_network_access](modules/services_network_access.md) ⇄ [notification_service](modules/notification_service.md) ⇄ [services_operating_teams](modules/services_operating_teams.md) ⇄ [outbound_webhook_service](modules/outbound_webhook_service.md) ⇄ [owner_acceptance](modules/owner_acceptance.md) ⇄ [pipeline_filters](modules/pipeline_filters.md) ⇄ [pipeline_read_service](modules/pipeline_read_service.md) ⇄ [planning_input_context](modules/planning_input_context.md) ⇄ [planning_window_reconciliation](modules/planning_window_reconciliation.md) ⇄ [pm_harness_service](modules/pm_harness_service.md) ⇄ [pm_ownership_service](modules/pm_ownership_service.md) ⇄ [profile_merge_service](modules/profile_merge_service.md) ⇄ [project_service](modules/project_service.md) ⇄ [quota_coverage](modules/quota_coverage.md) ⇄ [quota_planning](modules/quota_planning.md) ⇄ [quota_review](modules/quota_review.md) ⇄ [request_source_service](modules/request_source_service.md) ⇄ [retained_planning_output](modules/retained_planning_output.md) ⇄ [retained_work](modules/retained_work.md) ⇄ [services_review_evidence](modules/services_review_evidence.md) ⇄ [review_provenance](modules/review_provenance.md) ⇄ [review_workload](modules/review_workload.md) ⇄ [reviewer_feasibility](modules/reviewer_feasibility.md) ⇄ [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) ⇄ [routing_qualification_key_service](modules/routing_qualification_key_service.md) ⇄ [saved_view_service](modules/saved_view_service.md) ⇄ [scheduler_service](modules/scheduler_service.md) ⇄ [scheduling_rules_service](modules/scheduling_rules_service.md) ⇄ [session_service](modules/session_service.md) ⇄ [snapshot_service](modules/snapshot_service.md) ⇄ [subscription_learning](modules/subscription_learning.md) ⇄ [supplier_capacity_service](modules/supplier_capacity_service.md) ⇄ [supplier_limit_service](modules/supplier_limit_service.md) ⇄ [supplier_quota_service](modules/supplier_quota_service.md) ⇄ [supplier_run_service](modules/supplier_run_service.md) ⇄ [system_settings_service](modules/system_settings_service.md) ⇄ [task_approval_service](modules/task_approval_service.md) ⇄ [task_brief_service](modules/task_brief_service.md) ⇄ [task_context_revision_service](modules/task_context_revision_service.md) ⇄ [task_display_state](modules/task_display_state.md) ⇄ [task_domain_service](modules/task_domain_service.md) ⇄ [task_hierarchy_service](modules/task_hierarchy_service.md) ⇄ [task_import_service](modules/task_import_service.md) ⇄ [task_postponement_service](modules/task_postponement_service.md) ⇄ [task_reactivation_service](modules/task_reactivation_service.md) ⇄ [task_recovery_service](modules/task_recovery_service.md) ⇄ [task_replacement_service](modules/task_replacement_service.md) ⇄ [task_review_projection](modules/task_review_projection.md) ⇄ [task_root_blocker_service](modules/task_root_blocker_service.md) ⇄ [task_routing_service](modules/task_routing_service.md) ⇄ [task_service](modules/task_service.md) ⇄ [task_status_service](modules/task_status_service.md) ⇄ [task_timeline_service](modules/task_timeline_service.md) ⇄ [team_eligibility](modules/team_eligibility.md) ⇄ [team_service](modules/team_service.md) ⇄ [template_service](modules/template_service.md) ⇄ [triage_service](modules/triage_service.md) ⇄ [upgrade_service](modules/upgrade_service.md) ⇄ [services_work_metrics](modules/services_work_metrics.md) ⇄ [settings_read](modules/settings_read.md) ⇄ [import_parser](modules/import_parser.md) ⇄ [source_link_policy](modules/source_link_policy.md) ⇄ [url_policy](modules/url_policy.md)
- [iteration_advisory](modules/iteration_advisory.md) ⇄ [iteration_delivery](modules/iteration_delivery.md) ⇄ [iteration_dispatch](modules/iteration_dispatch.md) ⇄ [iteration_limits](modules/iteration_limits.md) ⇄ [iteration_publish](modules/iteration_publish.md) ⇄ [iteration_recovery](modules/iteration_recovery.md) ⇄ [iteration_release](modules/iteration_release.md) ⇄ [iteration_review](modules/iteration_review.md) ⇄ [iteration_supervisor](modules/iteration_supervisor.md) ⇄ [iteration_watch](modules/iteration_watch.md) ⇄ [subscription_sources](modules/subscription_sources.md)
- [iteration_hooks](modules/iteration_hooks.md) ⇄ [iteration_profiles](modules/iteration_profiles.md) ⇄ [iteration_throttle](modules/iteration_throttle.md)
- [test_acceptance_attribution](modules/test_acceptance_attribution.md) ⇄ [test_delivery_dependencies](modules/test_delivery_dependencies.md) ⇄ [test_delivery_merge_gate](modules/test_delivery_merge_gate.md) ⇄ [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md) ⇄ [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md) ⇄ [test_github_reconciliation](modules/test_github_reconciliation.md) ⇄ [test_release_review_verdicts](modules/test_release_review_verdicts.md) ⇄ [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
- [test_agent_admin_read](modules/test_agent_admin_read.md) ⇄ [test_agent_write_route_authority](modules/test_agent_write_route_authority.md)
- [test_review_provenance_transports](modules/test_review_provenance_transports.md) ⇄ [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md) ⇄ [test_team_pm_recovery](modules/test_team_pm_recovery.md)
- [AssigneeSelect](modules/AssigneeSelect.md) ⇄ [TaskRow](modules/TaskRow.md)
- [TaskFiltersBar](modules/TaskFiltersBar.md) ⇄ [taskFilterDefaults](modules/taskFilterDefaults.md)

### Explicit type dependencies

Type-only bindings and declaration-file dependencies remain part of the coupling graph. Declaration-level `import type` is erased. Specifier-only type imports can retain module evaluation depending on compiler settings; see each module's Imports table.

| From | To |
|------|----|
| [UserSessionBadge](modules/UserSessionBadge.md) | [sessionService](modules/sessionService.md) |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | [AdminLockedSurface](modules/AdminLockedSurface.md) |
| [AdminUnlockButton](modules/AdminUnlockButton.md) | [useAdminUnlock](modules/useAdminUnlock.md) |
| [AgentAdminSession.test](modules/AgentAdminSession.test.md) | [identityService](modules/identityService.md) |
| [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md) | [types_agent](modules/types_agent.md) |
| [AssignedAgentsSummary](modules/AssignedAgentsSummary.md) | [types_agent](modules/types_agent.md) |
| [ReviewerFeasibilityPanel](modules/ReviewerFeasibilityPanel.md) | [useReviewerFeasibility](modules/useReviewerFeasibility.md) |
| [ReviewerFeasibilityPanel](modules/ReviewerFeasibilityPanel.md) | [types_agent](modules/types_agent.md) |
| [RoutingCandidateComparison](modules/RoutingCandidateComparison.md) | [types_agent](modules/types_agent.md) |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | [types_agent](modules/types_agent.md) |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | [types_task](modules/types_task.md) |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | [types_agent](modules/types_agent.md) |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | [types_task](modules/types_task.md) |
| [useReviewerFeasibility](modules/useReviewerFeasibility.md) | [types_agent](modules/types_agent.md) |
| [useReviewerFeasibility](modules/useReviewerFeasibility.md) | [types_task](modules/types_task.md) |
| [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md) | [deliveryMetrics](modules/deliveryMetrics.md) |
| [DeliveryAnalytics](modules/DeliveryAnalytics.md) | [deliveryMetrics](modules/deliveryMetrics.md) |
| [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md) | [executionUsage](modules/executionUsage.md) |
| [ExecutionUsagePanel](modules/ExecutionUsagePanel.md) | [analyticsScope](modules/analyticsScope.md) |
| [IterationOutlook.test](modules/IterationOutlook.test.md) | [types_iteration](modules/types_iteration.md) |
| [OnTrackSummary](modules/OnTrackSummary.md) | [types_iteration](modules/types_iteration.md) |
| [StatusDistribution](modules/StatusDistribution.md) | [types_iteration](modules/types_iteration.md) |
| [StatusDistribution](modules/StatusDistribution.md) | [types_task](modules/types_task.md) |
| [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md) | [types_iteration](modules/types_iteration.md) |
| [useAnalyticsScope](modules/useAnalyticsScope.md) | [analyticsScope](modules/analyticsScope.md) |
| [CapacitySection.test](modules/CapacitySection.test.md) | [types_iteration](modules/types_iteration.md) |
| [CapacitySection.test](modules/CapacitySection.test.md) | [types_team](modules/types_team.md) |
| [CapacitySection](modules/CapacitySection.md) | [types_iteration](modules/types_iteration.md) |
| [CapacitySection](modules/CapacitySection.md) | [quota](modules/quota.md) |
| [CapacitySection](modules/CapacitySection.md) | [types_task](modules/types_task.md) |
| [CapacitySection](modules/CapacitySection.md) | [types_team](modules/types_team.md) |
| [CapacityTable](modules/CapacityTable.md) | [quota](modules/quota.md) |
| [CapacityTable](modules/CapacityTable.md) | [types_team](modules/types_team.md) |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | [types_iteration](modules/types_iteration.md) |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | [types_team](modules/types_team.md) |
| [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md) | [types_iteration](modules/types_iteration.md) |
| [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md) | [types_team](modules/types_team.md) |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | [types_iteration](modules/types_iteration.md) |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | [quota](modules/quota.md) |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | [types_team](modules/types_team.md) |
| [QuotaReading.states.test](modules/QuotaReading.states.test.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaReading.test](modules/QuotaReading.test.md) | [types_agent](modules/types_agent.md) |
| [QuotaReading.test](modules/QuotaReading.test.md) | [quota](modules/quota.md) |
| [QuotaReading.test](modules/QuotaReading.test.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaReading.test](modules/QuotaReading.test.md) | [types_team](modules/types_team.md) |
| [frontend_src_components_capacity_QuotaReading](modules/frontend_src_components_capacity_QuotaReading.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaReviewPanel.test](modules/QuotaReviewPanel.test.md) | [types_task](modules/types_task.md) |
| [QuotaReviewPanel](modules/QuotaReviewPanel.md) | [types_iteration](modules/types_iteration.md) |
| [QuotaReviewPanel](modules/QuotaReviewPanel.md) | [types_task](modules/types_task.md) |
| [QuotaTargetEditor](modules/QuotaTargetEditor.md) | [quota](modules/quota.md) |
| [QuotaUtilizationPanel](modules/QuotaUtilizationPanel.md) | [quota](modules/quota.md) |
| [StaffingRoster](modules/StaffingRoster.md) | [useStaffingRoster](modules/useStaffingRoster.md) |
| [TeamForm.test](modules/TeamForm.test.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [TeamForm.test](modules/TeamForm.test.md) | [types_team](modules/types_team.md) |
| [TeamForm](modules/TeamForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TeamForm](modules/TeamForm.md) | [planningInputService](modules/planningInputService.md) |
| [TeamForm](modules/TeamForm.md) | [types_team](modules/types_team.md) |
| [TeamList.test](modules/TeamList.test.md) | [types_team](modules/types_team.md) |
| [TeamList](modules/TeamList.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TeamList](modules/TeamList.md) | [planningInputService](modules/planningInputService.md) |
| [TeamList](modules/TeamList.md) | [quota](modules/quota.md) |
| [TeamList](modules/TeamList.md) | [types_team](modules/types_team.md) |
| [UndispatchableAgentRows](modules/UndispatchableAgentRows.md) | [types_iteration](modules/types_iteration.md) |
| [VacationManager](modules/VacationManager.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [VacationManager](modules/VacationManager.md) | [planningInputService](modules/planningInputService.md) |
| [VacationManager](modules/VacationManager.md) | [types_team](modules/types_team.md) |
| [capacityMutations](modules/capacityMutations.md) | [types_team](modules/types_team.md) |
| [quotaPlanning](modules/quotaPlanning.md) | [quota](modules/quota.md) |
| [Button](modules/Button.md) | [buttonStyles](modules/buttonStyles.md) |
| [ButtonLink](modules/ButtonLink.md) | [buttonStyles](modules/buttonStyles.md) |
| [TechnicalDetails](modules/TechnicalDetails.md) | [describeRefusal](modules/describeRefusal.md) |
| [useConfirmDialog](modules/useConfirmDialog.md) | [ConfirmDialog](modules/ConfirmDialog.md) |
| [ToastProvider](modules/ToastProvider.md) | [toast](modules/toast.md) |
| [GanttBarInputs](modules/GanttBarInputs.md) | [types_gantt](modules/types_gantt.md) |
| [GanttChart.test](modules/GanttChart.test.md) | [types_gantt](modules/types_gantt.md) |
| [GanttChart](modules/GanttChart.md) | [OverflowMenu](modules/OverflowMenu.md) |
| [GanttChart](modules/GanttChart.md) | [types_gantt](modules/types_gantt.md) |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | [types_gantt](modules/types_gantt.md) |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | [types_gantt](modules/types_gantt.md) |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | [types_task](modules/types_task.md) |
| [TaskEditDrawer](modules/TaskEditDrawer.md) | [types_gantt](modules/types_gantt.md) |
| [TaskEditDrawer](modules/TaskEditDrawer.md) | [types_task](modules/types_task.md) |
| [UnscheduledTasks](modules/UnscheduledTasks.md) | [types_gantt](modules/types_gantt.md) |
| [unscheduledReason](modules/unscheduledReason.md) | [types_gantt](modules/types_gantt.md) |
| [AllIterationsDrawer](modules/AllIterationsDrawer.md) | [types_iteration](modules/types_iteration.md) |
| [AnnualCalendarFields](modules/AnnualCalendarFields.md) | [types_calendar](modules/types_calendar.md) |
| [IterationEditorDrawer](modules/IterationEditorDrawer.md) | [types_iteration](modules/types_iteration.md) |
| [IterationForm.test](modules/IterationForm.test.md) | [types_iteration](modules/types_iteration.md) |
| [IterationForm](modules/IterationForm.md) | [planningInputService](modules/planningInputService.md) |
| [IterationForm](modules/IterationForm.md) | [types_iteration](modules/types_iteration.md) |
| [IterationImportDialog](modules/IterationImportDialog.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [IterationImportDialog](modules/IterationImportDialog.md) | [planningInputService](modules/planningInputService.md) |
| [IterationList](modules/IterationList.md) | [planningInputService](modules/planningInputService.md) |
| [IterationList](modules/IterationList.md) | [types_iteration](modules/types_iteration.md) |
| [iterationImportMapping.test](modules/iterationImportMapping.test.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [iterationImportMapping](modules/iterationImportMapping.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [LabelSelector.test](modules/LabelSelector.test.md) | [labelLookupFixtures](modules/labelLookupFixtures.md) |
| [LabelSelector.test](modules/LabelSelector.test.md) | [types_label](modules/types_label.md) |
| [LabelSelector](modules/LabelSelector.md) | [types_label](modules/types_label.md) |
| [AppSidebar](modules/AppSidebar.md) | [destinations](modules/destinations.md) |
| [CommandMenu](modules/CommandMenu.md) | [workScope](modules/workScope.md) |
| [CommandMenu](modules/CommandMenu.md) | [savedView](modules/savedView.md) |
| [ContextHelp](modules/ContextHelp.md) | [helpContexts](modules/helpContexts.md) |
| [ScopeBar](modules/ScopeBar.md) | [ScopePicker](modules/ScopePicker.md) |
| [ScopeBar](modules/ScopeBar.md) | [workScope](modules/workScope.md) |
| [ScopeBar](modules/ScopeBar.md) | [types_iteration](modules/types_iteration.md) |
| [ScopeBar](modules/ScopeBar.md) | [types_project](modules/types_project.md) |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | [types_iteration](modules/types_iteration.md) |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | [types_gantt](modules/types_gantt.md) |
| [CapacityIssueList](modules/CapacityIssueList.md) | [types_gantt](modules/types_gantt.md) |
| [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md) | [taskStateChip](modules/taskStateChip.md) |
| [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md) | [types_iteration](modules/types_iteration.md) |
| [PlanBlockersSection.test](modules/PlanBlockersSection.test.md) | [types_iteration](modules/types_iteration.md) |
| [PlanBlockersSection.test](modules/PlanBlockersSection.test.md) | [types_task](modules/types_task.md) |
| [PlanBlockersSection](modules/PlanBlockersSection.md) | [types_task](modules/types_task.md) |
| [PlanBlockersSection](modules/PlanBlockersSection.md) | [types_team](modules/types_team.md) |
| [PlanBlockersSection](modules/PlanBlockersSection.md) | [routingCheck](modules/routingCheck.md) |
| [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md) | [types_iteration](modules/types_iteration.md) |
| [PlanIterationDrawers](modules/PlanIterationDrawers.md) | [types_iteration](modules/types_iteration.md) |
| [PlanOwnerApprovals](modules/PlanOwnerApprovals.md) | [types_task](modules/types_task.md) |
| [PlanReviewSection](modules/PlanReviewSection.md) | [types_gantt](modules/types_gantt.md) |
| [PlanReviewSection](modules/PlanReviewSection.md) | [types_iteration](modules/types_iteration.md) |
| [PlanReviewSection](modules/PlanReviewSection.md) | [types_team](modules/types_team.md) |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | [scheduleApply](modules/scheduleApply.md) |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | [types_gantt](modules/types_gantt.md) |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | [types_iteration](modules/types_iteration.md) |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | [types_task](modules/types_task.md) |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | [types_team](modules/types_team.md) |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | [planShareService](modules/planShareService.md) |
| [PlanShareSection](modules/PlanShareSection.md) | [planShareService](modules/planShareService.md) |
| [PlanWorkSection](modules/PlanWorkSection.md) | [types_iteration](modules/types_iteration.md) |
| [PlanWorkSection](modules/PlanWorkSection.md) | [types_task](modules/types_task.md) |
| [PlanningInputBoundary](modules/PlanningInputBoundary.md) | [planningInputService](modules/planningInputService.md) |
| [AddMilestoneModal](modules/AddMilestoneModal.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [AddMilestoneModal](modules/AddMilestoneModal.md) | [types_project](modules/types_project.md) |
| [InitiativeForm](modules/InitiativeForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [InitiativeForm](modules/InitiativeForm.md) | [types_project](modules/types_project.md) |
| [InitiativeGroupHeader](modules/InitiativeGroupHeader.md) | [projectPortfolio](modules/projectPortfolio.md) |
| [InitiativeGroupHeader](modules/InitiativeGroupHeader.md) | [types_project](modules/types_project.md) |
| [MilestoneFormDrawer](modules/MilestoneFormDrawer.md) | [projectDetailShared](modules/projectDetailShared.md) |
| [MilestoneFormDrawer](modules/MilestoneFormDrawer.md) | [types_project](modules/types_project.md) |
| [MilestonesSection](modules/MilestonesSection.md) | [types_project](modules/types_project.md) |
| [OperatingTeamField](modules/OperatingTeamField.md) | [useOperatingTeamChoices](modules/useOperatingTeamChoices.md) |
| [PostUpdateDrawer](modules/PostUpdateDrawer.md) | [projectDetailShared](modules/projectDetailShared.md) |
| [PostUpdateDrawer](modules/PostUpdateDrawer.md) | [types_project](modules/types_project.md) |
| [ProjectForm.test](modules/ProjectForm.test.md) | [types_project](modules/types_project.md) |
| [ProjectForm](modules/ProjectForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ProjectForm](modules/ProjectForm.md) | [planningInputService](modules/planningInputService.md) |
| [ProjectForm](modules/ProjectForm.md) | [types_project](modules/types_project.md) |
| [ProjectForm](modules/ProjectForm.md) | [types_template](modules/types_template.md) |
| [ProjectHeaderFields](modules/ProjectHeaderFields.md) | [planningInputService](modules/planningInputService.md) |
| [ProjectHeaderFields](modules/ProjectHeaderFields.md) | [types_project](modules/types_project.md) |
| [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md) | [types_iteration](modules/types_iteration.md) |
| [ProjectIterationsSection](modules/ProjectIterationsSection.md) | [planningInputService](modules/planningInputService.md) |
| [ProjectIterationsSection](modules/ProjectIterationsSection.md) | [types_iteration](modules/types_iteration.md) |
| [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md) | [types_release](modules/types_release.md) |
| [ProjectReleasesTab](modules/ProjectReleasesTab.md) | [types_release](modules/types_release.md) |
| [ProjectSummaryTab](modules/ProjectSummaryTab.md) | [types_project](modules/types_project.md) |
| [ProjectTaskTree.test](modules/ProjectTaskTree.test.md) | [types_task](modules/types_task.md) |
| [ProjectTaskTree](modules/ProjectTaskTree.md) | [types_task](modules/types_task.md) |
| [ProjectTasksTab](modules/ProjectTasksTab.md) | [types_task](modules/types_task.md) |
| [ProjectUpdatesTab](modules/ProjectUpdatesTab.md) | [types_project](modules/types_project.md) |
| [RoadmapView.test](modules/RoadmapView.test.md) | [types_project](modules/types_project.md) |
| [RoadmapView](modules/RoadmapView.md) | [projectPortfolio](modules/projectPortfolio.md) |
| [RoadmapView](modules/RoadmapView.md) | [types_project](modules/types_project.md) |
| [SetDatesPopover](modules/SetDatesPopover.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [SetDatesPopover](modules/SetDatesPopover.md) | [planningInputService](modules/planningInputService.md) |
| [SetDatesPopover](modules/SetDatesPopover.md) | [types_project](modules/types_project.md) |
| [projectDetailShared](modules/projectDetailShared.md) | [types_project](modules/types_project.md) |
| [projectDetailShared](modules/projectDetailShared.md) | [types_release](modules/types_release.md) |
| [projectPortfolio](modules/projectPortfolio.md) | [types_project](modules/types_project.md) |
| [projectStatusStyles](modules/projectStatusStyles.md) | [tone](modules/tone.md) |
| [projectStatusStyles](modules/projectStatusStyles.md) | [types_project](modules/types_project.md) |
| [ReleaseArchiveForm](modules/ReleaseArchiveForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ReleaseArchiveForm](modules/ReleaseArchiveForm.md) | [types_release](modules/types_release.md) |
| [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md) | [types_release](modules/types_release.md) |
| [ReleaseForm](modules/ReleaseForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ReleaseForm](modules/ReleaseForm.md) | [types_release](modules/types_release.md) |
| [ReleaseForm](modules/ReleaseForm.md) | [types_task](modules/types_task.md) |
| [ReleaseMoveForm](modules/ReleaseMoveForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ReleaseMoveForm](modules/ReleaseMoveForm.md) | [types_release](modules/types_release.md) |
| [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md) | [requestSource](modules/requestSource.md) |
| [AdminAccessGate.test](modules/AdminAccessGate.test.md) | [identityService](modules/identityService.md) |
| [AdminAccessGate](modules/AdminAccessGate.md) | [AdminLockedSurface](modules/AdminLockedSurface.md) |
| [AdminMembersPanel](modules/AdminMembersPanel.md) | [identityService](modules/identityService.md) |
| [AgentAccessPanel.test](modules/AgentAccessPanel.test.md) | [types_agent](modules/types_agent.md) |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | [useAgentTeamReadiness](modules/useAgentTeamReadiness.md) |
| [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md) | [identityService](modules/identityService.md) |
| [ConnectedReadersPanel](modules/ConnectedReadersPanel.md) | [identityService](modules/identityService.md) |
| [ConstraintsPanel](modules/ConstraintsPanel.md) | [schedulingRules](modules/schedulingRules.md) |
| [EffortModifierCard.test](modules/EffortModifierCard.test.md) | [schedulingRules](modules/schedulingRules.md) |
| [EffortModifierCard](modules/EffortModifierCard.md) | [schedulingRules](modules/schedulingRules.md) |
| [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md) | [emailSettings](modules/emailSettings.md) |
| [EmailSettingsPanel](modules/EmailSettingsPanel.md) | [emailSettings](modules/emailSettings.md) |
| [EmailSettingsPanel](modules/EmailSettingsPanel.md) | [systemSettings](modules/systemSettings.md) |
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | [types_github](modules/types_github.md) |
| [GitHubSettingsPanel](modules/GitHubSettingsPanel.md) | [types_github](modules/types_github.md) |
| [GitHubSettingsPanel](modules/GitHubSettingsPanel.md) | [types_task](modules/types_task.md) |
| [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md) | [systemSettings](modules/systemSettings.md) |
| [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md) | [outboundWebhook](modules/outboundWebhook.md) |
| [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md) | [outboundWebhook](modules/outboundWebhook.md) |
| [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md) | [types_agent](modules/types_agent.md) |
| [QualificationKeysPanel](modules/QualificationKeysPanel.md) | [types_agent](modules/types_agent.md) |
| [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md) | [systemSettings](modules/systemSettings.md) |
| [RuntimeConfigSettings](modules/RuntimeConfigSettings.md) | [systemSettings](modules/systemSettings.md) |
| [SchedulingPassCard](modules/SchedulingPassCard.md) | [schedulingRules](modules/schedulingRules.md) |
| [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md) | [schedulingRules](modules/schedulingRules.md) |
| [SchedulingRulesSettings](modules/SchedulingRulesSettings.md) | [schedulingRules](modules/schedulingRules.md) |
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | [types_label](modules/types_label.md) |
| [TemplateLabelSettings](modules/TemplateLabelSettings.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TemplateLabelSettings](modules/TemplateLabelSettings.md) | [types_label](modules/types_label.md) |
| [TemplateLabelSettings](modules/TemplateLabelSettings.md) | [types_template](modules/types_template.md) |
| [WorkCalendarSettings](modules/WorkCalendarSettings.md) | [types_calendar](modules/types_calendar.md) |
| [AcceptedCriteria.test](modules/AcceptedCriteria.test.md) | [types_task](modules/types_task.md) |
| [AcceptedCriteria](modules/AcceptedCriteria.md) | [types_task](modules/types_task.md) |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | [types_task](modules/types_task.md) |
| [AssigneePicker](modules/AssigneePicker.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [AssigneePicker](modules/AssigneePicker.md) | [types_team](modules/types_team.md) |
| [AssigneeSelect](modules/AssigneeSelect.md) | [TaskRow](modules/TaskRow.md) |
| [AtRiskTaskReasons](modules/AtRiskTaskReasons.md) | [types_task](modules/types_task.md) |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | [types_task](modules/types_task.md) |
| [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md) | [types_task](modules/types_task.md) |
| [DefinitionReasonsChip](modules/DefinitionReasonsChip.md) | [taskStateChip](modules/taskStateChip.md) |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | [identityService](modules/identityService.md) |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | [types_github](modules/types_github.md) |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | [types_task](modules/types_task.md) |
| [DeliveryDependencies](modules/DeliveryDependencies.md) | [taskViewSession](modules/taskViewSession.md) |
| [DeliveryDependencies](modules/DeliveryDependencies.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [DeliveryDependencies](modules/DeliveryDependencies.md) | [types_github](modules/types_github.md) |
| [DeliveryDependencies](modules/DeliveryDependencies.md) | [types_task](modules/types_task.md) |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | [identityService](modules/identityService.md) |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | [types_github](modules/types_github.md) |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | [types_task](modules/types_task.md) |
| [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md) | [taskViewSession](modules/taskViewSession.md) |
| [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md) | [types_github](modules/types_github.md) |
| [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md) | [types_task](modules/types_task.md) |
| [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md) | [describeRefusal](modules/describeRefusal.md) |
| [GuardedTaskDrawer](modules/GuardedTaskDrawer.md) | [types_task](modules/types_task.md) |
| [ImportTasksModal](modules/ImportTasksModal.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ImportTasksModal](modules/ImportTasksModal.md) | [types_task](modules/types_task.md) |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | [types_task](modules/types_task.md) |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | [types_task](modules/types_task.md) |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | [types_team](modules/types_team.md) |
| [KanbanBoard](modules/KanbanBoard.md) | [KanbanCard](modules/KanbanCard.md) |
| [KanbanBoard](modules/KanbanBoard.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [KanbanBoard](modules/KanbanBoard.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [KanbanBoard](modules/KanbanBoard.md) | [types_task](modules/types_task.md) |
| [KanbanBoard](modules/KanbanBoard.md) | [types_team](modules/types_team.md) |
| [KanbanCard](modules/KanbanCard.md) | [types_task](modules/types_task.md) |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | [types_task](modules/types_task.md) |
| [KanbanColumn](modules/KanbanColumn.md) | [KanbanCard](modules/KanbanCard.md) |
| [KanbanColumn](modules/KanbanColumn.md) | [tone](modules/tone.md) |
| [KanbanColumn](modules/KanbanColumn.md) | [types_task](modules/types_task.md) |
| [KanbanStoppedLane](modules/KanbanStoppedLane.md) | [types_task](modules/types_task.md) |
| [MergeHoldNote](modules/MergeHoldNote.md) | [types_task](modules/types_task.md) |
| [MetricCount.test](modules/MetricCount.test.md) | [workMetrics](modules/workMetrics.md) |
| [MetricCount](modules/MetricCount.md) | [taskService](modules/taskService.md) |
| [OwnerApprovalNotice.test](modules/OwnerApprovalNotice.test.md) | [identityService](modules/identityService.md) |
| [OwnerApprovalNotice.test](modules/OwnerApprovalNotice.test.md) | [types_task](modules/types_task.md) |
| [OwnerApprovalNotice](modules/OwnerApprovalNotice.md) | [tasks_ownerApproval](modules/tasks_ownerApproval.md) |
| [OwnerApprovalNotice](modules/OwnerApprovalNotice.md) | [types_task](modules/types_task.md) |
| [PersonCapacity](modules/PersonCapacity.md) | [supplierQuota](modules/supplierQuota.md) |
| [PipelineMergeHold](modules/PipelineMergeHold.md) | [types_task](modules/types_task.md) |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | [types_agent](modules/types_agent.md) |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | [types_task](modules/types_task.md) |
| [PipelineView](modules/PipelineView.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [PipelineView](modules/PipelineView.md) | [types_task](modules/types_task.md) |
| [QuickCapture](modules/QuickCapture.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [QuickCapture](modules/QuickCapture.md) | [types_task](modules/types_task.md) |
| [QuickCapture](modules/QuickCapture.md) | [types_triage](modules/types_triage.md) |
| [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md) | [types_task](modules/types_task.md) |
| [RefusalNextStepNote](modules/RefusalNextStepNote.md) | [types_task](modules/types_task.md) |
| [RoutingCheckNotice](modules/RoutingCheckNotice.md) | [types_task](modules/types_task.md) |
| [RoutingCheckNotice](modules/RoutingCheckNotice.md) | [routingCheck](modules/routingCheck.md) |
| [SavedViewDialogs](modules/SavedViewDialogs.md) | [savedView](modules/savedView.md) |
| [SavedViewsControl](modules/SavedViewsControl.md) | [savedView](modules/savedView.md) |
| [StatusChangeControl](modules/StatusChangeControl.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [StatusChangeControl](modules/StatusChangeControl.md) | [types_task](modules/types_task.md) |
| [StoppedWork.test](modules/StoppedWork.test.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [StoppedWork.test](modules/StoppedWork.test.md) | [identityService](modules/identityService.md) |
| [StoppedWork.test](modules/StoppedWork.test.md) | [types_task](modules/types_task.md) |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | [types_task](modules/types_task.md) |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | [deliveryState](modules/deliveryState.md) |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | [types_task](modules/types_task.md) |
| [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md) | [types_task](modules/types_task.md) |
| [TaskApprovalsPanel](modules/TaskApprovalsPanel.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskApprovalsPanel](modules/TaskApprovalsPanel.md) | [types_task](modules/types_task.md) |
| [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md) | [useTaskDeliveryFacts](modules/useTaskDeliveryFacts.md) |
| [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md) | [types_gantt](modules/types_gantt.md) |
| [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md) | [types_task](modules/types_task.md) |
| [TaskBriefEditor](modules/TaskBriefEditor.md) | [types_task](modules/types_task.md) |
| [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md) | [types_task](modules/types_task.md) |
| [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md) | [routingCheck](modules/routingCheck.md) |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | [types_task](modules/types_task.md) |
| [TaskContextSummary](modules/TaskContextSummary.md) | [types_task](modules/types_task.md) |
| [TaskDiscussion](modules/TaskDiscussion.md) | [discussionService](modules/discussionService.md) |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | [types_task](modules/types_task.md) |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | [types_task](modules/types_task.md) |
| [TaskEditorDrawer](modules/TaskEditorDrawer.md) | [types_task](modules/types_task.md) |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | [types_task](modules/types_task.md) |
| [TaskEvidenceHistory](modules/TaskEvidenceHistory.md) | [types_task](modules/types_task.md) |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [TaskFiltersBar](modules/TaskFiltersBar.md) | [index](modules/index.md) |
| [TaskFiltersBar](modules/TaskFiltersBar.md) | [planningTaskIssues](modules/planningTaskIssues.md) |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | [types_task](modules/types_task.md) |
| [TaskForm.test](modules/TaskForm.test.md) | [types_task](modules/types_task.md) |
| [TaskForm.test](modules/TaskForm.test.md) | [types_template](modules/types_template.md) |
| [TaskForm](modules/TaskForm.md) | [taskEditorContract](modules/taskEditorContract.md) |
| [TaskForm](modules/TaskForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskForm](modules/TaskForm.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [TaskForm](modules/TaskForm.md) | [types_iteration](modules/types_iteration.md) |
| [TaskForm](modules/TaskForm.md) | [types_task](modules/types_task.md) |
| [TaskForm](modules/TaskForm.md) | [types_team](modules/types_team.md) |
| [TaskForm](modules/TaskForm.md) | [types_template](modules/types_template.md) |
| [TaskForm](modules/TaskForm.md) | [types_triage](modules/types_triage.md) |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | [types_task](modules/types_task.md) |
| [TaskHeldAcceptance](modules/TaskHeldAcceptance.md) | [types_task](modules/types_task.md) |
| [TaskLabelNotice](modules/TaskLabelNotice.md) | [useTaskLabels](modules/useTaskLabels.md) |
| [TaskList.labels.test](modules/TaskList.labels.test.md) | [labelLookupFixtures](modules/labelLookupFixtures.md) |
| [TaskList.labels.test](modules/TaskList.labels.test.md) | [types_label](modules/types_label.md) |
| [TaskList.labels.test](modules/TaskList.labels.test.md) | [types_task](modules/types_task.md) |
| [TaskList.test](modules/TaskList.test.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [TaskList.test](modules/TaskList.test.md) | [TaskList](modules/TaskList.md) |
| [TaskList.test](modules/TaskList.test.md) | [types_task](modules/types_task.md) |
| [TaskList](modules/TaskList.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [TaskList](modules/TaskList.md) | [TaskRow](modules/TaskRow.md) |
| [TaskList](modules/TaskList.md) | [useAgentRowFacts](modules/useAgentRowFacts.md) |
| [TaskList](modules/TaskList.md) | [types_label](modules/types_label.md) |
| [TaskList](modules/TaskList.md) | [types_task](modules/types_task.md) |
| [TaskOwnWork.test](modules/TaskOwnWork.test.md) | [identityService](modules/identityService.md) |
| [TaskOwnWork.test](modules/TaskOwnWork.test.md) | [types_task](modules/types_task.md) |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | [identityService](modules/identityService.md) |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | [types_task](modules/types_task.md) |
| [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md) | [types_task](modules/types_task.md) |
| [TaskPostponeForm](modules/TaskPostponeForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskPostponeForm](modules/TaskPostponeForm.md) | [types_task](modules/types_task.md) |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | [identityService](modules/identityService.md) |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | [types_task](modules/types_task.md) |
| [TaskPostponementPanel](modules/TaskPostponementPanel.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskPostponementPanel](modules/TaskPostponementPanel.md) | [types_task](modules/types_task.md) |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | [types_task](modules/types_task.md) |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | [types_task](modules/types_task.md) |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | [types_task](modules/types_task.md) |
| [TaskReadView.test](modules/TaskReadView.test.md) | [types_task](modules/types_task.md) |
| [TaskReadView](modules/TaskReadView.md) | [taskViewSession](modules/taskViewSession.md) |
| [TaskReadView](modules/TaskReadView.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskReadView](modules/TaskReadView.md) | [types_task](modules/types_task.md) |
| [TaskReassign.capability.test](modules/TaskReassign.capability.test.md) | [types_agent](modules/types_agent.md) |
| [TaskReassign.capability.test](modules/TaskReassign.capability.test.md) | [types_task](modules/types_task.md) |
| [TaskReassign.test](modules/TaskReassign.test.md) | [types_task](modules/types_task.md) |
| [TaskReassign](modules/TaskReassign.md) | [ModelCardsView](modules/ModelCardsView.md) |
| [TaskReassign](modules/TaskReassign.md) | [types_task](modules/types_task.md) |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | [identityService](modules/identityService.md) |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | [types_task](modules/types_task.md) |
| [TaskRecordAcceptance](modules/TaskRecordAcceptance.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskRecordAcceptance](modules/TaskRecordAcceptance.md) | [types_task](modules/types_task.md) |
| [TaskRecordProvenance](modules/TaskRecordProvenance.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskRecordProvenance](modules/TaskRecordProvenance.md) | [types_task](modules/types_task.md) |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | [identityService](modules/identityService.md) |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | [types_task](modules/types_task.md) |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | [types_task](modules/types_task.md) |
| [TaskReviewHistory](modules/TaskReviewHistory.md) | [types_task](modules/types_task.md) |
| [TaskReviewer](modules/TaskReviewer.md) | [types_task](modules/types_task.md) |
| [TaskRoutingSummary](modules/TaskRoutingSummary.md) | [types_task](modules/types_task.md) |
| [TaskRow](modules/TaskRow.md) | [taskStateChip](modules/taskStateChip.md) |
| [TaskRow](modules/TaskRow.md) | [OverflowMenu](modules/OverflowMenu.md) |
| [TaskRow](modules/TaskRow.md) | [agentDispatch](modules/agentDispatch.md) |
| [TaskRow](modules/TaskRow.md) | [types_task](modules/types_task.md) |
| [TaskSelectionBar](modules/TaskSelectionBar.md) | [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md) |
| [TaskSupersedeForm](modules/TaskSupersedeForm.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskSupersedeForm](modules/TaskSupersedeForm.md) | [types_task](modules/types_task.md) |
| [TaskTextEditorModal](modules/TaskTextEditorModal.md) | [types_task](modules/types_task.md) |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | [types_task](modules/types_task.md) |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | [types_task](modules/types_task.md) |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | [describeRefusal](modules/describeRefusal.md) |
| [TaskViewOptions](modules/TaskViewOptions.md) | [TaskList](modules/TaskList.md) |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | [types_task](modules/types_task.md) |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | [TaskApprovalsPanel](modules/TaskApprovalsPanel.md) |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | [planningInputService](modules/planningInputService.md) |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | [types_iteration](modules/types_iteration.md) |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | [types_task](modules/types_task.md) |
| [TimeEntriesPanel](modules/TimeEntriesPanel.md) | [timeEntryService](modules/timeEntryService.md) |
| [WaitingWorkNotice.test](modules/WaitingWorkNotice.test.md) | [types_agent](modules/types_agent.md) |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | [connectAgent](modules/connectAgent.md) |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | [types_agent](modules/types_agent.md) |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | [types_task](modules/types_task.md) |
| [WorkMetricsLine](modules/WorkMetricsLine.md) | [taskService](modules/taskService.md) |
| [WorkMetricsLine](modules/WorkMetricsLine.md) | [workMetrics](modules/workMetrics.md) |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | [types_agent](modules/types_agent.md) |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | [types_gantt](modules/types_gantt.md) |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | [types_task](modules/types_task.md) |
| [claimExpiry.test](modules/claimExpiry.test.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [claimExpiry.test](modules/claimExpiry.test.md) | [types_gantt](modules/types_gantt.md) |
| [claimExpiry.test](modules/claimExpiry.test.md) | [types_task](modules/types_task.md) |
| [closedAcceptance](modules/closedAcceptance.md) | [types_task](modules/types_task.md) |
| [deliveryCases.test](modules/deliveryCases.test.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [deliveryCases.test](modules/deliveryCases.test.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [deliveryCases.test](modules/deliveryCases.test.md) | [types_gantt](modules/types_gantt.md) |
| [deliveryCases.test](modules/deliveryCases.test.md) | [types_task](modules/types_task.md) |
| [deliveryLabels.test](modules/deliveryLabels.test.md) | [types_gantt](modules/types_gantt.md) |
| [deliveryLabels.test](modules/deliveryLabels.test.md) | [types_task](modules/types_task.md) |
| [deliveryReads.test](modules/deliveryReads.test.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [deliveryReads.test](modules/deliveryReads.test.md) | [types_gantt](modules/types_gantt.md) |
| [deliveryReads.test](modules/deliveryReads.test.md) | [types_task](modules/types_task.md) |
| [effortDisplay.test](modules/effortDisplay.test.md) | [usePipelineBoard](modules/usePipelineBoard.md) |
| [effortDisplay.test](modules/effortDisplay.test.md) | [types_gantt](modules/types_gantt.md) |
| [effortDisplay.test](modules/effortDisplay.test.md) | [types_project](modules/types_project.md) |
| [effortDisplay.test](modules/effortDisplay.test.md) | [types_task](modules/types_task.md) |
| [heldAcceptance](modules/heldAcceptance.md) | [types_task](modules/types_task.md) |
| [tasks_ownerApproval](modules/tasks_ownerApproval.md) | [types_task](modules/types_task.md) |
| [taskDraftStorage](modules/taskDraftStorage.md) | [taskEditorContract](modules/taskEditorContract.md) |
| [taskEditorContract](modules/taskEditorContract.md) | [types_task](modules/types_task.md) |
| [taskEditorSnapshot](modules/taskEditorSnapshot.md) | [types_task](modules/types_task.md) |
| [taskRowParts](modules/taskRowParts.md) | [taskStateChip](modules/taskStateChip.md) |
| [taskRowParts](modules/taskRowParts.md) | [agentDispatch](modules/agentDispatch.md) |
| [taskRowValues](modules/taskRowValues.md) | [types_task](modules/types_task.md) |
| [taskSearchResults](modules/taskSearchResults.md) | [types_task](modules/types_task.md) |
| [taskStateChip](modules/taskStateChip.md) | [deliveryState](modules/deliveryState.md) |
| [taskStateChip](modules/taskStateChip.md) | [types_task](modules/types_task.md) |
| [useAgentRowFacts](modules/useAgentRowFacts.md) | [TaskRow](modules/TaskRow.md) |
| [useAgentRowFacts](modules/useAgentRowFacts.md) | [agentDispatch](modules/agentDispatch.md) |
| [useAgentRowFacts](modules/useAgentRowFacts.md) | [deliveryState](modules/deliveryState.md) |
| [useAgentRowFacts](modules/useAgentRowFacts.md) | [types_task](modules/types_task.md) |
| [useIterationRowData](modules/useIterationRowData.md) | [TaskRow](modules/TaskRow.md) |
| [useIterationRowData](modules/useIterationRowData.md) | [types_task](modules/types_task.md) |
| [usePipeline](modules/usePipeline.md) | [workScope](modules/workScope.md) |
| [usePipelineBoard](modules/usePipelineBoard.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [usePipelineBoard](modules/usePipelineBoard.md) | [workScope](modules/workScope.md) |
| [usePipelineBoard](modules/usePipelineBoard.md) | [types_agent](modules/types_agent.md) |
| [useSavedViewManager](modules/useSavedViewManager.md) | [SavedViewDialogs](modules/SavedViewDialogs.md) |
| [useSavedViewManager](modules/useSavedViewManager.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [useSavedViewManager](modules/useSavedViewManager.md) | [TaskList](modules/TaskList.md) |
| [useSavedViewManager](modules/useSavedViewManager.md) | [savedView](modules/savedView.md) |
| [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md) | [useTaskDeliveryFacts](modules/useTaskDeliveryFacts.md) |
| [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md) | [types_gantt](modules/types_gantt.md) |
| [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md) | [types_task](modules/types_task.md) |
| [useTaskDeliveryFacts](modules/useTaskDeliveryFacts.md) | [types_task](modules/types_task.md) |
| [useTaskLabels](modules/useTaskLabels.md) | [types_label](modules/types_label.md) |
| [useTaskReviewer](modules/useTaskReviewer.md) | [types_task](modules/types_task.md) |
| [useTaskRowEdits](modules/useTaskRowEdits.md) | [TaskRow](modules/TaskRow.md) |
| [useTaskRowEdits](modules/useTaskRowEdits.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [useTaskRowEdits](modules/useTaskRowEdits.md) | [types_task](modules/types_task.md) |
| [useTaskRowEdits](modules/useTaskRowEdits.md) | [types_team](modules/types_team.md) |
| [useWaitingWork](modules/useWaitingWork.md) | [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) |
| [useWaitingWork](modules/useWaitingWork.md) | [types_task](modules/types_task.md) |
| [ActorDirectoryBrowser](modules/ActorDirectoryBrowser.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [AgentManifestWorkflow.failures.test](modules/AgentManifestWorkflow.failures.test.md) | [types_agent](modules/types_agent.md) |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | [types_agent](modules/types_agent.md) |
| [AgentManifestWorkflow](modules/AgentManifestWorkflow.md) | [manifestLocations](modules/manifestLocations.md) |
| [AgentManifestWorkflow](modules/AgentManifestWorkflow.md) | [statusScopes](modules/statusScopes.md) |
| [AgentManifestWorkflow](modules/AgentManifestWorkflow.md) | [types_agent](modules/types_agent.md) |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | [types_agent](modules/types_agent.md) |
| [AgentModelAdministration](modules/AgentModelAdministration.md) | [auditedChange](modules/auditedChange.md) |
| [AgentModelAdministration](modules/AgentModelAdministration.md) | [OverflowMenu](modules/OverflowMenu.md) |
| [AgentModelAdministration](modules/AgentModelAdministration.md) | [types_agent](modules/types_agent.md) |
| [AgentQuotaCoveragePanel](modules/AgentQuotaCoveragePanel.md) | [supplierQuota](modules/supplierQuota.md) |
| [AgentQuotaSourceFields](modules/AgentQuotaSourceFields.md) | [supplierQuota](modules/supplierQuota.md) |
| [AgentTeams](modules/AgentTeams.md) | [types_agent](modules/types_agent.md) |
| [AgentWaitingRemovalDialog](modules/AgentWaitingRemovalDialog.md) | [types_agent](modules/types_agent.md) |
| [AuditedChangeDialog](modules/AuditedChangeDialog.md) | [auditedChange](modules/auditedChange.md) |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | [types_agent](modules/types_agent.md) |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | [types_team](modules/types_team.md) |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | [connectAgent](modules/connectAgent.md) |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | [requestFailure](modules/requestFailure.md) |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | [types_agent](modules/types_agent.md) |
| [ConnectSupplierAccount](modules/ConnectSupplierAccount.md) | [supplierQuota](modules/supplierQuota.md) |
| [ConnectionState](modules/ConnectionState.md) | [connectAgent](modules/connectAgent.md) |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | [types_agent](modules/types_agent.md) |
| [ConnectionSteps](modules/ConnectionSteps.md) | [connectAgent](modules/connectAgent.md) |
| [ConnectionSteps](modules/ConnectionSteps.md) | [types_agent](modules/types_agent.md) |
| [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md) | [types_agent](modules/types_agent.md) |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | [types_team](modules/types_team.md) |
| [ImportTeamModal](modules/ImportTeamModal.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ModelBindings](modules/ModelBindings.md) | [types_agent](modules/types_agent.md) |
| [ModelCardManagement](modules/ModelCardManagement.md) | [types_agent](modules/types_agent.md) |
| [ModelCardsView.test](modules/ModelCardsView.test.md) | [types_agent](modules/types_agent.md) |
| [ModelCardsView](modules/ModelCardsView.md) | [modelCardsModel](modules/modelCardsModel.md) |
| [ModelCardsView](modules/ModelCardsView.md) | [types_agent](modules/types_agent.md) |
| [ModelCatalog](modules/ModelCatalog.md) | [types_agent](modules/types_agent.md) |
| [ModelCleanupDialog](modules/ModelCleanupDialog.md) | [teamService](modules/teamService.md) |
| [OperatingTeams.test](modules/OperatingTeams.test.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [OperatingTeams](modules/OperatingTeams.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [PMHarnessPanel](modules/PMHarnessPanel.md) | [connectAgent](modules/connectAgent.md) |
| [PMHarnessPanel](modules/PMHarnessPanel.md) | [types_agent](modules/types_agent.md) |
| [PMProjectOwnership](modules/PMProjectOwnership.md) | [types_agent](modules/types_agent.md) |
| [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md) | [types_team](modules/types_team.md) |
| [ProfileMergeDialog](modules/ProfileMergeDialog.md) | [types_team](modules/types_team.md) |
| [ProfileSetupKey](modules/ProfileSetupKey.md) | [types_team](modules/types_team.md) |
| [QuotaAccountAgents](modules/QuotaAccountAgents.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaAccountPanel](modules/QuotaAccountPanel.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaAdministration.test](modules/QuotaAdministration.test.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaAdministration](modules/QuotaAdministration.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaCostLimits](modules/QuotaCostLimits.md) | [QuotaChangeDialog](modules/QuotaChangeDialog.md) |
| [QuotaCostLimits](modules/QuotaCostLimits.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaLedger](modules/QuotaLedger.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaModelWeights](modules/QuotaModelWeights.md) | [supplierQuota](modules/supplierQuota.md) |
| [QuotaWindowRow](modules/QuotaWindowRow.md) | [supplierQuota](modules/supplierQuota.md) |
| [RegisterAgentDialog](modules/RegisterAgentDialog.md) | [types_agent](modules/types_agent.md) |
| [RegisterAgentDialog](modules/RegisterAgentDialog.md) | [supplierQuota](modules/supplierQuota.md) |
| [RequestFailureText](modules/RequestFailureText.md) | [requestFailure](modules/requestFailure.md) |
| [RuntimeIdentity](modules/RuntimeIdentity.md) | [types_agent](modules/types_agent.md) |
| [TaskModelPicker.test](modules/TaskModelPicker.test.md) | [types_task](modules/types_task.md) |
| [TaskModelPicker](modules/TaskModelPicker.md) | [types_task](modules/types_task.md) |
| [TeamConnect](modules/TeamConnect.md) | [ConnectAgentSteps](modules/ConnectAgentSteps.md) |
| [TeamConnect](modules/TeamConnect.md) | [types_agent](modules/types_agent.md) |
| [TeamDirectory](modules/TeamDirectory.md) | [directoryModel](modules/directoryModel.md) |
| [TeamDirectory](modules/TeamDirectory.md) | [index](modules/index.md) |
| [TeamManifestForm](modules/TeamManifestForm.md) | [connectAgent](modules/connectAgent.md) |
| [TeamManifestForm](modules/TeamManifestForm.md) | [types_agent](modules/types_agent.md) |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | [directoryModel](modules/directoryModel.md) |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | [types_agent](modules/types_agent.md) |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | [types_team](modules/types_team.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [directoryModel](modules/directoryModel.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [planningInputService](modules/planningInputService.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [types_agent](modules/types_agent.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [supplierQuota](modules/supplierQuota.md) |
| [TeamProfileManager](modules/TeamProfileManager.md) | [types_team](modules/types_team.md) |
| [TeamRecordLink](modules/TeamRecordLink.md) | [teamRecords](modules/teamRecords.md) |
| [TeamRequestAdvice.test](modules/TeamRequestAdvice.test.md) | [types_agent](modules/types_agent.md) |
| [TeamRequestRefusals.test](modules/TeamRequestRefusals.test.md) | [types_agent](modules/types_agent.md) |
| [TeamReview](modules/TeamReview.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [VacationCsvImport](modules/VacationCsvImport.md) | [planningInputService](modules/planningInputService.md) |
| [auditedChange](modules/auditedChange.md) | [types_agent](modules/types_agent.md) |
| [directoryModel.test](modules/directoryModel.test.md) | [types_agent](modules/types_agent.md) |
| [directoryModel.test](modules/directoryModel.test.md) | [types_team](modules/types_team.md) |
| [directoryModel](modules/directoryModel.md) | [connectAgent](modules/connectAgent.md) |
| [directoryModel](modules/directoryModel.md) | [types_agent](modules/types_agent.md) |
| [directoryModel](modules/directoryModel.md) | [types_team](modules/types_team.md) |
| [modelCardsModel](modules/modelCardsModel.md) | [types_agent](modules/types_agent.md) |
| [modelCardsModel](modules/modelCardsModel.md) | [types_task](modules/types_task.md) |
| [quotaAdminModel](modules/quotaAdminModel.md) | [quota](modules/quota.md) |
| [quotaAdminModel](modules/quotaAdminModel.md) | [supplierQuota](modules/supplierQuota.md) |
| [quotaCoverageModel](modules/quotaCoverageModel.md) | [supplierQuota](modules/supplierQuota.md) |
| [roleAssignmentModes](modules/roleAssignmentModes.md) | [types_team](modules/types_team.md) |
| [ConvertTriageDrawer](modules/ConvertTriageDrawer.md) | [types_iteration](modules/types_iteration.md) |
| [ConvertTriageDrawer](modules/ConvertTriageDrawer.md) | [types_project](modules/types_project.md) |
| [ConvertTriageDrawer](modules/ConvertTriageDrawer.md) | [types_team](modules/types_team.md) |
| [ConvertTriageDrawer](modules/ConvertTriageDrawer.md) | [types_triage](modules/types_triage.md) |
| [CreateTriageDrawer](modules/CreateTriageDrawer.md) | [types_iteration](modules/types_iteration.md) |
| [CreateTriageDrawer](modules/CreateTriageDrawer.md) | [types_project](modules/types_project.md) |
| [CreateTriageDrawer](modules/CreateTriageDrawer.md) | [types_template](modules/types_template.md) |
| [CreateTriageDrawer](modules/CreateTriageDrawer.md) | [types_triage](modules/types_triage.md) |
| [StatusPill](modules/StatusPill.md) | [types_triage](modules/types_triage.md) |
| [TriageActionModal](modules/TriageActionModal.md) | [triageUtils](modules/triageUtils.md) |
| [TriageActionModal](modules/TriageActionModal.md) | [types_iteration](modules/types_iteration.md) |
| [TriageActionModal](modules/TriageActionModal.md) | [types_triage](modules/types_triage.md) |
| [TriageConvertSource](modules/TriageConvertSource.md) | [types_triage](modules/types_triage.md) |
| [TriageDetailPanel](modules/TriageDetailPanel.md) | [triageUtils](modules/triageUtils.md) |
| [TriageDetailPanel](modules/TriageDetailPanel.md) | [types_triage](modules/types_triage.md) |
| [TriageDraftPreview](modules/TriageDraftPreview.md) | [types_task](modules/types_task.md) |
| [TriageDraftPreview](modules/TriageDraftPreview.md) | [types_triage](modules/types_triage.md) |
| [TriageList.test](modules/TriageList.test.md) | [types_triage](modules/types_triage.md) |
| [TriageList](modules/TriageList.md) | [types_triage](modules/types_triage.md) |
| [TriageRow](modules/TriageRow.md) | [types_triage](modules/types_triage.md) |
| [TriageSuggestions](modules/TriageSuggestions.md) | [types_triage](modules/types_triage.md) |
| [triageUtils.test](modules/triageUtils.test.md) | [triageUtils](modules/triageUtils.md) |
| [triageUtils.test](modules/triageUtils.test.md) | [savedView](modules/savedView.md) |
| [triageUtils](modules/triageUtils.md) | [savedView](modules/savedView.md) |
| [triageUtils](modules/triageUtils.md) | [types_task](modules/types_task.md) |
| [triageUtils](modules/triageUtils.md) | [types_triage](modules/types_triage.md) |
| [triageViewDraft](modules/triageViewDraft.md) | [triageUtils](modules/triageUtils.md) |
| [triageViewList](modules/triageViewList.md) | [savedView](modules/savedView.md) |
| [useTriageSavedView](modules/useTriageSavedView.md) | [SavedViewsControl](modules/SavedViewsControl.md) |
| [useTriageSavedView](modules/useTriageSavedView.md) | [TriageViewMessages](modules/TriageViewMessages.md) |
| [useTriageSavedView](modules/useTriageSavedView.md) | [triageUtils](modules/triageUtils.md) |
| [useTriageSavedView](modules/useTriageSavedView.md) | [triageViewList](modules/triageViewList.md) |
| [useTriageSavedView](modules/useTriageSavedView.md) | [savedView](modules/savedView.md) |
| [FilterBar.test](modules/FilterBar.test.md) | [FilterBar](modules/FilterBar.md) |
| [OverflowMenu](modules/OverflowMenu.md) | [buttonStyles](modules/buttonStyles.md) |
| [PageLayout](modules/PageLayout.md) | [OverflowMenu](modules/OverflowMenu.md) |
| [Pill](modules/Pill.md) | [tone](modules/tone.md) |
| [StatusSegmentStrip](modules/StatusSegmentStrip.md) | [tone](modules/tone.md) |
| [ViewSwitch](modules/ViewSwitch.md) | [SegmentedControl](modules/SegmentedControl.md) |
| [tone](modules/tone.md) | [types_task](modules/types_task.md) |
| [MutationSuccessFeedback](modules/MutationSuccessFeedback.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [agentDispatch.test](modules/agentDispatch.test.md) | [agentDispatch](modules/agentDispatch.md) |
| [agentDispatch](modules/agentDispatch.md) | [deliveryState](modules/deliveryState.md) |
| [agentDispatch](modules/agentDispatch.md) | [types_task](modules/types_task.md) |
| [connectAgent.test](modules/connectAgent.test.md) | [types_agent](modules/types_agent.md) |
| [connectAgent](modules/connectAgent.md) | [manifestLocations](modules/manifestLocations.md) |
| [connectAgent](modules/connectAgent.md) | [types_agent](modules/types_agent.md) |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | [types_agent](modules/types_agent.md) |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | [types_agent](modules/types_agent.md) |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | [types_agent](modules/types_agent.md) |
| [requestFailure](modules/requestFailure.md) | [manifestLocations](modules/manifestLocations.md) |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | [types_agent](modules/types_agent.md) |
| [statusScopes.test](modules/statusScopes.test.md) | [types_agent](modules/types_agent.md) |
| [statusScopes](modules/statusScopes.md) | [types_agent](modules/types_agent.md) |
| [teamQueries](modules/teamQueries.md) | [types_agent](modules/types_agent.md) |
| [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) | [connectAgent](modules/connectAgent.md) |
| [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) | [types_agent](modules/types_agent.md) |
| [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) | [types_task](modules/types_task.md) |
| [deliveryState.test](modules/deliveryState.test.md) | [deliveryState](modules/deliveryState.md) |
| [deliveryState.test](modules/deliveryState.test.md) | [types_task](modules/types_task.md) |
| [deliveryState](modules/deliveryState.md) | [types_task](modules/types_task.md) |
| [CreateProjectModal](modules/CreateProjectModal.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [CreateProjectModal](modules/CreateProjectModal.md) | [types_project](modules/types_project.md) |
| [FirstRunLanding.test](modules/FirstRunLanding.test.md) | [types_project](modules/types_project.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [identityService](modules/identityService.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [operatingTeamService](modules/operatingTeamService.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [types_iteration](modules/types_iteration.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [types_project](modules/types_project.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [types_task](modules/types_task.md) |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | [types_team](modules/types_team.md) |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | [identityService](modules/identityService.md) |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | [types_iteration](modules/types_iteration.md) |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | [types_project](modules/types_project.md) |
| [GetStartedPanel](modules/GetStartedPanel.md) | [firstRunSteps](modules/firstRunSteps.md) |
| [GetStartedPanel](modules/GetStartedPanel.md) | [useFirstRunProgress](modules/useFirstRunProgress.md) |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | [firstRunSteps](modules/firstRunSteps.md) |
| [NextStepEmptyState](modules/NextStepEmptyState.md) | [useNextSetupAction](modules/useNextSetupAction.md) |
| [SampleProjectAction](modules/SampleProjectAction.md) | [sampleProject](modules/sampleProject.md) |
| [SampleProjectAction](modules/SampleProjectAction.md) | [workScope](modules/workScope.md) |
| [firstRunSteps](modules/firstRunSteps.md) | [planningReturn](modules/planningReturn.md) |
| [sampleProject.fixture](modules/sampleProject.fixture.md) | [types_task](modules/types_task.md) |
| [sampleProject.test](modules/sampleProject.test.md) | [sampleProject](modules/sampleProject.md) |
| [sampleProject.test](modules/sampleProject.test.md) | [identityService](modules/identityService.md) |
| [sampleProject.test](modules/sampleProject.test.md) | [types_project](modules/types_project.md) |
| [sampleProject](modules/sampleProject.md) | [identityService](modules/identityService.md) |
| [sampleProject](modules/sampleProject.md) | [workScope](modules/workScope.md) |
| [sampleProjectStore](modules/sampleProjectStore.md) | [sampleProject](modules/sampleProject.md) |
| [useFirstRunProgress](modules/useFirstRunProgress.md) | [firstRunSteps](modules/firstRunSteps.md) |
| [useFirstRunProgress](modules/useFirstRunProgress.md) | [types_iteration](modules/types_iteration.md) |
| [IdentityProvider.language.test](modules/IdentityProvider.language.test.md) | [systemSettings](modules/systemSettings.md) |
| [IdentityProvider](modules/IdentityProvider.md) | [identityService](modules/identityService.md) |
| [IdentityProvider](modules/IdentityProvider.md) | [agentAccess](modules/agentAccess.md) |
| [LocalProfilePicker](modules/LocalProfilePicker.md) | [identityService](modules/identityService.md) |
| [adminState](modules/adminState.md) | [identityService](modules/identityService.md) |
| [identityContext](modules/identityContext.md) | [identityService](modules/identityService.md) |
| [useReadOnly.test](modules/useReadOnly.test.md) | [identityService](modules/identityService.md) |
| [useReadOnly](modules/useReadOnly.md) | [identityService](modules/identityService.md) |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [overviewBacklog](modules/overviewBacklog.md) | [types_task](modules/types_task.md) |
| [overviewSignals.test](modules/overviewSignals.test.md) | [types_iteration](modules/types_iteration.md) |
| [overviewSignals.test](modules/overviewSignals.test.md) | [types_task](modules/types_task.md) |
| [overviewSignals](modules/overviewSignals.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [overviewSignals](modules/overviewSignals.md) | [workScope](modules/workScope.md) |
| [overviewSignals](modules/overviewSignals.md) | [types_agent](modules/types_agent.md) |
| [overviewSignals](modules/overviewSignals.md) | [types_iteration](modules/types_iteration.md) |
| [overviewSignals](modules/overviewSignals.md) | [types_task](modules/types_task.md) |
| [assignmentOptions](modules/assignmentOptions.md) | [types_task](modules/types_task.md) |
| [assignmentOptions](modules/assignmentOptions.md) | [types_team](modules/types_team.md) |
| [atRiskReasons](modules/atRiskReasons.md) | [types_task](modules/types_task.md) |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | [planningMasters_masters](modules/planningMasters_masters.md) |
| [planningMasters_masters](modules/planningMasters_masters.md) | [planningReturn](modules/planningReturn.md) |
| [planningMasters_masters](modules/planningMasters_masters.md) | [planningTaskIssues](modules/planningTaskIssues.md) |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | [planningMasters_masters](modules/planningMasters_masters.md) |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | [types_iteration](modules/types_iteration.md) |
| [planCheckpoints](modules/planCheckpoints.md) | [planningReturn](modules/planningReturn.md) |
| [planCheckpoints](modules/planCheckpoints.md) | [types_iteration](modules/types_iteration.md) |
| [planEvidence](modules/planEvidence.md) | [planningMasters_masters](modules/planningMasters_masters.md) |
| [planEvidence](modules/planEvidence.md) | [planningReturn](modules/planningReturn.md) |
| [planEvidence](modules/planEvidence.md) | [planningTaskIssues](modules/planningTaskIssues.md) |
| [planEvidence](modules/planEvidence.md) | [types_iteration](modules/types_iteration.md) |
| [planProgress.test](modules/planProgress.test.md) | [types_iteration](modules/types_iteration.md) |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | [types_task](modules/types_task.md) |
| [planningTaskIssues](modules/planningTaskIssues.md) | [planningReturn](modules/planningReturn.md) |
| [planningTaskIssues](modules/planningTaskIssues.md) | [types_task](modules/types_task.md) |
| [scheduleApply.test](modules/scheduleApply.test.md) | [scheduleApply](modules/scheduleApply.md) |
| [scheduleApply.test](modules/scheduleApply.test.md) | [types_gantt](modules/types_gantt.md) |
| [scheduleApply](modules/scheduleApply.md) | [types_gantt](modules/types_gantt.md) |
| [scheduleCapacityIssues](modules/scheduleCapacityIssues.md) | [types_gantt](modules/types_gantt.md) |
| [scheduleEvidence](modules/scheduleEvidence.md) | [types_gantt](modules/types_gantt.md) |
| [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md) | [types_team](modules/types_team.md) |
| [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md) | [types_iteration](modules/types_iteration.md) |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | [types_gantt](modules/types_gantt.md) |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | [types_iteration](modules/types_iteration.md) |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | [types_task](modules/types_task.md) |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | [types_team](modules/types_team.md) |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | [planningMasters_masters](modules/planningMasters_masters.md) |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | [types_gantt](modules/types_gantt.md) |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | [types_iteration](modules/types_iteration.md) |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | [types_task](modules/types_task.md) |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | [types_team](modules/types_team.md) |
| [frontend_src_features_quotaReading](modules/frontend_src_features_quotaReading.md) | [supplierQuota](modules/supplierQuota.md) |
| [taskViewParams](modules/taskViewParams.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [taskViewParams](modules/taskViewParams.md) | [TaskList](modules/TaskList.md) |
| [taskViewState](modules/taskViewState.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [taskViewState](modules/taskViewState.md) | [TaskList](modules/TaskList.md) |
| [taskViewState](modules/taskViewState.md) | [savedView](modules/savedView.md) |
| [planningLinks.test](modules/planningLinks.test.md) | [types_iteration](modules/types_iteration.md) |
| [scopeStore](modules/scopeStore.md) | [workScope](modules/workScope.md) |
| [useScopeLink](modules/useScopeLink.md) | [scopeStore](modules/scopeStore.md) |
| [useScopeLink](modules/useScopeLink.md) | [workScope](modules/workScope.md) |
| [useWorkScope.test](modules/useWorkScope.test.md) | [useWorkScope](modules/useWorkScope.md) |
| [useWorkScope](modules/useWorkScope.md) | [scopeStore](modules/scopeStore.md) |
| [useWorkScope](modules/useWorkScope.md) | [workScope](modules/workScope.md) |
| [workScope](modules/workScope.md) | [destinations](modules/destinations.md) |
| [taskTransitions](modules/taskTransitions.md) | [types_task](modules/types_task.md) |
| [usePlanningObservation](modules/usePlanningObservation.md) | [planningInputService](modules/planningInputService.md) |
| [useAdminView.test](modules/useAdminView.test.md) | [identityService](modules/identityService.md) |
| [schedulingDisplay](modules/schedulingDisplay.md) | [schedulingRules](modules/schedulingRules.md) |
| [seedDisplay.test](modules/seedDisplay.test.md) | [types_label](modules/types_label.md) |
| [seedDisplay.test](modules/seedDisplay.test.md) | [savedView](modules/savedView.md) |
| [seedDisplay.test](modules/seedDisplay.test.md) | [types_template](modules/types_template.md) |
| [seedDisplay](modules/seedDisplay.md) | [types_github](modules/types_github.md) |
| [seedDisplay](modules/seedDisplay.md) | [types_label](modules/types_label.md) |
| [seedDisplay](modules/seedDisplay.md) | [savedView](modules/savedView.md) |
| [seedDisplay](modules/seedDisplay.md) | [types_template](modules/types_template.md) |
| [helpContexts](modules/helpContexts.md) | [destinations](modules/destinations.md) |
| [helpContexts](modules/helpContexts.md) | [routeModules](modules/routeModules.md) |
| [routeModules](modules/routeModules.md) | [destinations](modules/destinations.md) |
| [workspaces](modules/workspaces.md) | [destinations](modules/destinations.md) |
| [GanttPage.test](modules/GanttPage.test.md) | [types_gantt](modules/types_gantt.md) |
| [GanttPage.test](modules/GanttPage.test.md) | [types_iteration](modules/types_iteration.md) |
| [GanttPage](modules/GanttPage.md) | [OverflowMenu](modules/OverflowMenu.md) |
| [GanttPage](modules/GanttPage.md) | [snapshotService](modules/snapshotService.md) |
| [GanttPage](modules/GanttPage.md) | [types_gantt](modules/types_gantt.md) |
| [GanttPage](modules/GanttPage.md) | [types_iteration](modules/types_iteration.md) |
| [GanttPage](modules/GanttPage.md) | [types_task](modules/types_task.md) |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | [types_task](modules/types_task.md) |
| [MyWorkPage](modules/MyWorkPage.md) | [taskStateChip](modules/taskStateChip.md) |
| [MyWorkPage](modules/MyWorkPage.md) | [types_task](modules/types_task.md) |
| [OverviewPage.test](modules/OverviewPage.test.md) | [types_agent](modules/types_agent.md) |
| [OverviewPage.test](modules/OverviewPage.test.md) | [types_iteration](modules/types_iteration.md) |
| [OverviewPage.test](modules/OverviewPage.test.md) | [types_task](modules/types_task.md) |
| [OverviewPage](modules/OverviewPage.md) | [tone](modules/tone.md) |
| [OverviewPage](modules/OverviewPage.md) | [overviewSignals](modules/overviewSignals.md) |
| [OverviewPage](modules/OverviewPage.md) | [workScope](modules/workScope.md) |
| [OverviewPage](modules/OverviewPage.md) | [types_iteration](modules/types_iteration.md) |
| [OverviewPage](modules/OverviewPage.md) | [types_task](modules/types_task.md) |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | [types_agent](modules/types_agent.md) |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | [types_task](modules/types_task.md) |
| [PlanIterations.test](modules/PlanIterations.test.md) | [types_iteration](modules/types_iteration.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [types_gantt](modules/types_gantt.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [types_iteration](modules/types_iteration.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [quota](modules/quota.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [supplierQuota](modules/supplierQuota.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [types_task](modules/types_task.md) |
| [PlanPage.test](modules/PlanPage.test.md) | [types_team](modules/types_team.md) |
| [PlanPage](modules/PlanPage.md) | [planCheckpoints](modules/planCheckpoints.md) |
| [PlanPage](modules/PlanPage.md) | [planningReturn](modules/planningReturn.md) |
| [PlanPage](modules/PlanPage.md) | [usePlanningReadiness](modules/usePlanningReadiness.md) |
| [PlanPage](modules/PlanPage.md) | [types_iteration](modules/types_iteration.md) |
| [PlanPage](modules/PlanPage.md) | [types_task](modules/types_task.md) |
| [PlanPage](modules/PlanPage.md) | [types_team](modules/types_team.md) |
| [PlanSharePage](modules/PlanSharePage.md) | [planShareService](modules/planShareService.md) |
| [ProjectDetailPage](modules/ProjectDetailPage.md) | [projectDetailShared](modules/projectDetailShared.md) |
| [ProjectDetailPage](modules/ProjectDetailPage.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ProjectDetailPage](modules/ProjectDetailPage.md) | [planningInputService](modules/planningInputService.md) |
| [ProjectDetailPage](modules/ProjectDetailPage.md) | [types_project](modules/types_project.md) |
| [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md) | [types_release](modules/types_release.md) |
| [ProjectsPage](modules/ProjectsPage.md) | [projectPortfolio](modules/projectPortfolio.md) |
| [ProjectsPage](modules/ProjectsPage.md) | [index](modules/index.md) |
| [ProjectsPage](modules/ProjectsPage.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [ProjectsPage](modules/ProjectsPage.md) | [types_project](modules/types_project.md) |
| [ProjectsPage](modules/ProjectsPage.md) | [savedView](modules/savedView.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [settingsFieldLabels](modules/settingsFieldLabels.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [identityService](modules/identityService.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [types_github](modules/types_github.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [types_label](modules/types_label.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [outboundWebhook](modules/outboundWebhook.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [schedulingRules](modules/schedulingRules.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [systemSettings](modules/systemSettings.md) |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | [types_template](modules/types_template.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [identityService](modules/identityService.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [types_github](modules/types_github.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [types_label](modules/types_label.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [outboundWebhook](modules/outboundWebhook.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [schedulingRules](modules/schedulingRules.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [systemSettings](modules/systemSettings.md) |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | [types_template](modules/types_template.md) |
| [SettingsPage](modules/SettingsPage.md) | [settingsFieldLabels](modules/settingsFieldLabels.md) |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | [identityService](modules/identityService.md) |
| [TasksPage.address.test](modules/TasksPage.address.test.md) | [savedView](modules/savedView.md) |
| [TasksPage.address.test](modules/TasksPage.address.test.md) | [types_task](modules/types_task.md) |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | [types_task](modules/types_task.md) |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | [labelLookupFixtures](modules/labelLookupFixtures.md) |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | [types_label](modules/types_label.md) |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | [savedView](modules/savedView.md) |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | [types_task](modules/types_task.md) |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | [types_agent](modules/types_agent.md) |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | [types_task](modules/types_task.md) |
| [TasksPage.test](modules/TasksPage.test.md) | [types_task](modules/types_task.md) |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | [types_label](modules/types_label.md) |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | [savedView](modules/savedView.md) |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | [types_task](modules/types_task.md) |
| [TasksPage](modules/TasksPage.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [TasksPage](modules/TasksPage.md) | [TaskList](modules/TaskList.md) |
| [TasksPage](modules/TasksPage.md) | [workScope](modules/workScope.md) |
| [TasksPage](modules/TasksPage.md) | [savedView](modules/savedView.md) |
| [TasksPage](modules/TasksPage.md) | [types_task](modules/types_task.md) |
| [TeamPage.test](modules/TeamPage.test.md) | [types_agent](modules/types_agent.md) |
| [TeamPage.test](modules/TeamPage.test.md) | [types_team](modules/types_team.md) |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | [types_agent](modules/types_agent.md) |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | [types_team](modules/types_team.md) |
| [TeamPage](modules/TeamPage.md) | [AgentModelAdministration](modules/AgentModelAdministration.md) |
| [TeamPage](modules/TeamPage.md) | [TeamConnect](modules/TeamConnect.md) |
| [TeamPage](modules/TeamPage.md) | [TeamDirectory](modules/TeamDirectory.md) |
| [TriagePage.test](modules/TriagePage.test.md) | [types_iteration](modules/types_iteration.md) |
| [TriagePage.test](modules/TriagePage.test.md) | [types_project](modules/types_project.md) |
| [TriagePage.test](modules/TriagePage.test.md) | [types_triage](modules/types_triage.md) |
| [TriagePage](modules/TriagePage.md) | [triageUtils](modules/triageUtils.md) |
| [TriagePage](modules/TriagePage.md) | [mutationFeedback](modules/mutationFeedback.md) |
| [TriagePage](modules/TriagePage.md) | [types_triage](modules/types_triage.md) |
| [TriagePage.views.test](modules/TriagePage.views.test.md) | [identityService](modules/identityService.md) |
| [TriagePage.views.test](modules/TriagePage.views.test.md) | [savedView](modules/savedView.md) |
| [TriagePage.views.test](modules/TriagePage.views.test.md) | [types_triage](modules/types_triage.md) |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | [identityService](modules/identityService.md) |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | [types_project](modules/types_project.md) |
| [agentService.contract.test](modules/agentService.contract.test.md) | [apiContract](modules/apiContract.md) |
| [agentService.contract.test](modules/agentService.contract.test.md) | [types_agent](modules/types_agent.md) |
| [agentService.test](modules/agentService.test.md) | [types_agent](modules/types_agent.md) |
| [agentService](modules/agentService.md) | [types_agent](modules/types_agent.md) |
| [calendarService](modules/calendarService.md) | [planningInputService](modules/planningInputService.md) |
| [calendarService](modules/calendarService.md) | [types_calendar](modules/types_calendar.md) |
| [deliveryMetricsService](modules/deliveryMetricsService.md) | [analyticsScope](modules/analyticsScope.md) |
| [deliveryMetricsService](modules/deliveryMetricsService.md) | [deliveryMetrics](modules/deliveryMetrics.md) |
| [emailSettingsService](modules/emailSettingsService.md) | [emailSettings](modules/emailSettings.md) |
| [executionUsageService](modules/executionUsageService.md) | [analyticsScope](modules/analyticsScope.md) |
| [executionUsageService](modules/executionUsageService.md) | [executionUsage](modules/executionUsage.md) |
| [exportService](modules/exportService.md) | [planningInputService](modules/planningInputService.md) |
| [ganttService](modules/ganttService.md) | [types_gantt](modules/types_gantt.md) |
| [ganttService](modules/ganttService.md) | [types_task](modules/types_task.md) |
| [githubService](modules/githubService.md) | [types_github](modules/types_github.md) |
| [iterationService](modules/iterationService.md) | [planningInputService](modules/planningInputService.md) |
| [iterationService](modules/iterationService.md) | [types_iteration](modules/types_iteration.md) |
| [iterationService](modules/iterationService.md) | [quota](modules/quota.md) |
| [labelService](modules/labelService.md) | [types_label](modules/types_label.md) |
| [outboundWebhookService](modules/outboundWebhookService.md) | [outboundWebhook](modules/outboundWebhook.md) |
| [projectService](modules/projectService.md) | [planningInputService](modules/planningInputService.md) |
| [projectService](modules/projectService.md) | [types_iteration](modules/types_iteration.md) |
| [projectService](modules/projectService.md) | [types_project](modules/types_project.md) |
| [projectService](modules/projectService.md) | [types_task](modules/types_task.md) |
| [releaseService](modules/releaseService.md) | [types_release](modules/types_release.md) |
| [requestSourceService](modules/requestSourceService.md) | [requestSource](modules/requestSource.md) |
| [savedViewService](modules/savedViewService.md) | [savedView](modules/savedView.md) |
| [schedulingRulesService](modules/schedulingRulesService.md) | [schedulingRules](modules/schedulingRules.md) |
| [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md) | [apiContract](modules/apiContract.md) |
| [supplierQuotaService](modules/supplierQuotaService.md) | [supplierQuota](modules/supplierQuota.md) |
| [systemSettingsService](modules/systemSettingsService.md) | [systemSettings](modules/systemSettings.md) |
| [taskService](modules/taskService.md) | [types_task](modules/types_task.md) |
| [taskService](modules/taskService.md) | [types_team](modules/types_team.md) |
| [teamService.contract.test](modules/teamService.contract.test.md) | [apiContract](modules/apiContract.md) |
| [teamService.contract.test](modules/teamService.contract.test.md) | [types_team](modules/types_team.md) |
| [teamService](modules/teamService.md) | [planningInputService](modules/planningInputService.md) |
| [teamService](modules/teamService.md) | [supplierQuota](modules/supplierQuota.md) |
| [teamService](modules/teamService.md) | [types_team](modules/types_team.md) |
| [templateService](modules/templateService.md) | [types_template](modules/types_template.md) |
| [triageService](modules/triageService.md) | [types_team](modules/types_team.md) |
| [triageService](modules/triageService.md) | [types_triage](modules/types_triage.md) |
| [iterationStore](modules/iterationStore.md) | [scopeStore](modules/scopeStore.md) |
| [iterationStore](modules/iterationStore.md) | [workScope](modules/workScope.md) |
| [adminAccessMock](modules/adminAccessMock.md) | [useAdminAccess](modules/useAdminAccess.md) |
| [adminSession](modules/adminSession.md) | [identityService](modules/identityService.md) |
| [apiContract.test](modules/apiContract.test.md) | [apiContract](modules/apiContract.md) |
| [deliveryEvidence](modules/deliveryEvidence.md) | [types_task](modules/types_task.md) |
| [modelAwareRouting](modules/modelAwareRouting.md) | [types_agent](modules/types_agent.md) |
| [fixtures_ownerApproval](modules/fixtures_ownerApproval.md) | [types_task](modules/types_task.md) |
| [taskDetail](modules/taskDetail.md) | [types_task](modules/types_task.md) |
| [fixtures_waitingWork](modules/fixtures_waitingWork.md) | [types_agent](modules/types_agent.md) |
| [fixtures_waitingWork](modules/fixtures_waitingWork.md) | [types_task](modules/types_task.md) |
| [ganttChrome.test](modules/ganttChrome.test.md) | [types_gantt](modules/types_gantt.md) |
| [ganttChrome.test](modules/ganttChrome.test.md) | [types_iteration](modules/types_iteration.md) |
| [identityFixtures](modules/identityFixtures.md) | [identityService](modules/identityService.md) |
| [labelLookupFixtures](modules/labelLookupFixtures.md) | [types_label](modules/types_label.md) |
| [labelLookupFixtures](modules/labelLookupFixtures.md) | [types_task](modules/types_task.md) |
| [renderWithProviders](modules/renderWithProviders.md) | [identityService](modules/identityService.md) |
| [routeRegistry](modules/routeRegistry.md) | [routeModules](modules/routeModules.md) |
| [taskServiceMock](modules/taskServiceMock.md) | [taskService](modules/taskService.md) |
| [workspaceApi](modules/workspaceApi.md) | [types_task](modules/types_task.md) |
| [types_agent](modules/types_agent.md) | [types_task](modules/types_task.md) |
| [emailSettings](modules/emailSettings.md) | [systemSettings](modules/systemSettings.md) |
| [types_gantt](modules/types_gantt.md) | [types_iteration](modules/types_iteration.md) |
| [types_gantt](modules/types_gantt.md) | [types_task](modules/types_task.md) |
| [types_github](modules/types_github.md) | [types_task](modules/types_task.md) |
| [types_iteration](modules/types_iteration.md) | [quota](modules/quota.md) |
| [types_iteration](modules/types_iteration.md) | [types_task](modules/types_task.md) |
| [types_iteration](modules/types_iteration.md) | [workMetrics](modules/workMetrics.md) |
| [types_project](modules/types_project.md) | [types_task](modules/types_task.md) |
| [types_project](modules/types_project.md) | [types_team](modules/types_team.md) |
| [types_project](modules/types_project.md) | [workMetrics](modules/workMetrics.md) |
| [types_release](modules/types_release.md) | [types_task](modules/types_task.md) |
| [types_release](modules/types_release.md) | [workMetrics](modules/workMetrics.md) |
| [supplierQuota](modules/supplierQuota.md) | [quota](modules/quota.md) |
| [types_task](modules/types_task.md) | [types_team](modules/types_team.md) |
| [types_task](modules/types_task.md) | [types_triage](modules/types_triage.md) |
| [types_triage](modules/types_triage.md) | [types_task](modules/types_task.md) |
| [apiError](modules/apiError.md) | [types_gantt](modules/types_gantt.md) |
| [apiError](modules/apiError.md) | [types_task](modules/types_task.md) |
| [describeRefusal](modules/describeRefusal.md) | [types_task](modules/types_task.md) |
| [modelRouting.test](modules/modelRouting.test.md) | [types_agent](modules/types_agent.md) |
| [modelRouting](modules/modelRouting.md) | [types_agent](modules/types_agent.md) |
| [refusalSentences](modules/refusalSentences.md) | [types_task](modules/types_task.md) |
| [routingCheck](modules/routingCheck.md) | [types_task](modules/types_task.md) |
| [savedViewState.test](modules/savedViewState.test.md) | [savedView](modules/savedView.md) |
| [savedViewState](modules/savedViewState.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [savedViewState](modules/savedViewState.md) | [savedView](modules/savedView.md) |
| [taskFilterDefaults](modules/taskFilterDefaults.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [taskFilters.test](modules/taskFilters.test.md) | [types_task](modules/types_task.md) |
| [taskFilters](modules/taskFilters.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [taskFilters](modules/taskFilters.md) | [types_label](modules/types_label.md) |
| [taskFilters](modules/taskFilters.md) | [types_task](modules/types_task.md) |
| [taskState](modules/taskState.md) | [types_task](modules/types_task.md) |
| [teamMemberLabels](modules/teamMemberLabels.md) | [types_team](modules/types_team.md) |
| [visibleWork.test](modules/visibleWork.test.md) | [types_task](modules/types_task.md) |
| [visibleWork](modules/visibleWork.md) | [TaskFiltersBar](modules/TaskFiltersBar.md) |
| [visibleWork](modules/visibleWork.md) | [types_label](modules/types_label.md) |
| [visibleWork](modules/visibleWork.md) | [types_task](modules/types_task.md) |

#### Type dependency cycles

- [types_task](modules/types_task.md) ⇄ [types_triage](modules/types_triage.md)

## Fan-in / Fan-out

| Module | Fan-in | Fan-out |
|--------|--------|---------|
| [models_agent](modules/models_agent.md) | 275 | 5 |
| [models_task](modules/models_task.md) | 254 | 9 |
| [time](modules/time.md) | 221 | 0 |
| [Button](modules/Button.md) | 221 | 1 |
| [renderWithProviders](modules/renderWithProviders.md) | 201 | 5 |
| [app_authority](modules/app_authority.md) | 198 | 9 |
| [types_task](modules/types_task.md) | 185 | 2 |
| [config](modules/config.md) | 184 | 2 |
| [commands](modules/commands.md) | 181 | 22 |
| [models_identity](modules/models_identity.md) | 166 | 2 |
| [app_database](modules/app_database.md) | 154 | 6 |
| [test_delivery_scenarios](modules/test_delivery_scenarios.md) | 146 | 9 |
| [app_main](modules/app_main.md) | 139 | 55 |
| [models_project](modules/models_project.md) | 139 | 10 |
| [i18n](modules/i18n.md) | 139 | 1 |
| [models_iteration](modules/models_iteration.md) | 138 | 6 |
| [team_member](modules/team_member.md) | 127 | 6 |
| [agent_service](modules/agent_service.md) | 124 | 30 |
| [QueryState](modules/QueryState.md) | 119 | 2 |
| [apiError](modules/apiError.md) | 116 | 5 |
| [task_service](modules/task_service.md) | 105 | 35 |
| [identity_service](modules/identity_service.md) | 78 | 11 |
| [Select](modules/Select.md) | 74 | 1 |
| [formatDate](modules/formatDate.md) | 73 | 1 |
| [types_agent](modules/types_agent.md) | 72 | 1 |
| [test_managed_authority](modules/test_managed_authority.md) | 70 | 16 |
| [schemas_agent](modules/schemas_agent.md) | 67 | 13 |
| [identityContext](modules/identityContext.md) | 67 | 1 |
| [Input](modules/Input.md) | 66 | 0 |
| [upgrade_service](modules/upgrade_service.md) | 65 | 14 |
| [useReadOnly](modules/useReadOnly.md) | 62 | 2 |
| [taskService](modules/taskService.md) | 60 | 3 |
| [schemas_task](modules/schemas_task.md) | 59 | 10 |
| [services_work_metrics](modules/services_work_metrics.md) | 59 | 10 |
| [query_limits](modules/query_limits.md) | 57 | 0 |
| [api](modules/api.md) | 57 | 3 |
| [identityFixtures](modules/identityFixtures.md) | 57 | 1 |
| [types_iteration](modules/types_iteration.md) | 57 | 3 |
| [mcp_server](modules/mcp_server.md) | 56 | 34 |
| [agent_work_service](modules/agent_work_service.md) | 54 | 60 |
| [models_calendar](modules/models_calendar.md) | 51 | 2 |
| [useScopeLink](modules/useScopeLink.md) | 51 | 4 |
| [DisabledControl](modules/DisabledControl.md) | 50 | 1 |
| [task_brief_service](modules/task_brief_service.md) | 48 | 25 |
| [types_team](modules/types_team.md) | 48 | 0 |
| [iteration_ci](modules/iteration_ci.md) | 46 | 2 |
| [test_team_pm_dispatch](modules/test_team_pm_dispatch.md) | 46 | 13 |
| [index](modules/index.md) | 44 | 0 |
| [teamService](modules/teamService.md) | 44 | 4 |
| [models_task_brief](modules/models_task_brief.md) | 43 | 2 |
| [user_session](modules/user_session.md) | 43 | 6 |
| [identityService](modules/identityService.md) | 41 | 1 |
| [agent_routing_service](modules/agent_routing_service.md) | 40 | 33 |
| [iteration_service](modules/iteration_service.md) | 40 | 35 |
| [schemas_task_brief](modules/schemas_task_brief.md) | 39 | 2 |
| [schemas_agent_planning](modules/schemas_agent_planning.md) | 38 | 1 |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | 37 | 29 |
| [mutationFeedback](modules/mutationFeedback.md) | 37 | 0 |
| [agent_routing](modules/agent_routing.md) | 36 | 3 |
| [agent_routing_policy](modules/agent_routing_policy.md) | 36 | 0 |
| [team_service](modules/team_service.md) | 36 | 20 |
| [toast](modules/toast.md) | 36 | 0 |
| [iteration_publish](modules/iteration_publish.md) | 35 | 16 |
| [Modal](modules/Modal.md) | 35 | 2 |
| [agentService](modules/agentService.md) | 35 | 3 |
| [projectService](modules/projectService.md) | 35 | 5 |
| [delivery_dependency_service](modules/delivery_dependency_service.md) | 34 | 23 |
| [services_operating_teams](modules/services_operating_teams.md) | 34 | 15 |
| [iterationService](modules/iterationService.md) | 34 | 4 |
| [workNumbers](modules/workNumbers.md) | 34 | 0 |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | 33 | 86 |
| [agent_team_setup](modules/agent_team_setup.md) | 33 | 4 |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | 33 | 18 |
| [scopeStore](modules/scopeStore.md) | 33 | 1 |
| [useAdminAccess](modules/useAdminAccess.md) | 33 | 2 |
| [models_external_link](modules/models_external_link.md) | 32 | 2 |
| [schemas_team](modules/schemas_team.md) | 32 | 2 |
| [task_domain_service](modules/task_domain_service.md) | 32 | 32 |
| [types_gantt](modules/types_gantt.md) | 32 | 2 |
| [recovery](modules/recovery.md) | 31 | 3 |
| [supplier_quota_service](modules/supplier_quota_service.md) | 31 | 12 |
| [types_project](modules/types_project.md) | 31 | 3 |
| [review_provenance](modules/review_provenance.md) | 30 | 27 |
| [snapshot_service](modules/snapshot_service.md) | 30 | 25 |
| [not_found](modules/not_found.md) | 30 | 0 |
| [external_link_service](modules/external_link_service.md) | 29 | 10 |
| [github_status_service](modules/github_status_service.md) | 29 | 17 |
| [github_links](modules/github_links.md) | 29 | 0 |
| [ButtonLink](modules/ButtonLink.md) | 29 | 1 |
| [models_release](modules/models_release.md) | 28 | 5 |
| [models_supplier_quota](modules/models_supplier_quota.md) | 28 | 2 |
| [capacity_service](modules/capacity_service.md) | 28 | 21 |
| [planningInputService](modules/planningInputService.md) | 28 | 1 |
| [models_delivery_dependency](modules/models_delivery_dependency.md) | 27 | 3 |
| [schemas_supplier_quota](modules/schemas_supplier_quota.md) | 27 | 1 |
| [schemas_task_domain](modules/schemas_task_domain.md) | 27 | 0 |
| [protectedQueries](modules/protectedQueries.md) | 27 | 1 |
| [models_capacity](modules/models_capacity.md) | 26 | 2 |
| [execution_planning_window](modules/execution_planning_window.md) | 25 | 14 |
| [refusal_next_steps](modules/refusal_next_steps.md) | 24 | 0 |
| [scheduler_service](modules/scheduler_service.md) | 24 | 21 |
| [useDraftDismissal](modules/useDraftDismissal.md) | 24 | 0 |
| [useWorkScope](modules/useWorkScope.md) | 24 | 6 |
| [autonomy_canonical](modules/autonomy_canonical.md) | 23 | 0 |
| [routers_agent](modules/routers_agent.md) | 23 | 46 |
| [language_service](modules/language_service.md) | 23 | 2 |
| [taskEditorContract](modules/taskEditorContract.md) | 23 | 2 |
| [operatingTeamService](modules/operatingTeamService.md) | 23 | 1 |
| [supplierQuota](modules/supplierQuota.md) | 23 | 1 |
| [taskState](modules/taskState.md) | 23 | 1 |
| [task_status_log](modules/task_status_log.md) | 22 | 3 |
| [models_triage](modules/models_triage.md) | 22 | 7 |
| [schemas_iteration](modules/schemas_iteration.md) | 22 | 4 |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | 22 | 17 |
| [tone](modules/tone.md) | 22 | 1 |
| [delivery_merge_gate](modules/delivery_merge_gate.md) | 21 | 9 |
| [github_reconciliation_service](modules/github_reconciliation_service.md) | 21 | 17 |
| [DisabledReason](modules/DisabledReason.md) | 21 | 0 |
| [planningReturn](modules/planningReturn.md) | 20 | 0 |
| [adminAccessMock](modules/adminAccessMock.md) | 20 | 1 |
| [savedView](modules/savedView.md) | 20 | 0 |
| [http_authority](modules/http_authority.md) | 19 | 19 |
| [TeamRecordLink](modules/TeamRecordLink.md) | 19 | 1 |
| [types_triage](modules/types_triage.md) | 19 | 1 |
| [accepted_prerequisites](modules/accepted_prerequisites.md) | 18 | 13 |
| [agent_model_catalog_service](modules/agent_model_catalog_service.md) | 18 | 13 |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | 18 | 13 |
| [project_service](modules/project_service.md) | 18 | 24 |
| [quotaAdminModel](modules/quotaAdminModel.md) | 18 | 4 |
| [admin_read](modules/admin_read.md) | 17 | 3 |
| [task_merge_approval](modules/task_merge_approval.md) | 17 | 2 |
| [ConfirmDialog](modules/ConfirmDialog.md) | 17 | 3 |
| [directoryModel](modules/directoryModel.md) | 17 | 3 |
| [connectAgent](modules/connectAgent.md) | 17 | 3 |
| [workScope](modules/workScope.md) | 17 | 2 |
| [types_label](modules/types_label.md) | 17 | 0 |
| [agent_contract](modules/agent_contract.md) | 16 | 0 |
| [models_outbound_webhook](modules/models_outbound_webhook.md) | 16 | 2 |
| [schemas_common](modules/schemas_common.md) | 16 | 0 |
| [calendar_rules](modules/calendar_rules.md) | 16 | 4 |
| [quota_coverage](modules/quota_coverage.md) | 16 | 9 |
| [release_service](modules/release_service.md) | 16 | 14 |
| [supplier_limit_service](modules/supplier_limit_service.md) | 16 | 10 |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | 16 | 17 |
| [TaskFiltersBar](modules/TaskFiltersBar.md) | 16 | 9 |
| [planningTaskIssues](modules/planningTaskIssues.md) | 16 | 2 |
| [useAdminView](modules/useAdminView.md) | 16 | 2 |
| [deliveryEvidence](modules/deliveryEvidence.md) | 16 | 1 |
| [iteration_profiles](modules/iteration_profiles.md) | 15 | 2 |
| [schemas_triage](modules/schemas_triage.md) | 15 | 4 |
| [supplier_capacity_service](modules/supplier_capacity_service.md) | 15 | 12 |
| [system_settings_service](modules/system_settings_service.md) | 15 | 5 |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | 15 | 22 |
| [AdminLockedSurface](modules/AdminLockedSurface.md) | 15 | 4 |
| [Checkbox](modules/Checkbox.md) | 15 | 0 |
| [Textarea](modules/Textarea.md) | 15 | 1 |
| [triageUtils](modules/triageUtils.md) | 15 | 4 |
| [seedDisplay](modules/seedDisplay.md) | 15 | 5 |
| [models_task_replacement](modules/models_task_replacement.md) | 14 | 3 |
| [runtime_telemetry](modules/runtime_telemetry.md) | 14 | 0 |
| [backlog_snapshot_service](modules/backlog_snapshot_service.md) | 14 | 15 |
| [capacity_adjustments](modules/capacity_adjustments.md) | 14 | 14 |
| [task_postponement_service](modules/task_postponement_service.md) | 14 | 17 |
| [task_replacement_service](modules/task_replacement_service.md) | 14 | 21 |
| [url_policy](modules/url_policy.md) | 14 | 1 |
| [test_github_reconciliation](modules/test_github_reconciliation.md) | 14 | 24 |
| [test_review_provenance](modules/test_review_provenance.md) | 14 | 18 |
| [TaskReadView](modules/TaskReadView.md) | 14 | 36 |
| [SlideOverDrawer](modules/SlideOverDrawer.md) | 14 | 2 |
| [deliveryState](modules/deliveryState.md) | 14 | 2 |
| [firstRunSteps](modules/firstRunSteps.md) | 14 | 1 |
| [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md) | 14 | 4 |
| [supplierQuotaService](modules/supplierQuotaService.md) | 14 | 2 |
| [taskFilterDefaults](modules/taskFilterDefaults.md) | 14 | 1 |
| [models_operating_teams](modules/models_operating_teams.md) | 13 | 2 |
| [models_system_settings](modules/models_system_settings.md) | 13 | 2 |
| [task_routing](modules/task_routing.md) | 13 | 0 |
| [pm_harness_service](modules/pm_harness_service.md) | 13 | 14 |
| [triage_service](modules/triage_service.md) | 13 | 21 |
| [test_iteration_release](modules/test_iteration_release.md) | 13 | 5 |
| [useConfirmDialog](modules/useConfirmDialog.md) | 13 | 1 |
| [taskStateChip](modules/taskStateChip.md) | 13 | 3 |
| [resources.en](modules/resources.en.md) | 13 | 17 |
| [destinations](modules/destinations.md) | 13 | 0 |
| [quota](modules/quota.md) | 13 | 0 |
| [iteration_release](modules/iteration_release.md) | 12 | 4 |
| [database_migration_manifest](modules/database_migration_manifest.md) | 12 | 0 |
| [models_task_postponement](modules/models_task_postponement.md) | 12 | 2 |
| [schemas_project](modules/schemas_project.md) | 12 | 3 |
| [agent_planning_service](modules/agent_planning_service.md) | 12 | 31 |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | 12 | 2 |
| [calendar_service](modules/calendar_service.md) | 12 | 8 |
| [planning_input_context](modules/planning_input_context.md) | 12 | 12 |
| [session_service](modules/session_service.md) | 12 | 9 |
| [sql_semantics](modules/sql_semantics.md) | 12 | 0 |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | 12 | 19 |
| [test_observer_sessions](modules/test_observer_sessions.md) | 12 | 6 |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | 12 | 15 |
| [NextStepEmptyState](modules/NextStepEmptyState.md) | 12 | 5 |
| [pageChrome](modules/pageChrome.md) | 12 | 0 |
| [iteration_supervisor](modules/iteration_supervisor.md) | 11 | 6 |
| [schemas_external_link](modules/schemas_external_link.md) | 11 | 1 |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | 11 | 1 |
| [merge_approval_service](modules/merge_approval_service.md) | 11 | 17 |
| [host_names](modules/host_names.md) | 11 | 3 |
| [frontend_src_components_capacity_QuotaReading](modules/frontend_src_components_capacity_QuotaReading.md) | 11 | 6 |
| [ScopeBar](modules/ScopeBar.md) | 11 | 9 |
| [TaskRow](modules/TaskRow.md) | 11 | 12 |
| [useAgentAccess](modules/useAgentAccess.md) | 11 | 1 |
| [resources.ru](modules/resources.ru.md) | 11 | 26 |
| [TasksPage](modules/TasksPage.md) | 11 | 53 |
| [iterationStore](modules/iterationStore.md) | 11 | 3 |
| [load_common](modules/load_common.md) | 11 | 1 |
| [iteration_coordinator](modules/iteration_coordinator.md) | 10 | 9 |
| [database_config](modules/database_config.md) | 10 | 0 |
| [app_maintenance](modules/app_maintenance.md) | 10 | 2 |
| [delivery_observation](modules/delivery_observation.md) | 10 | 6 |
| [models_time_entry](modules/models_time_entry.md) | 10 | 2 |
| [app_project_access](modules/app_project_access.md) | 10 | 5 |
| [routers_task_domain](modules/routers_task_domain.md) | 10 | 45 |
| [schemas_execution_usage](modules/schemas_execution_usage.md) | 10 | 0 |
| [schemas_release](modules/schemas_release.md) | 10 | 1 |
| [execution_usage_service](modules/execution_usage_service.md) | 10 | 15 |
| [profile_merge_service](modules/profile_merge_service.md) | 10 | 16 |
| [quota_planning](modules/quota_planning.md) | 10 | 21 |
| [task_approval_service](modules/task_approval_service.md) | 10 | 13 |
| [task_routing_service](modules/task_routing_service.md) | 10 | 14 |
| [task_status_service](modules/task_status_service.md) | 10 | 27 |
| [transactions](modules/transactions.md) | 10 | 0 |
| [test_supplier_quota](modules/test_supplier_quota.md) | 10 | 15 |
| [CollapsibleSection](modules/CollapsibleSection.md) | 10 | 0 |
| [ToastProvider](modules/ToastProvider.md) | 10 | 2 |
| [TaskList](modules/TaskList.md) | 10 | 39 |
| [teamQueries](modules/teamQueries.md) | 10 | 2 |
| [stepUp](modules/stepUp.md) | 10 | 0 |
| [types_github](modules/types_github.md) | 10 | 1 |
| [schedulingRules](modules/schedulingRules.md) | 10 | 0 |
| [types_template](modules/types_template.md) | 10 | 0 |
| [modelRouting](modules/modelRouting.md) | 10 | 2 |
| [iteration_limits](modules/iteration_limits.md) | 9 | 5 |
| [models___init__](modules/models___init__.md) | 9 | 44 |
| [models_autonomy](modules/models_autonomy.md) | 9 | 2 |
| [models_model_card](modules/models_model_card.md) | 9 | 3 |
| [schemas_github](modules/schemas_github.md) | 9 | 1 |
| [agent_readiness](modules/agent_readiness.md) | 9 | 6 |
| [delivery_metrics_service](modules/delivery_metrics_service.md) | 9 | 10 |
| [delivery_time_service](modules/delivery_time_service.md) | 9 | 19 |
| [manual_provenance_service](modules/manual_provenance_service.md) | 9 | 13 |
| [pm_ownership_service](modules/pm_ownership_service.md) | 9 | 14 |
| [supplier_run_service](modules/supplier_run_service.md) | 9 | 12 |
| [task_context_revision_service](modules/task_context_revision_service.md) | 9 | 6 |
| [task_reactivation_service](modules/task_reactivation_service.md) | 9 | 13 |
| [task_review_projection](modules/task_review_projection.md) | 9 | 4 |
| [team_eligibility](modules/team_eligibility.md) | 9 | 11 |
| [support___init__](modules/support___init__.md) | 9 | 5 |
| [both_databases](modules/both_databases.md) | 9 | 0 |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | 9 | 13 |
| [TaskWorkPanel](modules/TaskWorkPanel.md) | 9 | 40 |
| [OverflowMenu](modules/OverflowMenu.md) | 9 | 2 |
| [routeModules](modules/routeModules.md) | 9 | 2 |
| [scopeParams](modules/scopeParams.md) | 9 | 0 |
| [adminSession](modules/adminSession.md) | 9 | 2 |
| [types_release](modules/types_release.md) | 9 | 2 |
| [systemSettings](modules/systemSettings.md) | 9 | 0 |
| [agentAccess](modules/agentAccess.md) | 9 | 0 |
| [refusalSentences](modules/refusalSentences.md) | 9 | 2 |
| [postgresql___init__](modules/postgresql___init__.md) | 8 | 1 |
| [iteration_dispatch](modules/iteration_dispatch.md) | 8 | 5 |
| [iteration_throttle](modules/iteration_throttle.md) | 8 | 1 |
| [source](modules/source.md) | 8 | 5 |
| [models_execution_usage](modules/models_execution_usage.md) | 8 | 2 |
| [models_saved_view](modules/models_saved_view.md) | 8 | 3 |
| [mutation_versions](modules/mutation_versions.md) | 8 | 2 |
| [export](modules/export.md) | 8 | 18 |
| [schemas_system_settings](modules/schemas_system_settings.md) | 8 | 0 |
| [server_features](modules/server_features.md) | 8 | 0 |
| [services_delivery_evidence](modules/services_delivery_evidence.md) | 8 | 18 |
| [github_status_automation_service](modules/github_status_automation_service.md) | 8 | 16 |
| [routing_qualification_key_service](modules/routing_qualification_key_service.md) | 8 | 13 |
| [task_detail_service](modules/task_detail_service.md) | 8 | 24 |
| [source_link_policy](modules/source_link_policy.md) | 8 | 2 |
| [support_authority](modules/support_authority.md) | 8 | 4 |
| [support_database](modules/support_database.md) | 8 | 2 |
| [merge](modules/merge.md) | 8 | 4 |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | 8 | 14 |
| [test_delivery_merge_gate](modules/test_delivery_merge_gate.md) | 8 | 26 |
| [projectDetailShared](modules/projectDetailShared.md) | 8 | 4 |
| [SettingsUnsavedBar](modules/SettingsUnsavedBar.md) | 8 | 2 |
| [sharedUnlock](modules/sharedUnlock.md) | 8 | 0 |
| [RefusalNextStepNote](modules/RefusalNextStepNote.md) | 8 | 3 |
| [TaskEditorDrawer](modules/TaskEditorDrawer.md) | 8 | 16 |
| [TaskForm](modules/TaskForm.md) | 8 | 50 |
| [RequestFailureText](modules/RequestFailureText.md) | 8 | 3 |
| [MutationSuccessFeedback](modules/MutationSuccessFeedback.md) | 8 | 3 |
| [requestFailure](modules/requestFailure.md) | 8 | 3 |
| [useLiveWindow](modules/useLiveWindow.md) | 8 | 0 |
| [usePlanningObservation](modules/usePlanningObservation.md) | 8 | 2 |
| [useCurrentAddress](modules/useCurrentAddress.md) | 8 | 0 |
| [adminAccess](modules/adminAccess.md) | 8 | 1 |
| [catalog](modules/catalog.md) | 7 | 2 |
| [project_identity](modules/project_identity.md) | 7 | 0 |
| [models_github](modules/models_github.md) | 7 | 2 |
| [models_request_source](modules/models_request_source.md) | 7 | 5 |
| [models_routing_qualification](modules/models_routing_qualification.md) | 7 | 2 |
| [agent_skill_bundle](modules/agent_skill_bundle.md) | 7 | 0 |
| [schemas_task_approval](modules/schemas_task_approval.md) | 7 | 1 |
| [schemas_work_metrics](modules/schemas_work_metrics.md) | 7 | 0 |
| [agent_profile_catalog_service](modules/agent_profile_catalog_service.md) | 7 | 3 |
| [capacity_transfers](modules/capacity_transfers.md) | 7 | 12 |
| [execution_reconciliation](modules/execution_reconciliation.md) | 7 | 16 |
| [retained_work](modules/retained_work.md) | 7 | 8 |
| [settings_read](modules/settings_read.md) | 7 | 1 |
| [routes](modules/routes.md) | 7 | 1 |
| [saved_work](modules/saved_work.md) | 7 | 7 |
| [test_acceptance_attribution](modules/test_acceptance_attribution.md) | 7 | 24 |
| [test_iteration_delivery](modules/test_iteration_delivery.md) | 7 | 9 |
| [test_scoped_review_evidence](modules/test_scoped_review_evidence.md) | 7 | 37 |
| [test_task_domain](modules/test_task_domain.md) | 7 | 27 |
| [useStaffingRoster](modules/useStaffingRoster.md) | 7 | 2 |
| [TechnicalDetails](modules/TechnicalDetails.md) | 7 | 1 |
| [buttonStyles](modules/buttonStyles.md) | 7 | 0 |
| [LiveWindowStatus](modules/LiveWindowStatus.md) | 7 | 1 |
| [GanttChart](modules/GanttChart.md) | 7 | 19 |
| [AppSidebar](modules/AppSidebar.md) | 7 | 4 |
| [PlanningInputBoundary](modules/PlanningInputBoundary.md) | 7 | 4 |
| [DraftDismissalDialog](modules/DraftDismissalDialog.md) | 7 | 3 |
| [useAgentRowFacts](modules/useAgentRowFacts.md) | 7 | 5 |
| [usePipelineBoard](modules/usePipelineBoard.md) | 7 | 9 |
| [getStartedVisibility](modules/getStartedVisibility.md) | 7 | 0 |
| [IdentityProvider](modules/IdentityProvider.md) | 7 | 15 |
| [adminUnlockPath](modules/adminUnlockPath.md) | 7 | 2 |
| [workspaceQueryPolicy](modules/workspaceQueryPolicy.md) | 7 | 2 |
| [LegacyRedirect](modules/LegacyRedirect.md) | 7 | 1 |
| [triageService](modules/triageService.md) | 7 | 3 |
| [evidence](modules/evidence.md) | 6 | 2 |
| [signing](modules/signing.md) | 6 | 1 |
| [iteration_advisory](modules/iteration_advisory.md) | 6 | 8 |
| [iteration_ci_jobs](modules/iteration_ci_jobs.md) | 6 | 0 |
| [subscription_sources](modules/subscription_sources.md) | 6 | 4 |
| [demo_mode](modules/demo_mode.md) | 6 | 1 |
| [models_label](modules/models_label.md) | 6 | 2 |
| [routers_agent_planning](modules/routers_agent_planning.md) | 6 | 25 |
| [routers_gantt](modules/routers_gantt.md) | 6 | 15 |
| [schemas_calendar](modules/schemas_calendar.md) | 6 | 1 |
| [schemas_delivery_time](modules/schemas_delivery_time.md) | 6 | 3 |
| [schemas_gantt](modules/schemas_gantt.md) | 6 | 4 |
| [schemas_model_card](modules/schemas_model_card.md) | 6 | 1 |
| [planning_inputs](modules/planning_inputs.md) | 6 | 0 |
| [schemas_request_source](modules/schemas_request_source.md) | 6 | 1 |
| [schemas_routing_qualification](modules/schemas_routing_qualification.md) | 6 | 1 |
| [schemas_saved_view](modules/schemas_saved_view.md) | 6 | 0 |
| [schemas_task_postponement](modules/schemas_task_postponement.md) | 6 | 1 |
| [schemas_task_replacement](modules/schemas_task_replacement.md) | 6 | 0 |
| [admin_elevation](modules/admin_elevation.md) | 6 | 5 |
| [agent_dispatchability](modules/agent_dispatchability.md) | 6 | 6 |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | 6 | 8 |
| [model_card_service](modules/model_card_service.md) | 6 | 11 |
| [services_review_evidence](modules/services_review_evidence.md) | 6 | 14 |
| [review_workload](modules/review_workload.md) | 6 | 18 |
| [saved_view_service](modules/saved_view_service.md) | 6 | 9 |
| [task_display_state](modules/task_display_state.md) | 6 | 2 |
| [task_hierarchy_service](modules/task_hierarchy_service.md) | 6 | 4 |
| [task_root_blocker_service](modules/task_root_blocker_service.md) | 6 | 6 |
| [legacy_iteration](modules/legacy_iteration.md) | 6 | 0 |
| [test_capacity_adjustments](modules/test_capacity_adjustments.md) | 6 | 25 |
| [test_iteration_date_move](modules/test_iteration_date_move.md) | 6 | 18 |
| [test_iteration_publish](modules/test_iteration_publish.md) | 6 | 10 |
| [test_quota_observation](modules/test_quota_observation.md) | 6 | 24 |
| [useAdminUnlock](modules/useAdminUnlock.md) | 6 | 4 |
| [StaffingRoster](modules/StaffingRoster.md) | 6 | 4 |
| [PlanReturnBar](modules/PlanReturnBar.md) | 6 | 3 |
| [AdminAccessGate](modules/AdminAccessGate.md) | 6 | 5 |
| [GuardedTaskDrawer](modules/GuardedTaskDrawer.md) | 6 | 7 |
| [PipelineView](modules/PipelineView.md) | 6 | 17 |
| [tasks_ownerApproval](modules/tasks_ownerApproval.md) | 6 | 2 |
| [taskViewSession](modules/taskViewSession.md) | 6 | 0 |
| [useTaskRowEdits](modules/useTaskRowEdits.md) | 6 | 9 |
| [agentDispatch](modules/agentDispatch.md) | 6 | 3 |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | 6 | 1 |
| [useRefocusAfterRefusal](modules/useRefocusAfterRefusal.md) | 6 | 1 |
| [useFirstRunProgress](modules/useFirstRunProgress.md) | 6 | 7 |
| [overviewTaskThread](modules/overviewTaskThread.md) | 6 | 0 |
| [legacyPaths](modules/legacyPaths.md) | 6 | 0 |
| [labelService](modules/labelService.md) | 6 | 2 |
| [savedViewService](modules/savedViewService.md) | 6 | 2 |
| [apiContract](modules/apiContract.md) | 6 | 0 |
| [taskDetail](modules/taskDetail.md) | 6 | 1 |
| [describeRefusal](modules/describeRefusal.md) | 6 | 4 |
| [routingCheck](modules/routingCheck.md) | 6 | 2 |
| [safeUrl](modules/safeUrl.md) | 6 | 0 |
| [result](modules/result.md) | 6 | 1 |
| [charter](modules/charter.md) | 5 | 2 |
| [ci_scope](modules/ci_scope.md) | 5 | 0 |
| [iteration_delivery](modules/iteration_delivery.md) | 5 | 7 |
| [iteration_recovery](modules/iteration_recovery.md) | 5 | 6 |
| [iteration_watch](modules/iteration_watch.md) | 5 | 6 |
| [reviewer_preflight](modules/reviewer_preflight.md) | 5 | 0 |
| [database_migration_cutover](modules/database_migration_cutover.md) | 5 | 2 |
| [transfer](modules/transfer.md) | 5 | 9 |
| [database_runtime](modules/database_runtime.md) | 5 | 1 |
| [models_plan_share](modules/models_plan_share.md) | 5 | 4 |
| [models_routing_calibration](modules/models_routing_calibration.md) | 5 | 2 |
| [task_acceptance](modules/task_acceptance.md) | 5 | 5 |
| [tasks](modules/tasks.md) | 5 | 25 |
| [manual_provenance](modules/manual_provenance.md) | 5 | 0 |
| [security](modules/security.md) | 5 | 2 |
| [import_review_service](modules/import_review_service.md) | 5 | 14 |
| [label_service](modules/label_service.md) | 5 | 5 |
| [planning_issues](modules/planning_issues.md) | 5 | 0 |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | 5 | 15 |
| [quota_review](modules/quota_review.md) | 5 | 10 |
| [request_source_service](modules/request_source_service.md) | 5 | 9 |
| [retained_planning_output](modules/retained_planning_output.md) | 5 | 13 |
| [task_timeline_service](modules/task_timeline_service.md) | 5 | 9 |
| [agent_rationale](modules/agent_rationale.md) | 5 | 0 |
| [unusable_input](modules/unusable_input.md) | 5 | 0 |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | 5 | 9 |
| [test_iteration_coordinator](modules/test_iteration_coordinator.md) | 5 | 28 |
| [test_iteration_limits](modules/test_iteration_limits.md) | 5 | 3 |
| [test_profile_capacity](modules/test_profile_capacity.md) | 5 | 16 |
| [test_quota_planning](modules/test_quota_planning.md) | 5 | 28 |
| [test_supplier_capacity](modules/test_supplier_capacity.md) | 5 | 12 |
| [AdminUnlockButton](modules/AdminUnlockButton.md) | 5 | 4 |
| [capacityMutations](modules/capacityMutations.md) | 5 | 3 |
| [quotaPlanning](modules/quotaPlanning.md) | 5 | 1 |
| [LabelSelector](modules/LabelSelector.md) | 5 | 10 |
| [CommandMenu](modules/CommandMenu.md) | 5 | 18 |
| [ProjectTaskTree](modules/ProjectTaskTree.md) | 5 | 14 |
| [projectStatusStyles](modules/projectStatusStyles.md) | 5 | 2 |
| [KanbanBoard](modules/KanbanBoard.md) | 5 | 31 |
| [KanbanCard](modules/KanbanCard.md) | 5 | 9 |
| [MetricCount](modules/MetricCount.md) | 5 | 5 |
| [PersonCapacity](modules/PersonCapacity.md) | 5 | 14 |
| [RoutingCheckNotice](modules/RoutingCheckNotice.md) | 5 | 2 |
| [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md) | 5 | 7 |
| [taskRowParts](modules/taskRowParts.md) | 5 | 5 |
| [AgentManifestWorkflow](modules/AgentManifestWorkflow.md) | 5 | 35 |
| [modelCardsModel](modules/modelCardsModel.md) | 5 | 2 |
| [manifestLocations](modules/manifestLocations.md) | 5 | 0 |
| [FirstRunLanding](modules/FirstRunLanding.md) | 5 | 6 |
| [frontend_src_features_quotaReading](modules/frontend_src_features_quotaReading.md) | 5 | 1 |
| [taskTransitions](modules/taskTransitions.md) | 5 | 1 |
| [dateLocale](modules/dateLocale.md) | 5 | 1 |
| [OverviewPage](modules/OverviewPage.md) | 5 | 30 |
| [PlanPage](modules/PlanPage.md) | 5 | 32 |
| [SettingsPage](modules/SettingsPage.md) | 5 | 28 |
| [TeamPage](modules/TeamPage.md) | 5 | 17 |
| [ganttService](modules/ganttService.md) | 5 | 3 |
| [releaseService](modules/releaseService.md) | 5 | 2 |
| [templateService](modules/templateService.md) | 5 | 2 |
| [fixtures_ownerApproval](modules/fixtures_ownerApproval.md) | 5 | 2 |
| [outboundWebhook](modules/outboundWebhook.md) | 5 | 0 |
| [workMetrics](modules/workMetrics.md) | 5 | 0 |
| [agentReason](modules/agentReason.md) | 5 | 0 |
| [copyText](modules/copyText.md) | 5 | 0 |
| [graphLimitError](modules/graphLimitError.md) | 5 | 0 |
| [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md) | 5 | 0 |
| [taskFilters](modules/taskFilters.md) | 5 | 4 |
| [teamMemberLabels](modules/teamMemberLabels.md) | 5 | 2 |
| [autonomy_server_acceptance](modules/autonomy_server_acceptance.md) | 4 | 3 |
| [build_identity](modules/build_identity.md) | 4 | 1 |
| [iteration_review](modules/iteration_review.md) | 4 | 4 |
| [models_pm](modules/models_pm.md) | 4 | 2 |
| [models_task_approval](modules/models_task_approval.md) | 4 | 2 |
| [observability](modules/observability.md) | 4 | 8 |
| [routers_agent_connect](modules/routers_agent_connect.md) | 4 | 6 |
| [agent_skill_bundles](modules/agent_skill_bundles.md) | 4 | 7 |
| [schemas_intake](modules/schemas_intake.md) | 4 | 0 |
| [schemas_label](modules/schemas_label.md) | 4 | 0 |
| [schemas_operating_teams](modules/schemas_operating_teams.md) | 4 | 0 |
| [schemas_pm](modules/schemas_pm.md) | 4 | 1 |
| [schemas_review_evidence](modules/schemas_review_evidence.md) | 4 | 0 |
| [schemas_routing_calibration](modules/schemas_routing_calibration.md) | 4 | 1 |
| [schemas_task_model_choice](modules/schemas_task_model_choice.md) | 4 | 1 |
| [schemas_template](modules/schemas_template.md) | 4 | 1 |
| [schemas_time_entry](modules/schemas_time_entry.md) | 4 | 0 |
| [agent_routing_observability](modules/agent_routing_observability.md) | 4 | 5 |
| [agent_run_read_service](modules/agent_run_read_service.md) | 4 | 6 |
| [delivery_time_github](modules/delivery_time_github.md) | 4 | 9 |
| [discussion_service](modules/discussion_service.md) | 4 | 12 |
| [email_settings_service](modules/email_settings_service.md) | 4 | 6 |
| [llm_service](modules/llm_service.md) | 4 | 7 |
| [maintenance_window_service](modules/maintenance_window_service.md) | 4 | 8 |
| [model_identity](modules/model_identity.md) | 4 | 0 |
| [pipeline_read_service](modules/pipeline_read_service.md) | 4 | 19 |
| [task_bulk_operation_service](modules/task_bulk_operation_service.md) | 4 | 15 |
| [time_entry_service](modules/time_entry_service.md) | 4 | 9 |
| [command_reason](modules/command_reason.md) | 4 | 0 |
| [test_project_identity](modules/test_project_identity.md) | 4 | 8 |
| [working_day](modules/working_day.md) | 4 | 0 |
| [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md) | 4 | 12 |
| [test_pm_harnesses_and_ownership](modules/test_pm_harnesses_and_ownership.md) | 4 | 22 |
| [test_scheduler_dependencies](modules/test_scheduler_dependencies.md) | 4 | 8 |
| [OnTrackSummary](modules/OnTrackSummary.md) | 4 | 6 |
| [dialogLayer](modules/dialogLayer.md) | 4 | 0 |
| [leaveGuardBypass](modules/leaveGuardBypass.md) | 4 | 0 |
| [AppTopNav](modules/AppTopNav.md) | 4 | 13 |
| [commandMenuEvents](modules/commandMenuEvents.md) | 4 | 0 |
| [ProjectForm](modules/ProjectForm.md) | 4 | 22 |
| [useOperatingTeamChoices](modules/useOperatingTeamChoices.md) | 4 | 1 |
| [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md) | 4 | 10 |
| [AdminAccessPanel](modules/AdminAccessPanel.md) | 4 | 7 |
| [ReadOnlyFieldset](modules/ReadOnlyFieldset.md) | 4 | 1 |
| [WithheldValuesNote](modules/WithheldValuesNote.md) | 4 | 0 |
| [settingsFieldLabels](modules/settingsFieldLabels.md) | 4 | 0 |
| [TaskBriefEditor](modules/TaskBriefEditor.md) | 4 | 3 |
| [TaskReviewer](modules/TaskReviewer.md) | 4 | 3 |
| [TimeEntriesPanel](modules/TimeEntriesPanel.md) | 4 | 17 |
| [WorkMetricsLine](modules/WorkMetricsLine.md) | 4 | 4 |
| [closedAcceptance](modules/closedAcceptance.md) | 4 | 1 |
| [taskRowValues](modules/taskRowValues.md) | 4 | 1 |
| [useTaskDeliveryFacts](modules/useTaskDeliveryFacts.md) | 4 | 2 |
| [AgentTeamRemovalDialog](modules/AgentTeamRemovalDialog.md) | 4 | 4 |
| [ModelCardsView](modules/ModelCardsView.md) | 4 | 19 |
| [PMProjectOwnership](modules/PMProjectOwnership.md) | 4 | 10 |
| [InlineEmptyState](modules/InlineEmptyState.md) | 4 | 0 |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | 4 | 1 |
| [sampleProjectStore](modules/sampleProjectStore.md) | 4 | 1 |
| [AccountMenu](modules/AccountMenu.md) | 4 | 14 |
| [useProjectEditAccess](modules/useProjectEditAccess.md) | 4 | 1 |
| [planningMasters_masters](modules/planningMasters_masters.md) | 4 | 2 |
| [taskViewParams](modules/taskViewParams.md) | 4 | 4 |
| [workQueryFreshness](modules/workQueryFreshness.md) | 4 | 0 |
| [useAgentReasonRefusal](modules/useAgentReasonRefusal.md) | 4 | 1 |
| [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md) | 4 | 1 |
| [adminView](modules/adminView.md) | 4 | 0 |
| [taskLabels.en](modules/taskLabels.en.md) | 4 | 0 |
| [AnalyticsPage](modules/AnalyticsPage.md) | 4 | 11 |
| [GanttPage](modules/GanttPage.md) | 4 | 30 |
| [calendarService](modules/calendarService.md) | 4 | 3 |
| [timeEntryService](modules/timeEntryService.md) | 4 | 1 |
| [modelAwareRouting](modules/modelAwareRouting.md) | 4 | 1 |
| [workspaceApi](modules/workspaceApi.md) | 4 | 2 |
| [analyticsScope](modules/analyticsScope.md) | 4 | 0 |
| [visibleWork](modules/visibleWork.md) | 4 | 4 |
| [acceptance_artifacts](modules/acceptance_artifacts.md) | 3 | 1 |
| [loader](modules/loader.md) | 3 | 1 |
| [status](modules/status.md) | 3 | 3 |
| [iteration_hooks](modules/iteration_hooks.md) | 3 | 3 |
| [database_migration_closeout](modules/database_migration_closeout.md) | 3 | 2 |
| [models_discussion](modules/models_discussion.md) | 3 | 3 |
| [models_maintenance](modules/models_maintenance.md) | 3 | 2 |
| [native_connection](modules/native_connection.md) | 3 | 2 |
| [models_runtime_observation](modules/models_runtime_observation.md) | 3 | 2 |
| [models_template](modules/models_template.md) | 3 | 2 |
| [agent_catalog](modules/agent_catalog.md) | 3 | 26 |
| [routers_github](modules/routers_github.md) | 3 | 9 |
| [routers_identity](modules/routers_identity.md) | 3 | 21 |
| [routers_llm](modules/routers_llm.md) | 3 | 9 |
| [snapshots](modules/snapshots.md) | 3 | 14 |
| [routers_team](modules/routers_team.md) | 3 | 17 |
| [schemas_delivery_dependency](modules/schemas_delivery_dependency.md) | 3 | 0 |
| [schemas_llm](modules/schemas_llm.md) | 3 | 1 |
| [schemas_maintenance](modules/schemas_maintenance.md) | 3 | 0 |
| [merge_approval](modules/merge_approval.md) | 3 | 1 |
| [schemas_network_access](modules/schemas_network_access.md) | 3 | 0 |
| [schemas_outbound_webhook](modules/schemas_outbound_webhook.md) | 3 | 1 |
| [schemas_project_access](modules/schemas_project_access.md) | 3 | 1 |
| [task_detail](modules/task_detail.md) | 3 | 4 |
| [admin_key_usage](modules/admin_key_usage.md) | 3 | 4 |
| [agent_team_credentials](modules/agent_team_credentials.md) | 3 | 0 |
| [allocation_removal](modules/allocation_removal.md) | 3 | 10 |
| [services_delivery_time](modules/services_delivery_time.md) | 3 | 1 |
| [live_attempt](modules/live_attempt.md) | 3 | 9 |
| [services_network_access](modules/services_network_access.md) | 3 | 2 |
| [owner_acceptance](modules/owner_acceptance.md) | 3 | 9 |
| [plan_checkpoints](modules/plan_checkpoints.md) | 3 | 0 |
| [project_github_repository_service](modules/project_github_repository_service.md) | 3 | 5 |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | 3 | 12 |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | 3 | 2 |
| [services_task_model_choice](modules/services_task_model_choice.md) | 3 | 18 |
| [template_service](modules/template_service.md) | 3 | 3 |
| [import_parser](modules/import_parser.md) | 3 | 1 |
| [delivery](modules/delivery.md) | 3 | 8 |
| [delivery_time_world](modules/delivery_time_world.md) | 3 | 17 |
| [live_saved_work](modules/live_saved_work.md) | 3 | 20 |
| [quota_world](modules/quota_world.md) | 3 | 11 |
| [wait_world](modules/wait_world.md) | 3 | 4 |
| [test_client_address_forwarding](modules/test_client_address_forwarding.md) | 3 | 2 |
| [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md) | 3 | 30 |
| [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md) | 3 | 25 |
| [test_iteration_release_target](modules/test_iteration_release_target.md) | 3 | 5 |
| [test_model_catalog_cleanup](modules/test_model_catalog_cleanup.md) | 3 | 3 |
| [test_supplier_cost_limits](modules/test_supplier_cost_limits.md) | 3 | 25 |
| [test_supplier_run_charges](modules/test_supplier_run_charges.md) | 3 | 18 |
| [App](modules/App.md) | 3 | 5 |
| [AdminViewIndicator](modules/AdminViewIndicator.md) | 3 | 2 |
| [RoutingCandidateComparison](modules/RoutingCandidateComparison.md) | 3 | 5 |
| [StatusDistribution](modules/StatusDistribution.md) | 3 | 5 |
| [CapacitySection](modules/CapacitySection.md) | 3 | 25 |
| [PlanQuotaWindows](modules/PlanQuotaWindows.md) | 3 | 6 |
| [TeamList](modules/TeamList.md) | 3 | 14 |
| [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md) | 3 | 2 |
| [TaskEditDrawer](modules/TaskEditDrawer.md) | 3 | 4 |
| [IterationForm](modules/IterationForm.md) | 3 | 16 |
| [labelLookups](modules/labelLookups.md) | 3 | 0 |
| [AppShell](modules/AppShell.md) | 3 | 12 |
| [Breadcrumbs](modules/Breadcrumbs.md) | 3 | 1 |
| [ContextHelp](modules/ContextHelp.md) | 3 | 11 |
| [DocumentMetadata](modules/DocumentMetadata.md) | 3 | 1 |
| [setupGuideEvents](modules/setupGuideEvents.md) | 3 | 0 |
| [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md) | 3 | 2 |
| [OperatingTeamField](modules/OperatingTeamField.md) | 3 | 4 |
| [RoadmapView](modules/RoadmapView.md) | 3 | 16 |
| [projectPortfolio](modules/projectPortfolio.md) | 3 | 1 |
| [EffortModifierCard](modules/EffortModifierCard.md) | 3 | 8 |
| [WorkCalendarSettings](modules/WorkCalendarSettings.md) | 3 | 20 |
| [AcceptedCriteria](modules/AcceptedCriteria.md) | 3 | 2 |
| [DeliveryDependencies](modules/DeliveryDependencies.md) | 3 | 13 |
| [ImportTasksModal](modules/ImportTasksModal.md) | 3 | 8 |
| [OwnerApprovalNotice](modules/OwnerApprovalNotice.md) | 3 | 7 |
| [PagedTaskBrowser](modules/PagedTaskBrowser.md) | 3 | 8 |
| [QuickCapture](modules/QuickCapture.md) | 3 | 7 |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | 3 | 4 |
| [TaskApprovalsPanel](modules/TaskApprovalsPanel.md) | 3 | 11 |
| [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md) | 3 | 13 |
| [TaskDiscussion](modules/TaskDiscussion.md) | 3 | 12 |
| [TaskHeldAcceptance](modules/TaskHeldAcceptance.md) | 3 | 3 |
| [TaskReassign](modules/TaskReassign.md) | 3 | 17 |
| [TaskReviewHistory](modules/TaskReviewHistory.md) | 3 | 4 |
| [TaskSelectionBar](modules/TaskSelectionBar.md) | 3 | 2 |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | 3 | 16 |
| [taskDraftStorage](modules/taskDraftStorage.md) | 3 | 1 |
| [useTaskSelection](modules/useTaskSelection.md) | 3 | 0 |
| [ActorDirectoryBrowser](modules/ActorDirectoryBrowser.md) | 3 | 8 |
| [AgentTeams](modules/AgentTeams.md) | 3 | 14 |
| [AgentWaitingRemovalDialog](modules/AgentWaitingRemovalDialog.md) | 3 | 8 |
| [ConnectionState](modules/ConnectionState.md) | 3 | 1 |
| [ConnectionSteps](modules/ConnectionSteps.md) | 3 | 9 |
| [IdentityChangeRemedy](modules/IdentityChangeRemedy.md) | 3 | 9 |
| [ServerCodes](modules/ServerCodes.md) | 3 | 0 |
| [TaskModelPicker](modules/TaskModelPicker.md) | 3 | 14 |
| [TeamConnect](modules/TeamConnect.md) | 3 | 13 |
| [roleAssignmentModes](modules/roleAssignmentModes.md) | 3 | 1 |
| [StatusPill](modules/StatusPill.md) | 3 | 2 |
| [SegmentedControl](modules/SegmentedControl.md) | 3 | 0 |
| [agentTeamSetup_waitingWork](modules/agentTeamSetup_waitingWork.md) | 3 | 5 |
| [GetStartedPanel](modules/GetStartedPanel.md) | 3 | 11 |
| [sampleProject](modules/sampleProject.md) | 3 | 9 |
| [setupReturn](modules/setupReturn.md) | 3 | 0 |
| [IdentityBanners](modules/IdentityBanners.md) | 3 | 2 |
| [LocalProfilePicker](modules/LocalProfilePicker.md) | 3 | 8 |
| [StepUpPrompt](modules/StepUpPrompt.md) | 3 | 6 |
| [adminState](modules/adminState.md) | 3 | 1 |
| [atRiskReasons](modules/atRiskReasons.md) | 3 | 2 |
| [scheduleCapacityIssues](modules/scheduleCapacityIssues.md) | 3 | 1 |
| [usePlanningReadiness](modules/usePlanningReadiness.md) | 3 | 13 |
| [namedIteration](modules/namedIteration.md) | 3 | 1 |
| [emptyStates](modules/emptyStates.md) | 3 | 0 |
| [teamRecords](modules/teamRecords.md) | 3 | 0 |
| [TriagePage](modules/TriagePage.md) | 3 | 21 |
| [githubService](modules/githubService.md) | 3 | 2 |
| [planShareService](modules/planShareService.md) | 3 | 1 |
| [sessionService](modules/sessionService.md) | 3 | 1 |
| [themeStore](modules/themeStore.md) | 3 | 0 |
| [labelLookupFixtures](modules/labelLookupFixtures.md) | 3 | 2 |
| [types_calendar](modules/types_calendar.md) | 3 | 0 |
| [deliveryMetrics](modules/deliveryMetrics.md) | 3 | 0 |
| [emailSettings](modules/emailSettings.md) | 3 | 1 |
| [focusLifecycle](modules/focusLifecycle.md) | 3 | 0 |
| [savedViewState](modules/savedViewState.md) | 3 | 3 |
| [sessionMode](modules/sessionMode.md) | 3 | 0 |
| [templateDefaults](modules/templateDefaults.md) | 3 | 0 |
| [agent_key_file](modules/agent_key_file.md) | 2 | 0 |
| [leases](modules/leases.md) | 2 | 4 |
| [preflight](modules/preflight.md) | 2 | 5 |
| [iteration_reads](modules/iteration_reads.md) | 2 | 0 |
| [iteration_wait_state](modules/iteration_wait_state.md) | 2 | 2 |
| [cli_server_acceptance](modules/cli_server_acceptance.md) | 2 | 3 |
| [allocation_identity](modules/allocation_identity.md) | 2 | 1 |
| [database_migration_canonical](modules/database_migration_canonical.md) | 2 | 2 |
| [team_links](modules/team_links.md) | 2 | 0 |
| [models_database_migration](modules/models_database_migration.md) | 2 | 2 |
| [calendars](modules/calendars.md) | 2 | 5 |
| [routers_email_settings](modules/routers_email_settings.md) | 2 | 5 |
| [routers_intake](modules/routers_intake.md) | 2 | 7 |
| [iterations](modules/iterations.md) | 2 | 14 |
| [labels](modules/labels.md) | 2 | 4 |
| [outbound_webhooks](modules/outbound_webhooks.md) | 2 | 6 |
| [projects](modules/projects.md) | 2 | 17 |
| [request_sources](modules/request_sources.md) | 2 | 4 |
| [revision_headers](modules/revision_headers.md) | 2 | 0 |
| [saved_views](modules/saved_views.md) | 2 | 7 |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | 2 | 5 |
| [routers_session](modules/routers_session.md) | 2 | 5 |
| [routers_system_settings](modules/routers_system_settings.md) | 2 | 4 |
| [templates](modules/templates.md) | 2 | 4 |
| [routers_triage](modules/routers_triage.md) | 2 | 10 |
| [agent_run_read](modules/agent_run_read.md) | 2 | 2 |
| [schemas_autonomy](modules/schemas_autonomy.md) | 2 | 0 |
| [schemas_delivery_evidence](modules/schemas_delivery_evidence.md) | 2 | 0 |
| [delivery_metrics](modules/delivery_metrics.md) | 2 | 0 |
| [schemas_email_settings](modules/schemas_email_settings.md) | 2 | 1 |
| [schemas_plan_share](modules/schemas_plan_share.md) | 2 | 0 |
| [schemas_runtime_observation](modules/schemas_runtime_observation.md) | 2 | 2 |
| [agent_definition_gaps](modules/agent_definition_gaps.md) | 2 | 4 |
| [bounded_scope_reads](modules/bounded_scope_reads.md) | 2 | 0 |
| [dependency_order](modules/dependency_order.md) | 2 | 4 |
| [github_webhook_service](modules/github_webhook_service.md) | 2 | 20 |
| [hierarchy_repair_service](modules/hierarchy_repair_service.md) | 2 | 8 |
| [import_planning_service](modules/import_planning_service.md) | 2 | 4 |
| [iteration_date_move](modules/iteration_date_move.md) | 2 | 11 |
| [notification_service](modules/notification_service.md) | 2 | 3 |
| [plan_share_service](modules/plan_share_service.md) | 2 | 6 |
| [release_deployment_service](modules/release_deployment_service.md) | 2 | 4 |
| [subscription_learning](modules/subscription_learning.md) | 2 | 3 |
| [task_recovery_service](modules/task_recovery_service.md) | 2 | 5 |
| [team_transition](modules/team_transition.md) | 2 | 11 |
| [time_report_service](modules/time_report_service.md) | 2 | 5 |
| [web_intake_service](modules/web_intake_service.md) | 2 | 5 |
| [public_origin](modules/public_origin.md) | 2 | 1 |
| [advisory](modules/advisory.md) | 2 | 4 |
| [lock_order](modules/lock_order.md) | 2 | 1 |
| [quota_capture_child](modules/quota_capture_child.md) | 2 | 2 |
| [quota_check_child](modules/quota_check_child.md) | 2 | 2 |
| [test_agent_admin_read](modules/test_agent_admin_read.md) | 2 | 17 |
| [test_agent_admin_session](modules/test_agent_admin_session.md) | 2 | 11 |
| [test_agent_definition_gaps](modules/test_agent_definition_gaps.md) | 2 | 8 |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | 2 | 21 |
| [test_agent_rationale_replay](modules/test_agent_rationale_replay.md) | 2 | 8 |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | 2 | 11 |
| [test_delivery_dependencies](modules/test_delivery_dependencies.md) | 2 | 14 |
| [test_delivery_evidence](modules/test_delivery_evidence.md) | 2 | 27 |
| [test_held_acceptance](modules/test_held_acceptance.md) | 2 | 19 |
| [test_iteration_dispatch](modules/test_iteration_dispatch.md) | 2 | 21 |
| [test_maintenance_window](modules/test_maintenance_window.md) | 2 | 13 |
| [test_manual_provenance_record](modules/test_manual_provenance_record.md) | 2 | 27 |
| [test_mcp_quota_card_tools](modules/test_mcp_quota_card_tools.md) | 2 | 11 |
| [test_model_cards](modules/test_model_cards.md) | 2 | 11 |
| [test_owner_override_acceptance](modules/test_owner_override_acceptance.md) | 2 | 14 |
| [test_publish_over_existing_commitment](modules/test_publish_over_existing_commitment.md) | 2 | 15 |
| [test_reviewer_feasibility](modules/test_reviewer_feasibility.md) | 2 | 39 |
| [test_start_on_accepted_prerequisite](modules/test_start_on_accepted_prerequisite.md) | 2 | 23 |
| [test_task_postponement](modules/test_task_postponement.md) | 2 | 25 |
| [test_workspace_admin_authority](modules/test_workspace_admin_authority.md) | 2 | 16 |
| [UserSessionBadge](modules/UserSessionBadge.md) | 2 | 3 |
| [AgentAdminSessionBanner](modules/AgentAdminSessionBanner.md) | 2 | 4 |
| [ReadOnlySessionFieldset](modules/ReadOnlySessionFieldset.md) | 2 | 1 |
| [AssignedAgentsSummary](modules/AssignedAgentsSummary.md) | 2 | 5 |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | 2 | 21 |
| [useReviewerFeasibility](modules/useReviewerFeasibility.md) | 2 | 4 |
| [DeliveryAnalytics](modules/DeliveryAnalytics.md) | 2 | 6 |
| [ExecutionUsagePanel](modules/ExecutionUsagePanel.md) | 2 | 5 |
| [useAnalyticsScope](modules/useAnalyticsScope.md) | 2 | 2 |
| [InteractiveCalendar](modules/InteractiveCalendar.md) | 2 | 3 |
| [CapacityTable](modules/CapacityTable.md) | 2 | 16 |
| [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md) | 2 | 10 |
| [QuotaReviewPanel](modules/QuotaReviewPanel.md) | 2 | 9 |
| [QuotaUtilizationPanel](modules/QuotaUtilizationPanel.md) | 2 | 9 |
| [TeamForm](modules/TeamForm.md) | 2 | 14 |
| [FullscreenWorkspace](modules/FullscreenWorkspace.md) | 2 | 1 |
| [WorkFreshness](modules/WorkFreshness.md) | 2 | 1 |
| [WorkRefreshStatus](modules/WorkRefreshStatus.md) | 2 | 2 |
| [GanttBarInputs](modules/GanttBarInputs.md) | 2 | 6 |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | 2 | 5 |
| [unscheduledReason](modules/unscheduledReason.md) | 2 | 1 |
| [AllIterationsDrawer](modules/AllIterationsDrawer.md) | 2 | 8 |
| [AnnualCalendarFields](modules/AnnualCalendarFields.md) | 2 | 2 |
| [IterationCapacityLine](modules/IterationCapacityLine.md) | 2 | 4 |
| [iterationImportMapping](modules/iterationImportMapping.md) | 2 | 1 |
| [LabelChip](modules/LabelChip.md) | 2 | 0 |
| [LabelLookupNotice](modules/LabelLookupNotice.md) | 2 | 1 |
| [BareLayout](modules/BareLayout.md) | 2 | 5 |
| [BrandMark](modules/BrandMark.md) | 2 | 0 |
| [RouteErrorBoundary](modules/RouteErrorBoundary.md) | 2 | 2 |
| [CapacityIssueList](modules/CapacityIssueList.md) | 2 | 6 |
| [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md) | 2 | 5 |
| [PlanBlockersSection](modules/PlanBlockersSection.md) | 2 | 18 |
| [PlanShareSection](modules/PlanShareSection.md) | 2 | 10 |
| [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md) | 2 | 2 |
| [InitiativeForm](modules/InitiativeForm.md) | 2 | 15 |
| [InitiativeGroupHeader](modules/InitiativeGroupHeader.md) | 2 | 9 |
| [ProjectReleasesTab](modules/ProjectReleasesTab.md) | 2 | 7 |
| [ProjectSummaryTab](modules/ProjectSummaryTab.md) | 2 | 11 |
| [ProjectTasksTab](modules/ProjectTasksTab.md) | 2 | 11 |
| [TimeEntriesReport](modules/TimeEntriesReport.md) | 2 | 11 |
| [ReleaseForm](modules/ReleaseForm.md) | 2 | 13 |
| [AccessKeysSummary](modules/AccessKeysSummary.md) | 2 | 0 |
| [AdminKeyUsagePanel](modules/AdminKeyUsagePanel.md) | 2 | 4 |
| [AdminMembersPanel](modules/AdminMembersPanel.md) | 2 | 10 |
| [AgentAccessPanel](modules/AgentAccessPanel.md) | 2 | 7 |
| [ConnectedReadersPanel](modules/ConnectedReadersPanel.md) | 2 | 5 |
| [EmailSettingsPanel](modules/EmailSettingsPanel.md) | 2 | 13 |
| [GitHubSettingsPanel](modules/GitHubSettingsPanel.md) | 2 | 17 |
| [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md) | 2 | 10 |
| [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md) | 2 | 17 |
| [QualificationKeysPanel](modules/QualificationKeysPanel.md) | 2 | 14 |
| [RuntimeConfigSettings](modules/RuntimeConfigSettings.md) | 2 | 13 |
| [SchedulingPassCard](modules/SchedulingPassCard.md) | 2 | 8 |
| [SchedulingRulesSettings](modules/SchedulingRulesSettings.md) | 2 | 15 |
| [SystemHealthPanel](modules/SystemHealthPanel.md) | 2 | 2 |
| [TemplateLabelSettings](modules/TemplateLabelSettings.md) | 2 | 17 |
| [protectedQueryKeys](modules/protectedQueryKeys.md) | 2 | 0 |
| [AssigneePicker](modules/AssigneePicker.md) | 2 | 6 |
| [AssigneeSelect](modules/AssigneeSelect.md) | 2 | 2 |
| [GitHubReadsOffNote](modules/GitHubReadsOffNote.md) | 2 | 2 |
| [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md) | 2 | 14 |
| [KanbanColumn](modules/KanbanColumn.md) | 2 | 4 |
| [claimTime](modules/claimTime.md) | 2 | 0 |
| [MergeHoldNote](modules/MergeHoldNote.md) | 2 | 3 |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | 2 | 11 |
| [SavedViewDialogs](modules/SavedViewDialogs.md) | 2 | 8 |
| [SavedViewsControl](modules/SavedViewsControl.md) | 2 | 4 |
| [StatusChangeControl](modules/StatusChangeControl.md) | 2 | 10 |
| [TaskCreateSections](modules/TaskCreateSections.md) | 2 | 1 |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | 2 | 5 |
| [TaskEvidenceHistory](modules/TaskEvidenceHistory.md) | 2 | 5 |
| [TaskSupersedeForm](modules/TaskSupersedeForm.md) | 2 | 10 |
| [TaskTextEditorModal](modules/TaskTextEditorModal.md) | 2 | 5 |
| [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md) | 2 | 2 |
| [WaitingWorkNotice](modules/WaitingWorkNotice.md) | 2 | 8 |
| [heldAcceptance](modules/heldAcceptance.md) | 2 | 2 |
| [taskEditorSnapshot](modules/taskEditorSnapshot.md) | 2 | 2 |
| [useIterationRowData](modules/useIterationRowData.md) | 2 | 5 |
| [useNarrowTaskRows](modules/useNarrowTaskRows.md) | 2 | 0 |
| [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md) | 2 | 8 |
| [useTaskLabels](modules/useTaskLabels.md) | 2 | 2 |
| [useTaskReviewer](modules/useTaskReviewer.md) | 2 | 3 |
| [AgentDeletionDialog](modules/AgentDeletionDialog.md) | 2 | 6 |
| [AgentModelAdministration](modules/AgentModelAdministration.md) | 2 | 32 |
| [AgentQuotaCoveragePanel](modules/AgentQuotaCoveragePanel.md) | 2 | 14 |
| [AgentQuotaSourceFields](modules/AgentQuotaSourceFields.md) | 2 | 2 |
| [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md) | 2 | 4 |
| [AuditedChangeDialog](modules/AuditedChangeDialog.md) | 2 | 6 |
| [ConnectAgentSteps](modules/ConnectAgentSteps.md) | 2 | 33 |
| [ConnectSupplierAccount](modules/ConnectSupplierAccount.md) | 2 | 9 |
| [CopyableBlock](modules/CopyableBlock.md) | 2 | 2 |
| [ImportTeamModal](modules/ImportTeamModal.md) | 2 | 11 |
| [ModelCardManagement](modules/ModelCardManagement.md) | 2 | 17 |
| [ModelCatalog](modules/ModelCatalog.md) | 2 | 5 |
| [ModelQuotaLinks](modules/ModelQuotaLinks.md) | 2 | 4 |
| [OperatingTeams](modules/OperatingTeams.md) | 2 | 13 |
| [ProfileMergeDialog](modules/ProfileMergeDialog.md) | 2 | 8 |
| [QuotaAccountPanel](modules/QuotaAccountPanel.md) | 2 | 16 |
| [QuotaAdministration](modules/QuotaAdministration.md) | 2 | 18 |
| [QuotaLedger](modules/QuotaLedger.md) | 2 | 8 |
| [QuotaWindowRow](modules/QuotaWindowRow.md) | 2 | 3 |
| [RuntimeIdentity](modules/RuntimeIdentity.md) | 2 | 2 |
| [TeamDirectory](modules/TeamDirectory.md) | 2 | 18 |
| [TeamProfileManager](modules/TeamProfileManager.md) | 2 | 37 |
| [TeamReview](modules/TeamReview.md) | 2 | 9 |
| [auditedChange](modules/auditedChange.md) | 2 | 1 |
| [quotaCoverageModel](modules/quotaCoverageModel.md) | 2 | 1 |
| [useDirectoryTeams](modules/useDirectoryTeams.md) | 2 | 2 |
| [ConvertTriageDrawer](modules/ConvertTriageDrawer.md) | 2 | 25 |
| [TriageActionModal](modules/TriageActionModal.md) | 2 | 11 |
| [TriageDetailPanel](modules/TriageDetailPanel.md) | 2 | 12 |
| [TriageList](modules/TriageList.md) | 2 | 8 |
| [MasterProgress](modules/MasterProgress.md) | 2 | 0 |
| [Pill](modules/Pill.md) | 2 | 1 |
| [ViewSwitch](modules/ViewSwitch.md) | 2 | 1 |
| [statusScopes](modules/statusScopes.md) | 2 | 1 |
| [useAgentTeamReadiness](modules/useAgentTeamReadiness.md) | 2 | 2 |
| [SampleProjectAction](modules/SampleProjectAction.md) | 2 | 14 |
| [sampleProject.fixture](modules/sampleProject.fixture.md) | 2 | 1 |
| [useGetStarted](modules/useGetStarted.md) | 2 | 3 |
| [LocalAdminCodeForm](modules/LocalAdminCodeForm.md) | 2 | 7 |
| [accountMenuRow](modules/accountMenuRow.md) | 2 | 0 |
| [overviewSignals](modules/overviewSignals.md) | 2 | 9 |
| [assignmentOptions](modules/assignmentOptions.md) | 2 | 5 |
| [planCheckpoints](modules/planCheckpoints.md) | 2 | 2 |
| [planEvidence](modules/planEvidence.md) | 2 | 6 |
| [planningNavigationInvalidation](modules/planningNavigationInvalidation.md) | 2 | 1 |
| [scheduleApply](modules/scheduleApply.md) | 2 | 2 |
| [scheduleEvidence](modules/scheduleEvidence.md) | 2 | 1 |
| [useIterationPanels](modules/useIterationPanels.md) | 2 | 0 |
| [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md) | 2 | 2 |
| [useTimeEntries](modules/useTimeEntries.md) | 2 | 2 |
| [SystemLanguageProvider](modules/SystemLanguageProvider.md) | 2 | 0 |
| [firstRun](modules/firstRun.md) | 2 | 0 |
| [pagination](modules/pagination.md) | 2 | 0 |
| [planSchedule](modules/planSchedule.md) | 2 | 0 |
| [planWork](modules/planWork.md) | 2 | 0 |
| [planningInputMessages](modules/planningInputMessages.md) | 2 | 0 |
| [quotaAdmin.en](modules/quotaAdmin.en.md) | 2 | 0 |
| [quotaAdmin.ru](modules/quotaAdmin.ru.md) | 2 | 0 |
| [schedulingDisplay](modules/schedulingDisplay.md) | 2 | 2 |
| [taskLabels.ru](modules/taskLabels.ru.md) | 2 | 0 |
| [timeEntries](modules/timeEntries.md) | 2 | 0 |
| [helpContexts](modules/helpContexts.md) | 2 | 3 |
| [workspaces](modules/workspaces.md) | 2 | 1 |
| [MyWorkPage](modules/MyWorkPage.md) | 2 | 30 |
| [PlanSharePage](modules/PlanSharePage.md) | 2 | 10 |
| [ProjectsPage](modules/ProjectsPage.md) | 2 | 25 |
| [discussionService](modules/discussionService.md) | 2 | 1 |
| [exportService](modules/exportService.md) | 2 | 2 |
| [snapshotService](modules/snapshotService.md) | 2 | 1 |
| [systemSettingsService](modules/systemSettingsService.md) | 2 | 2 |
| [accessibilityInvariants](modules/accessibilityInvariants.md) | 2 | 0 |
| [githubReadsRefusal](modules/githubReadsRefusal.md) | 2 | 0 |
| [narrowScreen](modules/narrowScreen.md) | 2 | 0 |
| [routeRegistry](modules/routeRegistry.md) | 2 | 1 |
| [executionUsage](modules/executionUsage.md) | 2 | 0 |
| [requestSource](modules/requestSource.md) | 2 | 0 |
| [source_binding](modules/source_binding.md) | 2 | 0 |
| [topology](modules/topology.md) | 1 | 1 |
| [execution_mode](modules/execution_mode.md) | 1 | 0 |
| [handoff](modules/handoff.md) | 1 | 5 |
| [orchestration](modules/orchestration.md) | 1 | 2 |
| [providers](modules/providers.md) | 1 | 2 |
| [cli_closeout](modules/cli_closeout.md) | 1 | 3 |
| [cli_cutover](modules/cli_cutover.md) | 1 | 2 |
| [demo_workspace](modules/demo_workspace.md) | 1 | 30 |
| [iteration_hook_process](modules/iteration_hook_process.md) | 1 | 0 |
| [iteration_queue](modules/iteration_queue.md) | 1 | 4 |
| [local_admin_code](modules/local_admin_code.md) | 1 | 4 |
| [upgrade](modules/upgrade.md) | 1 | 2 |
| [worker](modules/worker.md) | 1 | 5 |
| [routers_capacity](modules/routers_capacity.md) | 1 | 2 |
| [delivery_dependencies](modules/delivery_dependencies.md) | 1 | 4 |
| [routers_discussion](modules/routers_discussion.md) | 1 | 3 |
| [maintenance_windows](modules/maintenance_windows.md) | 1 | 4 |
| [routers_operating_teams](modules/routers_operating_teams.md) | 1 | 6 |
| [plan_shares](modules/plan_shares.md) | 1 | 6 |
| [supplier_accounts](modules/supplier_accounts.md) | 1 | 9 |
| [time_entries](modules/time_entries.md) | 1 | 7 |
| [schemas_agent_connect](modules/schemas_agent_connect.md) | 1 | 1 |
| [import_review](modules/import_review.md) | 1 | 0 |
| [schemas_scheduling_rules](modules/schemas_scheduling_rules.md) | 1 | 0 |
| [schemas_session](modules/schemas_session.md) | 1 | 0 |
| [snapshot](modules/snapshot.md) | 1 | 0 |
| [time_report](modules/time_report.md) | 1 | 0 |
| [agent_deletion](modules/agent_deletion.md) | 1 | 8 |
| [autonomy_work_package_service](modules/autonomy_work_package_service.md) | 1 | 10 |
| [model_binding_cleanup](modules/model_binding_cleanup.md) | 1 | 6 |
| [model_catalog_cleanup](modules/model_catalog_cleanup.md) | 1 | 8 |
| [native_session_service](modules/native_session_service.md) | 1 | 8 |
| [pipeline_filters](modules/pipeline_filters.md) | 1 | 2 |
| [reviewer_feasibility](modules/reviewer_feasibility.md) | 1 | 16 |
| [runtime_observation_service](modules/runtime_observation_service.md) | 1 | 8 |
| [task_import_service](modules/task_import_service.md) | 1 | 11 |
| [team_cleanup](modules/team_cleanup.md) | 1 | 7 |
| [text_similarity](modules/text_similarity.md) | 1 | 0 |
| [test_server_acceptance](modules/test_server_acceptance.md) | 1 | 6 |
| [test_cutover_evidence](modules/test_cutover_evidence.md) | 1 | 2 |
| [test_source_preflight](modules/test_source_preflight.md) | 1 | 4 |
| [app_reads](modules/app_reads.md) | 1 | 0 |
| [delivery_target](modules/delivery_target.md) | 1 | 0 |
| [factories](modules/factories.md) | 1 | 0 |
| [faults](modules/faults.md) | 1 | 0 |
| [iteration_cli_child](modules/iteration_cli_child.md) | 1 | 3 |
| [lock_races](modules/lock_races.md) | 1 | 1 |
| [preloaded_cli](modules/preloaded_cli.md) | 1 | 2 |
| [schema](modules/schema.md) | 1 | 0 |
| [test_admin_step_up](modules/test_admin_step_up.md) | 1 | 12 |
| [test_agent_dispatchability](modules/test_agent_dispatchability.md) | 1 | 14 |
| [test_agent_team_catalog](modules/test_agent_team_catalog.md) | 1 | 10 |
| [test_agent_write_route_authority](modules/test_agent_write_route_authority.md) | 1 | 8 |
| [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md) | 1 | 26 |
| [test_authority_migrations](modules/test_authority_migrations.md) | 1 | 2 |
| [test_execution_planning_window](modules/test_execution_planning_window.md) | 1 | 23 |
| [test_execution_usage](modules/test_execution_usage.md) | 1 | 11 |
| [test_iteration_review](modules/test_iteration_review.md) | 1 | 23 |
| [test_iteration_supervisor](modules/test_iteration_supervisor.md) | 1 | 15 |
| [test_iteration_wake_server](modules/test_iteration_wake_server.md) | 1 | 19 |
| [test_live_attempt_updates](modules/test_live_attempt_updates.md) | 1 | 27 |
| [test_owner_accepts_own_work](modules/test_owner_accepts_own_work.md) | 1 | 22 |
| [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md) | 1 | 25 |
| [test_postponement_agent_tools](modules/test_postponement_agent_tools.md) | 1 | 12 |
| [test_proxy_query_logs](modules/test_proxy_query_logs.md) | 1 | 1 |
| [test_quota_lost_report](modules/test_quota_lost_report.md) | 1 | 6 |
| [test_quota_renewal](modules/test_quota_renewal.md) | 1 | 10 |
| [test_rebaseline_reason_preview](modules/test_rebaseline_reason_preview.md) | 1 | 23 |
| [test_release_review_verdicts](modules/test_release_review_verdicts.md) | 1 | 34 |
| [test_retained_estimate_revalidation](modules/test_retained_estimate_revalidation.md) | 1 | 20 |
| [test_review_harness_sessions](modules/test_review_harness_sessions.md) | 1 | 12 |
| [test_row_occupied_days](modules/test_row_occupied_days.md) | 1 | 17 |
| [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md) | 1 | 23 |
| [test_task_approvals](modules/test_task_approvals.md) | 1 | 19 |
| [test_task_replacement](modules/test_task_replacement.md) | 1 | 33 |
| [test_task_routing_consistency](modules/test_task_routing_consistency.md) | 1 | 14 |
| [test_task_supersession](modules/test_task_supersession.md) | 1 | 25 |
| [test_team_member_agent_connected](modules/test_team_member_agent_connected.md) | 1 | 6 |
| [test_time_entries](modules/test_time_entries.md) | 1 | 14 |
| [single-page-toolbar](modules/single-page-toolbar.md) | 1 | 0 |
| [check-query-feedback](modules/check-query-feedback.md) | 1 | 0 |
| [ReviewerFeasibilityPanel](modules/ReviewerFeasibilityPanel.md) | 1 | 5 |
| [QuotaTargetEditor](modules/QuotaTargetEditor.md) | 1 | 9 |
| [UndispatchableAgentRows](modules/UndispatchableAgentRows.md) | 1 | 3 |
| [VacationManager](modules/VacationManager.md) | 1 | 12 |
| [UnscheduledTasks](modules/UnscheduledTasks.md) | 1 | 2 |
| [IterationEditorDrawer](modules/IterationEditorDrawer.md) | 1 | 4 |
| [IterationImportDialog](modules/IterationImportDialog.md) | 1 | 14 |
| [IterationList](modules/IterationList.md) | 1 | 13 |
| [ScopePicker](modules/ScopePicker.md) | 1 | 1 |
| [NotificationsPanel](modules/NotificationsPanel.md) | 1 | 5 |
| [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md) | 1 | 3 |
| [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md) | 1 | 11 |
| [PlanIterationDrawers](modules/PlanIterationDrawers.md) | 1 | 7 |
| [PlanOwnerApprovals](modules/PlanOwnerApprovals.md) | 1 | 6 |
| [PlanReviewSection](modules/PlanReviewSection.md) | 1 | 13 |
| [PlanScheduleSection](modules/PlanScheduleSection.md) | 1 | 23 |
| [PlanWorkSection](modules/PlanWorkSection.md) | 1 | 16 |
| [AddMilestoneModal](modules/AddMilestoneModal.md) | 1 | 7 |
| [MilestoneFormDrawer](modules/MilestoneFormDrawer.md) | 1 | 6 |
| [MilestonesSection](modules/MilestonesSection.md) | 1 | 8 |
| [PostUpdateDrawer](modules/PostUpdateDrawer.md) | 1 | 6 |
| [ProjectHeaderFields](modules/ProjectHeaderFields.md) | 1 | 15 |
| [ProjectIterationsSection](modules/ProjectIterationsSection.md) | 1 | 15 |
| [ProjectIterationsTab](modules/ProjectIterationsTab.md) | 1 | 0 |
| [ProjectRequestsTab](modules/ProjectRequestsTab.md) | 1 | 2 |
| [ProjectUpdatesTab](modules/ProjectUpdatesTab.md) | 1 | 5 |
| [SetDatesPopover](modules/SetDatesPopover.md) | 1 | 8 |
| [ReleaseArchiveForm](modules/ReleaseArchiveForm.md) | 1 | 6 |
| [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md) | 1 | 3 |
| [ReleaseMoveForm](modules/ReleaseMoveForm.md) | 1 | 9 |
| [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md) | 1 | 0 |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | 1 | 3 |
| [ConstraintsPanel](modules/ConstraintsPanel.md) | 1 | 3 |
| [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md) | 1 | 0 |
| [AtRiskTaskReasons](modules/AtRiskTaskReasons.md) | 1 | 2 |
| [BacklogPanel](modules/BacklogPanel.md) | 1 | 13 |
| [DefinitionReasonsChip](modules/DefinitionReasonsChip.md) | 1 | 4 |
| [KanbanStoppedLane](modules/KanbanStoppedLane.md) | 1 | 4 |
| [PipelineMergeHold](modules/PipelineMergeHold.md) | 1 | 4 |
| [TaskContextSummary](modules/TaskContextSummary.md) | 1 | 5 |
| [TaskLabelNotice](modules/TaskLabelNotice.md) | 1 | 4 |
| [TaskMergeDialog](modules/TaskMergeDialog.md) | 1 | 6 |
| [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md) | 1 | 13 |
| [TaskPostponeForm](modules/TaskPostponeForm.md) | 1 | 9 |
| [TaskPostponementPanel](modules/TaskPostponementPanel.md) | 1 | 10 |
| [TaskRecordAcceptance](modules/TaskRecordAcceptance.md) | 1 | 9 |
| [TaskRecordProvenance](modules/TaskRecordProvenance.md) | 1 | 11 |
| [TaskRoutingSummary](modules/TaskRoutingSummary.md) | 1 | 2 |
| [TaskViewOptions](modules/TaskViewOptions.md) | 1 | 3 |
| [taskSearchResults](modules/taskSearchResults.md) | 1 | 2 |
| [usePipeline](modules/usePipeline.md) | 1 | 7 |
| [useSavedViewManager](modules/useSavedViewManager.md) | 1 | 10 |
| [useWaitingWork](modules/useWaitingWork.md) | 1 | 10 |
| [ModelBindings](modules/ModelBindings.md) | 1 | 5 |
| [ModelCleanupDialog](modules/ModelCleanupDialog.md) | 1 | 4 |
| [PMHarnessPanel](modules/PMHarnessPanel.md) | 1 | 10 |
| [ProfileSetupKey](modules/ProfileSetupKey.md) | 1 | 5 |
| [QuotaAccountAgents](modules/QuotaAccountAgents.md) | 1 | 15 |
| [QuotaChangeDialog](modules/QuotaChangeDialog.md) | 1 | 3 |
| [QuotaCostLimits](modules/QuotaCostLimits.md) | 1 | 8 |
| [QuotaModelWeights](modules/QuotaModelWeights.md) | 1 | 11 |
| [RegisterAgentDialog](modules/RegisterAgentDialog.md) | 1 | 20 |
| [TeamCleanupDialog](modules/TeamCleanupDialog.md) | 1 | 5 |
| [TeamManifestForm](modules/TeamManifestForm.md) | 1 | 10 |
| [VacationCsvImport](modules/VacationCsvImport.md) | 1 | 7 |
| [CreateTriageDrawer](modules/CreateTriageDrawer.md) | 1 | 15 |
| [TriageConvertSource](modules/TriageConvertSource.md) | 1 | 5 |
| [TriageDraftPreview](modules/TriageDraftPreview.md) | 1 | 5 |
| [TriageRow](modules/TriageRow.md) | 1 | 4 |
| [TriageSuggestions](modules/TriageSuggestions.md) | 1 | 6 |
| [TriageToolbar](modules/TriageToolbar.md) | 1 | 3 |
| [TriageViewMessages](modules/TriageViewMessages.md) | 1 | 1 |
| [triageViewDraft](modules/triageViewDraft.md) | 1 | 1 |
| [triageViewList](modules/triageViewList.md) | 1 | 2 |
| [useFocusAfterRender](modules/useFocusAfterRender.md) | 1 | 0 |
| [useTriageSavedView](modules/useTriageSavedView.md) | 1 | 18 |
| [useViewAddress](modules/useViewAddress.md) | 1 | 0 |
| [FilterBar](modules/FilterBar.md) | 1 | 0 |
| [PageLayout](modules/PageLayout.md) | 1 | 1 |
| [PageToolbar](modules/PageToolbar.md) | 1 | 0 |
| [manifestCodes](modules/manifestCodes.md) | 1 | 0 |
| [useWaitingAgents](modules/useWaitingAgents.md) | 1 | 3 |
| [CreateProjectModal](modules/CreateProjectModal.md) | 1 | 9 |
| [SetupReturnBar](modules/SetupReturnBar.md) | 1 | 4 |
| [useNextSetupAction](modules/useNextSetupAction.md) | 1 | 3 |
| [ElevationComplete](modules/ElevationComplete.md) | 1 | 1 |
| [overviewBacklog](modules/overviewBacklog.md) | 1 | 2 |
| [taskViewState](modules/taskViewState.md) | 1 | 5 |
| [agentTeamSetup.ru](modules/agentTeamSetup.ru.md) | 1 | 0 |
| [deliveryRefusals.en](modules/deliveryRefusals.en.md) | 1 | 0 |
| [deliveryRefusals.ru](modules/deliveryRefusals.ru.md) | 1 | 0 |
| [githubReads.ru](modules/githubReads.ru.md) | 1 | 0 |
| [landing.en](modules/landing.en.md) | 1 | 0 |
| [landing.ru](modules/landing.ru.md) | 1 | 0 |
| [literals.ru](modules/literals.ru.md) | 1 | 0 |
| [modelSelection.ru](modules/modelSelection.ru.md) | 1 | 0 |
| [operatingTeams.en](modules/operatingTeams.en.md) | 1 | 0 |
| [operatingTeams.ru](modules/operatingTeams.ru.md) | 1 | 0 |
| [ownWork.ru](modules/ownWork.ru.md) | 1 | 0 |
| [ownerApproval.en](modules/ownerApproval.en.md) | 1 | 0 |
| [ownerApproval.ru](modules/ownerApproval.ru.md) | 1 | 0 |
| [plan.ru](modules/plan.ru.md) | 1 | 0 |
| [planApply.ru](modules/planApply.ru.md) | 1 | 0 |
| [planDays.en](modules/planDays.en.md) | 1 | 0 |
| [planDays.ru](modules/planDays.ru.md) | 1 | 0 |
| [surfaces.ru](modules/surfaces.ru.md) | 1 | 0 |
| [teamwork.en](modules/teamwork.en.md) | 1 | 0 |
| [teamwork.ru](modules/teamwork.ru.md) | 1 | 0 |
| [triageViews.en](modules/triageViews.en.md) | 1 | 0 |
| [triageViews.ru](modules/triageViews.ru.md) | 1 | 0 |
| [waitingWork.ru](modules/waitingWork.ru.md) | 1 | 0 |
| [LandingPage](modules/LandingPage.md) | 1 | 3 |
| [NativeConnectionPage](modules/NativeConnectionPage.md) | 1 | 8 |
| [ProjectDetailPage](modules/ProjectDetailPage.md) | 1 | 27 |
| [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md) | 1 | 21 |
| [deliveryMetricsService](modules/deliveryMetricsService.md) | 1 | 3 |
| [emailSettingsService](modules/emailSettingsService.md) | 1 | 2 |
| [executionUsageService](modules/executionUsageService.md) | 1 | 3 |
| [healthService](modules/healthService.md) | 1 | 0 |
| [outboundWebhookService](modules/outboundWebhookService.md) | 1 | 2 |
| [requestSourceService](modules/requestSourceService.md) | 1 | 2 |
| [schedulingRulesService](modules/schedulingRulesService.md) | 1 | 2 |
| [datedText](modules/datedText.md) | 1 | 1 |
| [fixtures_waitingWork](modules/fixtures_waitingWork.md) | 1 | 2 |
| [taskServiceMock](modules/taskServiceMock.md) | 1 | 1 |
| [commandReason](modules/commandReason.md) | 1 | 0 |
| [browser_worker](modules/browser_worker.md) | 1 | 0 |
| [local_baseline](modules/local_baseline.md) | 1 | 4 |
| [run](modules/run.md) | 1 | 2 |
| [record_release_deployment](modules/record_release_deployment.md) | 1 | 0 |
| [autonomy___init__](modules/autonomy___init__.md) | 0 | 1 |
| [contracts___init__](modules/contracts___init__.md) | 0 | 1 |
| [agent_preflight](modules/agent_preflight.md) | 0 | 3 |
| [cli_database_migration](modules/cli_database_migration.md) | 0 | 4 |
| [validate_dex_registration](modules/validate_dex_registration.md) | 0 | 0 |
| [database_migration___init__](modules/database_migration___init__.md) | 0 | 2 |
| [migrations_env](modules/migrations_env.md) | 0 | 5 |
| [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md) | 0 | 0 |
| [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md) | 0 | 0 |
| [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md) | 0 | 0 |
| [20260930_0004_discussion](modules/20260930_0004_discussion.md) | 0 | 0 |
| [20261003_0005_native_connections](modules/20261003_0005_native_connections.md) | 0 | 0 |
| [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md) | 0 | 0 |
| [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md) | 0 | 0 |
| [20261007_0008_time_entries](modules/20261007_0008_time_entries.md) | 0 | 0 |
| [20261008_0009_project_identity](modules/20261008_0009_project_identity.md) | 0 | 1 |
| [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md) | 0 | 1 |
| [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md) | 0 | 1 |
| [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md) | 0 | 0 |
| [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md) | 0 | 0 |
| [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md) | 0 | 0 |
| [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md) | 0 | 0 |
| [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md) | 0 | 0 |
| [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md) | 0 | 1 |
| [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md) | 0 | 0 |
| [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md) | 0 | 0 |
| [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md) | 0 | 0 |
| [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md) | 0 | 0 |
| [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md) | 0 | 0 |
| [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md) | 0 | 0 |
| [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md) | 0 | 0 |
| [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md) | 0 | 0 |
| [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md) | 0 | 0 |
| [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md) | 0 | 0 |
| [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md) | 0 | 0 |
| [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md) | 0 | 0 |
| [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md) | 0 | 0 |
| [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md) | 0 | 0 |
| [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md) | 0 | 0 |
| [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md) | 0 | 0 |
| [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md) | 0 | 0 |
| [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md) | 0 | 0 |
| [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md) | 0 | 0 |
| [20261202_0040_release_move_archive](modules/20261202_0040_release_move_archive.md) | 0 | 0 |
| [20261202_0041_release_deployments](modules/20261202_0041_release_deployments.md) | 0 | 0 |
| [20261202_0042_assignment_harness_sessions](modules/20261202_0042_assignment_harness_sessions.md) | 0 | 0 |
| [20261202_0043_run_harness_sessions](modules/20261202_0043_run_harness_sessions.md) | 0 | 0 |
| [20261202_0045_project_github_repositories](modules/20261202_0045_project_github_repositories.md) | 0 | 0 |
| [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md) | 0 | 0 |
| [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md) | 0 | 0 |
| [20261206_0048_model_cards](modules/20261206_0048_model_cards.md) | 0 | 0 |
| [20261206_0049_workspace_admin_grants](modules/20261206_0049_workspace_admin_grants.md) | 0 | 0 |
| [20261206_0050_admin_step_up](modules/20261206_0050_admin_step_up.md) | 0 | 0 |
| [20261206_0051_admin_key_usage](modules/20261206_0051_admin_key_usage.md) | 0 | 0 |
| [20261206_0052_supplier_accounts](modules/20261206_0052_supplier_accounts.md) | 0 | 0 |
| [20261206_0053_supplier_run_charges](modules/20261206_0053_supplier_run_charges.md) | 0 | 0 |
| [20261206_0054_supplier_model_settings](modules/20261206_0054_supplier_model_settings.md) | 0 | 0 |
| [20261206_0055_supplier_cost_limits](modules/20261206_0055_supplier_cost_limits.md) | 0 | 0 |
| [20261206_0056_iteration_model_targets](modules/20261206_0056_iteration_model_targets.md) | 0 | 0 |
| [20261208_0057_confirmed_privileged_scopes](modules/20261208_0057_confirmed_privileged_scopes.md) | 0 | 0 |
| [20261208_0058_profile_merge_tombstones](modules/20261208_0058_profile_merge_tombstones.md) | 0 | 0 |
| [20261209_0059_person_merge_approvals](modules/20261209_0059_person_merge_approvals.md) | 0 | 0 |
| [20261209_0060_task_approvals](modules/20261209_0060_task_approvals.md) | 0 | 0 |
| [20261210_0061_model_card_price_end](modules/20261210_0061_model_card_price_end.md) | 0 | 0 |
| [20261210_0062_model_catalog_archive](modules/20261210_0062_model_catalog_archive.md) | 0 | 0 |
| [20261210_0063_model_binding_archive](modules/20261210_0063_model_binding_archive.md) | 0 | 0 |
| [20261210_0064_agent_directory_archive](modules/20261210_0064_agent_directory_archive.md) | 0 | 0 |
| [20261211_0065_supplier_account_assignment](modules/20261211_0065_supplier_account_assignment.md) | 0 | 0 |
| [20261211_0066_pm_harnesses_and_project_owners](modules/20261211_0066_pm_harnesses_and_project_owners.md) | 0 | 0 |
| [20261211_0067_agent_team_display_names](modules/20261211_0067_agent_team_display_names.md) | 0 | 0 |
| [20261212_0068_operating_teams](modules/20261212_0068_operating_teams.md) | 0 | 1 |
| [20261212_0069_quota_coverage](modules/20261212_0069_quota_coverage.md) | 0 | 0 |
| [20261212_0070_task_model_choice](modules/20261212_0070_task_model_choice.md) | 0 | 1 |
| [20261215_0071_session_observation](modules/20261215_0071_session_observation.md) | 0 | 0 |
| [routers___init__](modules/routers___init__.md) | 0 | 23 |
| [schemas___init__](modules/schemas___init__.md) | 0 | 19 |
| [exceptions](modules/exceptions.md) | 0 | 1 |
| [tests___init__](modules/tests___init__.md) | 0 | 1 |
| [test_acceptance_artifacts](modules/test_acceptance_artifacts.md) | 0 | 4 |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | 0 | 12 |
| [test_autonomy_migrations](modules/test_autonomy_migrations.md) | 0 | 3 |
| [test_work_package_service](modules/test_work_package_service.md) | 0 | 7 |
| [conftest](modules/conftest.md) | 0 | 15 |
| [test_database_configuration](modules/test_database_configuration.md) | 0 | 3 |
| [test_deployment_topology](modules/test_deployment_topology.md) | 0 | 0 |
| [test_github_closure_concurrency](modules/test_github_closure_concurrency.md) | 0 | 21 |
| [test_observability](modules/test_observability.md) | 0 | 3 |
| [test_postgresql_concurrency](modules/test_postgresql_concurrency.md) | 0 | 15 |
| [test_postgresql_documentation](modules/test_postgresql_documentation.md) | 0 | 0 |
| [test_postgresql_usage](modules/test_postgresql_usage.md) | 0 | 0 |
| [test_query_boundaries](modules/test_query_boundaries.md) | 0 | 8 |
| [test_runtime_policy](modules/test_runtime_policy.md) | 0 | 4 |
| [test_schema_behavior](modules/test_schema_behavior.md) | 0 | 6 |
| [test_wal_archive_retention](modules/test_wal_archive_retention.md) | 0 | 0 |
| [test_documentation_boundary](modules/test_documentation_boundary.md) | 0 | 1 |
| [test_postgresql_closeout](modules/test_postgresql_closeout.md) | 0 | 3 |
| [test_postgresql_transfer](modules/test_postgresql_transfer.md) | 0 | 16 |
| [test_project_identity_scope](modules/test_project_identity_scope.md) | 0 | 8 |
| [test_transfer_catalog](modules/test_transfer_catalog.md) | 0 | 3 |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | 0 | 0 |
| [0001_wave0_probe](modules/0001_wave0_probe.md) | 0 | 0 |
| [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md) | 0 | 1 |
| [test_admin_step_up_migration](modules/test_admin_step_up_migration.md) | 0 | 1 |
| [test_allocation_identity](modules/test_allocation_identity.md) | 0 | 6 |
| [test_annual_calendar_migration](modules/test_annual_calendar_migration.md) | 0 | 6 |
| [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md) | 0 | 5 |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | 0 | 2 |
| [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md) | 0 | 4 |
| [test_initial_schema](modules/test_initial_schema.md) | 0 | 2 |
| [test_migration_chain_order](modules/test_migration_chain_order.md) | 0 | 1 |
| [test_migration_logging](modules/test_migration_logging.md) | 0 | 2 |
| [test_model_archive_migration](modules/test_model_archive_migration.md) | 0 | 4 |
| [test_model_cards_migration](modules/test_model_cards_migration.md) | 0 | 1 |
| [test_person_merge_approval_migration](modules/test_person_merge_approval_migration.md) | 0 | 7 |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | 0 | 4 |
| [test_postgresql_migrations](modules/test_postgresql_migrations.md) | 0 | 7 |
| [test_profile_identity](modules/test_profile_identity.md) | 0 | 6 |
| [test_profile_merge_tombstone_migration](modules/test_profile_merge_tombstone_migration.md) | 0 | 1 |
| [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md) | 0 | 4 |
| [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md) | 0 | 1 |
| [test_release_deployment_migration](modules/test_release_deployment_migration.md) | 0 | 2 |
| [test_release_move_archive_migration](modules/test_release_move_archive_migration.md) | 0 | 3 |
| [test_review_record_kind_migration](modules/test_review_record_kind_migration.md) | 0 | 2 |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | 0 | 1 |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | 0 | 2 |
| [test_run_harness_session_migration](modules/test_run_harness_session_migration.md) | 0 | 4 |
| [test_runtime_identity_migration](modules/test_runtime_identity_migration.md) | 0 | 2 |
| [test_sqlite_migrations](modules/test_sqlite_migrations.md) | 0 | 4 |
| [test_task_approvals_migration](modules/test_task_approvals_migration.md) | 0 | 6 |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | 0 | 6 |
| [test_task_replacement_migration](modules/test_task_replacement_migration.md) | 0 | 3 |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | 0 | 4 |
| [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md) | 0 | 3 |
| [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md) | 0 | 1 |
| [test_android_cleanup](modules/test_android_cleanup.md) | 0 | 0 |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | 0 | 1 |
| [test_load_tooling](modules/test_load_tooling.md) | 0 | 1 |
| [test_local_baseline](modules/test_local_baseline.md) | 0 | 0 |
| [test_routing_evidence](modules/test_routing_evidence.md) | 0 | 0 |
| [database_shards](modules/database_shards.md) | 0 | 0 |
| [runtime_peer](modules/runtime_peer.md) | 0 | 5 |
| [test_admin_key_break_glass](modules/test_admin_key_break_glass.md) | 0 | 7 |
| [test_agdash_link_provider](modules/test_agdash_link_provider.md) | 0 | 4 |
| [test_agent_admin_read_mcp](modules/test_agent_admin_read_mcp.md) | 0 | 9 |
| [test_agent_blocker_reason](modules/test_agent_blocker_reason.md) | 0 | 1 |
| [test_agent_deletion](modules/test_agent_deletion.md) | 0 | 5 |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | 0 | 5 |
| [test_agent_person_profile_links](modules/test_agent_person_profile_links.md) | 0 | 6 |
| [test_agent_project_access_notice](modules/test_agent_project_access_notice.md) | 0 | 10 |
| [test_agent_project_role_grants](modules/test_agent_project_role_grants.md) | 0 | 7 |
| [test_agent_rationale](modules/test_agent_rationale.md) | 0 | 18 |
| [test_agent_rationale_scripts](modules/test_agent_rationale_scripts.md) | 0 | 9 |
| [test_agent_route_permission_matrix](modules/test_agent_route_permission_matrix.md) | 0 | 15 |
| [test_agent_routing_contract](modules/test_agent_routing_contract.md) | 0 | 7 |
| [test_agent_routing_data](modules/test_agent_routing_data.md) | 0 | 8 |
| [test_agent_routing_harness](modules/test_agent_routing_harness.md) | 0 | 5 |
| [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md) | 0 | 6 |
| [test_agent_routing_migrations](modules/test_agent_routing_migrations.md) | 0 | 3 |
| [test_agent_routing_observability](modules/test_agent_routing_observability.md) | 0 | 6 |
| [test_agent_routing_rollout](modules/test_agent_routing_rollout.md) | 0 | 15 |
| [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md) | 0 | 2 |
| [test_agent_run_start_time](modules/test_agent_run_start_time.md) | 0 | 8 |
| [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md) | 0 | 4 |
| [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md) | 0 | 15 |
| [test_agent_skill_validation_modes](modules/test_agent_skill_validation_modes.md) | 0 | 0 |
| [test_agent_team_contract_scripts](modules/test_agent_team_contract_scripts.md) | 0 | 0 |
| [test_agent_team_manifest_codes](modules/test_agent_team_manifest_codes.md) | 0 | 6 |
| [test_agent_team_refusal_codes](modules/test_agent_team_refusal_codes.md) | 0 | 0 |
| [test_agent_team_removal](modules/test_agent_team_removal.md) | 0 | 13 |
| [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md) | 0 | 17 |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | 0 | 0 |
| [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md) | 0 | 8 |
| [test_allocation_recovery](modules/test_allocation_recovery.md) | 0 | 17 |
| [test_analytics_scopes](modules/test_analytics_scopes.md) | 0 | 12 |
| [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md) | 0 | 23 |
| [test_assignment_paging](modules/test_assignment_paging.md) | 0 | 4 |
| [test_backend_lock_files](modules/test_backend_lock_files.md) | 0 | 0 |
| [test_bounded_task_policy](modules/test_bounded_task_policy.md) | 0 | 8 |
| [test_capacity_contract](modules/test_capacity_contract.md) | 0 | 1 |
| [test_capacity_transfers](modules/test_capacity_transfers.md) | 0 | 17 |
| [test_catalog_read_scope](modules/test_catalog_read_scope.md) | 0 | 9 |
| [test_client_contract](modules/test_client_contract.md) | 0 | 8 |
| [test_closed_acceptance_record](modules/test_closed_acceptance_record.md) | 0 | 13 |
| [test_command_reason_header](modules/test_command_reason_header.md) | 0 | 8 |
| [test_compose_settings_coverage](modules/test_compose_settings_coverage.md) | 0 | 2 |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | 0 | 9 |
| [test_current_workload_transport](modules/test_current_workload_transport.md) | 0 | 10 |
| [test_database_harness](modules/test_database_harness.md) | 0 | 5 |
| [test_delivery_commit_identity](modules/test_delivery_commit_identity.md) | 0 | 23 |
| [test_delivery_metrics](modules/test_delivery_metrics.md) | 0 | 15 |
| [test_delivery_time](modules/test_delivery_time.md) | 0 | 2 |
| [test_delivery_time_catch_up](modules/test_delivery_time_catch_up.md) | 0 | 8 |
| [test_delivery_time_records](modules/test_delivery_time_records.md) | 0 | 15 |
| [test_delivery_time_routes](modules/test_delivery_time_routes.md) | 0 | 31 |
| [test_demo_workspace](modules/test_demo_workspace.md) | 0 | 22 |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | 0 | 6 |
| [test_deployment_configuration](modules/test_deployment_configuration.md) | 0 | 0 |
| [test_deployment_record](modules/test_deployment_record.md) | 0 | 0 |
| [test_discovery_routes](modules/test_discovery_routes.md) | 0 | 7 |
| [test_effective_deferral](modules/test_effective_deferral.md) | 0 | 16 |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | 0 | 17 |
| [test_execution_working_dates](modules/test_execution_working_dates.md) | 0 | 14 |
| [test_gantt_iteration_project](modules/test_gantt_iteration_project.md) | 0 | 5 |
| [test_github_reads_configuration](modules/test_github_reads_configuration.md) | 0 | 28 |
| [test_github_release_publication](modules/test_github_release_publication.md) | 0 | 12 |
| [test_harness_session_metadata](modules/test_harness_session_metadata.md) | 0 | 1 |
| [test_human_work_queries](modules/test_human_work_queries.md) | 0 | 10 |
| [test_identity_lifecycle](modules/test_identity_lifecycle.md) | 0 | 14 |
| [test_intake_source_link](modules/test_intake_source_link.md) | 0 | 9 |
| [test_iteration_advisory](modules/test_iteration_advisory.md) | 0 | 6 |
| [test_iteration_advisory_server](modules/test_iteration_advisory_server.md) | 0 | 20 |
| [test_iteration_closure](modules/test_iteration_closure.md) | 0 | 20 |
| [test_iteration_delivery_argv](modules/test_iteration_delivery_argv.md) | 0 | 4 |
| [test_iteration_delivery_releases](modules/test_iteration_delivery_releases.md) | 0 | 7 |
| [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md) | 0 | 15 |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | 0 | 0 |
| [test_iteration_journal_texts](modules/test_iteration_journal_texts.md) | 0 | 7 |
| [test_iteration_kept_decision](modules/test_iteration_kept_decision.md) | 0 | 3 |
| [test_iteration_kept_decision_server](modules/test_iteration_kept_decision_server.md) | 0 | 6 |
| [test_iteration_profiles](modules/test_iteration_profiles.md) | 0 | 2 |
| [test_iteration_resume_saved_work](modules/test_iteration_resume_saved_work.md) | 0 | 10 |
| [test_iteration_resumed_publication](modules/test_iteration_resumed_publication.md) | 0 | 4 |
| [test_iteration_saved_work](modules/test_iteration_saved_work.md) | 0 | 5 |
| [test_iteration_saved_work_branches](modules/test_iteration_saved_work_branches.md) | 0 | 4 |
| [test_iteration_saved_work_server](modules/test_iteration_saved_work_server.md) | 0 | 17 |
| [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md) | 0 | 5 |
| [test_iteration_wake](modules/test_iteration_wake.md) | 0 | 7 |
| [test_iteration_wake_decisions](modules/test_iteration_wake_decisions.md) | 0 | 4 |
| [test_iteration_watch](modules/test_iteration_watch.md) | 0 | 5 |
| [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md) | 0 | 1 |
| [test_llm_service](modules/test_llm_service.md) | 0 | 1 |
| [test_lock_order](modules/test_lock_order.md) | 0 | 14 |
| [test_managed_worker_discovery](modules/test_managed_worker_discovery.md) | 0 | 14 |
| [test_manual_review_findings](modules/test_manual_review_findings.md) | 0 | 14 |
| [test_manual_review_provenance](modules/test_manual_review_provenance.md) | 0 | 18 |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | 0 | 1 |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | 0 | 1 |
| [test_metric_matches](modules/test_metric_matches.md) | 0 | 4 |
| [test_mobile_contract](modules/test_mobile_contract.md) | 0 | 0 |
| [test_model_binding_cleanup](modules/test_model_binding_cleanup.md) | 0 | 6 |
| [test_model_card_explorer_converter](modules/test_model_card_explorer_converter.md) | 0 | 1 |
| [test_model_cards_rules](modules/test_model_cards_rules.md) | 0 | 3 |
| [test_model_command_audit](modules/test_model_command_audit.md) | 0 | 21 |
| [test_mutation_versions](modules/test_mutation_versions.md) | 0 | 15 |
| [test_native_connections](modules/test_native_connections.md) | 0 | 6 |
| [test_network_access](modules/test_network_access.md) | 0 | 6 |
| [test_not_found_error](modules/test_not_found_error.md) | 0 | 14 |
| [test_operating_teams](modules/test_operating_teams.md) | 0 | 20 |
| [test_own_work_history](modules/test_own_work_history.md) | 0 | 21 |
| [test_person_assignment_reads](modules/test_person_assignment_reads.md) | 0 | 9 |
| [test_person_run_reads](modules/test_person_run_reads.md) | 0 | 9 |
| [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md) | 0 | 11 |
| [test_pipeline_row_cap](modules/test_pipeline_row_cap.md) | 0 | 6 |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | 0 | 3 |
| [test_plan_import_dry_run](modules/test_plan_import_dry_run.md) | 0 | 16 |
| [test_plan_shares](modules/test_plan_shares.md) | 0 | 6 |
| [test_planning_input_context](modules/test_planning_input_context.md) | 0 | 18 |
| [test_planning_issues](modules/test_planning_issues.md) | 0 | 1 |
| [test_planning_read_models](modules/test_planning_read_models.md) | 0 | 25 |
| [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md) | 0 | 9 |
| [test_pm_agent_execution_refusal](modules/test_pm_agent_execution_refusal.md) | 0 | 7 |
| [test_pm_agent_reopen](modules/test_pm_agent_reopen.md) | 0 | 15 |
| [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md) | 0 | 12 |
| [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md) | 0 | 2 |
| [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md) | 0 | 17 |
| [test_principal_roles_listing](modules/test_principal_roles_listing.md) | 0 | 5 |
| [test_process_roles](modules/test_process_roles.md) | 0 | 3 |
| [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md) | 0 | 4 |
| [test_profile_merge](modules/test_profile_merge.md) | 0 | 17 |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | 0 | 14 |
| [test_project_review_policy](modules/test_project_review_policy.md) | 0 | 4 |
| [test_project_working_timezone](modules/test_project_working_timezone.md) | 0 | 13 |
| [test_projectless_agent_writes](modules/test_projectless_agent_writes.md) | 0 | 10 |
| [test_proxy_reason_headers](modules/test_proxy_reason_headers.md) | 0 | 2 |
| [test_public_origin](modules/test_public_origin.md) | 0 | 2 |
| [test_quota_check_journal](modules/test_quota_check_journal.md) | 0 | 10 |
| [test_quota_coverage](modules/test_quota_coverage.md) | 0 | 16 |
| [test_quota_drift_projection](modules/test_quota_drift_projection.md) | 0 | 21 |
| [test_quota_window_end](modules/test_quota_window_end.md) | 0 | 7 |
| [test_readiness_detail](modules/test_readiness_detail.md) | 0 | 2 |
| [test_readiness_stage](modules/test_readiness_stage.md) | 0 | 5 |
| [test_record_release_deployment](modules/test_record_release_deployment.md) | 0 | 2 |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | 0 | 13 |
| [test_rehearsal_ownership](modules/test_rehearsal_ownership.md) | 0 | 0 |
| [test_release_deployments](modules/test_release_deployments.md) | 0 | 9 |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | 0 | 26 |
| [test_release_move_archive](modules/test_release_move_archive.md) | 0 | 16 |
| [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md) | 0 | 17 |
| [test_review_refusal_causes](modules/test_review_refusal_causes.md) | 0 | 11 |
| [test_reviewer_preflight_runner](modules/test_reviewer_preflight_runner.md) | 0 | 3 |
| [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md) | 0 | 7 |
| [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md) | 0 | 16 |
| [test_routing_preview_focus](modules/test_routing_preview_focus.md) | 0 | 17 |
| [test_routing_preview_size](modules/test_routing_preview_size.md) | 0 | 13 |
| [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md) | 0 | 19 |
| [test_routing_qualification_keys](modules/test_routing_qualification_keys.md) | 0 | 17 |
| [test_row_lock_races](modules/test_row_lock_races.md) | 0 | 20 |
| [test_row_occupied_days_quota](modules/test_row_occupied_days_quota.md) | 0 | 9 |
| [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md) | 0 | 5 |
| [test_run_harness_sessions](modules/test_run_harness_sessions.md) | 0 | 12 |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | 0 | 8 |
| [test_runtime_boundaries](modules/test_runtime_boundaries.md) | 0 | 13 |
| [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md) | 0 | 3 |
| [test_runtime_observations](modules/test_runtime_observations.md) | 0 | 10 |
| [test_saved_dependency_order](modules/test_saved_dependency_order.md) | 0 | 6 |
| [test_saved_view_service](modules/test_saved_view_service.md) | 0 | 11 |
| [test_schedule_preview_allocation](modules/test_schedule_preview_allocation.md) | 0 | 6 |
| [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md) | 0 | 13 |
| [test_schedule_working_date](modules/test_schedule_working_date.md) | 0 | 7 |
| [test_scheduler_free_days](modules/test_scheduler_free_days.md) | 0 | 7 |
| [test_scheduling_rules_storage](modules/test_scheduling_rules_storage.md) | 0 | 9 |
| [test_server_features](modules/test_server_features.md) | 0 | 9 |
| [test_session_limit_dispatch](modules/test_session_limit_dispatch.md) | 0 | 3 |
| [test_session_limit_end](modules/test_session_limit_end.md) | 0 | 12 |
| [test_settings_read_access](modules/test_settings_read_access.md) | 0 | 5 |
| [test_shadow_review_independence](modules/test_shadow_review_independence.md) | 0 | 12 |
| [test_shared_member_revisions](modules/test_shared_member_revisions.md) | 0 | 9 |
| [test_shared_profile_revisions](modules/test_shared_profile_revisions.md) | 0 | 7 |
| [test_start_without_dates](modules/test_start_without_dates.md) | 0 | 24 |
| [test_strict_caller_matrix](modules/test_strict_caller_matrix.md) | 0 | 17 |
| [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md) | 0 | 32 |
| [test_subscription_course](modules/test_subscription_course.md) | 0 | 3 |
| [test_subscription_learning](modules/test_subscription_learning.md) | 0 | 2 |
| [test_subscription_sources](modules/test_subscription_sources.md) | 0 | 4 |
| [test_support_authority](modules/test_support_authority.md) | 0 | 5 |
| [test_support_routes](modules/test_support_routes.md) | 0 | 3 |
| [test_task_assignee_kind](modules/test_task_assignee_kind.md) | 0 | 5 |
| [test_task_discussion](modules/test_task_discussion.md) | 0 | 18 |
| [test_task_domain_integrity](modules/test_task_domain_integrity.md) | 0 | 22 |
| [test_task_domain_migrations](modules/test_task_domain_migrations.md) | 0 | 2 |
| [test_task_model_choice](modules/test_task_model_choice.md) | 0 | 15 |
| [test_task_pagination](modules/test_task_pagination.md) | 0 | 15 |
| [test_task_reactivation](modules/test_task_reactivation.md) | 0 | 25 |
| [test_task_root_blocker](modules/test_task_root_blocker.md) | 0 | 11 |
| [test_task_update_scheduler_dates](modules/test_task_update_scheduler_dates.md) | 0 | 7 |
| [test_team_directory_cleanup](modules/test_team_directory_cleanup.md) | 0 | 5 |
| [test_team_revision_headers](modules/test_team_revision_headers.md) | 0 | 11 |
| [test_team_topology_read](modules/test_team_topology_read.md) | 0 | 13 |
| [test_terminal_task_states](modules/test_terminal_task_states.md) | 0 | 16 |
| [test_time_reports](modules/test_time_reports.md) | 0 | 18 |
| [test_triage_label_filter](modules/test_triage_label_filter.md) | 0 | 8 |
| [test_triage_required_fields](modules/test_triage_required_fields.md) | 0 | 14 |
| [test_trusted_local_agent_authority](modules/test_trusted_local_agent_authority.md) | 0 | 16 |
| [test_unscheduled_tasks](modules/test_unscheduled_tasks.md) | 0 | 10 |
| [test_unused_allocation](modules/test_unused_allocation.md) | 0 | 30 |
| [test_verification_preview_history](modules/test_verification_preview_history.md) | 0 | 11 |
| [test_verifier_presence](modules/test_verifier_presence.md) | 0 | 17 |
| [test_work_correctness](modules/test_work_correctness.md) | 0 | 27 |
| [test_work_delivery_links](modules/test_work_delivery_links.md) | 0 | 10 |
| [test_workflow_vocabulary](modules/test_workflow_vocabulary.md) | 0 | 1 |
| [test_working_day_guard](modules/test_working_day_guard.md) | 0 | 3 |
| [role_lifecycle_example](modules/role_lifecycle_example.md) | 0 | 0 |
| [eslint.config](modules/eslint.config.md) | 0 | 1 |
| [check-bundle-budget](modules/check-bundle-budget.md) | 0 | 0 |
| [check-query-feedback.test](modules/check-query-feedback.test.md) | 0 | 1 |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | 0 | 0 |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | 0 | 0 |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | 0 | 0 |
| [find-unused-exports](modules/find-unused-exports.md) | 0 | 0 |
| [start-demo-server](modules/start-demo-server.md) | 0 | 0 |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | 0 | 1 |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | 0 | 2 |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | 0 | 5 |
| [AdminViewIndicator.test](modules/AdminViewIndicator.test.md) | 0 | 4 |
| [AgentAdminSession.test](modules/AgentAdminSession.test.md) | 0 | 15 |
| [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md) | 0 | 0 |
| [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md) | 0 | 3 |
| [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md) | 0 | 4 |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | 0 | 6 |
| [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md) | 0 | 6 |
| [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md) | 0 | 5 |
| [IterationOutlook.test](modules/IterationOutlook.test.md) | 0 | 5 |
| [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md) | 0 | 7 |
| [InteractiveCalendar.test](modules/InteractiveCalendar.test.md) | 0 | 3 |
| [CapacitySection.test](modules/CapacitySection.test.md) | 0 | 6 |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | 0 | 4 |
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | 0 | 8 |
| [QuotaReading.states.test](modules/QuotaReading.states.test.md) | 0 | 6 |
| [QuotaReading.test](modules/QuotaReading.test.md) | 0 | 22 |
| [QuotaReviewPanel.test](modules/QuotaReviewPanel.test.md) | 0 | 4 |
| [TeamForm.test](modules/TeamForm.test.md) | 0 | 4 |
| [TeamList.test](modules/TeamList.test.md) | 0 | 5 |
| [Button.test](modules/Button.test.md) | 0 | 1 |
| [ButtonLink.test](modules/ButtonLink.test.md) | 0 | 2 |
| [DisabledControl.test](modules/DisabledControl.test.md) | 0 | 3 |
| [Input.test](modules/Input.test.md) | 0 | 1 |
| [Select.test](modules/Select.test.md) | 0 | 3 |
| [formControlLabels.test](modules/formControlLabels.test.md) | 0 | 0 |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | 0 | 0 |
| [ToastProvider.test](modules/ToastProvider.test.md) | 0 | 3 |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | 0 | 3 |
| [GanttChart.test](modules/GanttChart.test.md) | 0 | 7 |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | 0 | 5 |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | 0 | 2 |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | 0 | 3 |
| [IterationForm.test](modules/IterationForm.test.md) | 0 | 3 |
| [iterationImportMapping.test](modules/iterationImportMapping.test.md) | 0 | 2 |
| [LabelSelector.test](modules/LabelSelector.test.md) | 0 | 6 |
| [AppShell.test](modules/AppShell.test.md) | 0 | 3 |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | 0 | 3 |
| [AppSidebar.test](modules/AppSidebar.test.md) | 0 | 2 |
| [AppTopNav.test](modules/AppTopNav.test.md) | 0 | 4 |
| [BareLayout.test](modules/BareLayout.test.md) | 0 | 3 |
| [CommandMenu.test](modules/CommandMenu.test.md) | 0 | 9 |
| [ContextHelp.test](modules/ContextHelp.test.md) | 0 | 5 |
| [ScopeBar.test](modules/ScopeBar.test.md) | 0 | 3 |
| [identityBanners.test](modules/identityBanners.test.md) | 0 | 6 |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | 0 | 6 |
| [shellViewport.test](modules/shellViewport.test.md) | 0 | 6 |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | 0 | 5 |
| [PlanBlockersSection.test](modules/PlanBlockersSection.test.md) | 0 | 9 |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | 0 | 3 |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | 0 | 3 |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | 0 | 3 |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | 0 | 4 |
| [ProjectForm.test](modules/ProjectForm.test.md) | 0 | 3 |
| [ProjectIterationsSection.test](modules/ProjectIterationsSection.test.md) | 0 | 4 |
| [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md) | 0 | 3 |
| [ProjectTaskTree.test](modules/ProjectTaskTree.test.md) | 0 | 6 |
| [RoadmapView.test](modules/RoadmapView.test.md) | 0 | 3 |
| [TimeEntriesReport.test](modules/TimeEntriesReport.test.md) | 0 | 3 |
| [projectStatusStyles.test](modules/projectStatusStyles.test.md) | 0 | 1 |
| [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md) | 0 | 2 |
| [AdminAccessGate.test](modules/AdminAccessGate.test.md) | 0 | 4 |
| [AdminAccessPanel.test](modules/AdminAccessPanel.test.md) | 0 | 7 |
| [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md) | 0 | 5 |
| [AdminMembersPanel.test](modules/AdminMembersPanel.test.md) | 0 | 5 |
| [AgentAccessPanel.test](modules/AgentAccessPanel.test.md) | 0 | 3 |
| [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md) | 0 | 4 |
| [EffortModifierCard.test](modules/EffortModifierCard.test.md) | 0 | 3 |
| [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md) | 0 | 4 |
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | 0 | 3 |
| [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md) | 0 | 4 |
| [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md) | 0 | 4 |
| [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md) | 0 | 5 |
| [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md) | 0 | 4 |
| [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md) | 0 | 5 |
| [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md) | 0 | 2 |
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | 0 | 6 |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | 0 | 2 |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | 0 | 5 |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | 0 | 2 |
| [AcceptedCriteria.test](modules/AcceptedCriteria.test.md) | 0 | 3 |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | 0 | 3 |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | 0 | 3 |
| [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md) | 0 | 6 |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | 0 | 7 |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | 0 | 9 |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | 0 | 5 |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | 0 | 6 |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | 0 | 8 |
| [MetricCount.test](modules/MetricCount.test.md) | 0 | 4 |
| [OwnerApprovalNotice.test](modules/OwnerApprovalNotice.test.md) | 0 | 8 |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | 0 | 2 |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | 0 | 4 |
| [QuickCapture.test](modules/QuickCapture.test.md) | 0 | 2 |
| [RefusalNextStepNote.test](modules/RefusalNextStepNote.test.md) | 0 | 4 |
| [SortableTaskItem](modules/SortableTaskItem.md) | 0 | 1 |
| [StoppedWork.test](modules/StoppedWork.test.md) | 0 | 14 |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | 0 | 2 |
| [TaskApprovalsPanel.test](modules/TaskApprovalsPanel.test.md) | 0 | 10 |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | 0 | 3 |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | 0 | 2 |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | 0 | 5 |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | 0 | 4 |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | 0 | 5 |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | 0 | 5 |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | 0 | 6 |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | 0 | 3 |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | 0 | 4 |
| [TaskForm.test](modules/TaskForm.test.md) | 0 | 7 |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | 0 | 4 |
| [TaskList.labels.test](modules/TaskList.labels.test.md) | 0 | 6 |
| [TaskList.test](modules/TaskList.test.md) | 0 | 11 |
| [TaskOwnWork.test](modules/TaskOwnWork.test.md) | 0 | 9 |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | 0 | 8 |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | 0 | 7 |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | 0 | 5 |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | 0 | 3 |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | 0 | 4 |
| [TaskReadView.test](modules/TaskReadView.test.md) | 0 | 6 |
| [TaskReassign.capability.test](modules/TaskReassign.capability.test.md) | 0 | 7 |
| [TaskReassign.test](modules/TaskReassign.test.md) | 0 | 6 |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | 0 | 8 |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | 0 | 10 |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | 0 | 3 |
| [TaskRow.test](modules/TaskRow.test.md) | 0 | 4 |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | 0 | 3 |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | 0 | 6 |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | 0 | 7 |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | 0 | 5 |
| [WaitingWorkNotice.test](modules/WaitingWorkNotice.test.md) | 0 | 9 |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | 0 | 12 |
| [claimExpiry.test](modules/claimExpiry.test.md) | 0 | 10 |
| [deliveryCases.test](modules/deliveryCases.test.md) | 0 | 19 |
| [deliveryLabels.test](modules/deliveryLabels.test.md) | 0 | 13 |
| [deliveryReads.test](modules/deliveryReads.test.md) | 0 | 10 |
| [effortDisplay.test](modules/effortDisplay.test.md) | 0 | 12 |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | 0 | 1 |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | 0 | 1 |
| [AgentManifestWorkflow.failures.test](modules/AgentManifestWorkflow.failures.test.md) | 0 | 5 |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | 0 | 7 |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | 0 | 12 |
| [AuditedChangeDialog.test](modules/AuditedChangeDialog.test.md) | 0 | 3 |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | 0 | 12 |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | 0 | 7 |
| [IdentityChangeRemedy.test](modules/IdentityChangeRemedy.test.md) | 0 | 8 |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | 0 | 3 |
| [ModelCardManagement.test](modules/ModelCardManagement.test.md) | 0 | 5 |
| [ModelCardsView.test](modules/ModelCardsView.test.md) | 0 | 6 |
| [ModelQuotaLinks.test](modules/ModelQuotaLinks.test.md) | 0 | 3 |
| [OperatingTeams.test](modules/OperatingTeams.test.md) | 0 | 8 |
| [ProfileMergeDialog.test](modules/ProfileMergeDialog.test.md) | 0 | 4 |
| [QuotaAdministration.test](modules/QuotaAdministration.test.md) | 0 | 8 |
| [TaskModelPicker.test](modules/TaskModelPicker.test.md) | 0 | 4 |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | 0 | 10 |
| [TeamRequestAdvice.test](modules/TeamRequestAdvice.test.md) | 0 | 12 |
| [TeamRequestRefusals.test](modules/TeamRequestRefusals.test.md) | 0 | 9 |
| [directoryModel.test](modules/directoryModel.test.md) | 0 | 5 |
| [TriageList.test](modules/TriageList.test.md) | 0 | 3 |
| [triageUtils.test](modules/triageUtils.test.md) | 0 | 2 |
| [FilterBar.test](modules/FilterBar.test.md) | 0 | 2 |
| [MasterProgress.test](modules/MasterProgress.test.md) | 0 | 1 |
| [OverflowMenu.test](modules/OverflowMenu.test.md) | 0 | 2 |
| [PageLayout.test](modules/PageLayout.test.md) | 0 | 2 |
| [PageToolbar.layout.test](modules/PageToolbar.layout.test.md) | 0 | 0 |
| [PageToolbar.test](modules/PageToolbar.test.md) | 0 | 1 |
| [SectionCard](modules/SectionCard.md) | 0 | 0 |
| [StatusSegmentStrip](modules/StatusSegmentStrip.md) | 0 | 1 |
| [StickyRail](modules/StickyRail.md) | 0 | 0 |
| [ViewSwitch.test](modules/ViewSwitch.test.md) | 0 | 2 |
| [tone.test](modules/tone.test.md) | 0 | 1 |
| [agentDispatch.test](modules/agentDispatch.test.md) | 0 | 2 |
| [connectAgent.test](modules/connectAgent.test.md) | 0 | 2 |
| [manifestCodes.test](modules/manifestCodes.test.md) | 0 | 2 |
| [manifestLocations.test](modules/manifestLocations.test.md) | 0 | 1 |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | 0 | 3 |
| [requestFailure.test](modules/requestFailure.test.md) | 0 | 2 |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | 0 | 2 |
| [statusScopes.test](modules/statusScopes.test.md) | 0 | 2 |
| [useRefocusAfterRefusal.test](modules/useRefocusAfterRefusal.test.md) | 0 | 1 |
| [deliveryState.test](modules/deliveryState.test.md) | 0 | 6 |
| [FirstRunLanding.test](modules/FirstRunLanding.test.md) | 0 | 5 |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | 0 | 20 |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | 0 | 16 |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | 0 | 5 |
| [sampleProject.test](modules/sampleProject.test.md) | 0 | 20 |
| [AccountMenu.test](modules/AccountMenu.test.md) | 0 | 5 |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | 0 | 11 |
| [IdentityProvider.language.test](modules/IdentityProvider.language.test.md) | 0 | 6 |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | 0 | 7 |
| [StepUpPrompt.test](modules/StepUpPrompt.test.md) | 0 | 6 |
| [signInLinks.test](modules/signInLinks.test.md) | 0 | 6 |
| [useReadOnly.test](modules/useReadOnly.test.md) | 0 | 5 |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | 0 | 4 |
| [overviewSignals.test](modules/overviewSignals.test.md) | 0 | 4 |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | 0 | 1 |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | 0 | 6 |
| [planProgress.test](modules/planProgress.test.md) | 0 | 3 |
| [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md) | 0 | 2 |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | 0 | 2 |
| [scheduleApply.test](modules/scheduleApply.test.md) | 0 | 2 |
| [scheduleCapacityIssues.test](modules/scheduleCapacityIssues.test.md) | 0 | 1 |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | 0 | 6 |
| [taskViewParams.test](modules/taskViewParams.test.md) | 0 | 2 |
| [backlogScope.test](modules/backlogScope.test.md) | 0 | 7 |
| [namedIteration.test](modules/namedIteration.test.md) | 0 | 1 |
| [planningLinks.test](modules/planningLinks.test.md) | 0 | 10 |
| [planningScope.test](modules/planningScope.test.md) | 0 | 4 |
| [scopedPages.test](modules/scopedPages.test.md) | 0 | 11 |
| [useScopeLink.test](modules/useScopeLink.test.md) | 0 | 2 |
| [useWorkScope.test](modules/useWorkScope.test.md) | 0 | 4 |
| [workScope.test](modules/workScope.test.md) | 0 | 1 |
| [taskTransitions.test](modules/taskTransitions.test.md) | 0 | 1 |
| [useLiveWindow.test](modules/useLiveWindow.test.md) | 0 | 2 |
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | 0 | 1 |
| [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md) | 0 | 2 |
| [useAdminView.test](modules/useAdminView.test.md) | 0 | 4 |
| [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md) | 0 | 3 |
| [emptyStates.test](modules/emptyStates.test.md) | 0 | 1 |
| [englishNames.test](modules/englishNames.test.md) | 0 | 1 |
| [formatsAndWording.test](modules/formatsAndWording.test.md) | 0 | 3 |
| [i18n.test](modules/i18n.test.md) | 0 | 3 |
| [nextStepKinds.test](modules/nextStepKinds.test.md) | 0 | 2 |
| [planWork.test](modules/planWork.test.md) | 0 | 1 |
| [russianDatePunctuation.test](modules/russianDatePunctuation.test.md) | 0 | 4 |
| [russianNames.test](modules/russianNames.test.md) | 0 | 1 |
| [seedDisplay.test](modules/seedDisplay.test.md) | 0 | 7 |
| [workflowVocabulary.test](modules/workflowVocabulary.test.md) | 0 | 2 |
| [src_main](modules/src_main.md) | 0 | 5 |
| [CalendarRedirect.test](modules/CalendarRedirect.test.md) | 0 | 1 |
| [LegacyRedirect.test](modules/LegacyRedirect.test.md) | 0 | 1 |
| [destinations.test](modules/destinations.test.md) | 0 | 4 |
| [helpContexts.test](modules/helpContexts.test.md) | 0 | 4 |
| [legacyPaths.check.test](modules/legacyPaths.check.test.md) | 0 | 1 |
| [scopeParams.check.test](modules/scopeParams.check.test.md) | 0 | 1 |
| [workspaces.test](modules/workspaces.test.md) | 0 | 2 |
| [AnalyticsPage.test](modules/AnalyticsPage.test.md) | 0 | 4 |
| [GanttPage.test](modules/GanttPage.test.md) | 0 | 8 |
| [LandingPage.test](modules/LandingPage.test.md) | 0 | 2 |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | 0 | 11 |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | 0 | 4 |
| [NotFoundPage](modules/NotFoundPage.md) | 0 | 3 |
| [OverviewPage.test](modules/OverviewPage.test.md) | 0 | 13 |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | 0 | 7 |
| [PlanIterations.test](modules/PlanIterations.test.md) | 0 | 9 |
| [PlanPage.test](modules/PlanPage.test.md) | 0 | 14 |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | 0 | 3 |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | 0 | 5 |
| [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md) | 0 | 4 |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | 0 | 7 |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | 0 | 3 |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | 0 | 15 |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | 0 | 10 |
| [SettingsPage.test](modules/SettingsPage.test.md) | 0 | 5 |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | 0 | 4 |
| [TasksPage.address.test](modules/TasksPage.address.test.md) | 0 | 9 |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | 0 | 4 |
| [TasksPage.labels.test](modules/TasksPage.labels.test.md) | 0 | 10 |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | 0 | 11 |
| [TasksPage.test](modules/TasksPage.test.md) | 0 | 5 |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | 0 | 8 |
| [TeamPage.test](modules/TeamPage.test.md) | 0 | 11 |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | 0 | 9 |
| [TriagePage.test](modules/TriagePage.test.md) | 0 | 12 |
| [TriagePage.views.test](modules/TriagePage.views.test.md) | 0 | 11 |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | 0 | 21 |
| [agentService.contract.test](modules/agentService.contract.test.md) | 0 | 3 |
| [agentService.reason.test](modules/agentService.reason.test.md) | 0 | 3 |
| [agentService.refusal.test](modules/agentService.refusal.test.md) | 0 | 3 |
| [agentService.test](modules/agentService.test.md) | 0 | 3 |
| [api.stepUp.test](modules/api.stepUp.test.md) | 0 | 3 |
| [ganttService.test](modules/ganttService.test.md) | 0 | 2 |
| [planningInputService.test](modules/planningInputService.test.md) | 0 | 2 |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | 0 | 2 |
| [supplierQuotaService.contract.test](modules/supplierQuotaService.contract.test.md) | 0 | 3 |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | 0 | 2 |
| [teamService.contract.test](modules/teamService.contract.test.md) | 0 | 6 |
| [timeEntryService.test](modules/timeEntryService.test.md) | 0 | 1 |
| [iterationStore.test](modules/iterationStore.test.md) | 0 | 3 |
| [colorRoles.test](modules/colorRoles.test.md) | 0 | 1 |
| [planning-masters.test](modules/planning-masters.test.md) | 0 | 0 |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | 0 | 8 |
| [apiContract.test](modules/apiContract.test.md) | 0 | 1 |
| [ganttChrome.test](modules/ganttChrome.test.md) | 0 | 6 |
| [lintRules.test](modules/lintRules.test.md) | 0 | 0 |
| [pageChrome.test](modules/pageChrome.test.md) | 0 | 9 |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | 0 | 2 |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | 0 | 8 |
| [setup](modules/setup.md) | 0 | 1 |
| [taskServiceMock.test](modules/taskServiceMock.test.md) | 0 | 2 |
| [agentReason.test](modules/agentReason.test.md) | 0 | 1 |
| [apiError.personProfile.test](modules/apiError.personProfile.test.md) | 0 | 2 |
| [apiError.reason.test](modules/apiError.reason.test.md) | 0 | 2 |
| [apiError.routing.test](modules/apiError.routing.test.md) | 0 | 2 |
| [apiError.test](modules/apiError.test.md) | 0 | 2 |
| [commandReason.test](modules/commandReason.test.md) | 0 | 1 |
| [copyText.test](modules/copyText.test.md) | 0 | 1 |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | 0 | 1 |
| [modelRouting.test](modules/modelRouting.test.md) | 0 | 2 |
| [savedViewState.test](modules/savedViewState.test.md) | 0 | 3 |
| [taskFilters.test](modules/taskFilters.test.md) | 0 | 3 |
| [visibleWork.test](modules/visibleWork.test.md) | 0 | 3 |
| [workNumbers.test](modules/workNumbers.test.md) | 0 | 1 |
| [vite.config](modules/vite.config.md) | 0 | 0 |
| [vitest.config](modules/vitest.config.md) | 0 | 0 |
| [create_agent_actor](modules/create_agent_actor.md) | 0 | 0 |
| [generate_workchord_keys](modules/generate_workchord_keys.md) | 0 | 0 |
| [pm_harness](modules/pm_harness.md) | 0 | 0 |
| [setup_agent_team](modules/setup_agent_team.md) | 0 | 0 |
| [build_agent_skills](modules/build_agent_skills.md) | 0 | 0 |
| [build_frontend_image_identity](modules/build_frontend_image_identity.md) | 0 | 0 |
| [android_qualification](modules/android_qualification.md) | 0 | 0 |
| [android_web_peer](modules/android_web_peer.md) | 0 | 0 |
| [apt_runtime](modules/apt_runtime.md) | 0 | 0 |
| [browser_managed_work](modules/browser_managed_work.md) | 0 | 1 |
| [browser_performance](modules/browser_performance.md) | 0 | 0 |
| [browser_planning_inputs](modules/browser_planning_inputs.md) | 0 | 0 |
| [browser_write_readback](modules/browser_write_readback.md) | 0 | 0 |
| [check_markdown_links](modules/check_markdown_links.md) | 0 | 0 |
| [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md) | 0 | 3 |
| [check_plan](modules/check_plan.md) | 0 | 3 |
| [check_postgresql_documentation](modules/check_postgresql_documentation.md) | 0 | 1 |
| [check_results](modules/check_results.md) | 0 | 1 |
| [ci_runtime](modules/ci_runtime.md) | 0 | 0 |
| [classify_change_scope](modules/classify_change_scope.md) | 0 | 1 |
| [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md) | 0 | 19 |
| [lane_report](modules/lane_report.md) | 0 | 0 |
| [postgres_runtime](modules/postgres_runtime.md) | 0 | 0 |
| [qualify_iteration_job](modules/qualify_iteration_job.md) | 0 | 2 |
| [run_android_checks](modules/run_android_checks.md) | 0 | 0 |
| [run_backend_checks](modules/run_backend_checks.md) | 0 | 0 |
| [run_disposable_checks](modules/run_disposable_checks.md) | 0 | 0 |
| [run_early_signal](modules/run_early_signal.md) | 0 | 0 |
| [select_backend_tests](modules/select_backend_tests.md) | 0 | 0 |
| [serve_disposable_api](modules/serve_disposable_api.md) | 0 | 11 |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | 0 | 1 |
| [postgresql_usage](modules/postgresql_usage.md) | 0 | 0 |
| [test_apt_runtime](modules/test_apt_runtime.md) | 0 | 0 |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | 0 | 0 |
| [test_check_plan](modules/test_check_plan.md) | 0 | 0 |
| [test_ci_runtime](modules/test_ci_runtime.md) | 0 | 0 |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | 0 | 0 |
| [test_database_shards](modules/test_database_shards.md) | 0 | 0 |
| [test_early_signal](modules/test_early_signal.md) | 0 | 0 |
| [test_frontend_outside_reads](modules/test_frontend_outside_reads.md) | 0 | 0 |
| [test_frontend_parts](modules/test_frontend_parts.md) | 0 | 0 |
| [test_lane_guide](modules/test_lane_guide.md) | 0 | 0 |
| [test_lane_report](modules/test_lane_report.md) | 0 | 0 |
| [test_native_runtimes](modules/test_native_runtimes.md) | 0 | 0 |
| [test_run_backend_checks](modules/test_run_backend_checks.md) | 0 | 0 |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | 0 | 0 |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | 0 | 0 |
| [vitest_progress_reporter](modules/vitest_progress_reporter.md) | 0 | 0 |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | 0 | 0 |
| [start_demo_workspace](modules/start_demo_workspace.md) | 0 | 1 |
| [generate_agent_team_contract](modules/generate_agent_team_contract.md) | 0 | 1 |
| [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md) | 0 | 1 |
| [generate_client_contract](modules/generate_client_contract.md) | 0 | 1 |
| [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md) | 0 | 6 |
| [collect](modules/collect.md) | 0 | 1 |
| [compare](modules/compare.md) | 0 | 2 |
| [finalize](modules/finalize.md) | 0 | 2 |
| [qualify](modules/qualify.md) | 0 | 2 |
| [resilience](modules/resilience.md) | 0 | 2 |
| [seal](modules/seal.md) | 0 | 1 |
| [seed](modules/seed.md) | 0 | 2 |
| [service_worksets](modules/service_worksets.md) | 0 | 16 |
| [explorer_cards](modules/explorer_cards.md) | 0 | 0 |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | 0 | 1 |
| [isolated_rehearsal](modules/isolated_rehearsal.md) | 0 | 0 |
| [seed_adoption_env](modules/seed_adoption_env.md) | 0 | 0 |
| [write_deployment_record](modules/write_deployment_record.md) | 0 | 1 |

## External dependencies

### python

- **Used:** `aiosmtplib`, `alembic`, `android-qualification`, `apt-runtime`, `check-markdown-links`, `check-plan`, `check-results`, `ci-runtime`, `classify-change-scope`, `cryptography`, `database-shards`, `fastapi`, `generate-client-contract`, `greenlet`, `httpx`, `jsonschema`, `lane-report`, `llm-wiki-cli`, `mcp`, `postgres-runtime`, `postgresql-usage`, `psycopg`, `pydantic`, `pydantic-settings`, `pyjwt`, `pytest`, `pytest-asyncio`, `pyyaml`, `qualify-iteration-job`, `record-release-deployment`, `run-android-checks`, `run-backend-checks`, `run-disposable-checks`, `run-early-signal`, `scripts`, `select-backend-tests`, `session-plugins`, `sqlalchemy`, `starlette`, `time-machine`, `uvicorn`, `wiki-lock-root-preflight`, `workchord-backend`, `xdist`
- ⚠️ **Undeclared:** `alembic`, `android-qualification`, `apt-runtime`, `check-markdown-links`, `check-plan`, `check-results`, `ci-runtime`, `classify-change-scope`, `cryptography`, `database-shards`, `fastapi`, `generate-client-contract`, `httpx`, `jsonschema`, `lane-report`, `llm-wiki-cli`, `mcp`, `postgres-runtime`, `postgresql-usage`, `psycopg`, `pyjwt`, `pytest`, `pytest-asyncio`, `pyyaml`, `qualify-iteration-job`, `record-release-deployment`, `run-android-checks`, `run-backend-checks`, `run-disposable-checks`, `run-early-signal`, `scripts`, `select-backend-tests`, `session-plugins`, `sqlalchemy`, `starlette`, `time-machine`, `uvicorn`, `wiki-lock-root-preflight`, `workchord-backend`, `xdist`
- **Unused (declared, not imported):** `aiosqlite`, `email-validator`, `python-dotenv`, `python-multipart`, `uvicorn`

### typescript

- **Used:** `@dnd-kit/core`, `@dnd-kit/sortable`, `@dnd-kit/utilities`, `@eslint/js`, `@fontsource-variable/inter`, `@tailwindcss/node`, `@tailwindcss/vite`, `@tanstack/react-query`, `@tanstack/react-virtual`, `@testing-library/dom`, `@testing-library/jest-dom`, `@testing-library/react`, `@testing-library/user-event`, `@vitejs/plugin-react`, `axios`, `clsx`, `date-fns`, `dom-accessibility-api`, `eslint`, `eslint-plugin-jsx-a11y`, `eslint-plugin-react-hooks`, `eslint-plugin-react-refresh`, `framer-motion`, `globals`, `i18next`, `lucide-react`, `playwright`, `react`, `react-dom`, `react-i18next`, `react-router-dom`, `tailwind-merge`, `typescript`, `typescript-eslint`, `vite`, `vitest`, `zustand`
- ⚠️ **Undeclared:** `playwright`

## Notes

This page reflects statically observed imports and declared dependencies. Dynamic or conditional imports and runtime-loaded integrations may not appear in the generated sections.

The authority and command modules are cross-cutting runtime boundaries. Intentional late imports connect the model registry, task services, recovery and identity without treating static cycles as proof of runtime order. The extraction remains bounded; unsupported Kotlin/shell sources and unsupported YAML candidates require direct source evidence.

Task, brief, status and recovery services use deliberate late imports to share command ownership without eager initialization cycles. The triage draft projection invokes the canonical renderer at serialization time. Bounded UI detail remains separate from the full graph used for assigned execution and scheduling.

Recovery models register the task deletion hook; the task recovery helper imports TaskService lazily to reuse command version reservations. This keeps the model-registration side effect explicit without treating static import order as runtime execution order.

The initial Alembic revision uses frozen SQLAlchemy DDL and does not import application model metadata. The Alembic environment still exposes model metadata for tooling, while upgrade_service owns revision inspection, migration locking and the separate repair boundary.

Both native orchestration entry points depend on ci_runtime for command deadlines, signal handling, process-group cleanup and receipt lifecycle. Result requirements remain caller-owned so a browser-only scope does not infer success from unrelated or absent JUnit files.

CapacityService imports snapshot and task collaborators lazily for derived revisions. commands imports the planning model at reservation time; models registration supplies the new tables before metadata is inspected. These cycles share transaction ownership rather than create separate commits.

Delivery and discussion model imports register flush listeners. The command owner invokes delivery reconciliation and outbox enqueue after flushing and before commit; previews roll back the same work. Outbound dispatch imports the discussion sink lazily, and the sink uses the existing transport error type lazily to avoid eager initialization cycles. Typed transfer references remain present where aggregate constraints forbid staging them as null.

NativeSessionService reuses IdentityService session issuance and the command transaction owner. Native exchange locks the principal before its approving browser session to align with account revocation. The Android session and cookie implementation requires direct platform evidence because Kotlin extraction is unavailable in the configured analyzer.

HTTP and MCP run reconciliation both call the execution reconciliation service. Assignment and verdict handling share the review provenance service, which also checks the repository evidence used to identify a submitted candidate.
