import { describe, expect, it } from 'vitest';
import { connectIssue, STEP_INDEX } from './connectAgent';

describe('connectIssue', () => {
    it('treats a real topology revision change as The team changed at the review step', () => {
        expect(connectIssue('agent_team_topology_revision_conflict')).toEqual({
            step: STEP_INDEX.review, reason: 'teamChanged', code: 'agent_team_topology_revision_conflict',
        });
    });

    it('never reports a draft for another topology as a team change', () => {
        expect(connectIssue('agent_team_topology_identity_mismatch').reason).not.toBe('teamChanged');
    });
});
