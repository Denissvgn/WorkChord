import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityContext } from '../../features/identity/identityContext';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { englishResources } from '../../i18n/resources.en';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import type { RefusalNextStep, Task } from '../../types/task';
import { getApiNextStep } from '../../utils/apiError';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskWorkPanel } from './TaskWorkPanel';

const service = await vi.hoisted(async () => (await import('../../test/taskServiceMock')).createTaskServiceMock());
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]) } }));

const resolved = {
    id: 42, iteration_id: null, project_id: 2, title: 'Human work', priority: 5, effort_days: null, effort_hours: null,
    status: 'resolved', execution_mode: 'manual', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 3, children: [], dependencies: [],
    brief_revision: 2, artifact_revision: 1, assignee: { id: 7, name: 'Sam' },
    brief: { ...emptyTaskBrief(), acceptance_criteria: [{ id: 'criterion', revision: 1, text: 'Inspect the result', verification: '' }] },
} as Task;

const identity = (overrides: Partial<WorkspaceIdentity>): WorkspaceIdentity => ({ mode: 'managed', authenticated: true, configured: true,
    principal: { id: 9, kind: 'human', display_name: 'Olga' }, profile: null, workspace_role: 'owner', projects: {}, csrf_token: 'x', access: 'full', ...overrides });

const provenanceStep: RefusalNextStep = { kind: 'record_provenance', authority: 'owner_operator_project_manager_or_pm_agent',
    message: 'Link exactly one pull request to the task, or record who executed the work and its exact commits with Record provenance.',
    commands: { rest: 'POST /api/tasks/42/manual-provenance', mcp: 'agent_record_manual_provenance' }, ui_action: 'record_provenance' };
const ownerStep: RefusalNextStep = { kind: 'accept_as_owner', authority: 'workspace_owner_or_operator',
    message: 'Assign an agent verifier to review this work, or accept it as owner with a reason.',
    commands: { rest: 'POST /api/tasks/42/owner-acceptance' }, ui_action: 'accept_as_owner' };
const candidateBlocker = { code: 'verification_candidate_unverifiable', message: 'An exact submitted candidate is required.', next_step: provenanceStep };
const publisherBlocker = { code: 'verified_publisher_review_required', message: 'Use an assigned agent verifier for formal review.', next_step: ownerStep };
const recordable = { action: 'record_provenance', allowed: true, blockers: [] as { code: string; message: string }[] };
const actionsWith = (blocker: { code: string; message: string; next_step?: RefusalNextStep }, record = recordable) => ({ task_id: 42, version: 3, claim_generation: 0,
    running_run_ids: [], live_assignment_ids: [], actions: [{ action: 'review', allowed: false, blockers: [blocker] }, { action: 'accept_review', allowed: false, blockers: [blocker] }, record] });

const renderPanel = (who: WorkspaceIdentity, onUpdated = vi.fn()) => ({ onUpdated, ...renderWithProviders(
    <IdentityContext.Provider value={{ identity: who, refresh: vi.fn(), signOut: vi.fn() }}>
        <TaskWorkPanel task={resolved} disabled={false} draftKey={null} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={onUpdated} onReload={vi.fn()} />
    </IdentityContext.Provider>) });

describe('the next step beside a verification refusal', () => {
    beforeEach(async () => {
        vi.clearAllMocks();
        await i18n.changeLanguage('en');
        service.actions.mockResolvedValue(actionsWith(candidateBlocker));
        service.getDetail.mockResolvedValue({ task: { ...resolved, version: 4 }, reviewer_name: null });
        service.reviews.mockResolvedValue([]);
        service.recordProvenance.mockResolvedValue({ event_id: 1, task_version: 4 });
    });

    it('names the step and its commands beside the refusal and offers Record provenance to an owner', async () => {
        renderPanel(identity({}));
        expect((await screen.findAllByTestId('refusal-next-step'))[0]).toHaveTextContent(/Next step:.*Record who executed the work/);
        expect(screen.getAllByText('POST /api/tasks/42/manual-provenance').length).toBeGreaterThan(0);
        expect(screen.getByRole('button', { name: 'Record provenance' })).toBeDisabled();
        expect(screen.queryByRole('button', { name: 'Accept as owner' })).not.toBeInTheDocument();
    });

    it('records provenance with the keyboard alone, naming what is still missing, and refreshes the task', async () => {
        const { user, onUpdated } = renderPanel(identity({}));
        const button = await screen.findByRole('button', { name: 'Record provenance' });
        expect(button).toHaveAccessibleDescription(expect.stringContaining('Add the head commit URL.'));
        expect(screen.getByRole('textbox', { name: /Person ID/ })).toHaveValue('');
        await user.type(screen.getByRole('textbox', { name: /Person ID/ }), '9');
        const head = screen.getByRole('textbox', { name: /Head commit URL/ });
        for (let step = 0; step < 60 && document.activeElement !== head; step += 1) await user.tab();
        expect(head).toHaveFocus();
        await user.keyboard('https://github.com/acme/app/commit/abc1234');
        await user.tab(); await user.tab();
        await user.keyboard('https://github.com/acme/app/pull/7');
        await user.tab(); await user.tab();
        await user.keyboard('Delivered by hand');
        expect(button).toBeEnabled();
        await user.keyboard('{Enter}');
        await waitFor(() => expect(service.recordProvenance).toHaveBeenCalledWith(42, {
            expected_version: 3, artifact_revision: 1, executor: { kind: 'human', principal_id: 9 },
            head_commit_url: 'https://github.com/acme/app/commit/abc1234', commit_urls: [],
            pr_url: 'https://github.com/acme/app/pull/7', reason: 'Delivered by hand' }));
        await waitFor(() => expect(onUpdated).toHaveBeenCalledWith(expect.objectContaining({ version: 4 })));
    });

    it('sends an agent executor with its binding and every extra commit', async () => {
        const { user } = renderPanel(identity({}));
        await user.selectOptions(await screen.findByRole('combobox', { name: 'Who executed the work' }), 'agent');
        await user.type(screen.getByRole('textbox', { name: /Agent ID/ }), '5');
        await user.type(screen.getByRole('textbox', { name: /Model binding ID/ }), '8');
        await user.type(screen.getByRole('textbox', { name: /Head commit URL/ }), 'https://github.com/acme/app/commit/abc1234');
        await user.type(screen.getByRole('textbox', { name: /Other commits/ }), 'https://github.com/acme/app/commit/def5678{Enter}https://github.com/acme/app/commit/0a1b2c3');
        await user.type(screen.getByRole('textbox', { name: /Base commit URL/ }), 'https://github.com/acme/app/commit/9999999');
        await user.type(screen.getByRole('textbox', { name: /Why the work was executed/ }), 'Agent ran outside the platform');
        await user.click(screen.getByRole('button', { name: 'Record provenance' }));
        await waitFor(() => expect(service.recordProvenance).toHaveBeenCalledWith(42, expect.objectContaining({
            executor: { kind: 'agent', actor_id: 5, model_binding_id: 8 }, base_commit_url: 'https://github.com/acme/app/commit/9999999',
            commit_urls: ['https://github.com/acme/app/commit/def5678', 'https://github.com/acme/app/commit/0a1b2c3'] })));
    });

    it('shows a refusal of the record with its own next step and keeps what was typed', async () => {
        service.recordProvenance.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'manual_provenance_candidate_unverifiable',
            message: 'The head commit is not part of the pull request.', next_step: { ...provenanceStep, message: 'Correct the head commit so it belongs to the pull request.' } } } } });
        const { user } = renderPanel(identity({}));
        await user.type(await screen.findByRole('textbox', { name: /Person ID/ }), '9');
        await user.type(screen.getByRole('textbox', { name: /Head commit URL/ }), 'https://github.com/acme/app/commit/abc1234');
        await user.type(screen.getByRole('textbox', { name: /Pull request URL/ }), 'https://github.com/acme/app/pull/7');
        await user.type(screen.getByRole('textbox', { name: /Why the work was executed/ }), 'Because');
        await user.click(screen.getByRole('button', { name: 'Record provenance' }));
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent('The head commit is not part of the pull request.');
        expect(within(alert).getByTestId('refusal-next-step')).toHaveTextContent('Record who executed the work');
        expect(screen.getByRole('textbox', { name: /Why the work was executed/ })).toHaveValue('Because');
    });

    it('hides the form when the server says a record would be refused, and says why the step stands', async () => {
        service.actions.mockResolvedValue(actionsWith(candidateBlocker, { action: 'record_provenance', allowed: false,
            blockers: [{ code: 'manual_provenance_execution_recorded', message: 'This task has recorded agent execution.' }] }));
        renderPanel(identity({}));
        expect((await screen.findAllByTestId('refusal-next-step')).length).toBeGreaterThan(0);
        expect(screen.queryByRole('button', { name: 'Record provenance' })).not.toBeInTheDocument();
    });

    it('closes the form after a record and shows each step once', async () => {
        const { user } = renderPanel(identity({}));
        await user.type(await screen.findByRole('textbox', { name: /Person ID/ }), '9');
        await user.type(screen.getByRole('textbox', { name: /Head commit URL/ }), 'https://github.com/acme/app/commit/abc1234');
        await user.type(screen.getByRole('textbox', { name: /Pull request URL/ }), 'https://github.com/acme/app/pull/7');
        await user.type(screen.getByRole('textbox', { name: /Why the work was executed/ }), 'By hand');
        await user.click(screen.getByRole('button', { name: 'Record provenance' }));
        expect(await screen.findByText('Provenance recorded for the current artifact.')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Record provenance' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Record again' }));
        expect(screen.getByRole('button', { name: 'Record provenance' })).toBeInTheDocument();
        expect(screen.getAllByTestId('refusal-next-step')).toHaveLength(1);
    });

    it('offers Record provenance to a project manager who is only a workspace member', async () => {
        renderPanel(identity({ workspace_role: 'member', projects: { '2': 'manager' } }));
        expect(await screen.findByRole('button', { name: 'Record provenance' })).toBeInTheDocument();
    });

    it.each([
        ['a member', identity({ workspace_role: 'member', projects: { '2': 'editor' } }), /Only a signed-in workspace owner, operator or project manager can record provenance/],
        ['a trusted-local browser', identity({ mode: 'trusted_local', authenticated: false, principal: null, workspace_role: null }), /Nobody is signed in to this browser, so provenance cannot be recorded here/],
    ])('tells %s why it cannot record provenance and shows the step', async (_name, who, text) => {
        renderPanel(who);
        expect(await screen.findByText(text)).toBeInTheDocument();
        expect(screen.getAllByTestId('refusal-next-step').length).toBeGreaterThan(0);
        expect(screen.queryByRole('button', { name: 'Record provenance' })).not.toBeInTheDocument();
    });

    it('offers neither action to a paired observer', async () => {
        renderPanel(identity({ access: 'observe' }));
        expect((await screen.findAllByTestId('refusal-next-step')).length).toBeGreaterThan(0);
        expect(screen.queryByRole('button', { name: 'Record provenance' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Accept as owner' })).not.toBeInTheDocument();
    });

    it('offers Accept as owner and Record provenance for the verified-publisher refusal', async () => {
        service.actions.mockResolvedValue(actionsWith(publisherBlocker));
        renderPanel(identity({}));
        expect(await screen.findByRole('button', { name: 'Accept as owner' })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Record provenance' })).toBeInTheDocument();
        expect((await screen.findAllByTestId('refusal-next-step'))[0]).toHaveTextContent('Assign an agent verifier');
    });

    it('shows the next step of a refused Accept command', async () => {
        service.actions.mockResolvedValue({ ...actionsWith({ code: 'x', message: 'x' }), actions: [
            { action: 'review', allowed: true, blockers: [] }, { action: 'accept_review', allowed: true, blockers: [] }, recordable] });
        service.review.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'verification_candidate_unverifiable',
            message: 'An exact submitted candidate is required for acceptance.', next_step: provenanceStep } } } });
        const { user } = renderPanel(identity({}));
        await screen.findByRole('button', { name: 'Accept' });
        await user.type(screen.getByRole('textbox', { name: /^Reason/ }), 'Looks right');
        await user.selectOptions(screen.getByRole('combobox', { name: /Result: Inspect the result/ }), 'pass');
        await user.click(screen.getByRole('button', { name: 'Accept' }));
        expect(await screen.findByText('An exact submitted candidate is required for acceptance.')).toBeInTheDocument();
        expect(await screen.findByRole('button', { name: 'Record provenance' })).toBeInTheDocument();
    });

    it('renders the step and the form in Russian', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        renderPanel(identity({}));
        expect((await screen.findAllByTestId('refusal-next-step'))[0]).toHaveTextContent(/Следующий шаг:.*Запишите, кто выполнил работу/);
        expect(screen.getByRole('button', { name: 'Записать происхождение' })).toBeDisabled();
        expect(screen.getByRole('textbox', { name: /Ссылка на головной коммит/ })).toBeInTheDocument();
    });
});

describe('getApiNextStep', () => {
    it('reads the step from a structured detail and ignores a malformed one', () => {
        expect(getApiNextStep({ response: { data: { detail: { code: 'x', message: 'm', next_step: provenanceStep } } } })).toEqual(provenanceStep);
        expect(getApiNextStep({ response: { data: { detail: { next_step: { kind: 'k' } } } } })).toBeNull();
        expect(getApiNextStep({ response: { data: { detail: 'plain' } } })).toBeNull();
        expect(getApiNextStep(new Error('offline'))).toBeNull();
    });
});

const mergeStep = (remedy: string): RefusalNextStep => ({ kind: 'wait_for_delivery_merge', authority: 'any_signed_in_member',
    message: 'Server sentence.', commands: {}, ui_action: null, remedy });
const mergeHold = (remedy: string, reason = remedy) => ({ code: 'delivery_merge_pending' as const, reason: reason as 'open',
    message: 'Server sentence.', external_key: 'example/project#39', next_step: mergeStep(remedy) });
/** What is so, and what to do about it, as one reads them. */
const whatOf = (remedy: string) => i18n.t(`deliveryRefusals.mergeCase.${remedy}`);
const nextOf = (remedy: string) => `${i18n.t(`deliveryRefusals.mergeNext.${remedy}`)}${['draft', 'open', 'closed_unmerged', 'unconfirmed', 'not_linked'].includes(remedy)
    ? ` ${i18n.t('deliveryRefusals.catchUp')}` : ''}`;
const count = (text: string) => (document.body.textContent ?? '').split(text).length - 1;
/** Whether the text is anywhere outside a closed technical-details element. */
const shownOutsideDetails = (text: string) => {
    const copy = document.body.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(node => { if (node.querySelector(':scope > summary')?.textContent === i18n.t('deliveryRefusals.technicalDetails')) node.remove(); });
    return (copy.textContent ?? '').includes(text);
};
const technicalDetails = () => [...document.querySelectorAll('details')].filter(node => node.querySelector(':scope > summary')?.textContent === i18n.t('deliveryRefusals.technicalDetails'));
const actionsOf = (accept: Record<string, unknown>, review: Record<string, unknown> = { allowed: true, blockers: [] }, ...rest: object[]) => ({
    task_id: 42, version: 3, claim_generation: 0, running_run_ids: [], live_assignment_ids: [],
    actions: [{ action: 'review', ...review }, { action: 'accept_review', ...accept }, ...rest] });
const refused = (status: number, detail: unknown) => ({ response: { status, data: { detail } } });
const BLOCKER_CODES = Object.keys(englishResources.translation.deliveryRefusals.blockers).filter(code => !code.endsWith('_own'));
const NAMED = ['prerequisites_not_closed', 'task_replaced'];

const show = async (language: 'en' | 'ru', actions: unknown, who = identity({}), task: Task = resolved) => {
    await ensureLanguageResources(language);
    await i18n.changeLanguage(language);
    service.actions.mockResolvedValue(actions);
    return renderWithProviders(<IdentityContext.Provider value={{ identity: who, refresh: vi.fn(), signOut: vi.fn() }}>
        <TaskWorkPanel task={task} disabled={false} draftKey={null} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />
    </IdentityContext.Provider>);
};
const acceptAWork = async (user: ReturnType<typeof renderWithProviders>['user']) => {
    const accept = await screen.findByRole('button', { name: i18n.t('domain.accept') });
    await user.type(screen.getByRole('textbox', { name: i18n.t('domain.reason') }), 'Checked');
    await user.selectOptions(screen.getByLabelText(i18n.t('domain.resultFor', { criterion: 'Inspect the result' })), 'pass');
    await user.click(accept);
};

describe('why a review is refused, in the person\'s language', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        service.getDetail.mockResolvedValue({ task: resolved, reviewer_name: null });
        service.reviews.mockResolvedValue([]);
    });

    it.each(['closed_unmerged', 'draft'])('says what holds the merge before Accept records its wait: %s', async remedy => {
        await show('ru', actionsOf({ allowed: true, blockers: [], holds_for_merge: true, merge_hold: mergeHold(remedy) }));
        expect(await screen.findByRole('button', { name: i18n.t('domain.acceptAwaitingMerge') })).toBeInTheDocument();
        expect(screen.getByText('Слияние example/project#39 ещё не подтверждено. Приёмка будет записана как «принято, ждёт слияния»: задача останется реализованной и закроется только после того, как WorkChord подтвердит это слияние. Зависящая от неё работа начнётся после этого.')).toBeInTheDocument();
        expect(screen.getByText(whatOf(remedy))).toBeInTheDocument();
        expect(screen.getByTestId('refusal-next-step')).toHaveTextContent(nextOf(remedy));
        expect(count(whatOf(remedy === 'draft' ? 'closed_unmerged' : 'draft'))).toBe(0);
    });

    const receipt = (remedy: string) => ({ id: 9, task_id: 42, approver_kind: 'person' as const, state: 'pending' as const,
        stale_reasons: [], close_ready: false, merge_hold: mergeHold(remedy), reviewed_task_version: 3, brief_revision: 2,
        artifact_revision: 1, commit_sha: 'a'.repeat(40), pr_url: 'https://github.com/example/project/pull/39', hold_reason: remedy,
        created_at: '2026-12-08T10:00:00Z' });

    it('says beside a held acceptance why its merge cannot count yet', async () => {
        await show('ru', actionsOf({ allowed: false, blockers: [] }), identity({}), { ...resolved, accepted_awaiting_merge: true,
            merge_approval: receipt('wrong_target'), delivery_evidence: deliveryEvidence('approved', { merge: { state: 'wrong_target' } }) });
        expect(screen.getByText('Задача закроется только после того, как WorkChord подтвердит слияние example/project#39; зависящая от неё работа начнётся после этого.')).toBeInTheDocument();
        expect(screen.getByText(whatOf('wrong_target'))).toBeInTheDocument();
        expect(screen.getByTestId('refusal-next-step')).toHaveTextContent(nextOf('wrong_target'));
    });

    it('says the merge hold once where the held acceptance and Accept both wait', async () => {
        await show('ru', actionsOf({ allowed: true, blockers: [], holds_for_merge: true, merge_hold: mergeHold('open') }), identity({}),
            { ...resolved, accepted_awaiting_merge: true, merge_approval: receipt('open'), delivery_evidence: deliveryEvidence('approved') });
        await screen.findByRole('button', { name: i18n.t('domain.acceptAwaitingMerge') });
        expect(screen.getByText(i18n.t('domain.acceptHoldsForMerge', { pr: 'example/project#39' }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.heldClosesOnMerge', { pr: 'example/project#39' }))).toBeInTheDocument();
        expect(count(whatOf('open'))).toBe(1);
        expect(count(nextOf('open'))).toBe(1);
    });

    it.each(BLOCKER_CODES)('says %s in Russian beside Accept and among the unavailable actions', async code => {
        await show('ru', actionsOf({ allowed: false, blockers: [{ code, message: 'Server sentence.' }] }));
        const sentence = i18n.t(`deliveryRefusals.blockers.${code}`);
        const expected = NAMED.includes(code) ? `${sentence} ${i18n.t('deliveryRefusals.namedInDetails')}` : sentence;
        const accept = await screen.findByRole('button', { name: i18n.t('domain.accept') });
        await waitFor(() => expect(accept).toHaveAccessibleDescription(expect.stringContaining(expected)));
        expect(count(expected)).toBe(2);
        expect(shownOutsideDetails('Server sentence.')).toBe(false);
        expect(technicalDetails().map(node => node.textContent)).toEqual(Array(2).fill(`${i18n.t('deliveryRefusals.technicalDetails')}${code}Server sentence.`));
        technicalDetails().forEach(node => expect(node).not.toHaveAttribute('open'));
    });

    it('names the prerequisite in the technical details, in English too', async () => {
        const message = "Prerequisites must be closed before this work can be accepted: task 5 'X' (resolved). Close task 5 first.";
        await show('en', actionsOf({ allowed: false, blockers: [{ code: 'prerequisites_not_closed', message }] }));
        await waitFor(() => expect(count('A prerequisite task is still open. It has to be closed first. The technical details name the task, if you may see it.')).toBe(2));
        expect(technicalDetails()[0]).toHaveTextContent(`prerequisites_not_closed${message}`);
    });

    it('says in other words that the person did the work themselves', async () => {
        const step: RefusalNextStep = { kind: 'accept_own_work_as_owner', authority: 'workspace_owner_or_operator', message: 'Own.', commands: {}, ui_action: 'accept_as_owner' };
        await show('ru', actionsOf({ allowed: false, blockers: [{ code: 'independent_review_required', message: 'Server sentence.', next_step: step }] }));
        await waitFor(() => expect(count('Вы сделали эту работу сами, поэтому это не может быть независимой проверкой.')).toBeGreaterThan(0));
        expect(count('Эту проверку должен провести тот, кто не участвовал в работе.')).toBe(0);
    });

    it('says what holds the merge of a person\'s own work under Accept as owner', async () => {
        const own: RefusalNextStep = { kind: 'accept_own_work_as_owner', authority: 'workspace_owner_or_operator', message: 'Own.', commands: {}, ui_action: 'accept_as_owner' };
        const blocked = { allowed: false, blockers: [{ code: 'independent_review_required', message: 'Own.', next_step: own }] };
        await show('ru', actionsOf(blocked, blocked, { action: 'accept_as_owner', allowed: false,
            blockers: [{ code: 'delivery_merge_pending', message: 'Server sentence.', next_step: mergeStep('draft') }] }));
        const button = await screen.findByRole('button', { name: i18n.t('domain.ownerAccept') });
        expect(button).toHaveAccessibleDescription(expect.stringContaining(`${whatOf('draft')} ${nextOf('draft')}`));
        expect(button).toHaveAccessibleDescription(expect.not.stringContaining('Server sentence.'));
    });

    it('says a refused owner acceptance once, with what to do', async () => {
        const policy: RefusalNextStep = { kind: 'accept_as_owner', authority: 'workspace_owner_or_operator', message: 'Owner.', commands: {}, ui_action: 'accept_as_owner' };
        const blocked = { allowed: false, blockers: [{ code: 'verified_publisher_review_required', message: 'Policy.', next_step: policy }] };
        service.ownerAccept.mockRejectedValue(refused(409, { code: 'delivery_merge_pending', message: 'Server sentence.', next_step: mergeStep('commit_unknown') }));
        const { user } = await show('ru', actionsOf(blocked, blocked, { action: 'accept_as_owner', allowed: true, blockers: [] }));
        await user.type(await screen.findByRole('textbox', { name: new RegExp(i18n.t('domain.ownerAcceptReason')) }), 'Checked');
        await user.click(screen.getByRole('button', { name: i18n.t('domain.ownerAccept') }));
        const expected = `${whatOf('commit_unknown')} ${nextOf('commit_unknown')}`;
        expect(await screen.findByText(expected)).toHaveAttribute('role', 'alert');
        expect(count(nextOf('commit_unknown'))).toBe(1);
        expect(shownOutsideDetails('Server sentence.')).toBe(false);
        expect(technicalDetails().map(node => node.textContent)).toContain(`${i18n.t('deliveryRefusals.technicalDetails')}delivery_merge_pendingServer sentence.`);
    });

    it.each(['ru', 'en'] as const)('has a safe sentence for a code it does not know, in %s', async language => {
        await show(language, actionsOf({ allowed: false, blockers: [{ code: 'something_new', message: 'Server sentence.' }] }));
        const accept = await screen.findByRole('button', { name: i18n.t('domain.accept') });
        await waitFor(() => expect(accept).toHaveAccessibleDescription(expect.stringContaining(language === 'ru'
            ? 'Сервер отказал по причине, для которой на этой странице нет текста.' : 'Server sentence.')));
        expect(shownOutsideDetails('Server sentence.')).toBe(language === 'en');
        // English shows the server's sentence itself, so there is nothing to keep beside it.
        expect(technicalDetails().map(node => node.textContent)).toEqual(language === 'ru'
            ? Array(2).fill(`${i18n.t('deliveryRefusals.technicalDetails')}something_newServer sentence.`) : []);
    });

    const open = actionsOf({ allowed: true, blockers: [] });

    it('says that the task changed, when the accept is refused for that', async () => {
        service.review.mockRejectedValue(refused(409, { code: 'task_version_conflict', message: 'Server sentence.' }));
        const { user } = await show('ru', open);
        await acceptAWork(user);
        expect(await screen.findByText('Задача изменилась после того, как вы её открыли. Загрузите текущую задачу и проверьте её снова.')).toBeInTheDocument();
        expect(shownOutsideDetails('Server sentence.')).toBe(false);
        expect(technicalDetails()[0]).toHaveTextContent('task_version_conflictServer sentence.');
    });

    it('keeps the words the page already had for a read-only session', async () => {
        service.review.mockRejectedValue(refused(403, { code: 'read_only_credential', message: 'Server sentence.' }));
        const { user } = await show('ru', open);
        await acceptAWork(user);
        expect(await screen.findByText(i18n.t('adminView.readOnlyRefused'))).toBeInTheDocument();
        expect(count(i18n.t('deliveryRefusals.unknownRefusal'))).toBe(0);
    });

    it.each(['ru', 'en'] as const)('shows the page\'s own sentence for a refusal without a code, in %s', async language => {
        service.review.mockRejectedValue(refused(422, [{ type: 'value_error', loc: ['body'], msg: 'Brief or artifact revision is stale' }]));
        const { user } = await show(language, open);
        await acceptAWork(user);
        expect(await screen.findByText(language === 'ru' ? i18n.t('domain.saveFailed') : 'Brief or artifact revision is stale')).toBeInTheDocument();
        expect(shownOutsideDetails('Brief or artifact revision is stale')).toBe(language === 'en');
        expect(technicalDetails().map(node => node.textContent)).toEqual(language === 'ru'
            ? [`${i18n.t('deliveryRefusals.technicalDetails')}Brief or artifact revision is stale`] : []);
    });
});
