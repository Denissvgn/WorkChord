import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import type { AxiosAdapter, InternalAxiosRequestConfig } from 'axios';
import api, { IDENTITY_EXPIRED_EVENT, setSessionIntegrity } from './api';
import { agentService } from './agentService';
import { getApiErrorMessage, getApiErrorStatus } from '../utils/apiError';

const originalAdapter = api.defaults.adapter;
const ended = vi.fn();

/** Answers every request at the transport level with one status, so the real interceptors of the API client run. */
const answer = (status: number, data: unknown = null) => {
    const adapter = vi.fn<AxiosAdapter>(async (config: InternalAxiosRequestConfig) => {
        const response = { data, status, statusText: String(status), headers: {}, config };
        throw new AxiosError(`Request failed with status ${status}`, 'ERR_BAD_REQUEST', config, null, response);
    });
    api.defaults.adapter = adapter;
    return adapter;
};

// Every read the Team, Settings and task pages make with an admin or agent key.
const keyGatedReads: [string, () => Promise<unknown>, string][] = [
    ['capabilities', () => agentService.getCapabilities(), '/agent/capabilities'],
    ['team status', () => agentService.getAgentTeamStatus(), '/agent/team-setup/status'],
    ['team status for a topology', () => agentService.getAgentTeamStatus('main'), '/agent/team-setup/status'],
    ['starting points', () => agentService.getAgentTeamStartingPoints(), '/agent/team-setup/starting-points'],
    ['actor roster', () => agentService.getActorRoster(true), '/agent/actors'],
    ['skill catalog', () => agentService.getProfileSkillCatalog(), '/agent/profile-skill-catalog'],
    ['profile presets', () => agentService.getProfilePresets(), '/agent/profile-presets'],
    ['model catalog', () => agentService.getModelCatalog(true), '/agent/model-catalog'],
    ['model catalog entry', () => agentService.getModelCatalogEntry('reasoner'), '/agent/model-catalog/reasoner'],
    ['qualification keys', () => agentService.getQualificationKeys(), '/agent/routing-qualification-keys'],
    ['qualification key', () => agentService.getQualificationKey('long-context'), '/agent/routing-qualification-keys/long-context'],
    ['model bindings', () => agentService.getModelBindings({ includeDisabled: true }), '/agent/model-bindings'],
    ['model binding', () => agentService.getModelBinding(4), '/agent/model-bindings/4'],
    ['reviewer feasibility', () => agentService.getReviewerFeasibility(7, {
        expected_task_version: 2, executor_actor_id: 3, executor_binding_id: 4, reviewer_profile_id: 5, reviewer_binding_id: 6,
    }), '/agent/tasks/7/reviewer-feasibility'],
    ['routing assessment', () => agentService.getTaskRoutingAssessment(7), '/agent/planning/tasks/7/routing-assessment'],
    ['routing assessment history', () => agentService.getTaskRoutingAssessmentHistory(7), '/agent/planning/tasks/7/routing-assessments'],
    ['assignments', () => agentService.listAssignments({ taskId: 7 }), '/agent/assignments'],
    ['pipeline page', () => agentService.getPipelinePage({ limit: 1 }), '/agent/pipeline/page'],
    ['run detail', () => agentService.getRunDetail(9), '/agent/runs/9'],
];

// Reads made with the person's own session: a refusal here is the session ending.
const sessionReads: [string, () => Promise<unknown>, string][] = [
    ['assignments of a task for a person', () => agentService.listTaskAssignmentsAsPerson(7), '/agent/assignments'],
    ['task timeline', () => agentService.getTaskTimeline(7), '/tasks/7/timeline'],
];

const metadata = { idempotencyKey: 'key', rationale: 'reason', correlationId: 'correlation' };

// What the server answers a person whose session is valid but may not use an agent route.
const keyRefusal = { code: 'agent_key_required', message: 'This request needs an agent key; signing in does not provide one.' };
const writeRefusal = { code: 'permission_denied', message: 'You do not have permission for this action.' };
const roleRefusal = { code: 'workspace_role_required', message: 'Reading agent runs needs a project role or a workspace role.' };
const permissionRefusals: [string, () => Promise<unknown>, { code: string; message: string }][] = [
    ['an agent-only read', () => agentService.getCapabilities(), keyRefusal],
    ['an agent-only write', () => agentService.createAssignment({} as never, metadata), keyRefusal],
    ['a write the workspace role does not allow', () => agentService.createModelBinding({} as never, metadata), writeRefusal],
    ['a read the person has no role for', () => agentService.getPipelinePage({ limit: 1 }), roleRefusal],
];

describe('refused reads through the API client', () => {
    beforeEach(() => window.addEventListener(IDENTITY_EXPIRED_EVENT, ended));
    afterEach(() => {
        window.removeEventListener(IDENTITY_EXPIRED_EVENT, ended);
        api.defaults.adapter = originalAdapter;
        ended.mockClear();
        setSessionIntegrity(null, false);
    });

    it.each(keyGatedReads)('reports a refused key on the %s read to its caller without ending the session', async (_name, read, url) => {
        const adapter = answer(401);
        await expect(read()).rejects.toMatchObject({ response: { status: 401 } });
        expect(adapter).toHaveBeenCalledWith(expect.objectContaining({ url }));
        expect(ended).not.toHaveBeenCalled();
    });

    it.each(sessionReads)('still ends the session when the %s read is refused', async (_name, read, url) => {
        const adapter = answer(401);
        await expect(read()).rejects.toMatchObject({ response: { status: 401 } });
        expect(adapter).toHaveBeenCalledWith(expect.objectContaining({ url }));
        expect(ended).toHaveBeenCalledTimes(1);
    });

    it.each(permissionRefusals)('keeps a person signed in and reports the refusal of %s', async (_name, request, detail) => {
        setSessionIntegrity('token', true);
        answer(403, { detail });
        const refusal = await request().catch((error: unknown) => error);
        expect(getApiErrorStatus(refusal)).toBe(403);
        expect(getApiErrorMessage(refusal, 'fallback')).toBe(detail.message);
        expect(ended).not.toHaveBeenCalled();
    });

    it.each(['session_expired', 'session_revoked'])('ends the session when a write finds %s', async code => {
        setSessionIntegrity('token', true);
        answer(401, { detail: { code, message: 'Sign in again to continue.' } });
        await expect(agentService.createAssignment({} as never, metadata)).rejects.toMatchObject({ response: { status: 401 } });
        expect(ended).toHaveBeenCalledTimes(1);
    });

    it.each(keyGatedReads)('ends the session when the %s read is refused for a person, who sends no key', async (_name, read) => {
        setSessionIntegrity('token', true);
        answer(401);
        await expect(read()).rejects.toMatchObject({ response: { status: 401 } });
        expect(ended).toHaveBeenCalledTimes(1);
    });
});
