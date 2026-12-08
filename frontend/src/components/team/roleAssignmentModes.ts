import type { TeamMemberAssignmentMode } from '../../types/team';

/**
 * The assignment modes a profile linked to an agent of each role holds, so that routing accepts it for the work
 * that agent can be given. Execution, rework and recovery work need the execution mode and reach only a worker:
 * routing never gives a PM agent that work, so a PM profile holds the ownership mode alone. Verification reaches
 * only the reviewer profile named for a task, so no role but the verifier implies it. The backend routing policy
 * keeps the same mapping; both are checked against config/role-profile-assignment-modes.json.
 */
export const ASSIGNMENT_MODES_FOR_ROLE: Readonly<Record<string, readonly TeamMemberAssignmentMode[]>> = {
    pm: ['ownership'],
    worker: ['execution'],
    verifier: ['verification'],
};
