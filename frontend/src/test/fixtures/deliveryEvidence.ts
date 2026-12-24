import type { TaskDeliveryEvidence } from '../../types/task';

type ReviewState = TaskDeliveryEvidence['review']['state'];

/** Review and delivery evidence of work a run submitted, with nothing known beyond the named review state. */
export const deliveryEvidence = (
    state: ReviewState,
    { review, ...overrides }: Partial<Omit<TaskDeliveryEvidence, 'review'>> & { review?: Partial<TaskDeliveryEvidence['review']> } = {},
): TaskDeliveryEvidence => ({
    artifact_revision: 1,
    submission: { actor_id: 1, run_id: 41 },
    checks: { state: 'unknown' },
    merge: { state: 'unknown' },
    deployment: { state: 'unknown' },
    next_owner: state === 'assigned' ? 'reviewer' : 'pm',
    ...overrides,
    review: { state, ...(state === 'assigned' ? { assignment_id: 71, actor_id: 8, reviewer_name: 'Morgan' } : {}), ...review },
});
