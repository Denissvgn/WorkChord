import { describe, expect, it } from 'vitest';
import type { AgentActorRosterItem, AgentModelBinding, AgentTeamMemberStatus, AgentTeamStatus, ModelEffort } from '../../types/agent';
import type { TeamMemberProfile } from '../../types/team';
import {
    UNKNOWN_STATUS, actorIdentityLabel, actorShortLabel, agentStatus, buildDirectory, catalogModelName, connectionKey, connectionLabelKey, heldRoles, indexTeamStatus,
    indexTeamStatuses, modelKey, modelName, reasoningTierLabel, sameForAllActors, statusKnown,
} from './directoryModel';
import { englishResources } from '../../i18n/resources.en';
import { russianResources } from '../../i18n/resources.ru';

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
        expect(row.actors.map(entry => [entry.actor.id, entry.role, entry.status.model?.model_catalog?.configured_model_alias, entry.status.connection])).toEqual([
            [9, 'worker', 'claude-sonnet-5-5', { basis: 'roster', contact: 'recent_contact' }],
            [10, 'reviewer', 'claude-opus-5-5', { basis: 'roster', contact: 'never_seen' }],
        ]);
        expect(row.status).toEqual({ model: row.actors[0].status.model, connection: { basis: 'roster', contact: 'recent_contact' }, identity: null });
    });

    it('gives a hybrid profile the hybrid kind whether or not its roster is loaded or its agent is linked', () => {
        const hybrid = profile({ id: 5, display_name: 'Pair Lead', profile_kind: 'hybrid' });
        const kinds = (roster: AgentActorRosterItem[], state: 'loaded' | 'unavailable') => buildDirectory([hybrid], roster, state, NOW).map(row => row.kind);

        expect(kinds([], 'loaded')).toEqual(['hybrid']);
        expect(kinds([], 'unavailable')).toEqual(['hybrid']);
        expect(kinds([actor({ profile_id: 5 })], 'loaded')).toEqual(['hybrid']);
        expect(kinds([actor({ profile_id: 5 })], 'unavailable')).toEqual(['hybrid']);
    });

    it('keeps a person profile a person when an actor is linked to it, and keeps that actor on the person row', () => {
        const person = profile({ id: 6, display_name: 'Ops Desk', profile_kind: 'human', automation_enabled: false });
        const linked = actor({ id: 12, display_name: 'Ops Bot', name: 'ops-bot', profile_id: 6 });
        const kindsOf = (state: 'loaded' | 'unavailable', roster: AgentActorRosterItem[]) => buildDirectory([person], roster, state, NOW)
            .map(row => [row.key, row.kind, row.actors.length]);

        expect(kindsOf('loaded', [linked])).toEqual([['profile-6', 'person', 1]]);
        expect(kindsOf('unavailable', [linked])).toEqual([['profile-6', 'person', 1]]);
        expect(kindsOf('unavailable', [])).toEqual([['profile-6', 'person', 0]]);
    });

    it('keeps a person as a person and an agent profile as an agent, with or without a linked actor', () => {
        const person = profile({ id: 6, display_name: 'Ada', profile_kind: 'human', automation_enabled: false });
        const agentProfile = profile({ id: 7, display_name: 'Builder', profile_kind: 'agent' });
        const rows = buildDirectory([person, agentProfile], [], 'unavailable', NOW);

        expect(rows.map(row => [row.name, row.kind])).toEqual([['Ada', 'person'], ['Builder', 'agent']]);
    });

    it('keeps two actors with the same role on one profile', () => {
        const rows = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second' })], 'loaded', NOW);
        expect(rows).toHaveLength(1);
        expect(rows[0].actors.map(entry => entry.actor.id)).toEqual([9, 11]);
    });

    it('groups the roles of a shared profile once each, with the actors that hold them', () => {
        const reviewer = actor({ id: 13, name: 'reviewer', display_name: 'Reviewer Actor', role: 'verifier' });
        const [row] = buildDirectory([profile({})], [actor({}), reviewer, actor({ id: 11, name: 'second', display_name: 'Second' })], 'loaded', NOW);

        expect(heldRoles(row).map(group => [group.role, group.entries.map(entry => entry.actor.id)])).toEqual([['worker', [9, 11]], ['reviewer', [13]]]);
    });

    it('keeps a current PM and another PM actor on separate role lines', () => {
        const team = indexTeamStatus({ members: [{ actor_id: 21, role: 'pm', configured: true }] } as unknown as AgentTeamStatus);
        const [row] = buildDirectory([profile({})], [actor({ id: 21, role: 'pm' }), actor({ id: 22, name: 'pm-two', role: 'pm' })], 'loaded', NOW, team);

        expect(heldRoles(row).map(group => [group.controller, group.entries.length])).toEqual([['current', 1], ['not_current', 1]]);
    });

    it('never promotes an additional PM, archived member or inactive team by position', () => {
        const pm = { actor_id: 9, role: 'pm', configured: true };
        const controller = (members: object[], topology_state = 'configured') => {
            const index = indexTeamStatus({ members, topology_state } as AgentTeamStatus);
            return buildDirectory([profile({})], [actor({ role: 'pm' })], 'loaded', NOW, index)[0].actors[0].controller;
        };
        expect(controller([pm])).toBe('current');
        expect(controller([pm, { ...pm, actor_id: 10 }])).toBe('unknown');
        expect(controller([{ ...pm, primary_pm: false }])).toBe('not_current');
        expect(controller([{ ...pm, primary_pm: true, directory_archived: true }])).toBe('not_current');
        expect(controller([{ ...pm, primary_pm: true, configured: false }])).toBe('not_current');
        expect(controller([{ ...pm, primary_pm: true }], 'disabled')).toBe('not_current');
    });

    it('retains both team identities when primary PMs share one profile', () => {
        const index = indexTeamStatuses([9, 10].map(id => ({
            label: 'Team ' + id,
            status: { members: [{ actor_id: id, role: 'pm', configured: true, primary_pm: true }] } as AgentTeamStatus,
        })));
        const managers = [9, 10].map(id => actor({ id, role: 'pm', name: 'lead-' + id }));
        const rows = buildDirectory([profile({})], managers, 'loaded', NOW, index);
        expect(rows).toHaveLength(1);
        expect(rows[0].name).toBe('Shared Agent');
        expect(rows[0].actors.map(a => [a.actor.name, a.controller, a.teamName])).toEqual([
            ['lead-9', 'current', 'Team 9'], ['lead-10', 'current', 'Team 10'],
        ]);
    });

    it('keeps handles in the accessible names of identically named single-agent profiles', () => {
        const profiles = [1, 2].map(id => profile({ id, display_name: 'Writer' }));
        const roster = profiles.map(p => actor({ id: p.id, profile_id: p.id, display_name: 'Writer', name: 'writer-' + p.id }));
        const rows = buildDirectory(profiles, roster, 'loaded', NOW);
        expect(rows.map(row => row.name)).toEqual(['Writer (writer-1)', 'Writer (writer-2)']);
    });

    it('names an actor within its row by its role, then its display name, then its stable name', () => {
        const reviewer = actor({ id: 13, name: 'reviewer', display_name: 'Reviewer Actor', role: 'verifier' });
        const [mixed] = buildDirectory([profile({})], [actor({}), reviewer], 'loaded', NOW);
        expect(mixed.actors.map(entry => actorShortLabel(mixed, entry))).toEqual([{ role: 'worker' }, { role: 'reviewer' }]);

        const [twoWorkers] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second', display_name: 'Second' })], 'loaded', NOW);
        expect(twoWorkers.actors.map(entry => actorShortLabel(twoWorkers, entry))).toEqual([{ name: 'Worker Actor' }, { name: 'Second' }]);

        const [sameName] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second' })], 'loaded', NOW);
        expect(sameName.actors.map(entry => actorShortLabel(sameName, entry))).toEqual([{ name: 'worker' }, { name: 'second' }]);
    });

    it('says a model or connection is shared only when every actor of the row shows the same one', () => {
        const [same] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second', eligible_model_bindings: [binding(11, 'claude-sonnet-5-5')] })], 'loaded', NOW);
        expect(sameForAllActors(same, modelKey)).toBe(true);
        expect(sameForAllActors(same, connectionKey)).toBe(true);

        const [differ] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second', last_seen_at: null, eligible_model_bindings: [binding(11, 'claude-opus-5-5')] })], 'loaded', NOW);
        expect(sameForAllActors(differ, modelKey)).toBe(false);
        expect(sameForAllActors(differ, connectionKey)).toBe(false);

        // No model and an Unknown model are different values; an unreadable roster makes every actor Unknown alike.
        const [noModel] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second', eligible_model_bindings: [] })], 'loaded', NOW);
        expect(noModel.actors.map(entry => modelKey(entry.status))).toEqual(['model:claude-sonnet-5-5', 'none']);
        const [unknown] = buildDirectory([profile({})], [actor({}), actor({ id: 11, name: 'second', eligible_model_bindings: [] })], 'unavailable', NOW);
        expect(sameForAllActors(unknown, modelKey)).toBe(true);
        expect(modelKey(unknown.actors[0].status)).toBe('unknown');
    });

    it('lists an actor whose profile is not in the list on its own row', () => {
        const rows = buildDirectory([profile({})], [actor({}), actor({ id: 12, display_name: 'Elsewhere', profile_id: 99 })], 'loaded', NOW);
        expect(rows.map(row => [row.key, row.actors.map(entry => entry.actor.id)])).toEqual([
            ['actor-12', [12]],
            ['profile-1', [9]],
        ]);
    });

    it('shows the default model of a waiting agent from the roster, and No model only without an enabled binding', () => {
        const other = { ...binding(21, 'other-model'), is_default: false };
        const waiting = actor({ id: 21, enabled: false, lifecycle_state: 'onboarding', eligible_model_bindings: [binding(21, 'waiting-model'), other] });
        const rows = buildDirectory([profile({})], [waiting], 'loaded', NOW);
        expect(rows[0].status!.model?.model_catalog?.configured_model_alias).toBe('waiting-model');
        expect(rows[0].actors[0].status.model?.model_catalog?.configured_model_alias).toBe('waiting-model');
        // Without a default, the first enabled binding.
        expect(buildDirectory([profile({})], [{ ...waiting, eligible_model_bindings: [other] }], 'loaded', NOW)[0].status!.model?.model_catalog?.configured_model_alias).toBe('other-model');
        // An actor with no enabled binding: No model.
        expect(buildDirectory([profile({})], [{ ...waiting, eligible_model_bindings: [{ ...other, enabled: false }] }], 'loaded', NOW)[0].status!.model).toBeNull();
        expect(buildDirectory([profile({})], [{ ...waiting, eligible_model_bindings: [] }], 'loaded', NOW)[0].status!.model).toBeNull();
        // An enabled actor keeps what the roster lists.
        expect(buildDirectory([profile({})], [actor({})], 'loaded', NOW)[0].status!.model?.model_catalog?.configured_model_alias).toBe('claude-sonnet-5-5');
    });

    it('says Unknown for an agent when the roster cannot be read', () => {
        const [row] = buildDirectory([profile({ assignment_modes: ['execution'] })], [], 'unavailable', NOW);
        expect(row.actors).toEqual([]);
        expect(row.status).toEqual(UNKNOWN_STATUS);
        expect(row.allowedRoles).toEqual(['worker']);
    });

    it('says Unknown for every actor and row when cached roster data is passed but the roster is not loaded', () => {
        const reviewer = actor({ id: 10, name: 'reviewer', role: 'verifier', eligible_model_bindings: [binding(10, 'claude-opus-5-5')] });
        const roster = [actor({}), reviewer, actor({ id: 12, display_name: 'Elsewhere', profile_id: 99 })];
        for (const state of ['unavailable', 'loading'] as const) {
            const rows = buildDirectory([profile({})], roster, state, NOW);
            expect(rows.map(row => row.actors.length)).toEqual([1, 2]);
            for (const row of rows) {
                expect(row.rosterState).toBe(state);
                expect(row.status).toEqual(UNKNOWN_STATUS);
                expect(statusKnown(row.status)).toBe(false);
                for (const entry of row.actors) expect(entry.status).toEqual(UNKNOWN_STATUS);
            }
        }
    });

    it('reads the model and connection only through agentStatus', () => {
        expect(agentStatus([actor({})], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'recent_contact' });
        expect(agentStatus([actor({})], 'unavailable', NOW)).toEqual(UNKNOWN_STATUS);
        // A profile with no agent says so, rather than that an agent is not connected.
        expect(agentStatus([], 'loaded', NOW)).toEqual({ model: null, connection: { basis: 'none' }, identity: null });
    });

    it('judges last contact by its own window only where the team status does not cover the actor, and never calls it connected', () => {
        const at = (minutesAgo: number) => new Date(NOW - minutesAgo * 60_000).toISOString();
        expect(agentStatus([actor({ last_seen_at: at(14) })], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'recent_contact' });
        expect(agentStatus([actor({ last_seen_at: at(16) })], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'no_recent_contact' });
        expect(agentStatus([actor({ last_seen_at: null })], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'never_seen' });
        expect(agentStatus([actor({ lifecycle_state: 'disabled', enabled: false })], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'disabled' });
        // A recently seen actor that is not enabled is not shown as seen recently.
        expect(agentStatus([actor({ enabled: false, lifecycle_state: 'active', last_seen_at: at(1) })], 'loaded', NOW).connection).toEqual({ basis: 'roster', contact: 'disabled' });
        // An agent waiting to be connected reads as waiting, not disabled, when only the roster is readable.
        const waiting = agentStatus([actor({ enabled: false, lifecycle_state: 'onboarding', last_seen_at: null })], 'loaded', NOW).connection;
        expect(waiting).toEqual({ basis: 'roster', contact: 'waiting' });
        expect(connectionLabelKey(waiting)).toBe('teamPage.connection.waiting');
        expect(connectionLabelKey({ basis: 'roster', contact: 'recent_contact' })).toBe('teamPage.connection.recent_contact');
    });

    it('takes the shared team state for an actor the team status covers, even when its last contact is recent', () => {
        const memberStatus = (overrides: Partial<AgentTeamMemberStatus>) => ({
            actor_id: 9, configured: true, enabled: true, lifecycle_state: 'runtime_ready', package_acknowledged: true, acknowledgement_state: 'current',
            connection_state: 'observed', ...overrides,
        } as AgentTeamMemberStatus);
        const team = (status: AgentTeamMemberStatus) => indexTeamStatus({ members: [status] } as AgentTeamStatus);
        // Ten minutes is inside the fifteen-minute window, but the topology's five-minute limit has passed.
        const tenMinutesAgo = actor({ last_seen_at: new Date(NOW - 10 * 60_000).toISOString() });
        const stale = agentStatus([tenMinutesAgo], 'loaded', NOW, team(memberStatus({ connection_state: 'stale' }))).connection;
        expect(stale).toMatchObject({ basis: 'team', member: { state: 'observation_stale', resumable: true } });
        expect(connectionLabelKey(stale)).toBe('agentTeamSetup.connectionState.states.observation_stale');
        const waiting = agentStatus([actor({ enabled: false, lifecycle_state: 'onboarding', last_seen_at: null })], 'loaded', NOW,
            team(memberStatus({ package_acknowledged: false, acknowledgement_state: 'missing', connection_state: 'unobserved' }))).connection;
        expect(waiting).toMatchObject({ basis: 'team', member: { state: 'awaiting_acknowledgement', action: 'resume' } });
        // An actor outside the topology keeps its last contact.
        expect(agentStatus([actor({ id: 44 })], 'loaded', NOW, team(memberStatus({}))).connection.basis).toBe('roster');
        // An acknowledged member whose agent was turned off is disabled, however recently it was observed.
        expect(agentStatus([actor({})], 'loaded', NOW, team(memberStatus({ enabled: false }))).connection)
            .toMatchObject({ basis: 'team', member: { state: 'disabled', action: 'advanced' } });
    });

    it('shows a runtime identity condition when any actor of a row has one, not only the actor nearest to working', () => {
        const team = indexTeamStatus({ members: [
            { actor_id: 9, configured: true, enabled: true, lifecycle_state: 'runtime_ready', package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed' },
            {
                actor_id: 10, configured: true, enabled: true, lifecycle_state: 'runtime_ready', package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'stale',
                runtime_identity: { state: 'changed', expected_instance_id: 'rti-2', acknowledged_instance_id: 'rti-2', previous_instance_id: 'rti-1', changed_at: '2026-12-01T00:00:00Z', refused_instance_id: null, refused_at: null },
            },
        ] } as unknown as AgentTeamStatus);
        const [row] = buildDirectory([profile({})], [actor({ id: 10, role: 'verifier' }), actor({})], 'loaded', NOW, team);
        expect(row.status).toMatchObject({ connection: { basis: 'team', member: { state: 'connected', identity: null } }, identity: 'changed' });
        expect(row.actors.map(entry => entry.status.identity)).toEqual([null, 'changed']);
    });

    it('shows the actor nearest to working on a row with several actors', () => {
        const team = indexTeamStatus({ members: [
            { actor_id: 9, configured: true, enabled: true, lifecycle_state: 'runtime_ready', package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed' },
            { actor_id: 10, configured: true, enabled: false, lifecycle_state: 'configured', package_acknowledged: false, acknowledgement_state: 'missing', connection_state: 'unobserved' },
        ] } as unknown as AgentTeamStatus);
        const [row] = buildDirectory([profile({})], [actor({ id: 10, role: 'verifier' }), actor({})], 'loaded', NOW, team);
        expect(row.status?.connection).toMatchObject({ basis: 'team', member: { state: 'connected' } });
        expect(row.actors.map(entry => entry.status.connection.basis === 'team' && entry.status.connection.member.state)).toEqual(['connected', 'awaiting_acknowledgement']);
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

    it('names a catalog entry for the picker and Review the same way as a binding, and keeps the alias when no effort is recorded', () => {
        const label = (effort: ModelEffort) => `effort:${effort}`;
        const entry = { configured_model_alias: 'gpt-6.2-sol', effort: 'medium' as ModelEffort };
        expect(catalogModelName(entry, label)).toBe('gpt-6.2-sol (effort:medium)');
        expect(catalogModelName({ ...entry, effort: 'unknown' }, label)).toBe('gpt-6.2-sol');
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

describe('reasoningTierLabel', () => {
    it('shows the governed tier name with the stored number in each language', () => {
        const english = englishResources.translation.modelAdministration.reasoningTierNames;
        const russian = russianResources.translation.modelAdministration.reasoningTierNames;
        expect([1, 2, 3].map(tier => reasoningTierLabel(tier as 1 | 2 | 3, band => english[band]))).toEqual(['Routine (1)', 'Standard (2)', 'Advanced (3)']);
        expect([1, 2, 3].map(tier => reasoningTierLabel(tier as 1 | 2 | 3, band => russian[band]))).toEqual(['Рутинный (1)', 'Стандартный (2)', 'Продвинутый (3)']);
    });
});
