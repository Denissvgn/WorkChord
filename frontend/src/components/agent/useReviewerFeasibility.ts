import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import type {
    AgentActorRosterItem, AgentCapabilities, AgentRoutingCandidate, ReviewerFeasibility,
    ReviewerFeasibilityRequest, TaskRoutingAssessment,
} from '../../types/agent';
import type { Task } from '../../types/task';
import { protectedQueryRetry } from '../../utils/protectedQueries';

interface Proposal {
    task: Task;
    execution: boolean;
    capabilities?: AgentCapabilities;
    roster: AgentActorRosterItem[];
    assessment?: TaskRoutingAssessment | null;
    onChange: () => void;
}

const bindingsFor = (roster: AgentActorRosterItem[], mode: 'execution' | 'verification') =>
    roster.flatMap(actor => actor.profile_id && actor.profile?.assignment_modes.includes(mode)
        ? actor.eligible_model_bindings.map(binding => ({ actor, binding }))
        : []);

const signature = (result: ReviewerFeasibility) => JSON.stringify([
    result.task_id, result.task_version, result.assessment_id, result.executor_actor_id, result.executor_binding_id,
    result.reviewer_actor_id, result.reviewer_profile_id, result.reviewer_binding_id, result.different_publisher_required,
    Object.entries(result.revisions).sort(), Object.entries(result.required_skill_levels).sort(),
    Object.entries(result.observed_skill_levels).sort(),
]);

/** This comparison never substitutes for an execution preview or the eventual artifact review. */
export const useReviewerFeasibility = ({ task, execution, capabilities, roster, assessment, onChange }: Proposal) => {
    const [selection, setSelection] = useState<{ task: number; worker?: number; reviewer?: number }>();
    const selected = selection?.task === task.id ? selection : undefined;
    const available = capabilities?.features.includes('reviewer-feasibility-v1') === true;
    const canRead = capabilities?.actor.role === 'pm' && capabilities.scopes.includes('planning:read');
    const released = task.status === 'active' && !!task.retained_work && !task.agent_working && !task.claimed_by;
    const designated = task.brief?.routing?.reviewer?.profile_id;
    const required = execution && (task.status === 'planned' || released)
        && (!!designated || assessment?.review_mode === 'independent' || assessment?.review_mode === 'specialist-independent'
            || (available && assessment?.review_mode !== 'none'));
    const workers = bindingsFor(roster, 'execution');
    const reviewers = bindingsFor(roster, 'verification');
    const worker = workers.find(row => row.binding.id === selected?.worker);
    const reviewer = reviewers.find(row => row.binding.id === selected?.reviewer);
    const request: ReviewerFeasibilityRequest | null = required && available && canRead && worker && reviewer?.actor.profile_id
        ? {
            expected_task_version: task.version,
            executor_actor_id: worker.actor.id,
            executor_binding_id: worker.binding.id,
            reviewer_profile_id: reviewer.actor.profile_id,
            reviewer_binding_id: reviewer.binding.id,
            assessment_id: assessment?.id,
        } : null;
    // Keep this read under the protected assessment root so locking the key also discards its evidence.
    // feedback-policy: query loading,error,retry,empty
    const query = useQuery({
        queryKey: ['routing-assessment', task.id, task.version, 'reviewer-feasibility', capabilities?.actor.id, request,
            worker?.binding.revision, worker?.actor.profile_revision, reviewer?.binding.revision, reviewer?.actor.profile_revision],
        queryFn: ({ signal }) => agentService.getReviewerFeasibility(task.id, request!, signal),
        enabled: !!request,
        retry: protectedQueryRetry,
        staleTime: 0,
        refetchOnWindowFocus: true,
    });
    const result = request && query.isSuccess && !query.isFetching ? query.data : undefined;
    const eligible = result?.status === 'eligible' && !!assessment && !!request && !result.blocker_codes.length
        && result.task_id === task.id && result.task_version === task.version && result.assessment_id === assessment.id
        && result.executor_actor_id === request.executor_actor_id && result.executor_binding_id === request.executor_binding_id
        && result.reviewer_actor_id === reviewer?.actor.id && result.reviewer_profile_id === request.reviewer_profile_id
        && result.reviewer_binding_id === request.reviewer_binding_id;
    const proof = eligible ? signature(result) : null;
    const matches = (candidate: AgentRoutingCandidate) => !required || (eligible && candidate.actor_id === request?.executor_actor_id
        && candidate.model_binding_id === request?.executor_binding_id);

    return {
        required, available, canRead, released, workers, reviewers, worker, reviewer, request, query, result, proof, matches,
        ready: !required || eligible,
        select: (key: 'worker' | 'reviewer', id: number) => {
            setSelection({ ...selected, task: task.id, [key]: id });
            onChange();
        },
        revalidate: async (prior: string | null, candidate?: AgentRoutingCandidate) => {
            if (!required) return prior === null;
            if (!request || !proof || prior !== proof || (candidate && !matches(candidate))) return false;
            const current = await agentService.getTaskRoutingAssessment(task.id);
            if (current.state !== 'current' || current.current_task_version !== task.version
                || !current.assessment?.is_current || current.assessment.id !== request.assessment_id) return false;
            const fresh = await query.refetch({ throwOnError: true });
            return fresh.data?.status === 'eligible' && !fresh.data.blocker_codes.length && proof === signature(fresh.data);
        },
    };
};
