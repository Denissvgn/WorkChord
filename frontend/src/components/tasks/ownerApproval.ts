import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { taskService } from '../../services/taskService';
import type { Task, TaskApprovalRecord, TaskApprovals } from '../../types/task';

/** Under the live actions root, so recording an approval refreshes this task's and its dependants' availability. */
export const approvalsKey = (taskId: number) => ['taskActions', taskId, 'approvals'];

/** The heading of the task's Owner approvals section, where the notice at the top of the task sends a recorder. */
export const approvalsHeadingId = (taskId: number) => `owner-approvals-${taskId}`;

/**
 * Whether a record speaks for the task as it was opened. The server's flag holds for the moment it was read, so a
 * record of an older revision than the opened one is not current, whatever a cached read says.
 */
export const isCurrentApproval = (record: TaskApprovalRecord, task: Task) => record.current
    && record.brief_revision >= (task.brief_revision ?? 0) && record.artifact_revision >= (task.artifact_revision ?? 0);

/** Whether a missing approval still holds the start of this task: planned, not canceled, without subtasks. */
export const awaitsItsStart = (task: Task) => task.status === 'planned' && !task.canceled_at && !task.is_composite;

export interface WaitingGate {
    task_id: number;
    /** Null when this reader cannot see the prerequisite. */
    title: string | null;
    /** The prerequisite has subtasks, so no approval can be recorded on it; known only for who may record. */
    summary: boolean;
}

export interface OwnerApproval {
    /** What can be said about this task's own gate; null when it has none or nothing is known about it yet. */
    gate: 'canceled' | 'recorded' | 'earlier' | 'summary' | 'missing' | null;
    /** The prerequisites whose missing approval holds this task's start. */
    waiting: { total: number; gates: WaitingGate[] } | null;
    /** The gate's approvals are being read for the first time. */
    checking: boolean;
    /** They could not be read, and nothing is known. */
    unread: boolean;
    /** What is shown may no longer be so: a read failed. */
    outOfDate: boolean;
    retrying: boolean;
    retry: () => void;
}

/**
 * The one decision of what the task view says about owner approvals. An approvals answer received since the task was
 * opened decides alone; until then the opened task says whether there is a gate and what it waits for, so that an
 * older cached answer never removes either. Records come from whatever answer there is. A task that names neither a
 * gate nor a wait is not read here.
 */
export const useOwnerApproval = (task: Task): OwnerApproval => {
    const client = useQueryClient();
    const key = approvalsKey(task.id);
    const [opened] = useState(() => {
        const state = client.getQueryState(key);
        return { readAt: state?.dataUpdatedAt ?? 0, failures: state?.errorUpdateCount ?? 0 };
    });
    const openedGate = task.brief?.owner_approval_gate === true;
    const held = awaitsItsStart(task);
    const openedWait = held ? task.owner_approval_wait ?? null : null;
    const cached = client.getQueryData<TaskApprovals>(key);
    const named = openedGate || openedWait !== null || Boolean(cached?.approval_gate || cached?.waiting_on?.length);
    // feedback-policy: query loading,error,retry,empty - the notice says when the read is under way, failed or old.
    const query = useQuery({ queryKey: key, queryFn: () => taskService.approvals(task.id), enabled: named, refetchOnMount: 'always' });
    const answer = query.data;
    // A record saved here is put into the list under the time of the read, so it does not count as a new read.
    const fresh = answer !== undefined && query.dataUpdatedAt > opened.readAt;
    const failedUnread = named && answer === undefined && (query.isError || query.errorUpdateCount > opened.failures);

    const hasGate = fresh ? answer.approval_gate : openedGate;
    let gate: OwnerApproval['gate'] = null;
    if (hasGate) {
        if (task.canceled_at) gate = 'canceled';
        else if (answer?.approvals.length) gate = answer.approvals.some(record => isCurrentApproval(record, task)) ? 'recorded' : 'earlier';
        else if (answer) gate = task.is_composite ? 'summary' : 'missing';
    }

    const summaryGate = (id: number) => task.owner_approval_wait?.gates
        .find(item => item.task_id === id)?.record_blocker === 'approval_requires_leaf_work';
    const listed = (items: { task_id: number; title?: string | null }[]): WaitingGate[] => items
        .map(item => ({ task_id: item.task_id, title: item.title ?? null, summary: summaryGate(item.task_id) }));
    let waiting: OwnerApproval['waiting'] = null;
    if (held && fresh) {
        if (answer.waiting_on.length) waiting = { total: answer.waiting_on.length, gates: listed(answer.waiting_on) };
    } else if (openedWait) {
        waiting = { total: openedWait.total, gates: listed(openedWait.gates) };
    }

    const readsOwnGate = openedGate && !task.canceled_at;
    return {
        gate, waiting,
        checking: readsOwnGate && answer === undefined && !failedUnread,
        unread: readsOwnGate && failedUnread,
        outOfDate: (answer !== undefined && query.isError) || (failedUnread && waiting !== null),
        retrying: query.isFetching,
        retry: () => void query.refetch(),
    };
};
