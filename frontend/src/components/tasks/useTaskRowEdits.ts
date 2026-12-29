import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import { teamService } from '../../services/teamService';
import { canTransition } from '../../features/taskTransitions';
import { getApiErrorMessage } from '../../utils/apiError';
import { useToast } from '../feedback/toast';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import type { Task, TaskStatus } from '../../types/task';
import type { TeamMember } from '../../types/team';
import type { TaskRowAssigneeOption } from './TaskRow';

type RowTarget = { id: number; title: string; status: TaskStatus; version: number };

/** The picker options for an iteration's team: the same people and agents, with their kind, on every surface. */
export const assigneeOptionsFrom = (members: TeamMember[]): TaskRowAssigneeOption[] => members.map(member => ({
    id: member.id,
    name: member.name,
    kind: member.profile?.profile_kind,
    profileId: member.profile_id ?? member.profile?.id ?? null,
    agentConnected: member.profile?.agent_connected,
}));

/** The people and agents a task in this iteration can be given to; empty without an iteration. */
export const useAssigneeOptions = (iterationId: number | null) => {
    // feedback-policy: query loading,error,retry,empty - the list shows the load failure with a retry; the picker keeps only Unassigned and the current assignee until it loads.
    const { data = [], error, refetch } = useQuery({
        queryKey: ['team', iterationId],
        queryFn: () => teamService.getByIteration(iterationId as number),
        enabled: iterationId !== null,
    });
    const options = assigneeOptionsFrom(data);
    return { options, error, refetch };
};

/** Inline writes for a task row: a status move and a new assignee, each reversible from the toast. */
export const useTaskRowEdits = () => {
    const queryClient = useQueryClient();
    const { t } = useTranslation();
    const toast = useToast();
    const refresh = () => Promise.all([
        queryClient.invalidateQueries({ queryKey: ['tasks'] }),
        queryClient.invalidateQueries({ queryKey: ['workload'] }),
        queryClient.invalidateQueries({ queryKey: ['gantt'] }),
        queryClient.invalidateQueries({ queryKey: ['human-my-work'] }),
    ]);

    // feedback-policy: mutation pending,toast - one write at a time; the global listener announces the result, this hook the failure.
    const statusMutation = useMutation({
        mutationFn: ({ task, status }: { task: RowTarget; status: TaskStatus }) => taskService.changeStatus(task.id, status, undefined, task.version),
        meta: {
            success: (data) => t('feedback.statusChanged', { name: (data as { task: Task }).task.title, status: t(`statuses.${(data as { task: Task }).task.status}`) }),
            undo: (data, variables) => {
                const changed = (data as { task: Task }).task;
                const { task } = variables as { task: RowTarget };
                if (!canTransition(changed.status, task.status)) return null;
                return { run: () => taskService.changeStatus(changed.id, task.status, t('feedback.undoReason'), changed.version) };
            },
        } satisfies MutationFeedbackMeta,
        onSuccess: () => refresh(),
        // The row has no place for a sentence, so a refusal is said in a toast that stays until it is closed.
        onError: (error: unknown) => toast.error(getApiErrorMessage(error, t('statusChange.updateFailed'))),
    });

    // feedback-policy: mutation pending,toast - one write at a time; the global listener announces the result, this hook the failure.
    const assignMutation = useMutation({
        mutationFn: ({ task, assigneeId }: { task: RowTarget; assigneeId: number | null }) => taskService.update(task.id, { assignee_id: assigneeId, expected_version: task.version }),
        meta: { success: (data) => t('feedback.saved', { kind: t('feedback.kinds.task'), name: (data as Task).title }) } satisfies MutationFeedbackMeta,
        onSuccess: () => refresh(),
        onError: (error: unknown) => toast.error(getApiErrorMessage(error, t('taskReassign.reassignFailed'))),
    });

    const pending = statusMutation.isPending || assignMutation.isPending;
    return {
        changeStatus: (task: RowTarget, status: TaskStatus) => { if (!pending) statusMutation.mutate({ task, status }); },
        assign: (task: RowTarget, assigneeId: number | null) => { if (!pending) assignMutation.mutate({ task, assigneeId }); },
        pending,
    };
};
