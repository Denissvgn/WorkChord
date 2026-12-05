import { describe, expect, it } from 'vitest';
import type {
    AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamRuntimeIdentityStatus, AgentTeamStatus,
} from '../../types/agent';
import { STEP_INDEX, connectIssue, connectivityCheck, isConnected, isLoopbackAddress, memberConnection, recoveryMembers, waitingMembers } from './connectAgent';

const spec = (key: string): AgentTeamMemberSpec => ({
    actor_key: key, actor_name: `workchord-${key}`, display_name: key, role: 'worker', scope_preset: 'worker-v1', profile_key: 'worker-profile',
    skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) },
    assignment_modes: ['execution'], model_binding_keys: ['model'], default_model_binding_key: 'model',
    runtime_ref: `runtime://codex/${key}`, credential_ref: `sink/${key}`,
});

const identity = (overrides: Partial<AgentTeamRuntimeIdentityStatus>): AgentTeamRuntimeIdentityStatus => ({
    state: 'current', expected_instance_id: 'rti-1', acknowledged_instance_id: 'rti-1', previous_instance_id: null,
    changed_at: null, refused_instance_id: null, refused_at: null, ...overrides,
});

const member = (overrides: Partial<AgentTeamMemberStatus> = {}): AgentTeamMemberStatus => ({
    actor_key: 'w1', actor_id: 9, actor_name: 'workchord-w1', display_name: 'w1', role: 'worker',
    desired: true, configured: true, lifecycle_state: 'runtime_ready', enabled: true, profile_key: 'worker-profile', profile_revision: null,
    binding_revisions: {}, skill_package: spec('w1').skill_package, package_acknowledged: true, acknowledgement_state: 'current',
    runtime_identity: identity({}),
    credential_delivery_state: 'delivered', connection_state: 'observed', last_seen_at: '2026-12-03T10:00:00Z', queued_assignments: 0,
    accepted_assignments: 0, running_runs: 0, runtime_ready: true, availability: 'availability_unknown', blocker_codes: [], handoff: null,
    ...overrides,
});

const waiting = { package_acknowledged: false, acknowledgement_state: 'missing', connection_state: 'unobserved', lifecycle_state: 'credential_delivered', enabled: false, runtime_identity: identity({ state: 'unknown', acknowledged_instance_id: null }) } as const;

describe('memberConnection', () => {
    it.each([
        ['unknown', undefined, 'check', false],
        ['not_configured', member({ configured: false, actor_id: null }), 'connect', false],
        ['delivery_unconfirmed', member({ ...waiting, lifecycle_state: 'disabled', enabled: false, credential_delivery_state: 'uncertain' }), 'advanced', false],
        ['delivery_unconfirmed', member({ ...waiting, lifecycle_state: 'onboarding', credential_delivery_state: 'uncertain' }), 'advanced', false],
        ['delivery_unconfirmed', member({ ...waiting, lifecycle_state: 'configured', credential_delivery_state: 'pending' }), 'advanced', false],
        ['delivery_unconfirmed', member({ credential_delivery_state: 'uncertain', runtime_identity: identity({ refused_instance_id: 'rti-x' }) }), 'advanced', false],
        ['awaiting_acknowledgement', member({ ...waiting, credential_delivery_state: 'not_required' }), 'resume', true],
        ['disabled', member({ lifecycle_state: 'disabled', enabled: false }), 'advanced', false],
        ['disabled', member({ enabled: false }), 'advanced', false],
        ['identity_refused', member({ runtime_identity: identity({ refused_instance_id: 'rti-x', refused_at: '2026-12-01T00:00:00Z' }) }), 'resume', true],
        ['awaiting_acknowledgement', member(waiting), 'resume', true],
        ['acknowledgement_stale', member({ acknowledgement_state: 'stale' }), 'resume', true],
        ['identity_stale', member({ acknowledgement_state: 'stale', runtime_identity: identity({ state: 'stale', acknowledged_instance_id: 'rti-0' }) }), 'resume', true],
        ['awaiting_observation', member({ connection_state: 'unobserved', last_seen_at: null }), 'check', true],
        ['observation_stale', member({ connection_state: 'stale' }), 'check', true],
        ['connected', member(), 'none', false],
    ] as const)('reads %s with its next action', (state, status, action, resumable) => {
        expect(memberConnection(status)).toMatchObject({ state, action, resumable });
        expect(isConnected(status)).toBe(state === 'connected');
    });

    it('does not call a member waiting for its first acknowledgement disabled, though its agent is not enabled yet', () => {
        expect(memberConnection(member({ ...waiting, enabled: false })).state).toBe('awaiting_acknowledgement');
    });

    it('never calls a member connected on an acknowledgement for another package, whatever the observation', () => {
        expect(memberConnection(member({ package_acknowledged: false, acknowledgement_state: 'stale' })).state).toBe('acknowledgement_stale');
        expect(memberConnection(member({ package_acknowledged: false, acknowledgement_state: undefined })).state).toBe('awaiting_acknowledgement');
    });

    it('takes observation age from the server, which applies the topology freshness limit', () => {
        // A runtime seen ten minutes ago that the server judges stale under a five-minute limit is not connected.
        const tenMinutesAgo = new Date(Date.now() - 10 * 60 * 1000).toISOString();
        expect(memberConnection(member({ last_seen_at: tenMinutesAgo, connection_state: 'stale' })).state).toBe('observation_stale');
    });

    it('names a changed, stale or refused runtime identity as its own condition', () => {
        expect(memberConnection(member()).identity).toBeNull();
        expect(memberConnection(member({ runtime_identity: identity({ state: 'changed', previous_instance_id: 'rti-0', changed_at: '2026-12-01T00:00:00Z' }) })))
            .toMatchObject({ state: 'connected', identity: 'changed' });
        expect(memberConnection(member({ acknowledgement_state: 'stale', runtime_identity: identity({ state: 'stale', acknowledged_instance_id: 'rti-0' }) })).identity).toBe('stale');
        // A refused runtime used this member's key, so its recent observation does not make the member connected.
        expect(memberConnection(member({ runtime_identity: identity({ refused_instance_id: 'rti-x', refused_at: '2026-12-01T00:00:00Z' }) })))
            .toMatchObject({ state: 'identity_refused', action: 'resume', resumable: true, identity: 'refused' });
        expect(memberConnection(member({ configured: false, runtime_identity: identity({ refused_instance_id: 'rti-x' }) })).identity).toBeNull();
    });
});

describe('waitingMembers', () => {
    const manifest = { controller: spec('pm'), workers: [spec('w1'), spec('w2'), spec('w3'), spec('w4')], verifiers: [spec('v1')] } as unknown as AgentTeamMaster;
    const status = (members: AgentTeamMemberStatus[]) => ({ members } as unknown as AgentTeamStatus);

    it('offers every member whose connection can be resumed, including a current acknowledgement with stale or absent evidence', () => {
        const result = waitingMembers(manifest, status([
            member({ actor_key: 'pm', configured: false }),
            member({ actor_key: 'w1', ...waiting }),
            member({ actor_key: 'w2', connection_state: 'stale' }),
            member({ actor_key: 'w3', connection_state: 'unobserved' }),
            member({ actor_key: 'w4' }),
            member({ actor_key: 'v1', lifecycle_state: 'disabled' }),
        ]));
        expect(result.map(entry => entry.member.actor_key)).toEqual(['w1', 'w2', 'w3']);
    });

    it('offers nothing without a topology', () => {
        expect(waitingMembers(null, status([member(waiting)]))).toEqual([]);
    });

    it('leaves out a member whose key delivery was not confirmed, which recovery lists instead, and lists neither for a member only disabled', () => {
        const members = status([
            member({ actor_key: 'w1', ...waiting }),
            member({ actor_key: 'w2', ...waiting, credential_delivery_state: 'uncertain' }),
            member({ actor_key: 'w3', ...waiting, lifecycle_state: 'disabled', credential_delivery_state: 'uncertain' }),
            member({ actor_key: 'v1', lifecycle_state: 'disabled', enabled: false }),
        ]);
        expect(waitingMembers(manifest, members).map(entry => entry.member.actor_key)).toEqual(['w1']);
        expect(recoveryMembers(manifest, members).map(entry => entry.member.actor_key)).toEqual(['w2', 'w3']);
        expect(recoveryMembers(null, members)).toEqual([]);
    });
});

describe('connectIssue', () => {
    it('matches credential blocker codes exactly', () => {
        expect(connectIssue('credential_delivery_uncertain').reason).toBe('otherDeliveryUnconfirmed');
        expect(connectIssue('credential_sink_unavailable').reason).toBe('sink');
        expect(connectIssue('agent_team_credential_sink_unavailable').reason).toBe('sink');
        expect(connectIssue('credential_sink_reference_mismatch').reason).toBe('sink');
        expect(connectIssue('agent_team_ack_credential_state_invalid').reason).not.toBe('sink');
    });

    it('treats a real topology revision change as The team changed at the review step', () => {
        expect(connectIssue('agent_team_topology_revision_conflict')).toEqual({
            step: STEP_INDEX.review, reason: 'teamChanged', code: 'agent_team_topology_revision_conflict',
        });
    });

    it('never reports a draft for another topology as a team change', () => {
        expect(connectIssue('agent_team_topology_identity_mismatch').reason).not.toBe('teamChanged');
    });
});

describe('isLoopbackAddress', () => {
    it('recognizes addresses that only reach the machine that uses them', () => {
        for (const address of ['http://localhost:8480', 'http://127.0.0.1:8480/', 'http://127.1.2.3', 'http://[::1]:8480', 'http://0.0.0.0:8000', 'http://workchord.localhost']) {
            expect(isLoopbackAddress(address), address).toBe(true);
        }
    });

    it('treats a named host or a network address as usable from other machines', () => {
        for (const address of ['https://workchord.example', 'http://192.168.1.20:8480', 'http://127.example.com', 'http://localhost.example.com', 'not a url']) {
            expect(isLoopbackAddress(address), address).toBe(false);
        }
    });
});

describe('connectivityCheck', () => {
    it('reads the keyless health endpoint of the same address the configuration uses', () => {
        expect(connectivityCheck('https://workchord.example/')).toBe("curl -fsS 'https://workchord.example/health'");
        expect(connectivityCheck('http://127.0.0.1:8480')).not.toMatch(/AGENT_API_KEY|Authorization/);
    });
});
