import type { Task, TaskStatus } from '../types/task';
import { deliveryStateOf, DELIVERY_STATE_LABEL_KEY, hasLiveClaim } from './deliveryState';
import type { DeliveryFacts, DeliveryState } from './deliveryState';
import { isEndedState, stateOf } from '../utils/taskState';

/**
 * Where an agent's work on a task stands, as one line under the agent's name. `unknown` is the
 * neutral line while the reads that say whether the agent is connected are loading or failed.
 */
export type AgentDispatchState = 'noAgentConnected' | 'notSentYet' | 'queued' | 'working' | 'claimExpired' | 'submitted' | 'waitingForReview'
    | 'inReview' | 'acceptedAwaitingMerge' | 'acceptedAwaitingClosure' | 'retained' | 'estimateCurrent' | 'estimateStale' | 'estimateMissing' | 'unknown';

export interface AgentDispatchFacts {
    status: TaskStatus;
    retained?: boolean;
    estimateState?: NonNullable<Task['retained_work']>['estimate_state'];
    /** A live execution assignment, queued or begun, holds the task (`Task.agent_working`); null or undefined when not loaded. */
    liveAssignment?: boolean | null;
    /** An agent began a run and holds the task's claim (`Task.claimed_by`). */
    runBegun: boolean;
    /** That claim ran out, so the run is not known to be going on. */
    claimExpired?: boolean;
    /** Where submitted work stands, from `deliveryStateOf`. */
    delivery?: DeliveryState | null;
    /** An enabled agent is bound to the assignee's profile (`profile.agent_connected`); undefined while that is not known. */
    agentConnected?: boolean;
}

/**
 * The dispatch state of a task given to an agent, from fields the task and team APIs return.
 * A submitted task names the same state as its chip, a begun run is working while its claim is
 * live, and an assignment not yet begun is queued. Without a live assignment, a connected agent has not been sent the task yet and an
 * agent with nothing bound has no agent connected. When either fact is not known yet, the state
 * is `unknown`, so the line never claims what the data does not show. Null for closed work.
 */
export const agentDispatchState = ({ status, liveAssignment, runBegun, claimExpired, delivery, agentConnected, retained, estimateState }: AgentDispatchFacts): AgentDispatchState | null => {
    if (status === 'closed') return null;
    if (status === 'resolved') {
        if (delivery === 'awaitingReview') return 'waitingForReview';
        return delivery === 'inReview' || delivery === 'acceptedAwaitingMerge' || delivery === 'acceptedAwaitingClosure' ? delivery : 'submitted';
    }
    if (runBegun) return claimExpired ? 'claimExpired' : 'working';
    if (liveAssignment) return 'queued';
    if (status === 'active' && retained) {
        if (estimateState === 'review_required') return 'estimateStale';
        if (estimateState === 'current') return 'estimateCurrent';
        if (estimateState === 'never_reviewed') return 'estimateMissing';
        return 'retained';
    }
    if (liveAssignment !== false || agentConnected === undefined) return 'unknown';
    return agentConnected ? 'notSentYet' : 'noAgentConnected';
};

/** The dispatch facts a loaded task carries; whether the agent is connected comes from the team read. */
export const taskAgentDispatchState = (task: DeliveryFacts, agentConnected: boolean | undefined): AgentDispatchState | null =>
    // Canceled and superseded work keeps the status it had; no agent stands anywhere on it any more.
    isEndedState(stateOf(task)) ? null : agentDispatchState({
    status: task.status,
    liveAssignment: task.agent_working,
    retained: Boolean(task.retained_work),
    estimateState: task.retained_work?.estimate_state,
    runBegun: Boolean(task.claimed_by),
    claimExpired: Boolean(task.claimed_by) && !hasLiveClaim(task),
    delivery: deliveryStateOf(task),
    agentConnected,
});

/** Translation keys for each state, shared by every surface that shows the line. */
export const AGENT_DISPATCH_LABEL_KEY: Record<AgentDispatchState, string> = {
    noAgentConnected: 'agentDispatch.noAgentConnected',
    notSentYet: 'agentDispatch.notSentYet',
    queued: 'agentDispatch.queued',
    working: 'agentDispatch.working',
    claimExpired: 'agentDispatch.claimExpired',
    submitted: DELIVERY_STATE_LABEL_KEY.implemented,
    waitingForReview: DELIVERY_STATE_LABEL_KEY.awaitingReview,
    inReview: DELIVERY_STATE_LABEL_KEY.inReview,
    acceptedAwaitingMerge: DELIVERY_STATE_LABEL_KEY.acceptedAwaitingMerge,
    acceptedAwaitingClosure: DELIVERY_STATE_LABEL_KEY.acceptedAwaitingClosure,
    unknown: 'agentDispatch.unknown',
    retained: 'agentDispatch.retained',
    estimateCurrent: 'agentDispatch.estimateCurrent',
    estimateStale: 'agentDispatch.estimateStale',
    estimateMissing: 'agentDispatch.estimateMissing',
};
