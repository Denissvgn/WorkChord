import type { TeamMemberAssignmentMode } from '../../types/team';

/**
 * The assignment modes a profile linked to an agent of each role holds, so that routing accepts it for the work
 * that agent can be given. Routing gives a PM agent execution, rework and recovery work as it does a worker, and
 * all of those need the execution mode, so a PM profile holds execution next to ownership. Verification reaches
 * only the reviewer profile named for a task, so no role but the verifier implies it. The backend routing policy
 * keeps the same mapping; both are checked against config/role-profile-assignment-modes.json.
 */
export const ASSIGNMENT_MODES_FOR_ROLE: Readonly<Record<string, readonly TeamMemberAssignmentMode[]>> = {
    pm: ['ownership', 'execution'],
    worker: ['execution'],
    verifier: ['verification'],
};
