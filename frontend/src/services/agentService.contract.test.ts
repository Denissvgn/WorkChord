import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { AgentCommandMetadata, AgentTeamMaster, AgentTeamPlan, ModelCardImportReport } from '../types/agent';
import { callFromAxiosArgs, contractViolations, expectContractCall, loadContract, type ContractCall } from '../test/apiContract';
import { agentService } from './agentService';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() }));
vi.mock('./api', () => ({ default: api }));

const contract = loadContract('admin-client-contract-v1');
type Method = keyof typeof api;

beforeEach(() => {
    for (const mock of Object.values(api)) mock.mockReset().mockResolvedValue({ data: {} });
});

/** The single request the service sent, in the shape the contract check reads. */
const sentCall = (): ContractCall => {
    const used = (Object.keys(api) as Method[]).filter((method) => api[method].mock.calls.length > 0);
    expect(used).toHaveLength(1);
    expect(api[used[0]].mock.calls).toHaveLength(1);
    return callFromAxiosArgs(used[0], api[used[0]].mock.calls[0]);
};

const digest = 'a'.repeat(64);
const member = (role: 'pm' | 'worker' | 'verifier', key: string) => ({
    actor_key: key,
    actor_name: key,
    display_name: `Agent ${key}`,
    role,
    scope_preset: `${role}-v1`,
    profile_key: `${key}-profile`,
    skill_package: { name: `workchord-${role}`, version: '1.2.0', sha256: digest },
    assignment_modes: role === 'verifier' ? ['verification'] : ['execution'],
    model_binding_keys: ['standard-code'],
    default_model_binding_key: 'standard-code',
    runtime_ref: `runtime://${key}`,
    credential_ref: `secret://${key}`,
});

const manifest = {
    schema_version: 'agent-team-master-v1',
    topology_key: 'delivery-team',
    server_url: 'https://workchord.example.test',
    credential_sink_ref: 'secret://team',
    required_server_features: ['agent-team-master-v1'],
    readiness_policy: { minimum_execution_workers: 1 },
    controller: member('pm', 'planner'),
    workers: [member('worker', 'builder')],
    verifiers: [member('verifier', 'checker')],
} as unknown as AgentTeamMaster;

const plan = { expected_topology_revision: 3, plan_digest: digest } as unknown as AgentTeamPlan;
const connection = { topology_key: manifest.topology_key, expected_topology_revision: 3, member: manifest.workers[0] };
const metadata: AgentCommandMetadata = { idempotencyKey: 'team-apply-1', rationale: 'Apply the reviewed team plan.', correlationId: 'corr-1' };

type Case = { name: string; send: () => Promise<unknown>; method: string; url: string };

const cases: Case[] = [
    { name: 'reads the team status', send: () => agentService.getAgentTeamStatus(), method: 'get', url: '/agent/team-setup/status' },
    { name: 'reads the status of one topology', send: () => agentService.getAgentTeamStatus('delivery-team'), method: 'get', url: '/agent/team-setup/status' },
    { name: 'reads the team members of one topology', send: () => agentService.getAgentTeamTopology('delivery-team'), method: 'get', url: '/agent/team-setup/topology' },
    { name: 'reads the starting points', send: () => agentService.getAgentTeamStartingPoints(), method: 'get', url: '/agent/team-setup/starting-points' },
    { name: 'reads the visible actor roster', send: () => agentService.getActorRoster(true, true), method: 'get', url: '/agent/actors' },
    { name: 'validates a manifest', send: () => agentService.validateAgentTeamMaster(manifest), method: 'post', url: '/agent/team-setup/validate' },
    { name: 'plans without a topology key', send: () => agentService.planAgentTeamMaster(manifest, 0), method: 'post', url: '/agent/team-setup/plan' },
    { name: 'plans for a named topology', send: () => agentService.planAgentTeamMaster(manifest, 3, 'delivery-team'), method: 'post', url: '/agent/team-setup/plan' },
    { name: 'reviews team settings', send: () => agentService.planAgentTeamMaster(manifest, 3, 'delivery-team', true), method: 'post', url: '/agent/team-setup/plan' },
    { name: 'reviews a new connection', send: () => agentService.planAgentTeamConnection(connection), method: 'post', url: '/agent/team-setup/connection/plan' },
    {
        name: 'reviews a named team with its first PM',
        send: () => agentService.planAgentTeamConnection({ ...connection, expected_topology_revision: 0, member: manifest.controller, team_display_name: 'Delivery' }),
        method: 'post', url: '/agent/team-setup/connection/plan',
    },
    { name: 'renames a team', send: () => agentService.renameAgentTeam('delivery-team', 'Delivery', 1), method: 'put', url: '/agent/team-setup/teams/delivery-team/name' },
    { name: 'previews waiting agent removal', send: () => agentService.previewWaitingAgentRemoval('delivery-team', 'builder'),
        method: 'get', url: '/agent/team-setup/teams/delivery-team/waiting/builder/removal' },
    { name: 'removes a reviewed waiting agent', send: () => agentService.removeWaitingAgent('delivery-team', 'builder', digest),
        method: 'post', url: '/agent/team-setup/teams/delivery-team/waiting/builder/removal' },
    {
        name: 'applies a confirmed connection',
        send: () => agentService.applyAgentTeamConnection(connection, plan, 'create-actor:builder', metadata),
        method: 'post', url: '/agent/team-setup/connection/apply',
    },
    { name: 'applies one confirmed action', send: () => agentService.applyAgentTeamAction(manifest, plan, 'create-actor:builder', true, metadata), method: 'post', url: '/agent/team-setup/apply' },
    { name: 'applies one unconfirmed action', send: () => agentService.applyAgentTeamAction(manifest, plan, 'create-actor:builder', false, metadata), method: 'post', url: '/agent/team-setup/apply' },
    { name: 'applies only the team settings action', send: () => agentService.applyAgentTeamAction(manifest, plan, 'update-team-settings', false, metadata, true),
        method: 'post', url: '/agent/team-setup/apply' },
    {
        name: 'applies several safe actions',
        send: () => agentService.applyAgentTeamActions(manifest, plan, ['update-profile:builder', 'update-profile:checker'], metadata),
        method: 'post', url: '/agent/team-setup/apply',
    },
    {
        name: 'applies a group of explicitly confirmed removals',
        send: () => agentService.applyAgentTeamActions(manifest, plan, ['disable:old'], metadata, ['disable:old']),
        method: 'post', url: '/agent/team-setup/apply',
    },
    {
        name: 'acknowledges a changed runtime identity',
        send: () => agentService.acknowledgeRuntimeIdentityChange(
            'builder', { topologyKey: 'delivery-team', previousInstanceId: 'host-a:1', acknowledgedInstanceId: 'host-b:2' }, metadata,
        ),
        method: 'post', url: '/agent/team-setup/members/builder/runtime-identity/acknowledge-change',
    },
    {
        name: 'acknowledges a change to a runtime that sent no identity',
        send: () => agentService.acknowledgeRuntimeIdentityChange(
            'builder', { topologyKey: null, previousInstanceId: 'host-a:1', acknowledgedInstanceId: null }, metadata,
        ),
        method: 'post', url: '/agent/team-setup/members/builder/runtime-identity/acknowledge-change',
    },
];

describe('team-setup calls match the admin client contract', () => {
    it.each(cases)('$name', async ({ send, method, url }) => {
        await send();
        const call = sentCall();
        expect({ method: call.method, url: call.url }).toEqual({ method, url });
        expectContractCall(contract, call);
    });
});

it('checks the exact proposed reviewer through the read-only contract', async () => {
    const params = {
        expected_task_version: 7, assessment_id: 91, executor_actor_id: 11,
        executor_binding_id: 31, reviewer_profile_id: 202, reviewer_binding_id: 32,
    };
    await agentService.getReviewerFeasibility(42, params);
    const call = sentCall();
    expect(call).toMatchObject({ method: 'get', url: '/agent/tasks/42/reviewer-feasibility', params });
    expectContractCall(contract, call);
});

describe('model card calls match the admin client contract', () => {
    const cards = [
        { key: 'new-card', name: 'New card', provider: 'Example', create_only: true },
        { key: 'existing-card', name: 'Existing card', provider: 'Example', expected_revision: 3 },
    ];
    const headers = {
        'Idempotency-Key': metadata.idempotencyKey,
        'X-Agent-Rationale': metadata.rationale,
        'X-Correlation-ID': metadata.correlationId,
    };

    it('requests the card list including retired cards', async () => {
        await agentService.getModelCards();
        const call = sentCall();
        expect(call).toMatchObject({ method: 'get', url: '/agent/model-cards', params: { include_retired: true } });
        expectContractCall(contract, call);
    });

    it.each([true, false])('sends an audited import (dry run: %s) and returns partial refusals', async dryRun => {
        const report: ModelCardImportReport = {
            dry_run: dryRun, created: ['new-card'], updated: [], unchanged: [],
            refused: [{
                index: 1, key: 'existing-card', code: 'model_card_revision_conflict', message: 'Revision is stale',
                errors: [{ field: 'expected_revision', message: 'Revision is stale' }],
            }],
            audit_event_ids: dryRun ? [] : [12],
        };
        api.post.mockResolvedValue({ data: report });
        const data = { dry_run: dryRun, cards };
        await expect(agentService.importModelCards(data, metadata)).resolves.toEqual(report);
        const call = sentCall();
        expect(call).toMatchObject({ method: 'post', url: '/agent/model-cards/import', data, headers });
        expectContractCall(contract, call);
        expect(contract.components.schemas.ModelCardImportItem.properties).toEqual(expect.objectContaining({
            create_only: expect.objectContaining({ type: 'boolean' }),
            expected_revision: expect.any(Object),
        }));
    });

    it('sends the audited retirement at the reviewed revision', async () => {
        const receipt = { operation: 'model_card.retire', target_type: 'model_card', authoritative_revision: 4 };
        api.post.mockResolvedValue({ data: receipt });
        const data = { expected_revision: 3 };
        await expect(agentService.retireModelCard('existing-card', data, metadata)).resolves.toEqual(receipt);
        const call = sentCall();
        expect(call).toMatchObject({ method: 'post', url: '/agent/model-cards/existing-card/retire', data, headers });
        expectContractCall(contract, call);
    });

    it('propagates denied writes and stale retirement errors', async () => {
        const denied = { response: { status: 403 } };
        const stale = { response: { status: 409, data: { detail: { code: 'model_card_revision_conflict' } } } };
        api.post.mockRejectedValueOnce(denied).mockRejectedValueOnce(stale);
        await expect(agentService.importModelCards({ cards }, metadata)).rejects.toBe(denied);
        await expect(agentService.retireModelCard('existing-card', { expected_revision: 3 }, metadata)).rejects.toBe(stale);
    });
});

describe('the contract check on team-setup calls', () => {
    const applyBody = {
        manifest, expected_topology_revision: 3, plan_digest: digest, approved_action_ids: ['a'], confirmed_action_ids: [],
    };
    const headers = { 'Idempotency-Key': 'k', 'X-Agent-Rationale': 'r', 'X-Correlation-ID': 'c' };

    it('reports a path the contract does not declare', () => {
        expect(contractViolations(contract, { method: 'post', url: '/agent/team-setup/applies', data: applyBody, headers })).toEqual([
            'POST /api/agent/team-setup/applies: no contract route matches this path',
        ]);
    });

    it('reports a body field the route does not accept', () => {
        expect(contractViolations(contract, { method: 'post', url: '/agent/team-setup/apply', data: { ...applyBody, digest }, headers }))
            .toEqual([expect.stringContaining('POST /api/agent/team-setup/apply body: field `digest` is not accepted')]);
        expect(contractViolations(contract, {
            method: 'post', url: '/agent/team-setup/plan', data: { manifest, topology_revision: 3 },
        })).toEqual([
            'POST /api/agent/team-setup/plan body: required field `expected_topology_revision` is missing',
            'POST /api/agent/team-setup/plan body: revision field `topology_revision` is not accepted; the route takes `expected_topology_revision`',
        ]);
    });

    it('reports a query parameter the route does not declare', () => {
        expect(contractViolations(contract, { method: 'get', url: '/agent/team-setup/status', params: { topology: 'x' } })).toEqual([
            'GET /api/agent/team-setup/status: query parameter `topology` is not declared (declared: topology_key)',
        ]);
    });

    it('reports a command header the route requires', () => {
        const partial = { 'Idempotency-Key': 'k', 'X-Agent-Rationale': 'r' };
        expect(contractViolations(contract, { method: 'post', url: '/agent/team-setup/apply', data: applyBody, headers: partial })).toEqual([
            'POST /api/agent/team-setup/apply: required header `X-Correlation-ID` is missing',
        ]);
        expect(contractViolations(contract, { method: 'post', url: '/agent/team-setup/apply', data: applyBody, headers })).toEqual([]);
    });
});
