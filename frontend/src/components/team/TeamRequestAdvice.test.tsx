/**
 * What the Team page advises after a refused or failed request has to work for whoever reads it: in a trusted-local
 * workspace and with managed sign-in, without dropping what was typed, and without saying how a change ended when
 * the page does not know.
 */
import { act, screen, waitFor } from '@testing-library/react';
import { AxiosError } from 'axios';
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../../test/adminAccessMock';
import { adminIdentity, confirmedLocalIdentity } from '../../test/identityFixtures';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { describeRequestFailure } from '../../features/agentTeamSetup/requestFailure';
import type { AgentTeamStatus } from '../../types/agent';
import AgentManifestWorkflow from './AgentManifestWorkflow';
import { AgentTeamRemovalDialog } from './AgentTeamRemovalDialog';
import { AgentTeams } from './AgentTeams';
import { AgentWaitingRemovalDialog } from './AgentWaitingRemovalDialog';
import { IdentityChangeRemedy } from './IdentityChangeRemedy';
import { PMProjectOwnership } from './PMProjectOwnership';

const service = vi.hoisted(() => ({
    getAgentTeamStatus: vi.fn(), getAgentTeamSetupTargets: vi.fn(), getAgentTeamStartingPoints: vi.fn(), renameAgentTeam: vi.fn(),
    previewAgentTeamRemoval: vi.fn(), removeAgentTeam: vi.fn(), previewWaitingAgentRemoval: vi.fn(), removeWaitingAgent: vi.fn(),
    getPMProjectOwners: vi.fn(), setPMProjectOwner: vi.fn(), transferPrimaryPM: vi.fn(), acknowledgeRuntimeIdentityChange: vi.fn(),
}));
const projects = vi.hoisted(() => ({ getAll: vi.fn() }));
vi.mock('../../services/agentService', () => ({ agentService: service }));
vi.mock('../../services/projectService', () => ({ projectService: projects }));
vi.mock('../../hooks/useAdminAccess', () => ({
    useAdminAccess: () => adminAccess({ hasAdminAccess: true }),
    useKeylessReader: () => keylessReader({ settings: false, workViews: false }),
}));

type Language = 'en' | 'ru';
const t = (key: string, options?: Record<string, unknown>) => i18n.t(`agentTeamSetup.${key}`, options ?? {}) as string;
const useLanguage = async (language: Language) => { await act(async () => { await i18n.changeLanguage(language); }); };

const answered = (status: number, data: unknown) => new AxiosError('Refused', 'ERR_BAD_REQUEST', undefined, undefined,
    { status, data, headers: {}, statusText: '', config: {} as never });
const coded = (code: string, status = 409) => answered(status, { detail: { code, message: 'Said in English' } });
const uncoded = (status: number) => answered(status, { detail: 'Said in English' });
const noAnswer = () => new AxiosError('Network Error', 'ERR_NETWORK', undefined, {});
/** The text a person reads without opening a disclosure. */
const primaryText = (element: HTMLElement) => {
    const copy = element.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(details => details.remove());
    return copy.textContent ?? '';
};
const said = (error: unknown, write = false) => describeRequestFailure(i18n.t.bind(i18n), i18n, error, write).lines.join(' ');

beforeAll(async () => { await ensureLanguageResources('ru'); });
afterEach(async () => { await useLanguage('en'); });

// ---- the sentences themselves ----

/** One way in for every refusal of access: a worker key kept in the tab, an ended admin view or a missing role. */
const RESTORE = {
    en: [/Copy anything you typed/, /agent key, clear it under Settings → Access/, /in a new tab/, /turn on the admin view, or who can/, /after half a minute/],
    ru: [/Скопируйте то, что ввели/, /ключ агента, очистите его в разделе «Настройки → Доступ»/, /в новой вкладке/, /режим администратора или кто может/, /через полминуты/],
};
const NO_SIGN_IN_ADVICE = { en: /Ask an operator|sign in as one|workspace owner|Sign in again|Sign out/i, ru: /Попросите|Обратитесь|Войдите|Выйдите/i };

describe.each(['en', 'ru'] as const)('advice after a refusal of access in %s', language => {
    beforeEach(async () => { await useLanguage(language); });

    it.each([
        ['operator_required', 403], ['workspace_role_required', 403], ['permission_denied', 403], ['agent_permission_denied', 403],
        ['read_only_credential', 403], ['authentication_required', 401], ['conflicting_credentials', 401],
    ])('gives %s a way that works with and without sign-in', (code, status) => {
        const text = said(coded(code, status));
        for (const part of RESTORE[language]) expect(text).toMatch(part);
        expect(text).not.toMatch(NO_SIGN_IN_ADVICE[language]);
    });

    it.each([401, 403])('does the same for a %s without a code, for a read and a change', status => {
        for (const write of [false, true]) {
            const text = said(uncoded(status), write);
            for (const part of RESTORE[language]) expect(text).toMatch(part);
        }
    });

    it.each(['session_expired', 'session_revoked'])('has a signed-in person sign in again elsewhere after %s, so the page stays', code => {
        expect(said(coded(code, 401))).toMatch(language === 'en' ? /Sign in again in a new tab/ : /Войдите снова в новой вкладке/);
    });

    it('asks to repeat the action after a confirmation was set aside, not to turn on a view that is on', () => {
        const text = said(coded('step_up_required', 403), true);
        expect(text).toMatch(language === 'en' ? /Repeat the action, and confirm it when you are asked/ : /Повторите действие и подтвердите его/);
        expect(text).not.toMatch(language === 'en' ? /admin view again/ : /Снова включите/);
    });
});

const OWN_WORDS: Array<[string, number, Record<Language, [RegExp[], RegExp | null]>]> = [
    ['agent_team_member_holds_work', 409, {
        en: [[/Wait until the agent’s queued, accepted and running work has ended/, /project manager agent/, /review it first|reviewing it first/], /\bDrain\b/],
        ru: [[/Дождитесь окончания/, /менеджер проекта/], /Выведите агента/],
    }],
    ['agent_team_member_has_live_work', 409, {
        en: [[/project manager agent can take back/], /or release it/],
        ru: [[/менеджер проекта/], /или освободите её/],
    }],
    ['agent_team_name_revision_conflict', 409, {
        en: [[/select “Use the current revision”, then save yours again/], null],
        ru: [[/нажмите «Использовать текущую версию»/], null],
    }],
    ['agent_team_topology_revision_conflict', 409, {
        en: [[/make the change again\. Where the page offers a review/], /then apply/],
        ru: [[/внесите изменение ещё раз\. Если страница предлагает/], /и примените/],
    }],
    ['agent_team_actor_revision_conflict', 409, {
        en: [[/make the change again\. Where the page offers a review/], /then apply/],
        ru: [[/внесите изменение ещё раз\. Если страница предлагает/], /и примените/],
    }],
    ['agent_team_connect_manifest_conflict', 409, {
        en: [[/Correct your answers/], /listed here/],
        ru: [[/Исправьте ответы/], /перечисленное/],
    }],
    ['agent_resource_not_found', 404, {
        en: [[/server’s reason under “Server code” below/], /[Rr]eload/],
        ru: [[/причину от сервера под заголовком «Код сервера»/], /[Пп]ерезагрузите/],
    }],
    ['agent_state_conflict', 409, {
        en: [[/server’s reason under “Server code” below/], /[Rr]eload/],
        ru: [[/причину от сервера под заголовком «Код сервера»/], /[Пп]ерезагрузите/],
    }],
    ['agent_validation_error', 400, {
        en: [[/server’s reason under “Server code” below/], /[Rr]eload/],
        ru: [[/причину от сервера под заголовком «Код сервера»/], /[Пп]ерезагрузите/],
    }],
    ['agent_team_idempotency_conflict', 409, { en: [[/Review the change again/], /[Rr]eload/], ru: [[/Проверьте изменение/], /[Пп]ерезагрузите/] }],
    ['agent_team_idempotency_key_reused', 409, { en: [[/Check the identities shown now/], /[Rr]eload/], ru: [[/идентификатор/], /[Пп]ерезагрузите/] }],
    ['agent_team_member_not_found', 409, { en: [[/Check which members the team has now/], /[Rr]eload/], ru: [[/участники есть в команде сейчас/], /[Пп]ерезагрузите/] }],
    ['agent_team_runtime_identity_not_changed', 409, { en: [[/Check the agent as it is now/], /[Rr]eload/], ru: [[/текущее состояние агента/], /[Пп]ерезагрузите/] }],
    ['agent_team_topology_not_found', 409, { en: [[/Check which teams there are now/], /[Rr]eload/], ru: [[/какие команды есть сейчас/], /[Пп]ерезагрузите/] }],
    ['quota_coverage_changed', 409, { en: [[/Check them in Team › Quotas/], /[Rr]eload/], ru: [[/Проверьте их в разделе «Команда › Квоты»/], /[Пп]ерезагрузите/] }],
    ['request_integrity_required', 403, {
        en: [[/Wait half a minute and try again/, /copy what you typed and reload/], null],
        ru: [[/Подождите полминуты/, /скопируйте то, что ввели, и перезагрузите/], null],
    }],
];

describe.each(['en', 'ru'] as const)('advice that names what can be done, in %s', language => {
    beforeEach(async () => { await useLanguage(language); });

    it.each(OWN_WORDS)('%s', (code, status, wanted) => {
        const [parts, never] = wanted[language];
        const text = said(coded(code, status));
        for (const part of parts) expect(text).toMatch(part);
        if (never) expect(text).not.toMatch(never);
    });

    it.each([
        ['no answer to a change', noAnswer(), true],
        ['a proxy that did not confirm a change', uncoded(502), true],
        ['a 404 without a code', uncoded(404), false],
        ['a refusal without a code', uncoded(409), false],
        ['a code the page does not know', coded('rule_from_a_newer_server'), false],
    ] as const)('never sends a person to reload after %s', (_name, error, write) => {
        const text = said(error, write);
        expect(text).not.toMatch(language === 'en' ? /reload/i : /перезагруз/i);
    });

    it('allows that what a request names is gone, as after a removal whose answer was lost', () => {
        expect(said(uncoded(404))).toMatch(language === 'en' ? /may have been removed/ : /возможно, это уже удалено/);
    });

    it('says that a code is unknown without saying how the request ended', () => {
        const text = said(coded('rule_from_a_newer_server', 500), true);
        expect(text).not.toMatch(language === 'en' ? /could not|refused|failed/i : /не выполнил|отклонил|не удалось/i);
        expect(text).toContain(t('requestFailure.unknownOutcome'));
    });

    // What the team routes answer for a reason they did not get, or could not use.
    const reasonItem = (type: string) => ({ type, loc: ['header', 'X-Agent-Rationale'], msg: 'Words of the server' });
    const structured = (code: string) => answered(400, { detail: { code, message: 'Words of the server' } });

    it.each([
        ['an empty reason', answered(400, { detail: { code: 'agent_validation_error', message: 'Words of the server', errors: [reasonItem('string_too_short')] } })],
        ['a missing reason header', answered(422, { detail: [reasonItem('missing')] })],
    ])('says of %s that the server received none, and asks for nothing the page cannot do', (_name, error) => {
        const failure = describeRequestFailure(i18n.t.bind(i18n), i18n, error, true);
        expect(failure.lines).toEqual([t('requestFailure.reasonNotReceived')]);
        expect(failure.lines[0]).toMatch(language === 'en' ? /may be older than this page/ : /сервер старее этой страницы/);
        expect(failure.lines[0]).not.toMatch(/Latin|латин|X-Agent|Add this field|Добавьте/i);
        expect(failure.messages).toEqual([]);
    });

    it.each(['agent_rationale_malformed', 'agent_rationale_unprintable'])('words %s and keeps the server text out of the sentences', code => {
        const failure = describeRequestFailure(i18n.t.bind(i18n), i18n, structured(code), true);
        expect(failure.lines).toEqual([t(`refusals.${code}.label`), t(`refusals.${code}.recovery`)]);
        expect(failure.codes).toEqual([code]);
        expect(failure.messages).toEqual([]);
    });

    it('does not tell a person to repeat an acknowledgement just because the status was read again', () => {
        expect(t('runtimeIdentity.remedy.reread')).not.toMatch(language === 'en' ? /try again|repeat/i : /повторите/i);
    });

    it('has no sentence about a reload that does not say first what to keep', () => {
        const catalog = i18n.getResourceBundle(language, 'translation').agentTeamSetup as Record<string, unknown>;
        const sentences: Array<[string, string]> = [];
        const walk = (value: unknown, path: string) => {
            if (typeof value === 'string') sentences.push([path, value]);
            else if (value && typeof value === 'object') for (const [key, nested] of Object.entries(value)) walk(nested, `${path}.${key}`);
        };
        for (const group of ['refusals', 'requestFailure', 'codes', 'schemaErrors']) walk(catalog[group], group);
        const [reload, keep] = language === 'en' ? [/reload/i, /copy/i] : [/перезагруз/i, /скопируй/i];

        expect(sentences.filter(([, text]) => reload.test(text) && !keep.test(text)).map(([path]) => path)).toEqual([]);
    });
});

// ---- the page in a trusted-local workspace and with managed sign-in ----

const saved = { schema_version: 'agent-team-master-v1', topology_key: 'team' };
const status = {
    schema_version: 'agent-team-status-v1', topology_key: 'team', topology_revision: 4, manifest_digest: 'a'.repeat(64),
    topology_state: 'blocked', runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], steps: [], members: [],
    pending_action_ids: [], can_mutate: true, next_action: '',
} as AgentTeamStatus;
const manager = (actor_key: string, primary_pm: boolean) => ({
    actor_key, actor_name: actor_key, display_name: actor_key, role: 'pm', configured: true, primary_pm, enabled: true, lifecycle_state: 'runtime_ready',
});
const owned = { ...status, members: [manager('first', true), manager('second', false)] } as unknown as AgentTeamStatus;
const changedIdentity = {
    ...status,
    members: [{
        actor_key: 'worker', actor_id: 9,
        runtime_identity: { state: 'changed', previous_instance_id: 'rti-1', acknowledged_instance_id: 'rti-2' },
    }],
} as unknown as AgentTeamStatus;

beforeEach(() => {
    vi.resetAllMocks();
    service.getAgentTeamSetupTargets.mockResolvedValue([
        { topology_key: 'team', topology_revision: 4, display_name: 'Delivery', name_revision: 1, members: [{ actor_key: 'worker', actor_id: 9 }] },
    ]);
    service.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template: saved });
    service.getAgentTeamStatus.mockResolvedValue(status);
    service.previewAgentTeamRemoval.mockResolvedValue({ revision: 'r', agents: [], assignments: 0, runs: 0, claims: 0 });
    service.previewWaitingAgentRemoval.mockResolvedValue({ revision: 'r', blocker: null });
    projects.getAll.mockResolvedValue([{ id: 7, name: 'Harbor' }]);
    service.getPMProjectOwners.mockResolvedValue([{ project_id: 7, actor_key: null, revision: 0 }]);
});

const MODES = [['a trusted-local workspace', confirmedLocalIdentity()], ['managed sign-in', adminIdentity()]] as const;
const CASES = (['en', 'ru'] as const).flatMap(language => MODES.map(([mode, identity]) => [language, mode, identity] as const));

describe.each(CASES)('the status read refused in %s with %s', (language, _mode, identity) => {
    beforeEach(async () => { await useLanguage(language); });

    it.each([
        ['for a missing role', coded('workspace_role_required', 403)],
        ['without a code', uncoded(403)],
    ])('gives the way to the admin view %s, and names no admin key', async (_name, refusal) => {
        service.getAgentTeamStatus.mockRejectedValue(refusal);
        const view = renderWithProviders(<AgentManifestWorkflow />, { identity });
        await view.user.click(await screen.findByText(t('diagnostics'), { selector: 'summary' }));

        const alert = await screen.findByRole('alert');
        for (const part of RESTORE[language]) expect(primaryText(alert)).toMatch(part);
        expect(primaryText(alert)).not.toMatch(language === 'en' ? /admin(istrator)? key/i : /ключ администратора/i);
    });
});

/** The answers a change can lose: nothing at all, a proxy page, an unknown failure and a database that stopped answering. */
const LOST = [
    ['no answer', noAnswer(), 'requestFailure.noAnswerWrite'],
    ['a proxy page', uncoded(502), 'requestFailure.unavailableWrite'],
    ['an unknown server failure', coded('rule_from_a_newer_server', 500), 'requestFailure.unknownOutcome'],
    ['an unreachable database', coded('database_unavailable', 503), 'requestFailure.unknownOutcome'],
] as const;
const FAILED_WORDS = { en: /Could not|was not|failed|Unable to/i, ru: /Не удалось|не выполнен|не подтверждено|не подтверждён/i };

/** Each change the page makes outside setup, up to the answer of its request. */
const CHANGES = {
    rename: {
        request: service.renameAgentTeam, lead: 'teamManagement.renameFailed',
        send: async () => {
            const view = renderWithProviders(<AgentTeams teamKey="team" onTeamRemoved={() => {}} />);
            await view.user.click(await screen.findByRole('button', { name: t('teamManagement.rename') }));
            const name = screen.getByRole('textbox', { name: t('teamManagement.name') });
            await view.user.clear(name);
            await view.user.type(name, 'My new name{Enter}');
        },
    },
    removal: {
        request: service.removeAgentTeam, lead: 'removal.failed',
        send: async () => {
            const view = renderWithProviders(<AgentTeamRemovalDialog teamKey="team" onClose={() => {}} onRemoved={() => {}} />);
            const confirm = await screen.findByRole('button', { name: t('removal.confirm') });
            await waitFor(() => expect(confirm).toBeEnabled());
            await view.user.click(confirm);
        },
    },
    'waiting removal': {
        request: service.removeWaitingAgent, lead: 'teamManagement.removeFailed',
        send: async () => {
            const actor = { actor_key: 'worker', display_name: 'Worker' } as never;
            const view = renderWithProviders(<AgentWaitingRemovalDialog teamKey="team" teamName="Delivery" actor={actor} onClose={() => {}} onRemoved={() => {}} />);
            const confirm = await screen.findByRole('button', { name: t('teamManagement.removeAgent') });
            await waitFor(() => expect(confirm).toBeEnabled());
            await view.user.click(confirm);
        },
    },
    'project owner': {
        request: service.setPMProjectOwner, lead: 'pm.ownerFailed',
        send: async () => {
            const view = renderWithProviders(<PMProjectOwnership status={owned} />);
            await view.user.click(screen.getByText(t('pm.projects')));
            await view.user.selectOptions(await screen.findByRole('combobox', { name: t('pm.owner') }), 'second');
            await view.user.click(screen.getByRole('button', { name: t('pm.saveOwner') }));
        },
    },
    'primary role': {
        request: service.transferPrimaryPM, lead: 'pm.transferFailed',
        send: async () => {
            const view = renderWithProviders(<PMProjectOwnership status={owned} />);
            await view.user.click(screen.getByText(t('pm.projects')));
            await view.user.click(screen.getByText(t('pm.transfer'), { selector: 'summary' }));
            await view.user.selectOptions(screen.getByRole('combobox', { name: t('pm.newPrimary') }), 'second');
            await view.user.click(screen.getByRole('button', { name: t('pm.transfer') }));
        },
    },
    'identity acknowledgement': {
        request: service.acknowledgeRuntimeIdentityChange, lead: 'runtimeIdentity.remedy.failed',
        send: async () => {
            service.getAgentTeamStatus.mockResolvedValue(changedIdentity);
            const view = renderWithProviders(<IdentityChangeRemedy actorId={9} />);
            await view.user.click(await screen.findByRole('button', { name: t('runtimeIdentity.remedy.acknowledge') }));
        },
    },
};

describe.each(['en', 'ru'] as const)('a change outside setup whose answer is lost, in %s', language => {
    beforeEach(async () => { await useLanguage(language); });

    describe.each(Object.entries(CHANGES))('%s', (_name, change) => {
        it.each(LOST)('says nothing about how it ended after %s', async (_answer, error, sentence) => {
            change.request.mockRejectedValue(error);

            await change.send();

            const alert = await screen.findByRole('alert');
            expect(primaryText(alert)).toContain(t(sentence));
            expect(primaryText(alert)).not.toContain(t(change.lead));
            expect(primaryText(alert)).not.toMatch(FAILED_WORDS[language]);
            expect(primaryText(alert)).not.toContain(i18n.t('queryFeedback.title'));
            expect(primaryText(alert)).not.toContain(t('runtimeIdentity.remedy.reread'));
        });

        it.each([
            ['the server refused it', coded('agent_team_action_stale')],
            ['maintenance refused it', coded('maintenance_mode', 503)],
        ])('still says that it was not done when %s', async (_why, error) => {
            change.request.mockRejectedValue(error);

            await change.send();

            const alert = await screen.findByRole('alert');
            expect(primaryText(alert)).toContain(t(change.lead));
            expect(primaryText(alert)).not.toContain(i18n.t('queryFeedback.title'));
        });
    });

    it.each([
        ['a team', 'removal.failed', service.previewAgentTeamRemoval, () => <AgentTeamRemovalDialog teamKey="team" onClose={() => {}} onRemoved={() => {}} />],
        ['a waiting agent', 'teamManagement.removeFailed', service.previewWaitingAgentRemoval,
            () => <AgentWaitingRemovalDialog teamKey="team" teamName="Delivery" actor={{ actor_key: 'worker', display_name: 'Worker' } as never} onClose={() => {}} onRemoved={() => {}} />],
    ])('does not call a failed read before removing %s a failed removal', async (_name, lead, preview, dialog) => {
        // After a removal whose answer was lost, Retry reads what is no longer there.
        preview.mockRejectedValue(coded('agent_resource_not_found', 404));

        renderWithProviders(dialog());

        const alert = await screen.findByRole('alert');
        expect(primaryText(alert)).not.toContain(t(lead));
        expect(primaryText(alert)).toContain(t('refusals.agent_resource_not_found.label'));
    });
});
