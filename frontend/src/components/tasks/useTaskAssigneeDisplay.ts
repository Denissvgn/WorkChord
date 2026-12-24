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
 * The assignee of one task with its status line, Reviewer and delivery state. The row's own read
 * is what the view shows; a separate read of the task only completes it, and replaces it only when
 * it is known to be newer. `listed` is what the iteration list says about a row without evidence.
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
    // feedback-policy: query loading,error,retry,empty - a missing dispatch fact keeps the shared unknown state until the read succeeds.
    const detail = useQuery({ queryKey: ['tasks', 'assignee-detail', task.id], queryFn: () => taskService.getById(task.id), enabled: needsDetail, staleTime: 30_000 });
    // A claim or a review changes without a new task version, so a cached read of the same version
    // may be older than the row. It counts as newer only when it finished after the row arrived.
    const [arrived, setArrived] = useState(() => ({ task, readAt: detail.dataUpdatedAt }));
    if (followDispatch && arrived.task !== task) setArrived({ task, readAt: detail.dataUpdatedAt });
    const version = (task as Partial<Task>).version ?? 0;
    // Only a read this task still asks for, and never one of an older version.
    const separate = needsDetail && detail.data?.id === task.id && detail.data.version >= version ? detail.data : undefined;
    const fresh = followDispatch && separate && detail.isSuccess && separate.assignee?.id === task.assignee?.id
        && (separate.version > version || detail.dataUpdatedAt > arrived.readAt) ? separate : null;
    const evidence = (task as Partial<Task>).delivery_evidence ?? listed?.row?.delivery_evidence;
    const facts = useAgentRowFacts([{ id: task.id, status: task.status, delivery_evidence: evidence, evidencePending: listed?.pending }]);
    const displayed = fresh ? { ...fresh, assignee: task.assignee }
        : {
            ...separate, ...task, agent_working: liveAssignment ?? separate?.agent_working,
            delivery_evidence: evidence, accepted_awaiting_merge: listed?.row?.accepted_awaiting_merge ?? task.accepted_awaiting_merge,
        };
    const values = agentRowValues(displayed, options, facts);
    // The assignee's profile id once the team read has found the assignee's row: null for a row
    // without a profile, undefined while the read loads, after it fails, or when the row is missing.
    // `delivery` comes from the same read as the status line, so a chip beside the line agrees with it.
    return { ...values, delivery: deliveryStateOf(displayed), profileId: option ? option.profileId ?? null : undefined, kind };
};

