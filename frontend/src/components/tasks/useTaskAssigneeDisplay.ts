import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { teamService } from '../../services/teamService';
import { taskService } from '../../services/taskService';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { agentRowValues, assigneeKind, useAgentRowFacts } from './useAgentRowFacts';
import { assigneeOptionsFrom } from './useTaskRowEdits';
import type { ListedDelivery } from './useTaskDeliveryFacts';
import { deliveryStateOf } from '../../features/deliveryState';

/**
 * What a task panel has learned from separate reads about one row. It is kept with the row object,
 * so the same row shown again, as after the edit form, is not a new arrival and loses nothing.
 */
const PANEL_READS = new WeakMap<object, { readAt: number; newer?: Task }>();

/**
 * The assignee of one task with its status line, Reviewer and delivery state. The row's own read
 * is what the view shows; a separate read of the task only completes it, and replaces it only when
 * it is known to be newer. `listed` is given by a surface whose rows carry no review evidence.
 */
export const useTaskAssigneeDisplay = (task: Task | GanttTask, iterationId: number | null, followDispatch = false, listed?: ListedDelivery) => {
    // feedback-policy: query loading,error,retry,empty - unavailable capacity identity leaves the task's supplied name visible.
    const team = useQuery({ queryKey: ['team', iterationId], queryFn: () => teamService.getByIteration(iterationId!), enabled: iterationId !== null });
    const options = team.data ? assigneeOptionsFrom(team.data) : undefined;
    const option = options?.find(member => member.id === task.assignee?.id);
    const kind = assigneeKind(task.assignee, option);
    // Gantt rows carry no dispatch facts and pipeline cards leave the live assignment unset; the
    // task read has it. Only an open task of an agent assignee has a status line that needs it.
    const liveAssignment = (task as Partial<Task>).agent_working;
    const needsDetail = kind === 'agent' && (followDispatch || liveAssignment == null)
        && task.status !== 'resolved' && task.status !== 'closed';
    // A Gantt row or a pipeline card counts only a separate read that finished after its surface opened.
    const [mountedAt] = useState(() => Date.now());
    const openedAt = listed?.openedAt ?? mountedAt;
    // feedback-policy: query loading,error,retry,empty - a missing dispatch fact keeps the shared unknown state until the read succeeds.
    const detail = useQuery({
        queryKey: ['tasks', 'assignee-detail', task.id], queryFn: () => taskService.getById(task.id), enabled: needsDetail,
        // A read that does not count for the surface is stale to it, also when the row asks for it later.
        staleTime: followDispatch ? 30_000 : query => (query.state.dataUpdatedAt < openedAt ? 0 : 30_000),
    });
    const version = (task as Partial<Task>).version ?? 0;
    // Read on every render, so a refresh that returns the same facts still redraws the row: a claim
    // runs out by the clock.
    const readAt = detail.dataUpdatedAt;
    const read = detail.data?.id === task.id && detail.data.version >= version ? detail.data : undefined;
    let newer: Task | undefined;
    if (followDispatch) {
        let panel = PANEL_READS.get(task);
        if (!panel) PANEL_READS.set(task, panel = { readAt });
        // A claim or a review changes without a new task version. A submitted row takes only a newer
        // version, because a read already on its way can end after the row arrived. An open one also
        // takes the same version from a read that finished after the row arrived. What was taken
        // stays when a later read fails.
        if (read && read.assignee?.id === task.assignee?.id && read.version >= (panel.newer?.version ?? 0)
            && (read.version > version || (task.status !== 'resolved' && readAt > panel.readAt))) panel.newer = read;
        newer = panel.newer;
    }
    // A refresh on its way keeps the last good read of a row; a failed one ends it.
    const completing = !followDispatch && detail.isSuccess && readAt >= openedAt ? read : undefined;
    const displayed = newer ? { ...newer, assignee: task.assignee }
        : {
            ...completing, ...task, agent_working: liveAssignment ?? completing?.agent_working,
            delivery_evidence: (task as Partial<Task>).delivery_evidence ?? listed?.row?.delivery_evidence,
        };
    // The reviewer comes from the same facts as the line. A surface that reads its evidence from a
    // list names nobody without it, and reads nothing per row.
    const facts = useAgentRowFacts([{ id: task.id, status: displayed.status, delivery_evidence: displayed.delivery_evidence, evidenceOnly: Boolean(listed) }]);
    const values = agentRowValues(displayed, options, facts);
    // The assignee's profile id once the team read has found the assignee's row: null for a row
    // without a profile, undefined while the read loads, after it fails, or when the row is missing.
    // `delivery` comes from the same read as the status line, so a chip beside the line agrees with it.
    return { ...values, delivery: deliveryStateOf(displayed), profileId: option ? option.profileId ?? null : undefined, kind };
};

