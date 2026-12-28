import { emptyTaskBrief } from '../../components/tasks/taskEditorContract';
import type { OwnerApprovalGate, OwnerApprovalWait, Task, TaskApprovalRecord, TaskApprovals } from '../../types/task';

/** A gate, "Design export" (#9), and the planned work that depends on it, "Build export" (#12). */
export const approvalTask = (overrides: Partial<Task> = {}): Task => ({
    id: 12, iteration_id: 2, project_id: 2, title: 'Build export', priority: 2, effort_days: 1, effort_hours: 8,
    status: 'planned', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 3, children: [], dependencies: [9],
    brief_revision: 1, artifact_revision: 1, ...overrides,
} as Task);

export const gateTask = (overrides: Partial<Task> = {}): Task => approvalTask({
    id: 9, title: 'Design export', status: 'closed', displayed_state: 'accepted', accepted_at: '2026-12-08T10:00:00Z', dependencies: [],
    brief: { ...emptyTaskBrief(), goal: 'Design the export', owner_approval_gate: true }, ...overrides,
});

export const gateWait = (overrides: Partial<OwnerApprovalGate> = {}): OwnerApprovalGate => ({
    task_id: 9, title: 'Design export', status: 'closed', accepted: true, can_record: false,
    record_blocker: 'approval_recorder_required', record_commands: {}, ...overrides,
});

export const approvalWait = (gates: OwnerApprovalGate[] = [gateWait()], total = gates.length): OwnerApprovalWait => ({
    code: 'owner_approval_required', total, gates,
    next_step: { kind: 'ask_approval_recorder', message: 'Ask a recorder.', authority: 'any', commands: {}, ui_action: null },
});

export const approvalRecord = (overrides: Partial<TaskApprovalRecord> = {}): TaskApprovalRecord => ({
    id: 7, task_id: 9, approver_name: 'Olga', approved_on: '2026-12-08', task_version: 3, brief_revision: 1, artifact_revision: 1,
    note: null, reason: 'The owner approved it in chat', recorded_by_kind: 'person', recorded_by_name: 'Ivan',
    created_at: '2026-12-08T10:00:00Z', current: true, ...overrides,
});

export const approvalsRead = (overrides: Partial<TaskApprovals> = {}): TaskApprovals => ({
    task_id: 9, approval_gate: true, approvals: [], waiting_on: [], advisory: true, ...overrides,
});

/** The gate's approvals: none, one current, one of an earlier revision; and what the dependent reads. */
export const noRecord = () => approvalsRead();
export const oneRecord = () => approvalsRead({ approvals: [approvalRecord()] });
export const earlierRecord = () => approvalsRead({ approvals: [approvalRecord({ current: false })] });
export const waitsForGate = (waiting_on = [{ task_id: 9, title: 'Design export' as string | null }]) =>
    approvalsRead({ task_id: 12, approval_gate: false, waiting_on });

export const recordActions = (allowed: boolean, taskId = 9, version = 3) => ({
    task_id: taskId, version, claim_generation: 0, running_run_ids: [], live_assignment_ids: [],
    actions: [{ action: 'record_approval', allowed, blockers: allowed ? [] : [{ code: 'approval_recorder_required', message: 'No.' }] }],
});
