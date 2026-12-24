import { createElement } from 'react';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import type { InternalAxiosRequestConfig } from 'axios';
import type { TeamMemberProfileMergePreview } from '../types/team';
import {
    callFromRequestConfig, contractRoute, contractViolations, expectContractCall, loadContract, revisionContextViolations,
    type ContractCall, type RevisionContextPlace,
} from '../test/apiContract';
import { renderWithProviders } from '../test/renderWithProviders';
import { PersonCapacity } from '../components/tasks/PersonCapacity';
import api from './api';
import { teamService } from './teamService';

const contract = loadContract('admin-client-contract-v1');

/** Every request as the real client hands it to its transport, which is replaced here. */
const sent: ContractCall[] = [];
let answer: (call: ContractCall) => unknown;
const originalAdapter = api.defaults.adapter;

beforeEach(() => {
    sent.length = 0;
    answer = () => ({});
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
        const call = callFromRequestConfig(config);
        sent.push(call);
        return { data: answer(call), status: 200, statusText: 'OK', headers: {}, config };
    };
});
afterEach(() => { api.defaults.adapter = originalAdapter; });

/** The single request the service sent, in the shape the contract check reads. */
const sentCall = (): ContractCall => {
    expect(sent).toHaveLength(1);
    return sent[0];
};

/**
 * Where each profile and skill mutation has to carry the planning revisions it observed, as the description
 * of its operation says. A server setting decides whether they are demanded, so the contract declares the
 * header optional and the places are stated here. `none`: the operation takes no observed context.
 */
const revisionContext: Record<string, RevisionContextPlace> = {
    'post /api/team-member-profiles': 'none',
    'put /api/team-member-profiles/{profile_id}': 'header or body',
    'delete /api/team-member-profiles/{profile_id}': 'header',
    'post /api/team-member-profiles/{profile_id}/merge': 'body',
    'post /api/team-member-profiles/{profile_id}/skills': 'header or body',
    'put /api/team-member-profiles/{profile_id}/skills/{skill_id}': 'header or body',
    'delete /api/team-member-profiles/{profile_id}/skills/{skill_id}': 'header',
    'put /api/team-member-profiles/{profile_id}/availability': 'none',
    'post /api/team-member-profiles/{profile_id}/absences': 'none',
    'put /api/team-member-profiles/{profile_id}/absences/{absence_id}': 'none',
};

/** A call that fits the contract and, where it is a mutation, says which revisions it observed. */
const expectProfileCall = (call: ContractCall) => {
    expectContractCall(contract, call);
    if (call.method === 'get') return;
    const place = revisionContext[contractRoute(contract, call)!];
    expect(place).toBeDefined();
    expect(revisionContextViolations(call, place)).toEqual([]);
};

const revisions = { 4: 2, 9: 1 };
const preview = {
    survivor_profile_id: 4, source_profile_id: 9, preview_digest: 'b'.repeat(64), expected_revisions: { 4: 2, 9: 1 },
} as unknown as TeamMemberProfileMergePreview;
const skill = { skill_key: 'frontend-react', skill_name: 'React', level: 4, interest: 3, is_weakness: false };

type ProfileMethod =
    | 'getProfiles' | 'getProfile' | 'createProfile' | 'updateProfile' | 'deleteProfile' | 'getProfileMergePreview'
    | 'mergeProfile' | 'createProfileSkill' | 'updateProfileSkill' | 'deleteProfileSkill' | 'getProfileCapacity';
type Case = { name: string; send: () => Promise<unknown>; method: string; url: string };

const profileCases: Record<ProfileMethod, Case[]> = {
    getProfiles: [{ name: 'lists profiles', send: () => teamService.getProfiles(), method: 'get', url: '/team-member-profiles' }],
    getProfile: [{ name: 'reads a profile', send: () => teamService.getProfile(4), method: 'get', url: '/team-member-profiles/4' }],
    createProfile: [
        {
            name: 'creates a person profile',
            send: () => teamService.createProfile({ display_name: 'Ana', automation_enabled: false, profile_kind: 'human', assignment_modes: ['execution'] }),
            method: 'post', url: '/team-member-profiles',
        },
        {
            name: 'creates a profile with every optional field',
            send: () => teamService.createProfile({
                seed_key: 'ana', display_name: 'Ana', email: 'ana@example.test', headline: 'Builder', summary: 'Builds', notes: 'Notes',
                automation_enabled: true, profile_kind: 'agent', assignment_modes: ['execution', 'verification'],
            }),
            method: 'post', url: '/team-member-profiles',
        },
    ],
    updateProfile: [
        {
            name: 'updates a profile at observed revisions',
            send: () => teamService.updateProfile(4, { display_name: 'Ana B', headline: null, assignment_modes: ['ownership'] }, revisions),
            method: 'put', url: '/team-member-profiles/4',
        },
        {
            name: 'clears every nullable field of a profile',
            send: () => teamService.updateProfile(4, { email: null, headline: null, summary: null, notes: null }, revisions),
            method: 'put', url: '/team-member-profiles/4',
        },
    ],
    deleteProfile: [{ name: 'deletes a profile', send: () => teamService.deleteProfile(4, revisions), method: 'delete', url: '/team-member-profiles/4' }],
    getProfileMergePreview: [{ name: 'previews a merge', send: () => teamService.getProfileMergePreview(4, 9), method: 'get', url: '/team-member-profiles/4/merge-preview' }],
    mergeProfile: [{ name: 'applies a previewed merge', send: () => teamService.mergeProfile(4, preview, 'Same person'), method: 'post', url: '/team-member-profiles/4/merge' }],
    createProfileSkill: [
        { name: 'adds a skill', send: () => teamService.createProfileSkill(4, skill, revisions), method: 'post', url: '/team-member-profiles/4/skills' },
        {
            name: 'adds a skill with every optional field',
            send: () => teamService.createProfileSkill(4, { ...skill, category: 'frontend', keywords_json: ['react'], notes: 'Hooks' }, revisions),
            method: 'post', url: '/team-member-profiles/4/skills',
        },
    ],
    updateProfileSkill: [
        { name: 'changes a skill level', send: () => teamService.updateProfileSkill(4, 12, { level: 5 }, revisions), method: 'put', url: '/team-member-profiles/4/skills/12' },
        {
            name: 'clears every nullable field of a skill',
            send: () => teamService.updateProfileSkill(4, 12, { category: null, notes: null }, revisions),
            method: 'put', url: '/team-member-profiles/4/skills/12',
        },
    ],
    deleteProfileSkill: [{ name: 'removes a skill', send: () => teamService.deleteProfileSkill(4, 12, revisions), method: 'delete', url: '/team-member-profiles/4/skills/12' }],
    getProfileCapacity: [{ name: 'reads capacity for a range', send: () => teamService.getProfileCapacity(4, '2027-01-04', '2027-01-08'), method: 'get', url: '/team-member-profiles/4/capacity' }],
};

describe('team member profile calls match the admin client contract', () => {
    it.each(Object.values(profileCases).flat())('$name', async ({ send, method, url }) => {
        await send();
        const call = sentCall();
        expect({ method: call.method, url: call.url }).toEqual({ method, url });
        expectProfileCall(call);
    });
});

describe('the availability panel sends only contract calls', () => {
    it('reads capacity and availability, saves a calendar, and adds, edits and removes an absence', async () => {
        answer = ({ url }) => url === '/calendars'
            ? [{ id: 1, name: 'Current calendar', year: 2026, timezone: 'UTC' }, { id: 2, name: 'Next calendar', year: 2026, timezone: 'UTC' }]
            : url.endsWith('/availability')
                ? {
                    version: 1, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [],
                    absences: [{ id: 7, version: 3, start_date: '2027-01-04', end_date: '2027-01-08' }],
                }
                : { days: [], allocations: [], timezone: 'UTC' };
        const writesOf = (method: string) => sent.filter((call) => call.method === method);
        const view = renderWithProviders(createElement(PersonCapacity, { profileId: 42, manage: true, startDate: '2026-12-14', endDate: '2026-12-18' }));
        await view.user.click(screen.getByText('My availability'));
        await view.user.selectOptions(await screen.findByLabelText('Person calendar'), '2');
        await view.user.click(screen.getByRole('button', { name: 'Save calendar' }));
        await waitFor(() => expect(writesOf('put')).toHaveLength(1));

        fireEvent.change(screen.getByLabelText('Absent from'), { target: { value: '2027-02-01' } });
        fireEvent.change(screen.getByLabelText('Absent through'), { target: { value: '2027-02-03' } });
        await view.user.click(screen.getByRole('button', { name: 'Add absence' }));
        await waitFor(() => expect(writesOf('post')).toHaveLength(1));

        await view.user.click(await screen.findByRole('button', { name: 'Edit' }));
        fireEvent.change(screen.getByLabelText('Absent through'), { target: { value: '2027-01-09' } });
        await view.user.click(screen.getByRole('button', { name: 'Update absence' }));
        await waitFor(() => expect(writesOf('put')).toHaveLength(2));

        await view.user.click(await screen.findByRole('button', { name: 'Remove' }));
        await waitFor(() => expect(writesOf('put')).toHaveLength(3));

        const calls = sent.filter((call) => call.url.startsWith('/team-member-profiles/'));
        expect(new Set(calls.map((call) => `${call.method} ${call.url}`))).toEqual(new Set([
            'get /team-member-profiles/42/capacity',
            'get /team-member-profiles/42/availability',
            'put /team-member-profiles/42/availability',
            'post /team-member-profiles/42/absences',
            'put /team-member-profiles/42/absences/7',
        ]));
        for (const call of calls) expectProfileCall(call);
    });
});

describe('the observed revision context of profile and skill mutations', () => {
    it('is stated for every one the contract declares, as its description says', () => {
        const phrases: [string, RevisionContextPlace][] = [
            ['reads it from this header only', 'header'],
            ['The body field expected_revisions carries the same context', 'header or body'],
            ['this header does not replace it', 'body'],
        ];
        const declared = Object.entries(contract.paths)
            .filter(([path]) => path.startsWith('/api/team-member-profiles'))
            .flatMap(([path, operations]) => Object.entries(operations).filter(([method]) => method !== 'get').map(([method, operation]) => {
                const header = operation.parameters?.find((parameter) => parameter.name === 'X-Expected-Revisions') as { description?: string } | undefined;
                const place = header ? phrases.find(([phrase]) => header.description?.includes(phrase))?.[1] : 'none';
                return [`${method} ${path}`, place ?? `unreadable description: ${header?.description}`];
            }));
        expect(Object.fromEntries(declared)).toEqual(revisionContext);
    });

    /** Each mutation of the client that has to send a context, as it is captured with the context taken away. */
    const bare = (call: ContractCall): ContractCall => {
        const headers = Object.fromEntries(Object.entries(call.headers ?? {}).filter(([name]) => name !== 'X-Expected-Revisions'));
        const data = call.data && { ...(call.data as Record<string, unknown>), expected_revisions: undefined };
        return { ...call, headers, data };
    };
    const contextCases = Object.values(profileCases).flat()
        .filter(({ method, url }) => (revisionContext[contractRoute(contract, { method, url }) ?? ''] ?? 'none') !== 'none');

    it.each(contextCases)('$name: fails when the call sends none', async ({ send }) => {
        await send();
        const call = sentCall();
        const place = revisionContext[contractRoute(contract, call)!];
        expect(revisionContextViolations(bare(call), place)).toEqual([expect.stringMatching(
            new RegExp(`^${call.method.toUpperCase()} /api${call.url}: no observed revision context in `),
        )]);
    });
});

describe('a captured profile request that breaks a declared limit fails at its field', () => {
    const broken: [string, () => Promise<unknown>, string][] = [
        ['a blank display name', () => teamService.createProfile({ display_name: '', automation_enabled: false, profile_kind: 'human', assignment_modes: [] }),
            'POST /api/team-member-profiles body.display_name: length 0 is less than minLength 1'],
        ['a headline one character too long', () => teamService.updateProfile(4, { headline: 'h'.repeat(256) }, revisions),
            'PUT /api/team-member-profiles/4 body.headline: length 256 is greater than maxLength 255'],
        ['an unknown assignment mode', () => teamService.updateProfile(4, { assignment_modes: ['execution', 'planning' as 'execution'] }, revisions),
            'PUT /api/team-member-profiles/4 body.assignment_modes[1]: "planning" is not one of ["ownership","execution","verification","design_handoff"]'],
        ['a level above the scale', () => teamService.createProfileSkill(4, { ...skill, level: 6 }, revisions),
            'POST /api/team-member-profiles/4/skills body.level: 6 is greater than maximum 5'],
        ['an interest below the scale', () => teamService.updateProfileSkill(4, 12, { interest: 0 }, revisions),
            'PUT /api/team-member-profiles/4/skills/12 body.interest: 0 is less than minimum 1'],
        ['a preview digest that is too short', () => teamService.mergeProfile(4, { ...preview, preview_digest: 'b' }, 'Same person'),
            'POST /api/team-member-profiles/4/merge body.preview_digest: length 1 is less than minLength 16'],
        ['a revision of zero in the body', () => teamService.mergeProfile(4, { ...preview, expected_revisions: { 4: 0 } }, 'Same person'),
            'POST /api/team-member-profiles/4/merge body.expected_revisions.4: 0 is not greater than exclusiveMinimum 0'],
        ['a capacity range that is no date', () => teamService.getProfileCapacity(4, '2027-01-04', 'Friday'),
            'GET /api/team-member-profiles/4/capacity query `end`: "Friday" is not a valid date'],
    ];

    it.each(broken)('%s', async (_name, send, problem) => {
        await send();
        expect(contractViolations(contract, sentCall())).toEqual([problem]);
    });
});

describe('the contract check on profile calls', () => {
    it('reports a path the contract does not declare', () => {
        expect(contractViolations(contract, { method: 'get', url: '/team-member-profile/4' })).toEqual([
            'GET /api/team-member-profile/4: no contract route matches this path',
        ]);
        expect(contractViolations(contract, { method: 'post', url: '/team-member-profiles/4/seed-key' })).toEqual([
            'POST /api/team-member-profiles/4/seed-key: no contract route matches this path',
        ]);
    });

    it('reports an undeclared or missing query parameter', () => {
        expect(contractViolations(contract, { method: 'get', url: '/team-member-profiles/4/merge-preview', params: { source_id: 9 } })).toEqual([
            'GET /api/team-member-profiles/4/merge-preview: query parameter `source_id` is not declared (declared: source_profile_id)',
            'GET /api/team-member-profiles/4/merge-preview: required query parameter `source_profile_id` is missing',
        ]);
    });

    it('reports a body field the route does not accept', () => {
        expect(contractViolations(contract, {
            method: 'post', url: '/team-member-profiles/4/merge',
            data: { source_profile_id: 9, preview_digest: preview.preview_digest, reason: 'Same', digest: 'x' },
        })).toEqual([expect.stringContaining('POST /api/team-member-profiles/4/merge body: field `digest` is not accepted')]);
        expect(contractViolations(contract, {
            method: 'put', url: '/team-member-profiles/4/absences/7', data: { start_date: '2027-01-04', end_date: '2027-01-08', version: 3 },
        })).toEqual([
            'PUT /api/team-member-profiles/4/absences/7 body: required field `expected_version` is missing',
            'PUT /api/team-member-profiles/4/absences/7 body: revision field `version` is not accepted; the route takes `expected_version`',
        ]);
    });
});

type ContextInput = 'header' | 'body' | 'none';
type Write = { context: ContextInput; send: () => Promise<unknown> };
type ReadMethod =
    | 'getAll' | 'getByIteration' | 'getUniqueEmployees' | 'getProfiles' | 'getProfile' | 'getProfileMergePreview'
    | 'getProfileCapacity' | 'getWorkload' | 'getCapacity' | 'previewAgentDeletion' | 'previewBindingCleanup'
    | 'previewModelCleanup' | 'previewCleanup';
// The seed key route is not part of the admin contract.
type WriteMethod = Exclude<keyof typeof teamService, ReadMethod | 'bindProfileKey'>;

const digest = 'a'.repeat(64);
const member = { name: 'Ana', position: 'Developer', availability_percent: 80, professionalism_coefficient: 1, operational_utilization: 20 };

/** Every write the service sends, with where it puts the observed planning revisions. */
const writes: Record<WriteMethod, Write> = {
    create: { context: 'header', send: () => teamService.create(4, member, revisions) },
    update: { context: 'header', send: () => teamService.update(12, { availability_percent: 50 }, revisions) },
    delete: { context: 'header', send: () => teamService.delete(12, revisions) },
    addVacation: { context: 'header', send: () => teamService.addVacation(12, { start_date: '2027-01-04', end_date: '2027-01-08' }, revisions) },
    deleteVacation: { context: 'header', send: () => teamService.deleteVacation(7, revisions) },
    importVacationsCsv: { context: 'header', send: () => teamService.importVacationsCsv(4, 'member_id,start_date,end_date', revisions) },
    importFromText: { context: 'body', send: () => teamService.importFromText(4, '-- "Ana" Developer 100 1.0 20', revisions, [3], [null]) },
    createProfile: { context: 'none', send: () => teamService.createProfile({ display_name: 'Ana', automation_enabled: false, profile_kind: 'human', assignment_modes: [] }) },
    updateProfile: { context: 'header', send: () => teamService.updateProfile(4, { headline: 'Builder' }, revisions) },
    deleteProfile: { context: 'header', send: () => teamService.deleteProfile(4, revisions) },
    mergeProfile: { context: 'body', send: () => teamService.mergeProfile(4, preview, 'Same person') },
    createProfileSkill: { context: 'header', send: () => teamService.createProfileSkill(4, skill, revisions) },
    updateProfileSkill: { context: 'header', send: () => teamService.updateProfileSkill(4, 12, { level: 5 }, revisions) },
    deleteProfileSkill: { context: 'header', send: () => teamService.deleteProfileSkill(4, 12, revisions) },
    archiveAgent: { context: 'none', send: () => teamService.archiveAgent(3, digest) },
    deleteAgent: { context: 'none', send: () => teamService.deleteAgent(3, digest) },
    cleanBindings: { context: 'none', send: () => teamService.cleanBindings(digest) },
    cleanModels: { context: 'none', send: () => teamService.cleanModels(digest) },
    cleanDirectory: { context: 'none', send: () => teamService.cleanDirectory(digest) },
};

describe('team writes put the observed revisions where the admin contract takes them', () => {
    it.each(Object.entries(writes))('%s', async (_name, { context, send }) => {
        await send();
        const call = sentCall();
        expectContractCall(contract, call);
        const header = (call.headers as Record<string, string> | undefined)?.['X-Expected-Revisions'];
        const body = (call.data as { expected_revisions?: unknown } | undefined)?.expected_revisions;
        expect({ header: header !== undefined, body: body !== undefined })
            .toEqual({ header: context === 'header', body: context === 'body' });
        if (header !== undefined) {
            expect(JSON.parse(header)).toEqual(revisions);
            const path = new RegExp(`^/api${call.url.replace(/\/\d+(?=\/|$)/g, '/\\{[a-z_]+\\}')}$`);
            const declared = Object.entries(contract.paths).find(([template]) => path.test(template))?.[1][call.method]?.parameters;
            expect(declared?.filter((parameter) => parameter.in === 'header').map((parameter) => parameter.name))
                .toContain('X-Expected-Revisions');
        }
    });
});
