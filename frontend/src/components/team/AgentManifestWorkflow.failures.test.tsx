import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AxiosError } from 'axios';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../../test/adminAccessMock';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { AgentTeamStatus } from '../../types/agent';
import AgentManifestWorkflow from './AgentManifestWorkflow';

const service = vi.hoisted(() => ({
    getAgentTeamStatus: vi.fn(),
    getAgentTeamSetupTargets: vi.fn(),
    getAgentTeamStartingPoints: vi.fn(),
    validateAgentTeamMaster: vi.fn(),
    planAgentTeamMaster: vi.fn(),
    applyAgentTeamAction: vi.fn(),
    applyAgentTeamActions: vi.fn(),
}));

vi.mock('../../services/agentService', () => ({ agentService: service }));
vi.mock('../../hooks/useAdminAccess', () => ({
    useAdminAccess: () => adminAccess({ hasAdminAccess: true }),
    useKeylessReader: () => keylessReader({ settings: false, workViews: false }),
}));

const status: AgentTeamStatus = {
    schema_version: 'agent-team-status-v1', topology_key: 'delivery-team', topology_revision: 4, manifest_digest: 'a'.repeat(64),
    topology_state: 'blocked', runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], steps: [], members: [],
    pending_action_ids: [], can_mutate: true, next_action: '',
};
const saved = { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' };
const typed = '{\n  "schema_version": "agent-team-master-v1",\n  "topology_key": "delivery-team",\n  "note": "typed by a person"\n}';
const action = {
    action_id: 'update-worker', action_digest: 'd'.repeat(64), reconciliation_class: 'safe_update', operation: 'update_member',
    actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 4, before: null, after: null,
    preconditions: {}, blocker_code: null, requires_explicit_confirmation: true, authority_change: true,
};
const plan = {
    schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
    manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [], actions: [action],
};

const answered = (code: number, data: unknown) => new AxiosError('Refused', 'ERR_BAD_REQUEST', undefined, undefined,
    { status: code, data, headers: {}, statusText: '', config: {} as never });
const coded = (code: string, message = 'The server said it in English', status_ = 409) => answered(status_, { detail: { code, message } });
const proxyPage = () => answered(502, '<html><body><h1>502 Bad Gateway</h1></body></html>');
const noAnswer = () => new AxiosError('Network Error', 'ERR_NETWORK', undefined, {});

/** What a browser does with the focus of a control it disables: it goes to the page body. */
const dropFocus = () => {
    const spot = document.body.appendChild(document.createElement('button'));
    spot.focus();
    spot.remove();
};
/** The text a person reads without opening a disclosure. */
const primaryText = (element: HTMLElement) => {
    const copy = element.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(details => details.remove());
    return copy.textContent ?? '';
};
const t = (key: string, options?: Record<string, unknown>) => i18n.t(`agentTeamSetup.${key}`, options ?? {}) as string;

const useLanguage = async (language: 'en' | 'ru') => {
    await ensureLanguageResources('ru');
    await act(async () => { await i18n.changeLanguage(language); });
};

const openDetails = async (label: string) => {
    const summary = await screen.findByText(t(label), { selector: 'summary' });
    if (!summary.closest('details')?.open) await userEvent.setup().click(summary);
    return summary.closest('details')!;
};

/** A person's draft, with a place in it marked and the editor scrolled. */
const writeDraft = async () => {
    await openDetails('editJson');
    const editor = await screen.findByRole('textbox', { name: t('secretFreeJson') }) as HTMLTextAreaElement;
    fireEvent.change(editor, { target: { value: typed } });
    editor.setSelectionRange(5, 19);
    editor.scrollTop = 37;
    return editor;
};
const expectDraftKept = (editor: HTMLTextAreaElement) => {
    expect(screen.getByRole('textbox', { name: t('secretFreeJson') })).toBe(editor);
    expect(editor).toHaveValue(typed);
    expect([editor.selectionStart, editor.selectionEnd, editor.scrollTop]).toEqual([5, 19, 37]);
};

const cases = [
    { name: 'a known code', error: () => coded('agent_team_action_stale'), lines: ['refusals.agent_team_action_stale.label', 'refusals.agent_team_action_stale.recovery'], code: 'agent_team_action_stale', message: null },
    { name: 'a code the page does not know', error: () => coded('agent_team_rule_from_a_newer_server'), lines: ['requestFailure.unknownCode'], code: 'agent_team_rule_from_a_newer_server', message: 'The server said it in English' },
    { name: 'a server without codes', error: () => answered(409, { detail: 'The team is busy' }), lines: ['requestFailure.refused'], code: null, message: 'The team is busy' },
] as const;

beforeEach(() => {
    vi.resetAllMocks();
    service.getAgentTeamSetupTargets.mockResolvedValue([{ topology_key: 'delivery-team', topology_revision: 4 }]);
    service.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template: saved });
    service.getAgentTeamStatus.mockResolvedValue(status);
    service.validateAgentTeamMaster.mockResolvedValue({ valid: true, blocker_codes: [] });
    service.planAgentTeamMaster.mockResolvedValue(plan);
});
afterEach(async () => { await useLanguage('en'); });

const refuseWith = (mock: ReturnType<typeof vi.fn>, error: AxiosError) => {
    mock.mockImplementation(async () => { dropFocus(); throw error; });
};

describe.each(['en', 'ru'] as const)('a refused team request in %s', language => {
    beforeEach(async () => { await useLanguage(language); });

    const failed = [
        ...cases,
        { name: 'a proxy error page', error: proxyPage, lines: ['requestFailure.unavailable'], code: null, message: 'HTTP 502' },
        { name: 'no answer', error: noAnswer, lines: ['requestFailure.noAnswer'], code: null, message: null },
    ] as const;

    it.each(failed)('says what happened to a plan refused with $name, and keeps what was typed', async ({ error, lines, code, message }) => {
        const user = userEvent.setup();
        refuseWith(service.planAgentTeamMaster, error());
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await writeDraft();
        const review = screen.getByRole('button', { name: t('reviewChanges') });

        await user.click(review);

        const alert = await screen.findByRole('alert');
        for (const line of lines) expect(within(alert).getByText(t(line))).toBeVisible();
        if (code) {
            expect(within(alert).getByText(code)).not.toBeVisible();
            expect(primaryText(alert)).not.toContain(code);
        }
        if (message) {
            expect(within(alert).getByText(message.startsWith('HTTP') ? message : t('connect.serverReason', { reason: message }))).not.toBeVisible();
        }
        expect(primaryText(alert)).not.toContain('The server said it in English');
        expectDraftKept(editor);
        await waitFor(() => expect(review).toHaveFocus());
    });

    const failedApply = [
        ...cases,
        { name: 'a proxy error page', error: proxyPage, lines: ['requestFailure.unavailableWrite'], code: null, message: 'HTTP 502' },
        { name: 'no answer', error: noAnswer, lines: ['requestFailure.noAnswerWrite'], code: null, message: null },
    ] as const;

    it.each(failedApply)('says what happened to an apply refused with $name, and keeps the reason and confirmation', async ({ error, lines, code }) => {
        const user = userEvent.setup();
        refuseWith(service.applyAgentTeamAction, error());
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await writeDraft();
        await user.click(screen.getByRole('button', { name: t('reviewChanges') }));
        const rationale = await screen.findByRole('textbox', { name: t('rationale') });
        fireEvent.change(rationale, { target: { value: 'Because the person says so' } });
        const names = { action: t('operations.updateMember'), actor: 'backend-worker' };
        const confirm = screen.getByRole('checkbox', { name: t('confirmActionFor', names) });
        await user.click(confirm);
        editor.setSelectionRange(5, 19);
        editor.scrollTop = 37;
        const apply = screen.getByRole('button', { name: t('applyActionFor', names) });

        await user.click(apply);

        const alert = await screen.findByRole('alert');
        for (const line of lines) expect(within(alert).getByText(t(line))).toBeVisible();
        if (code) expect(primaryText(alert)).not.toContain(code);
        expectDraftKept(editor);
        expect(rationale).toHaveValue('Because the person says so');
        expect(confirm).toBeChecked();
        await waitFor(() => expect(apply).toHaveFocus());
    });

    it.each(failed)('says what happened to the status read refused with $name, and keeps the draft', async ({ error, lines, code }) => {
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await writeDraft();
        const diagnostics = await openDetails('diagnostics');
        const refused = error();
        service.getAgentTeamStatus.mockImplementation(async () => { dropFocus(); throw refused; });

        await user.click(within(diagnostics).getByRole('button', { name: i18n.t('actions.refresh') }));

        const alert = await within(diagnostics).findByRole('alert');
        for (const line of lines) expect(within(alert).getByText(t(line))).toBeVisible();
        if (code) expect(primaryText(alert)).not.toContain(code);
        expectDraftKept(editor);
        // The Refresh button gave way to Retry, which takes its focus. A refused sign-in offers no retry.
        await waitFor(() => expect(within(alert).getByRole('button', { name: i18n.t('queryFeedback.retry') })).toHaveFocus());
    });

    it.each(cases)('says why the saved configuration could not be read, refused with $name', async ({ error, lines, code }) => {
        service.getAgentTeamStartingPoints.mockRejectedValue(error());

        renderWithProviders(<AgentManifestWorkflow />);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('start.unavailable'))).toBeVisible();
        for (const line of lines) expect(within(alert).getByText(t(line))).toBeVisible();
        if (code) expect(primaryText(alert)).not.toContain(code);
    });
});

describe('a refused team request', () => {
    it('lists the rules a 400 names, with no envelope sentence or server code in view', async () => {
        const user = userEvent.setup();
        service.planAgentTeamMaster.mockRejectedValue(answered(400, { detail: {
            code: 'agent_validation_error', message: 'Plan exceeds 131072 bytes',
            errors: [{ type: 'value_error', loc: [], msg: 'Plan exceeds 131072 bytes', code: 'plan_too_large', params: { maximum: 131072 } }],
        } }));
        renderWithProviders(<AgentManifestWorkflow />);
        await writeDraft();

        await user.click(screen.getByRole('button', { name: t('reviewChanges') }));

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('schemaErrors.rules.plan_too_large', { maximum: 131072 }))).toBeVisible();
        expect(primaryText(alert)).not.toMatch(/plan_too_large|agent_validation_error|Plan exceeds/);
        expect(within(alert).getByText('plan_too_large')).not.toBeVisible();
    });

    it('follows a change of language while it is on screen', async () => {
        const user = userEvent.setup();
        service.planAgentTeamMaster.mockRejectedValue(coded('agent_team_action_stale'));
        renderWithProviders(<AgentManifestWorkflow />);
        await writeDraft();
        await user.click(screen.getByRole('button', { name: t('reviewChanges') }));
        expect(await screen.findByText(t('refusals.agent_team_action_stale.label'))).toBeVisible();

        await useLanguage('ru');

        expect(screen.getByText(t('refusals.agent_team_action_stale.label'))).toBeVisible();
    });

    it('words the page\'s own check of a draft that holds a secret, on its line', async () => {
        await useLanguage('ru');
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await writeDraft();
        fireEvent.change(editor, { target: { value: '{\n  "token": "abc"\n}' } });

        await user.click(screen.getByRole('button', { name: t('reviewChanges') }));

        const alert = screen.getByRole('alert');
        expect(within(alert).getByText(t('schemaErrors.rules.secret_field_forbidden', { path: 'token' }))).toBeVisible();
        expect(alert).not.toHaveTextContent('Secret-bearing');
        expect(service.validateAgentTeamMaster).not.toHaveBeenCalled();
    });

    it('says why a member change in a receipt is blocked', async () => {
        const user = userEvent.setup();
        service.applyAgentTeamAction.mockResolvedValue({
            schema_version: 'agent-team-apply-receipt-v1', apply_id: 'e'.repeat(32), topology_key: 'delivery-team',
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), expected_topology_revision: 4, resulting_topology_revision: 4,
            status: 'blocked', replayed: false, pending_action_ids: [], blocker_codes: [],
            receipts: [{ ...action, status: 'blocked', blocker_code: 'member_has_live_work', next_action: null }],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        await writeDraft();
        await user.click(screen.getByRole('button', { name: t('reviewChanges') }));
        fireEvent.change(await screen.findByRole('textbox', { name: t('rationale') }), { target: { value: 'Because the person says so' } });
        const names = { action: t('operations.updateMember'), actor: 'backend-worker' };
        await user.click(screen.getByRole('checkbox', { name: t('confirmActionFor', names) }));

        await user.click(screen.getByRole('button', { name: t('applyActionFor', names) }));

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('codes.member_has_live_work.label'))).toBeVisible();
        expect(within(alert).getByText(t('codes.member_has_live_work.recovery'))).toBeVisible();
        expect(within(alert).getByText('member_has_live_work')).not.toBeVisible();
    });
});

describe('other failures of the setup page', () => {
    it('words a failed read of the saved teams', async () => {
        service.getAgentTeamSetupTargets.mockRejectedValue(proxyPage());

        renderWithProviders(<AgentManifestWorkflow />);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('loadTeamsFailed'))).toBeVisible();
        expect(within(alert).getByText(t('requestFailure.unavailable'))).toBeVisible();
    });

    it('words a refused status read, coded or not, with the way to the admin view and no retry', async () => {
        service.getAgentTeamStatus.mockRejectedValue(coded('workspace_role_required', 'English', 403));
        const first = renderWithProviders(<AgentManifestWorkflow />);
        const alert = await within(await openDetails('diagnostics')).findByRole('alert');
        expect(within(alert).getByText(t('refusals.workspace_role_required.label'))).toBeVisible();
        expect(within(alert).getByText(t('requestFailure.restoreAccess'))).toBeVisible();
        expect(within(alert).queryByRole('button', { name: i18n.t('queryFeedback.retry') })).not.toBeInTheDocument();
        first.unmount();

        service.getAgentTeamStatus.mockRejectedValue(answered(403, { detail: 'English' }));
        renderWithProviders(<AgentManifestWorkflow />);
        const next = await within(await openDetails('diagnostics')).findByRole('alert');
        expect(within(next).getByText(t('requestFailure.notAllowed'))).toBeVisible();
        expect(within(next).getByText(t('requestFailure.restoreAccess'))).toBeVisible();
    });

    it.each([
        ['text that is not JSON', '{ "schema_version": ', 'schemaErrors.types.json_invalid', {}],
        ['a file that is not one object', '[1]', 'requestFailure.notAnObject', {}],
        ['a file that holds a key', '{ "note": "Bearer abcdefghijklmnop" }', 'schemaErrors.rules.secret_value_forbidden', { path: 'note' }],
    ])('words the page\'s own check of an imported %s in Russian', async (_name, content, key, options) => {
        await useLanguage('ru');
        renderWithProviders(<AgentManifestWorkflow />);
        await writeDraft();

        await userEvent.setup().upload(screen.getByLabelText(t('import')), new File([content], 'team.json', { type: 'application/json' }));

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t(key, options))).toBeVisible();
        expect(primaryText(alert)).not.toMatch(/Unexpected|not allowed|must be one/);
        expect(screen.getByRole('textbox', { name: t('secretFreeJson') })).toHaveValue(typed);
    });
});
