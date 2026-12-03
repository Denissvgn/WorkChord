import { describe, expect, it } from 'vitest';
import type { AgentActorRosterItem, AgentModelBinding, ModelEffort } from '../../types/agent';
import type { TeamMemberProfile } from '../../types/team';
import { actorIdentityLabel, agentStatus, buildDirectory, modelName, statusKnown } from './directoryModel';

const NOW = Date.parse('2026-07-28T10:05:00Z');

const profile = (overrides: Partial<TeamMemberProfile>): TeamMemberProfile => ({
    id: 1, seed_key: null, display_name: 'Shared Agent', email: null, headline: null, summary: null, notes: null,
    automation_enabled: true, profile_kind: 'agent', assignment_modes: [], skills: [], created_at: '', updated_at: '',
    ...overrides,
});

const binding = (id: number, alias: string): AgentModelBinding => ({
    id, actor_id: id, model_catalog_id: id, is_default: true, enabled: true, tool_tags: [], data_policy_tags: [],
    revision: 1, model_catalog_key: alias, selectable: true, live_assignment_count: 0, historical_assignment_count: 0,
    run_reference_count: 0, created_at: '', updated_at: '',
    model_catalog: {
        id, key: alias, provider: 'anthropic', configured_model_alias: alias, reasoning_tier: 3, context_tier: 'large',
        modality_tags: [], cost_tier: 'medium', latency_tier: 'balanced', local_first: false, effort: 'unknown', enabled: true, revision: 1,
        last_verified_at: null, created_at: '', updated_at: '',
    },
});

const actor = (overrides: Partial<AgentActorRosterItem>): AgentActorRosterItem => ({
    id: 9, name: 'worker', display_name: 'Worker Actor', scopes: [], enabled: true, role: 'worker', profile_id: 1,
    work_policy: 'default', max_parallel_work: 1, queue_revision: 1, created_at: '', last_seen_at: '2026-07-28T10:00:00Z',
    actor_revision: 1, profile_revision: null, profile: null, eligible_model_bindings: [binding(9, 'claude-sonnet-5-5')],
    queued_assignments: 0, accepted_assignments: 0, running_runs: 0,
    ...overrides,
});

describe('team directory model', () => {
    it('keeps every actor linked to one profile, with its own role, model and connection', () => {
        const reviewer = actor({ id: 10, name: 'reviewer', display_name: 'Reviewer Actor', role: 'verifier', last_seen_at: null, eligible_model_bindings: [binding(10, 'claude-opus-5-5')] });
        // The reviewer comes first in the roster; the row still lists actors in role order.
        const rows = buildDirectory([profile({})], [reviewer, actor({})], 'loaded', NOW);

        expect(rows).toHaveLength(1);
        const [row] = rows;
        expect(row.kind).toBe('agent');
        expect(row.roles).toEqual(['worker', 'reviewer']);
        expect(row.actors.map(entry => [entry.actor.id, entry.role, entry.status.model?.model_catalog?.configured_model_alias, entry.status.connection])).toEqual([
            [9, 'worker', 'claude-sonnet-5-5', 'connected'],
            [10, 'reviewer', 'claude-opus-5-5', 'not_connected'],
        ]);
        expect(row.status).toEqual({ model: row.actors[0].status.model, connection: 'connected' });
    });

    it('keeps two actors with the same role on one profile', () => {
        const rows = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second' })], 'loaded', NOW);
        expect(rows).toHaveLength(1);
        expect(rows[0].actors.map(entry => entry.actor.id)).toEqual([9, 11]);
        expect(rows[0].roles).toEqual(['worker']);
    });

    it('lists an actor whose profile is not in the list on its own row', () => {
        const rows = buildDirectory([profile({})], [actor({}), actor({ id: 12, display_name: 'Elsewhere', profile_id: 99 })], 'loaded', NOW);
        expect(rows.map(row => [row.key, row.actors.map(entry => entry.actor.id)])).toEqual([
            ['actor-12', [12]],
            ['profile-1', [9]],
        ]);
    });

    it('says Unknown for an agent when the roster cannot be read', () => {
        const [row] = buildDirectory([profile({ assignment_modes: ['execution'] })], [], 'unavailable', NOW);
        expect(row.actors).toEqual([]);
        expect(row.status).toEqual({ model: undefined, connection: 'unknown' });
        expect(row.roles).toEqual(['worker']);
    });

    it('says Unknown for every actor and row when cached roster data is passed but the roster is not loaded', () => {
        const reviewer = actor({ id: 10, name: 'reviewer', role: 'verifier', eligible_model_bindings: [binding(10, 'claude-opus-5-5')] });
        const roster = [actor({}), reviewer, actor({ id: 12, display_name: 'Elsewhere', profile_id: 99 })];
        for (const state of ['unavailable', 'loading'] as const) {
            const rows = buildDirectory([profile({})], roster, state, NOW);
            expect(rows.map(row => row.actors.length)).toEqual([1, 2]);
            for (const row of rows) {
                expect(row.rosterState).toBe(state);
                expect(row.status).toEqual({ model: undefined, connection: 'unknown' });
                expect(statusKnown(row.status)).toBe(false);
                for (const entry of row.actors) expect(entry.status).toEqual({ model: undefined, connection: 'unknown' });
            }
        }
    });

    it('reads the model and connection only through agentStatus', () => {
        expect(agentStatus([actor({})], 'loaded', NOW).connection).toBe('connected');
        expect(agentStatus([actor({})], 'unavailable', NOW)).toEqual({ model: undefined, connection: 'unknown' });
        expect(agentStatus([], 'loaded', NOW)).toEqual({ model: null, connection: 'not_connected' });
    });

    it('names two catalog entries for one runtime model by their recorded effort, in the label the caller gives', () => {
        const withEffort = (effort: ModelEffort) => {
            const base = binding(5, 'shared-runtime');
            return { ...base, model_catalog: { ...base.model_catalog!, effort } };
        };
        const label = (effort: ModelEffort) => ({ high: 'Высокое', xhigh: 'Очень высокое' } as Record<string, string>)[effort] ?? effort;
        expect(modelName(withEffort('high'), label)).toBe('shared-runtime (Высокое)');
        expect(modelName(withEffort('xhigh'), label)).toBe('shared-runtime (Очень высокое)');
        expect(modelName(withEffort('unknown'), label)).toBe('shared-runtime');
    });
});

describe('actorIdentityLabel', () => {
    it('joins display name, stable actor name, role, runtime and model, skipping what is missing', () => {
        expect(actorIdentityLabel({ displayName: 'Backend Agent', actorName: 'backend-2', role: 'Worker', runtime: 'Codex', model: 'gpt-5' }))
            .toBe('Backend Agent (backend-2) · Worker · Codex · gpt-5');
        expect(actorIdentityLabel({ displayName: 'Backend Agent', actorName: 'backend-2' })).toBe('Backend Agent (backend-2)');
    });

    it('does not repeat a name that is the same as the display name, and falls back to either one', () => {
        expect(actorIdentityLabel({ displayName: 'solo', actorName: 'solo', role: 'PM' })).toBe('solo · PM');
        expect(actorIdentityLabel({ displayName: '', actorName: 'only-name' })).toBe('only-name');
        expect(actorIdentityLabel({ displayName: 'Only Display', actorName: null })).toBe('Only Display');
    });
});
