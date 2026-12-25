import type { OwnerApprovalWait, TaskDisplayedState } from './task';
import type { WorkMetrics } from './workMetrics';
import type { QuotaUtilization, SupplierQuotaIssue } from './quota';
export interface IterationProject {
    id: number;
    name: string;
    status: string;
    health: string;
}

export interface Iteration {
    nominal_day_hours?: number;
    revision?: number;
    closed_on?: string | null;
    id: number;
    name: string;
    calendar_id: number;
    additional_calendar_ids?: number[];
    missing_calendar_years?: number[];
    project_id?: number | null;
    project?: IterationProject | null;
    start_date: string; // ISO
    end_date: string; // ISO
    manager_email?: string;
    working_days: number;
}

export interface IterationCreate {
    name: string;
    calendar_id?: number | null;
    additional_calendar_ids?: number[];
    project_id?: number | null;
    start_date: string;
    end_date: string;
    manager_email?: string;
}

export interface IterationUpdate {
    name?: string;
    calendar_id?: number | null;
    additional_calendar_ids?: number[];
    project_id?: number | null;
    start_date?: string;
    end_date?: string;
    manager_email?: string | null;
}

export type IterationSeriesStop =
    | { mode: 'count'; count: number }
    | { mode: 'until_date'; until_date: string };

export interface IterationSeriesCreate {
    base_name: string;
    calendar_id?: number | null;
    additional_calendar_ids?: number[];
    project_id?: number | null;
    start_date: string;
    duration_days: number;
    stop: IterationSeriesStop;
    manager_email?: string;
}

export interface IterationSeriesResponse {
    iterations: Iteration[];
}

export interface IterationSummary extends WorkMetrics {
    missing_calendar_years?: number[];
    id: number;
    name: string;
    project_id?: number | null;
    project?: IterationProject | null;
    start_date: string;
    end_date: string;
    working_days: number;
    total_tasks: number;
    completed_tasks: number;
    total_effort_days: number;
    team_capacity_days: number;
    overdue_tasks_count: number;
    /** Leaf counts by status, from the same aggregate as the other counts. */
    status_counts?: Partial<Record<TaskDisplayedState, number>>;
    blocked_tasks?: number;
    remaining_effort_days?: number;
    unknown_estimate_tasks?: number;
    /** Latest scheduled end of the included work; null before the iteration is scheduled. */
    scheduled_finish?: string | null;
    remaining_working_days?: number | null;
}

export interface AgentDefinitionBlocker {
    task_id: number;
    task_title: string;
    criteria: Array<{ key: string; label: string; reason: string }>;
}

export interface IterationClosure {
    revision: number;
    can_manage: boolean;
    blocking_tasks: Record<string, number>;
    closed_on: string | null;
    released_hours: number | null;
    /** For a closed iteration: released hours per capacity row, computed on read from the rows as they are now. */
    released_hours_by_row?: ReleasedHoursRow[];
}

export interface ReleasedHoursRow {
    team_member_id: number;
    row_name: string;
    /** Null when the row's calendar misses a year on the released dates. */
    hours: number | null;
}

export interface QuotaReview {
    digest: string;
    at_risk_task_ids: number[];
    observed_at: string;
    expires_at: string;
    allowed_task_id: number | null;
    allowed_task_version: number | null;
}

export interface IterationPlanningReadinessSummary {
    quota_review?: QuotaReview | null;
    closure?: IterationClosure;
    iteration_id: number;
    calendar_name?: string | null;
    additional_calendar_ids?: number[];
    missing_calendar_years?: number[];
    team_member_count: number;
    team_capacity_hours: number;
    /** Effort of the iteration's planning leaves, and the part assigned to a capacity row. */
    planned_hours?: number;
    assigned_hours?: number;
    team_members_no_capacity: number;
    task_count: number;
    tasks_without_assignee: number;
    tasks_without_effort: number;
    tasks_agent_without_capacity?: number;
    /** Planned agent tasks that fail the agent definition check: the complete count, and a bounded list. */
    tasks_agent_definition_gaps?: number;
    agent_definition_blockers?: AgentDefinitionBlocker[];
    /** Planned tasks whose start waits for an owner's approval of a prerequisite: the complete count, and at most 20 of them. */
    tasks_waiting_on_owner_approval?: number;
    owner_approval_waits?: { task_id: number; task_title: string; wait: OwnerApprovalWait }[];
    team_agent_count?: number;
    /** Agent rows with open work that no agent can be dispatched for (reported, not enforced). */
    agent_rows_undispatchable?: number;
    undispatchable_agent_rows?: UndispatchableAgentRow[];
    /** Agent rows that plan by supplier quota: planned against available per supplier model, and the findings. */
    quota_utilization?: QuotaUtilization[];
    supplier_quota_issues?: SupplierQuotaIssue[];
    /** The team the rows were judged for: the reading PM's team; null for any team. */
    dispatch_team_key?: string | null;
    has_schedule: boolean;
    risk_count: number;
    /** Saved dependency pairs whose dates start the dependent on or before its prerequisite ends. */
    inverted_dependencies?: Array<{
        task_id: number;
        task_title: string;
        task_start_date: string;
        prerequisite_id: number;
        prerequisite_title: string;
        prerequisite_end_date: string;
    }>;
    /** The six plan checkpoints, derived on the server; the PM agent reads the same list. */
    checkpoints?: PlanCheckpoint[];
    checkpoints_done?: number;
    checkpoints_total?: number;
}

export type UndispatchableReason =
    | 'no_agent' | 'agent_disabled' | 'agent_not_active' | 'agent_not_authorized'
    | 'agent_team_disabled' | 'agent_outside_team' | 'no_model_binding';

export interface UndispatchableAgentRow {
    team_member_id: number;
    row_name: string;
    profile_id: number;
    /** Only for a reader who may read the profile itself. */
    profile_name?: string | null;
    reason: UndispatchableReason;
    open_task_count: number;
}

export interface PlanCheckpoint {
    id: 'iteration' | 'team' | 'work' | 'blockers' | 'schedule' | 'review';
    state: 'done' | 'warn' | 'todo' | 'blocked';
    reason_codes: string[];
    counts: Record<string, number>;
}
