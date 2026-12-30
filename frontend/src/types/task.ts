import type { TriageItem } from './triage';
import type { AssigneeRecommendation } from './team';

export interface TaskAssignee {
    id: number;
    name: string;
    /** Kind of the assignee's profile; null or absent when it is not known. */
    kind?: 'human' | 'agent' | 'hybrid' | null;
}

export interface TaskClaimedBy {
    id: number;
    name: string;
    display_name: string;
}

export interface TaskProject {
    id: number;
    name: string;
    status: string;
    health: string;
}

export interface TaskMilestone {
    id: number;
    project_id: number;
    name: string;
    status: string;
    target_date?: string | null;
}

export interface TaskAgentReadinessCriterion {
    key: string;
    label: string;
    passed: boolean;
    reason: string;
}

export type TaskReadinessStage = 'planned' | 'active' | 'in_review' | 'waiting_on_merge' | 'done' | 'postponed' | 'canceled';

export interface TaskAgentReadiness {
    /** Server-owned: where the work is. Only planned work is judged on start rules; other stages add no start blocker. */
    stage?: TaskReadinessStage | null;
    stage_reason?: string | null;
    blocker_codes?: string[];
    is_ready: boolean;
    /** Server-owned: the brief and planning fields are complete enough to route. */
    definition_ready?: boolean;
    /** Server-owned: definition-ready and free to start now. */
    start_ready?: boolean;
    blockers: string[];
    warnings: string[];
    criteria: TaskAgentReadinessCriterion[];
}

export type TaskStatus = 'planned' | 'active' | 'resolved' | 'postponed' | 'closed';
/** Withdrawn work: canceled, or superseded when another task delivers its work (a clean replacement included). */
export type TaskTerminalState = 'canceled' | 'superseded';
/** What a task is shown as: its stored status, or its terminal state. */
export type TaskDisplayedState = TaskStatus | TaskTerminalState;
export type ExternalLinkProvider = 'github' | 'gitlab' | 'figma' | 'sentry' | 'custom' | 'agdash' | string;

export interface ExternalLink {
    id?: number | null;
    entity_type: 'task' | 'project' | 'release' | string;
    entity_id: number;
    provider: ExternalLinkProvider;
    external_key?: string | null;
    url?: string | null;
    title?: string | null;
    status?: string | null;
    metadata_json: Record<string, unknown>;
    is_legacy: boolean;
    created_at?: string | null;
    updated_at?: string | null;
}

export interface ExternalLinkCreate {
    provider: ExternalLinkProvider;
    external_key?: string | null;
    url?: string | null;
    title?: string | null;
    status?: string | null;
    metadata_json?: Record<string, unknown>;
}

export interface GitHubExternalLinkCreate {
    url: string;
}

export interface ExternalLinkUpdate {
    provider?: ExternalLinkProvider;
    external_key?: string | null;
    url?: string | null;
    title?: string | null;
    status?: string | null;
    metadata_json?: Record<string, unknown>;
}

/** Why Implemented work waits for its delivery pull request before it can be accepted. */
export interface TaskMergeHold {
    code: 'delivery_merge_pending';
    reason: 'draft' | 'open' | 'closed_unmerged' | 'unconfirmed' | 'not_linked' | 'wrong_target' | 'stale_head' | 'too_many_links';
    message: string;
    pull_request?: string | null;
    external_key?: string | null;
    next_step?: RefusalNextStep | null;
}

export interface TaskDeliveryEnvironment {
    environment: string;
    status: 'failed' | 'rolled_back' | 'replaced' | 'not_verified' | 'unknown' | 'deployed';
    reason?: 'earlier_revision' | 'attempt_not_compared' | 'attempt_after_not_compared' | 'not_compared' | null;
    later_not_compared?: boolean | null;
    acceptance_decision: 'accepted' | 'blocked' | 'not_run';
    source_revision: string;
    release_id?: number | null;
    deployed_at: string;
}

/** Verified review and delivery facts of submitted work; each state stands alone and `unknown` is not a result.
 *  A detail with no record is absent. */
export interface TaskDeliveryEvidence {
    artifact_revision: number;
    /** The submitted run behind the current evidence; null for work a person resolved. */
    submission?: {
        actor_id: number;
        assignment_id?: number | null;
        run_id: number;
        commit_sha?: string | null;
        pull_request?: string | null;
        submitted_at?: string | null;
    } | null;
    review: {
        /** stale: review must be assigned again. approved: an approval waits for the delivery merge. */
        state: 'unassigned' | 'assigned' | 'stale' | 'approved' | 'accepted' | 'unknown';
        assignment_id?: number | null;
        actor_id?: number | null;
        reviewer_name?: string | null;
        approval_id?: number | null;
        approver_kind?: 'agent' | 'person' | 'operator' | null;
    };
    checks: {
        /** failure: a check failed, also while others still run. */
        state: 'unknown' | 'none' | 'pending' | 'success' | 'failure';
        total?: number | null;
        observed_at?: string | null;
        /** How many listed runs ended which way, by conclusion; also `running` and `replaced`. */
        counts?: Record<string, number> | null;
        /** Checks ran at that read and it is too old to say that they run now. */
        unfinished_long_ago?: boolean | null;
    };
    merge: {
        state: 'unknown' | 'draft' | 'open' | 'closed_unmerged' | 'head_changed' | 'wrong_target' | 'merged';
        target_branch?: string | null;
        head_sha?: string | null;
        merge_commit_sha?: string | null;
        merged_at?: string | null;
        /** When GitHub last reported on the pull request. */
        observed_at?: string | null;
    };
    /** The fields beside `state` describe the shown environment and are filled only where it is deployed. */
    deployment: {
        state: 'unknown' | 'deployed';
        acceptance_decision?: 'accepted' | 'blocked' | 'not_run' | null;
        environment?: string | null;
        source_revision?: string | null;
        release_id?: number | null;
        deployed_at?: string | null;
        /** Worst first. */
        environments?: TaskDeliveryEnvironment[];
        /** A release with the task deployed a revision that is not compared yet, where nothing is listed. */
        own_not_compared?: boolean | null;
    };
    /** Present once the merge is verified. */
    post_merge_checks?: {
        state: 'not_read' | 'unknown' | 'none' | 'pending' | 'success' | 'failure';
        observed_at?: string | null;
        counts?: Record<string, number> | null;
        unfinished_long_ago?: boolean | null;
    } | null;
    other_pull_requests?: number | null;
    next_owner: 'worker' | 'pm' | 'reviewer' | 'none';
    last_activity_at?: string | null;
}

/** An independent approval of the exact submitted delivery that waits for its merge: accepted, awaiting merge. */
export interface TaskMergeApprovalReceipt {
    id: number;
    task_id: number;
    /** agent: an assigned verifier; person: the independent reviewer; operator: a review override with its reason. */
    approver_kind: 'agent' | 'person' | 'operator';
    assignment_id?: number | null;
    actor_id?: number | null;
    principal_id?: number | null;
    override_reason?: string | null;
    state: 'pending' | 'closed' | 'stale';
    stale_reasons: string[];
    /** How to resubmit and review again when the delivery is not identified. */
    next_step?: RefusalNextStep | null;
    close_ready: boolean;
    merge_hold?: TaskMergeHold | null;
    reviewed_task_version: number;
    brief_revision: number;
    artifact_revision: number;
    commit_sha?: string | null;
    pr_url?: string | null;
    hold_reason: string;
    created_at: string;
    closed_at?: string | null;
}

export interface Task {
    iteration_revision?: number;
    effective_is_deferred?: boolean;
    effective_is_optional?: boolean;
    metric_contract_version?: number;
    is_late_start?: boolean;
    is_iteration_overflow?: boolean;
    is_project_target_overflow?: boolean;
    is_implemented?: boolean;
    is_accepted?: boolean;
    acceptance_unknown?: boolean;
    owner_profile_id?: number | null;
    owner?: TaskAssignee | null;
    ownership_provenance?: string;
    nominal_day_hours?: number;
    estimate_provenance?: string;
    brief?: TaskBrief | null;
    brief_revision?: number;
    brief_provenance?: string;
    legacy_description?: string | null;
    brief_migration_notes?: string[];
    progress?: TaskProgress | null;
    artifact_revision?: number;
    execution_mode?: 'manual' | 'scheduled';
    blocked_reason?: string | null;
    canceled_at?: string | null;
    canceled_reason?: string | null;
    detail_context?: TaskDetail;
    baseline_start_date?: string | null;
    baseline_end_date?: string | null;
    baseline_revision?: number;
    baseline_provenance?: string;
    started_at?: string | null;
    resolved_at?: string | null;
    accepted_at?: string | null;

    id: number;
    iteration_id: number | null;
    project_id?: number | null;
    milestone_id?: number | null;
    parent_id?: number | null;
    title: string;
    description?: string;
    priority: number;
    effort_days: number | null;
    effort_hours: number | null;
    project?: TaskProject | null;
    milestone?: TaskMilestone | null;
    assignee?: TaskAssignee | null;
    status: TaskStatus;
    /** The stored status, or canceled / superseded for withdrawn work, which keeps the status it had. Show and count by this. */
    displayed_state?: TaskDisplayedState;
    /** The task that delivers this task's work instead, for superseded work. */
    successor_task_id?: number | null;
    /** How the successor delivers it: a clean replacement or a supersession. */
    successor_kind?: 'replacement' | 'supersession' | null;
    start_date?: string | null;
    end_date?: string | null;
    actual_start_date?: string | null;
    actual_end_date?: string | null;
    min_start_date?: string | null;
    max_end_date?: string | null;
    is_overdue: boolean;
    is_delayed: boolean;
    is_composite: boolean;
    is_optional: boolean;
    is_deferred: boolean;
    is_outside_constraints?: boolean;
    tags: string[];
    sort_order: number;
    external_key?: string | null;
    source?: string | null;
    source_url?: string | null;
    external_links: ExternalLink[];
    request_count: number;
    agent_readiness: TaskAgentReadiness;
    /** Planned work whose start is refused until an owner's approval of a prerequisite is recorded; absent when none is missing. */
    owner_approval_wait?: OwnerApprovalWait | null;
    /** Implemented work that cannot be accepted until its delivery pull request's merge is verified. */
    merge_hold?: TaskMergeHold | null;
    /** Implemented work with a current independent approval that waits only for its delivery merge. */
    accepted_awaiting_merge?: boolean;
    /** Review, check, merge and deployment facts of Implemented or closed work, on task reads and lists. */
    delivery_evidence?: TaskDeliveryEvidence | null;
    /** The approval waiting for the delivery merge: on an accepting review held for it, and on the task detail. */
    merge_approval?: TaskMergeApprovalReceipt | null;
    /** Prerequisites this open work started on as accepted, awaiting merge, whose acceptance later changed. */
    prerequisite_acceptance_flags?: PrerequisiteAcceptanceFlag[];
    version: number;
    claimed_by?: TaskClaimedBy | null;
    /** An agent holds live execution work on this task. */
    agent_working?: boolean | null;
    retained_work?: {
        run_id: number;
        kind: 'local_commit' | 'draft' | 'unclassified';
        evidence_revision?: string | null;
        remaining_hours?: number | null;
        estimate_state?: 'current' | 'review_required' | 'never_reviewed';
        reviewed_by?: number | null;
        reviewed_at?: string | null;
        previous_hours?: number | null;
        review_reason?: 'basis_changed' | 'missing_evidence' | null;
    } | null;
    claim_expires_at?: string | null;
    updated_at?: string | null;
    children: Task[];
    dependencies: number[];
    /** Present on a write that changed the assignee or routing. */
    routing_check?: RoutingCheck | null;
}

/** A prerequisite whose acceptance, which this work started on, was withdrawn or replaced. */
export interface PrerequisiteAcceptanceFlag {
    task_id: number;
    title: string;
    reason: 'acceptance_withdrawn' | 'acceptance_superseded';
    approval_id?: number | null;
    current_approval_id?: number | null;
}

export interface TaskCreate {
    owner_profile_id?: number | null;
    brief?: TaskBrief;
    estimate_provenance?: "unknown" | "assumed" | "estimated";
    expected_revision?: number;
    parent_id?: number | null;
    title: string;
    description?: string;
    /** Left out, the server stores its middle default; capture never implies top priority. */
    priority?: number;
    effort_days: number | null;
    effort_hours?: number | null;
    assignee_id?: number | null;
    project_id?: number | null;
    milestone_id?: number | null;
    depends_on: number[];
    is_optional?: boolean;
    is_deferred?: boolean;
    tags?: string[];
    sort_order?: number;
    min_start_date?: string | null;
    max_end_date?: string | null;
    external_key?: string | null;
    source?: string | null;
    source_url?: string | null;
}

export interface TaskUpdate extends Partial<TaskCreate> {
    status?: string;
    /** `apply_suggestion` saves the consistent routing with an assignee change. */
    routing_resolution?: TaskRoutingResolution;
    /** Rendered task version used for optimistic concurrency. */
    expected_version?: number;
}

export interface TaskMoveRequest {
    expected_revisions?: Record<number, number>;
    iteration_id: number;
    parent_id?: number | null;
    expected_version?: number;
}

export interface TaskVersionConflictDetail {
    code: 'task_version_conflict';
    message: string;
    expected_version: number;
    current_task: Pick<Task, 'id' | 'version' | 'title' | 'status' | 'updated_at'>;
}

export interface SuggestedSubtask {
    title: string;
    effort_days: number;
}

export interface TaskFormalizeResponse {
    original_title: string;
    formalized_title: string;
    suggested_description: string;
    language?: 'en' | 'ru';
    suggested_effort_days?: number | null;
    suggested_subtasks: SuggestedSubtask[];
}

export interface TaskImproveDescriptionResponse {
    improved_description: string;
    language?: 'en' | 'ru';
}

export interface GroundedFact {
    claim: string;
    source: string;
}

export interface TaskAISuggestRequest {
    brief?: TaskBrief | null;
    title: string;
    description?: string | null;
    priority?: number | null;
    effort_days?: number | null;
    effort_hours?: number | null;
    assignee_id?: number | null;
    project_id?: number | null;
    milestone_id?: number | null;
    parent_id?: number | null;
    depends_on?: number[];
    tags?: string[];
    is_optional?: boolean | null;
    is_deferred?: boolean | null;
    min_start_date?: string | null;
    max_end_date?: string | null;
    source?: string | null;
    source_url?: string | null;
    external_key?: string | null;
    template_id?: number | null;
    user_context?: string | null;
    extra_context?: Record<string, unknown>;
}

export interface GroundedAISuggestionResponse {
    provider?: string | null;
    model?: string | null;
    language?: 'en' | 'ru';
    is_fallback: boolean;
    finish_reason?: string | null;
    is_truncated: boolean;
    suggested_title?: string | null;
    suggested_description: string;
    acceptance_criteria: string[];
    implementation_notes: string[];
    risks: string[];
    open_questions: string[];
    grounded_facts: GroundedFact[];
    ungrounded_suggestions: string[];
    warnings: string[];
}

export type TaskImportDestination = 'tasks' | 'triage' | 'auto';

export interface TasksImportRequest {
    text: string;
    destination?: TaskImportDestination;
    expected_revision?: number;
}

export interface TaskTextContext {
    text: string;
    iteration_id: number;
    iteration_revision: number;
}

export interface TasksImportResponse {
    imported_count: number;
    task_count: number;
    triage_count: number;
    tasks: Task[];
    triage_items: TriageItem[];
}

export interface TaskMergeRequest {
    expected_revision?: number;
    task_ids: number[];
    parent_title: string;
    parent_description?: string;
}

export type TaskBulkAction =
    | 'set_assignee'
    | 'clear_assignee'
    | 'auto_assign'
    | 'set_project'
    | 'clear_project'
    | 'set_milestone'
    | 'clear_milestone'
    | 'set_priority'
    | 'add_labels'
    | 'remove_labels'
    | 'set_flags'
    | 'change_status'
    | 'delete';

export type TaskBulkOutcome = 'updated' | 'deleted' | 'skipped' | 'failed' | 'would_update' | 'would_delete';

export interface TaskBulkOperationRequest {
    expected_versions?: Record<number, number>;
    expected_revisions?: Record<number, number>;
    task_ids: number[];
    action: TaskBulkAction;
    payload?: Record<string, unknown>;
    dry_run?: boolean;
}

export interface TaskBulkOperationResult {
    task_id: number;
    outcome: TaskBulkOutcome;
    changes: Record<string, { old: unknown; new: unknown } | unknown>;
    warnings: string[];
    error?: string | null;
    task?: Task | null;
    assignee_recommendation?: AssigneeRecommendation | null;
    routing_check?: RoutingCheck | null;
}

export interface TaskBulkOperationResponse {
    input_revisions?: Record<number, number>;
    task_versions?: Record<number, number>;
    requested_count: number;
    succeeded_count: number;
    failed_count: number;
    dry_run: boolean;
    results: TaskBulkOperationResult[];
}

export interface CascadeUpdateInfo {
    task_id: number;
    task_title: string;
    old_start_date: string | null;
    new_start_date: string | null;
    old_end_date: string | null;
    new_end_date: string | null;
}

export interface TaskStatusChangeResponse {
    task: Task;
    cascade_updates: CascadeUpdateInfo[];
    notifications_sent: boolean;
}

export interface TaskStatusLog {
    id: number;
    task_id: number;
    task_title?: string;
    from_status: TaskStatus;
    to_status: TaskStatus;
    changed_at: string;
    reason?: string;
    triggered_by: string;
    affected_task_ids: number[];
}

export interface TaskStatusStats {
    from_status: TaskStatus;
    to_status: TaskStatus;
    count: number;
}

export interface TaskTimelineItem {
    item_type: 'task_event' | 'status_log' | 'agent_run' | 'agent_run_event';
    timestamp: string;
    title: string;
    payload: Record<string, unknown>;
    actor_type?: string | null;
    actor_id?: number | null;
    actor_name?: string | null;
    trace_id?: string | null;
}

export interface TaskTimelineResponse {
    task_id: number;
    items: TaskTimelineItem[];
}

export interface TaskBatchUpdateItem {
    task_id: number;
    update: TaskUpdate;
    status_reason?: string | null;
    expected_version?: number;
}

export interface TaskBatchUpdateRequest {
    expected_revision?: number;
    tasks: TaskBatchUpdateItem[];
    expected_planning_revision?: number;
}

export interface TaskBatchUpdateResponseItem {
    task_id: number;
    success: boolean;
    error?: string | null;
}

export interface TaskBatchUpdateResponse {
    results: TaskBatchUpdateResponseItem[];
    updated_tasks: Task[];
}


export interface BriefCriterion {
    id: string;
    revision: number;
    text: string;
    verification: string;
}

export interface TaskBrief {
    schema_version: 1;
    goal: string;
    context: string;
    scope: string;
    exclusions: string;
    acceptance_criteria: BriefCriterion[];
    verification: string;
    artifact_expectations: string;
    /** First rung, escalation ladder and reviewer; the server keeps it when a brief write leaves it out. */
    routing?: TaskRouting | null;
    /** Work that depends on this task starts only after the owner's approval of it is recorded; kept when a write leaves it out. */
    owner_approval_gate?: boolean;
}

/** One model catalog entry that may execute a task or review its result. */
export interface RoutingRung {
    catalog_key: string;
    harness?: string;
    effort?: string | null;
    publisher_key?: string | null;
    configured_model_alias?: string | null;
}

export interface RoutingReviewer extends RoutingRung {
    profile_id?: number | null;
    instructions?: string;
}

export interface TaskRouting {
    schema_version: 1;
    first_rung?: RoutingRung | null;
    escalation: RoutingRung[];
    escalate_after_failed_runs: number;
    after_last_rung?: string;
    reviewer?: RoutingReviewer | null;
    notes?: string;
}

export type TaskRoutingConflictMode = 'refuse' | 'warn';
export type TaskRoutingResolution = 'check' | 'apply_suggestion';

export interface ModelTask {
    task_id: number;
    title: string;
    project_id: number | null;
    iteration_id: number | null;
    version: number;
    assignee_id: number | null;
    reason: string | null;
}

export interface ModelTaskPage {
    items: ModelTask[];
    next_after_id: number | null;
}

export interface TaskModelOption {
    actor_id: number;
    actor_name: string;
    binding_id: number;
    binding_revision: number;
    catalog_key: string;
    model: string;
    assignee_id: number;
    effort: string;
    quota_mode: string | null;
    available_hours: number | null;
    reason: string | null;
    revision: string;
    observation?: import('./supplierQuota').QuotaObservation | null;
}

export interface TaskModelOptions extends ModelTask {
    planned_actor_id?: number | null;
    planned_binding_id?: number | null;
    planned_catalog_key?: string | null;
    planned_stale?: boolean;
    options: TaskModelOption[];
    next_after_binding_id?: number | null;
    team_id?: number | null;
    team_source?: string | null;
}

export interface TaskModelChoiceRequest {
    expected_version: number;
    actor_id: number;
    binding_id: number;
    assignee_id: number;
    revision: string;
}

export interface TaskModelSaved {
    task_id: number;
    version: number;
    actor_id: number;
    binding_id: number;
    catalog_key: string;
}

export interface RoutingIssue {
    code: string;
    severity: 'conflict' | 'warning';
    field: 'first_rung' | 'escalation' | 'reviewer' | 'assignee' | 'routing';
    message: string;
    catalog_key?: string | null;
    publisher_key?: string | null;
}

/** Whether a task's routing fits an assignee and the project's review policy, with a consistent replacement. */
export interface RoutingCheck {
    task_id?: number | null;
    assignee_id?: number | null;
    assignee_profile_id?: number | null;
    assignee_publishers: string[];
    assignee_catalog_keys: string[];
    different_publisher_required: boolean;
    conflict_mode: TaskRoutingConflictMode;
    structured: boolean;
    text_routing: boolean;
    consistent: boolean;
    issues: RoutingIssue[];
    routing?: TaskRouting | null;
    suggestion?: TaskRouting | null;
    suggested_reviewer?: RoutingReviewer | null;
    applied: boolean;
}

export interface CriterionProgress {
    criterion_id: string;
    criterion_revision: number;
    state: 'pending' | 'in_progress' | 'completed';
    evidence: string;
}

export interface TaskProgress {
    criteria: CriterionProgress[];
    artifacts: string[];
    brief_revision: number;
    artifact_revision: number;
}

export interface TaskProgressHistoryEntry {
    id: number; task_version: number; brief_revision: number; artifact_revision: number; principal_id: number | null;
    criterion_texts?: { criterion_id: string; criterion_revision: number; text: string }[];
    payload: TaskProgress & { candidate?: { assignment_id: number; run_id: number; commit_url: string | null;
        commit_urls: string[]; pr_url: string | null; base_commit_url: string | null } }; created_at: string;
}

export interface TaskReference {
    acceptance_current?: boolean;
    project_name?: string | null; iteration_name?: string | null; blocked_reason?: string | null; canceled_at?: string | null;
    reviewer_name?: string | null;
    id: number; title: string; version: number; status: TaskStatus; displayed_state?: TaskDisplayedState;
    project_id: number | null; iteration_id: number | null; parent_id: number | null; owner_profile_id: number | null;
}
export interface TaskReferencePage { items: TaskReference[]; has_more: boolean; next_after_id: number | null; limit: number }
export interface TaskDetail {
    task: Task; ancestors: TaskReference[]; ancestors_complete: boolean;
    children: TaskReferencePage; dependencies: TaskReferencePage; execution_context_complete: false;
    reviewer_name?: string | null;
    /** The open postponement of postponed work. */
    postponement?: TaskPostponementRecord | null;
    /** The owner's approvals recorded on this task, and the approvals it waits on. */
    approvals?: TaskApprovals | null;
}
/** Who recorded an owner's approval: a signed-in owner or operator, the operator key, a trusted-local admin, or the PM agent. */
export type TaskApprovalRecorderKind = 'person' | 'operator_key' | 'local_operator' | 'pm_agent';
/** An owner's approval, recorded on the owner's instruction. Advisory: it never accepts work. */
export interface TaskApprovalRecord {
    id: number; task_id: number; approver_name: string; approver_principal_id?: number | null; approved_on: string;
    task_version: number; brief_revision: number; artifact_revision: number; note?: string | null; reason: string;
    recorded_by_kind: TaskApprovalRecorderKind; recorded_by_principal_id?: number | null; recorded_by_actor_id?: number | null;
    recorded_by_name?: string | null; created_at: string;
    /** Recorded at the task's current brief and artifact revisions. */
    current: boolean;
}
export interface TaskApprovals {
    task_id: number;
    /** The brief makes the owner's approval a start gate for the work that depends on this task. */
    approval_gate: boolean;
    approvals: TaskApprovalRecord[];
    /** Prerequisites of this task whose owner-approval gate is not met yet. */
    waiting_on: { task_id: number; title?: string | null }[];
    advisory: true;
}
/** A prerequisite whose missing owner approval holds the start. Its facts are null when this caller cannot read it. */
export interface OwnerApprovalGate {
    task_id: number; title?: string | null;
    /** `resolved` or `closed`: only the approval is missing on it. */
    status?: TaskStatus | null;
    /** Its work is accepted, which is not the owner's approval. */
    accepted?: boolean | null;
    /** This caller may record the approval on the owner's instruction, with `record_commands`. */
    can_record: boolean; record_blocker?: 'approval_recorder_required' | 'approval_requires_leaf_work' | null;
    record_commands?: Record<string, string>;
}
/** The start of this task is refused until these owner approvals are recorded. */
export interface OwnerApprovalWait {
    code: 'owner_approval_required';
    /** All waiting prerequisites; `gates` lists the first 10 by task ID. */
    total: number; gates: OwnerApprovalGate[];
    /** Kind `record_owner_approval`, `ask_approval_recorder` or `move_approval_gate`, by what this caller can do. */
    next_step: RefusalNextStep;
}
export interface TaskApprovalWrite {
    approver_name?: string; approver_principal_id?: number; approved_on?: string; brief_revision: number; artifact_revision: number;
    note?: string; reason: string;
}
export type ReactivationRequirementKind = 'predecessor_accepted' | 'date' | 'owner_decision' | 'linked_resolved';
export interface ReactivationRequirementInput {
    kind: ReactivationRequirementKind; task_id?: number; triage_item_id?: number; on_date?: string; description?: string;
}
export interface ReactivationRequirement {
    id: number; position: number; kind: ReactivationRequirementKind; task_id: number | null; triage_item_id: number | null;
    on_date: string | null; description: string | null; met: boolean; met_at: string | null;
}
export interface TaskPostponementRecord {
    id: number; task_id: number; open: boolean; from_status: 'planned' | 'active' | 'resolved'; reason: string; postponed_at: string;
    released: { claim_actor_id: number | null; claim_generation: number | null; assignment_ids: number[]; run_ids: number[] };
    requirements: ReactivationRequirement[];
    reactivated_at: string | null; reactivated_to_status: 'planned' | 'resolved' | null; reactivation_reason: string | null;
}
export interface TaskPostponementResponse { task: Task; postponement: TaskPostponementRecord | null }
/** One recorded review. `owner_override` marks an explicit owner or operator override. */
export interface TaskReviewRecord {
    id: number; task_version: number; reviewed_task_version?: number | null; brief_revision: number; artifact_revision: number; principal_id: number | null;
    verdict: 'accept' | 'reject' | string; kind: 'review' | 'owner_override'; reason: string; evidence: string; created_at: string;
}
/** What a person or agent may do about a refusal, from the server's one refusal catalogue. */
export interface RefusalNextStep {
    kind: string; authority: string; message: string; commands: Record<string, string>;
    /** The task page form that takes the step, when it has one. */
    ui_action: 'record_provenance' | 'accept_as_owner' | null;
    /** Delivery merge holds only, whose one kind serves several remedies: which of them the message is. */
    remedy?: string | null;
    /** Delivery merge holds only: demo, off or unreadable, when the message says this server reads no GitHub. */
    reads?: string | null;
}
/** The first task in a dependency chain that is blocked for its own reason. */
export interface RootBlocker { task_id: number; title: string; code: string; message: string; next_action: string }
export interface TaskActionAvailability {
    action: string; allowed: boolean; blockers: { code: string; message: string; next_step?: RefusalNextStep | null; root_blocker?: RootBlocker | null }[];
    /** accept_review only: accepting records accepted, awaiting merge because the delivery merge is not verified yet. */
    holds_for_merge?: boolean;
    merge_hold?: TaskMergeHold | null;
}
/** The executor of work that was delivered outside recorded runs. */
export interface ManualProvenanceExecutor { kind: 'human' | 'agent'; principal_id?: number; actor_id?: number; model_binding_id?: number }
export interface ManualProvenanceWrite {
    expected_version: number; artifact_revision: number; executor: ManualProvenanceExecutor; head_commit_url: string;
    commit_urls: string[]; pr_url?: string; base_commit_url?: string; reason: string;
}
export interface TaskActions {
    task_id: number; version: number; actions: TaskActionAvailability[];
    claim_generation: number; running_run_ids: number[]; live_assignment_ids: number[];
}
export interface TaskCommand {
    action: string; expected_version: number; reason: string; iteration_id?: number; expected_revisions?: Record<number, number>;
    expected_claim_generation?: number; expected_running_run_ids?: number[]; expected_live_assignment_ids?: number[];
}
