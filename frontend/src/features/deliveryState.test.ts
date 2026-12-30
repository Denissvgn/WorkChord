import { describe, expect, it } from 'vitest';
import { deliveryEvidence } from '../test/fixtures/deliveryEvidence';
import { taskStateChip } from '../components/tasks/taskStateChip';
import type { Task } from '../types/task';
import { deliveryStateOf } from './deliveryState';
import type { DeliveryFacts } from './deliveryState';
import { taskAgentDispatchState } from './agentDispatch';
import { waitingStep, mayWaitForAgent } from './agentTeamSetup/waitingWork';

const NOW = Date.parse('2026-11-20T12:00:00Z');
const LATER = '2026-11-20T13:00:00Z';
const EARLIER = '2026-11-20T11:00:00Z';
const retained = { run_id: 12, kind: 'local_commit' as const };

/** A runtime that reports its names, and one that reports nothing beyond the ids WorkChord assigned. */
const RUNTIMES = [
    { label: 'with runtime and client metadata', claimed_by: { id: 4, name: 'runtime', display_name: 'Runtime connection' },
        assigned: deliveryEvidence('assigned'), unassigned: deliveryEvidence('unassigned') },
    { label: 'with runtime and client metadata missing', claimed_by: { id: 5 } as Task['claimed_by'],
        assigned: deliveryEvidence('assigned', { submission: { actor_id: 0, run_id: 41 }, review: { reviewer_name: undefined, actor_id: undefined } }),
        unassigned: deliveryEvidence('unassigned', { submission: { actor_id: 0, run_id: 41 } }) },
];

describe.each(RUNTIMES)('deliveryStateOf $label', ({ claimed_by, assigned, unassigned }) => {
    it.each<[string, DeliveryFacts, string | null]>([
        ['idle retained work', { status: 'active', retained_work: retained }, 'savedPendingDelivery'],
        ['retained work whose claim ran out', { status: 'active', retained_work: retained, claimed_by, claim_expires_at: EARLIER }, null],
        ['retained work with a queued assignment', { status: 'active', retained_work: retained, agent_working: true }, null],
        ['a live claim', { status: 'active', claimed_by, claim_expires_at: LATER }, 'working'],
        ['a live claim over retained work', { status: 'active', retained_work: retained, claimed_by }, 'working'],
        ['an active task with nothing recorded', { status: 'active' }, null],
        ['a submission with no assignment', { status: 'resolved', delivery_evidence: unassigned }, 'awaitingReview'],
        ['a valid verifier assignment', { status: 'resolved', delivery_evidence: assigned }, 'inReview'],
        ['a stale assignment', { status: 'resolved', delivery_evidence: deliveryEvidence('stale') }, 'awaitingReview'],
        ['a current pass', { status: 'resolved', delivery_evidence: deliveryEvidence('approved') }, 'acceptedAwaitingMerge'],
        ['a held flag whose review was canceled', { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: unassigned }, 'awaitingReview'],
        ['a held flag whose review went stale', { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('stale') }, 'awaitingReview'],
        ['a held flag over a stale review of work with no submitted run', { status: 'resolved', accepted_awaiting_merge: true,
            delivery_evidence: deliveryEvidence('stale', { submission: null }) }, 'implemented'],
        ['a held flag over a missing review of work with no submitted run', { status: 'resolved', accepted_awaiting_merge: true,
            delivery_evidence: deliveryEvidence('unassigned', { submission: null }) }, 'implemented'],
        ['an assignment on a pull request submitted without a commit', { status: 'resolved', delivery_evidence: deliveryEvidence('assigned',
            { submission: { actor_id: 1, run_id: 41, pull_request: 'https://github.com/example/project/pull/39' } }) }, 'implemented'],
        ['a held flag over a pull request submitted without a commit', { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('approved',
            { submission: { actor_id: 1, run_id: 41, pull_request: 'https://github.com/example/project/pull/39' } }) }, 'implemented'],
        ['a valid assignment on an identified pull request', { status: 'resolved', delivery_evidence: deliveryEvidence('assigned',
            { submission: { actor_id: 1, run_id: 41, pull_request: 'https://github.com/example/project/pull/39', commit_sha: 'a'.repeat(40) } }) }, 'inReview'],
        ['a held flag alone', { status: 'resolved', accepted_awaiting_merge: true }, 'implemented'],
        ['a held flag over a review state the server calls unknown', { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('unknown') }, 'implemented'],
        ['a person\'s pass for work that no run submitted', { status: 'resolved', delivery_evidence: deliveryEvidence('approved', { submission: null, review: { approver_kind: 'person' } }) }, 'acceptedAwaitingMerge'],
        ['an agent\'s pass for work that no run submitted', { status: 'resolved', delivery_evidence: deliveryEvidence('approved', { submission: null, review: { approver_kind: 'agent', assignment_id: 71 } }) }, 'acceptedAwaitingMerge'],
        ['a current pass after the merge is verified and before the closure', { status: 'resolved', delivery_evidence: deliveryEvidence('approved', { merge: { state: 'merged' } }) }, 'acceptedAwaitingClosure'],
        ['a pass for a head the pull request moved past', { status: 'resolved', accepted_awaiting_merge: true,
            delivery_evidence: deliveryEvidence('approved', { merge: { state: 'head_changed' } }) }, 'implemented'],
        ['an assignment on a head the pull request moved past', { status: 'resolved',
            delivery_evidence: deliveryEvidence('assigned', { merge: { state: 'head_changed' } }) }, 'implemented'],
        ['no evidence at all', { status: 'resolved' }, 'implemented'],
        ['a review state the server calls unknown', { status: 'resolved', delivery_evidence: deliveryEvidence('unknown') }, 'implemented'],
        ['work a person resolved', { status: 'resolved', delivery_evidence: deliveryEvidence('assigned', { submission: null }) }, 'implemented'],
        ['a recorded acceptance', { status: 'closed', delivery_evidence: deliveryEvidence('accepted') }, 'accepted'],
        ['closure with no recorded acceptance', { status: 'closed', delivery_evidence: deliveryEvidence('unknown') }, null],
        ['closure with no evidence', { status: 'closed' }, null],
        ['canceled work under review', { status: 'resolved', displayed_state: 'canceled', delivery_evidence: assigned }, null],
        ['superseded work under review', { status: 'resolved', displayed_state: 'superseded', delivery_evidence: assigned }, null],
        ['planned work', { status: 'planned', retained_work: retained }, null],
    ])('names %s', (_, task, expected) => {
        expect(deliveryStateOf(task, NOW)).toBe(expected);
    });

    it('keeps the retained indicator on the agent line while the chip names saved work', () => {
        const task: DeliveryFacts = { status: 'active', retained_work: retained, agent_working: false };
        expect(deliveryStateOf(task, NOW)).toBe('savedPendingDelivery');
        expect(taskAgentDispatchState(task, true)).toBe('retained');
    });

    it('never reads a retained commit or an advisory approval as a review', () => {
        const advisory = { current: [{ id: 1, approver_name: 'Owner' }], waiting: [] };
        const saved = { status: 'active' as const, retained_work: retained, approvals: advisory };
        const submitted = { status: 'resolved' as const, retained_work: null, approvals: advisory, delivery_evidence: unassigned };
        expect(deliveryStateOf(saved, NOW)).toBe('savedPendingDelivery');
        expect(deliveryStateOf(submitted, NOW)).toBe('awaitingReview');
    });
});

const task = (overrides: Partial<Task>) => ({
    id: 1, status: 'resolved', dependencies: [], delivery_evidence: deliveryEvidence('assigned'),
    agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] }, ...overrides,
}) as Task;

describe('the chip priority and the facts around it', () => {
    it('keeps a blocker and a changed prerequisite above where the work stands', () => {
        expect(taskStateChip(task({ blocked_reason: 'Waiting on legal' }))).toEqual({ kind: 'blocked' });
        expect(taskStateChip(task({ prerequisite_acceptance_flags: [{ task_id: 2, title: 'Base' }] as never })))
            .toEqual({ kind: 'prerequisiteAcceptanceChanged', count: 1 });
        expect(taskStateChip(task({ status: 'planned', agent_readiness: { is_ready: false, start_ready: false, definition_ready: false, blockers: [], warnings: [], criteria: [] } })))
            .toMatchObject({ kind: 'needsDefinition' });
        expect(taskStateChip(task({ status: 'planned' }))).toEqual({ kind: 'ready' });
    });

    it.each(['unassigned', 'assigned', 'approved'] as const)('leaves a dependant waiting while the prerequisite is %s', state => {
        const prerequisite = task({ id: 2, status: 'active', delivery_evidence: deliveryEvidence(state) });
        const dependant = task({ status: 'active', dependencies: [2], delivery_evidence: undefined });
        expect(taskStateChip(dependant, new Map([[2, prerequisite]]))).toEqual({ kind: 'waits', count: 1 });
    });
});

describe('work that waits for an agent', () => {
    const verification = { id: 71, purpose: 'verification' } as never;

    it('asks for a new review assignment when the listed one is stale', () => {
        const stale = task({ delivery_evidence: deliveryEvidence('stale', { review: { assignment_id: 71 } }) });
        expect(waitingStep(stale, true, undefined, verification)).toBe('reviewRouting');
        expect(waitingStep(task({}), true, undefined, verification)).toBe('review');
    });

    it('claims no missing review for held work whose review evidence is unknown', () => {
        const receipted = task({ accepted_awaiting_merge: true, delivery_evidence: undefined });
        expect(waitingStep(receipted, true, undefined, undefined)).toBeNull();
        expect(waitingStep(task({ accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('unknown') }), true, undefined, undefined)).toBeNull();
        expect(waitingStep(task({ accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('unassigned') }), true, undefined, undefined)).toBe('reviewRouting');
    });

    it('stops waiting for an agent once a current pass is recorded', () => {
        const passed = task({ delivery_evidence: deliveryEvidence('approved') });
        expect(mayWaitForAgent(passed, true)).toBe(false);
        expect(mayWaitForAgent(task({}), true)).toBe(true);
    });
});
