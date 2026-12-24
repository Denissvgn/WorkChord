import { useQuery } from '@tanstack/react-query';
import { teamService } from '../../services/teamService';
import { taskService } from '../../services/taskService';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { agentRowValues, assigneeKind, useAgentRowFacts } from './useAgentRowFacts';
import { assigneeOptionsFrom } from './useTaskRowEdits';
import { useTaskDeliveryFacts } from './useTaskDeliveryFacts';

export const useTaskAssigneeDisplay = (task: Task | GanttTask, iterationId: number | null, followDispatch = false) => {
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
    // Where submitted work stands comes from the newest read of the task itself, never from an
    // older cached detail: a label that no longer holds is dropped with the evidence behind it.
    const listed = useTaskDeliveryFacts(task, iterationId);
    const evidence = (task as Partial<Task>).delivery_evidence ?? listed.row?.delivery_evidence;
    const facts = useAgentRowFacts([{ id: task.id, status: task.status, delivery_evidence: evidence, evidencePending: listed.pending }]);
    const fresh = followDispatch && detail.isSuccess && detail.data?.id === task.id && detail.data.assignee?.id === task.assignee?.id
        && detail.data.version >= ((task as Partial<Task>).version ?? 0) ? detail.data : null;
    const displayed = fresh ? { ...fresh, assignee: task.assignee }
        : { ...detail.data, ...task, agent_working: liveAssignment ?? detail.data?.agent_working };
    const values = agentRowValues({
        ...displayed,
        delivery_evidence: fresh ? fresh.delivery_evidence : evidence,
        accepted_awaiting_merge: fresh ? fresh.accepted_awaiting_merge : task.accepted_awaiting_merge,
    }, options, facts);
    // The assignee's profile id once the team read has found the assignee's row: null for a row
    // without a profile, undefined while the read loads, after it fails, or when the row is missing.
    return { ...values, profileId: option ? option.profileId ?? null : undefined, kind };
};

