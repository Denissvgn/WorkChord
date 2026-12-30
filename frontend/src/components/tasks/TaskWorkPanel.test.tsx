import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { TaskWorkPanel } from './TaskWorkPanel';
import { memberIdentity } from '../../test/identityFixtures';

const service = await vi.hoisted(async () => (await import('../../test/taskServiceMock')).createTaskServiceMock());
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]) } }));

const task: Task = {
    id: 42, iteration_id: null, project_id: 2, title: 'Human work', priority: 5, effort_days: null, effort_hours: null,
    status: 'active', execution_mode: 'manual', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 3, children: [], dependencies: [],
    brief_revision: 1, artifact_revision: 0,
    brief: { ...emptyTaskBrief(), acceptance_criteria: [{ id: 'criterion', revision: 1, text: 'Inspect the result', verification: '' }] },
};

const onNavigate = vi.fn();
const renderPanel = () => renderWithProviders(<TaskWorkPanel task={task} disabled={false} draftKey="workchord-draft:person:42"
    onNavigate={onNavigate} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);

describe('criterion progress saves', () => {
    beforeEach(() => {
        sessionStorage.clear();
        vi.clearAllMocks();
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
    });

    it('retains evidence after a save conflict and uses the displayed task version', async () => {
        service.progress.mockRejectedValue({ response: { status: 409, data: { detail: { message: 'Another editor changed this work' } } } });
        const { user } = renderPanel();
        await user.selectOptions(screen.getByLabelText('Inspect the result'), 'completed');
        await user.type(screen.getByRole('textbox', { name: 'Evidence' }), 'Observed the result directly');
        await user.click(screen.getByRole('button', { name: 'Save progress' }));
        await screen.findByText('Another editor changed this work');
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toHaveValue('Observed the result directly');
        expect(service.progress).toHaveBeenCalledWith(42, expect.objectContaining({ expected_version: 3, criteria: [
            { criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'Observed the result directly' },
        ] }));
        expect(service.review).not.toHaveBeenCalled();
    });

    it('requires explicit review before reapplying a stale saved evidence draft', async () => {
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(), criteria: [
            { criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'Saved evidence draft' },
        ] }));
        service.progress.mockResolvedValue(task);
        const { user } = renderPanel();
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toHaveValue('Saved evidence draft');
        expect(screen.getByRole('button', { name: 'Save progress' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Keep draft with current version' }));
        await user.click(screen.getByRole('button', { name: 'Save progress' }));
        await waitFor(() => expect(service.progress).toHaveBeenCalledWith(42, expect.objectContaining({ expected_version: 3 })));
    });

    it('lists the current criteria with no stale-draft warning after a brief change', async () => {
        // A draft taken while the brief had no criteria, before a criterion was added.
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(), criteria: [], base: [],
            reason: 'Checked the output', action: '' }));
        renderPanel();
        expect(screen.queryByText(/This progress draft belongs to an older version/)).not.toBeInTheDocument();
        expect(screen.queryByText('No acceptance criteria yet.')).not.toBeInTheDocument();
        expect(screen.getByLabelText('Inspect the result')).toHaveValue('pending');
        expect(screen.getByRole('textbox', { name: /Reason for the action or review/ })).toHaveValue('Checked the output');
        await waitFor(() => expect(JSON.parse(sessionStorage.getItem('workchord-draft:person:42:progress')!).version).toBe(3));
    });

    it('keeps evidence for an unchanged criterion across a brief change and saves it with the current version', async () => {
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(),
            criteria: [
                { criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'Saw it work' },
                { criterion_id: 'removed', criterion_revision: 1, state: 'completed', evidence: 'No longer in the brief' },
            ],
            base: [
                { criterion_id: 'criterion', criterion_revision: 1, state: 'pending', evidence: '' },
                { criterion_id: 'removed', criterion_revision: 1, state: 'pending', evidence: '' },
            ] }));
        service.progress.mockResolvedValue(task);
        const { user } = renderPanel();
        expect(screen.queryByText(/This progress draft belongs to an older version/)).not.toBeInTheDocument();
        expect(screen.queryByText('Criterion removed from the current brief')).not.toBeInTheDocument();
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toHaveValue('Saw it work');
        await user.click(screen.getByRole('button', { name: 'Save progress' }));
        await waitFor(() => expect(service.progress).toHaveBeenCalledWith(42, expect.objectContaining({ expected_version: 3, criteria: [
            { criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'Saw it work' },
        ] })));
    });

    it('shows the cleared server progress for an untouched criterion after a brief change, with no stale-draft warning', async () => {
        // Progress was saved, a review reason was begun, and then a brief edit cleared the saved progress on the server.
        const recorded = { criterion_id: 'criterion', criterion_revision: 1, state: 'completed' as const, evidence: 'Saw it work' };
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(),
            criteria: [recorded], base: [recorded], reason: 'Checked the output', action: '' }));
        renderPanel();
        expect(screen.queryByText(/This progress draft belongs to an older version/)).not.toBeInTheDocument();
        expect(screen.getByLabelText('Inspect the result')).toHaveValue('pending');
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toHaveValue('');
        // Review controls stay usable: a stale draft would disable them.
        await waitFor(() => expect(screen.getByRole('textbox', { name: /Reason for the action or review/ })).toBeEnabled());
        expect(screen.getByRole('textbox', { name: /Reason for the action or review/ })).toHaveValue('Checked the output');
        await waitFor(() => expect(JSON.parse(sessionStorage.getItem('workchord-draft:person:42:progress')!).version).toBe(3));
    });

    it('keeps the server value for an untouched criterion that another person saved', () => {
        const recorded = { ...task, progress: { criteria: [{ criterion_id: 'criterion', criterion_revision: 1, state: 'in_progress' as const, evidence: 'Recorded elsewhere' }], artifacts: [], brief_revision: 1, artifact_revision: 0 } } as Task;
        const pending = { criterion_id: 'criterion', criterion_revision: 1, state: 'pending' as const, evidence: '' };
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(),
            criteria: [pending], base: [pending], reason: 'Checked the output', action: '' }));
        renderWithProviders(<TaskWorkPanel task={recorded} disabled={false} draftKey="workchord-draft:person:42"
            onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);
        expect(screen.queryByText(/This progress draft belongs to an older version/)).not.toBeInTheDocument();
        expect(screen.getByLabelText('Inspect the result')).toHaveValue('in_progress');
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toHaveValue('Recorded elsewhere');
    });

    it('still warns when the saved progress of an edited criterion changed on the server', () => {
        const recorded = { ...task, progress: { criteria: [{ criterion_id: 'criterion', criterion_revision: 1, state: 'in_progress' as const, evidence: 'Recorded elsewhere' }], artifacts: [], brief_revision: 1, artifact_revision: 0 } } as Task;
        sessionStorage.setItem('workchord-draft:person:42:progress', JSON.stringify({ version: 2, savedAt: Date.now(),
            criteria: [{ criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'My evidence' }],
            base: [{ criterion_id: 'criterion', criterion_revision: 1, state: 'pending', evidence: '' }] }));
        renderWithProviders(<TaskWorkPanel task={recorded} disabled={false} draftKey="workchord-draft:person:42"
            onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);
        expect(screen.getByText(/This progress draft belongs to an older version/)).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Save progress' })).toBeDisabled();
    });
    it('shows the final state of each criterion of a closed accepted task instead of editable pending progress', () => {
        const closed = { ...task, status: 'closed', accepted_at: '2026-11-22T10:00:00Z', is_accepted: true,
            brief: { ...task.brief!, acceptance_criteria: [...task.brief!.acceptance_criteria, { id: 'second', revision: 1, text: 'Write it down', verification: '' }] },
            progress: { criteria: [{ criterion_id: 'criterion', criterion_revision: 1, state: 'completed', evidence: 'Observed directly' }], artifacts: [], brief_revision: 1, artifact_revision: 0 },
        } as Task;
        renderWithProviders(<TaskWorkPanel task={closed} disabled={false} draftKey={null}
            onNavigate={onNavigate} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);
        const progress = screen.getByRole('region', { name: 'Criterion progress' });
        const rows = within(progress).getAllByRole('listitem');
        expect(rows[0]).toHaveTextContent('MetInspect the resultEvidence: Observed directly');
        expect(rows[1]).toHaveTextContent('Accepted without per-criterion evidenceWrite it down');
        expect(screen.queryByRole('combobox', { name: 'Inspect the result' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Save progress' })).not.toBeInTheDocument();
    });
});

it('keeps the initial aggregate map through a failed uncommit and explicit current comparison', async () => {
    sessionStorage.clear();
    const committed = { ...task, iteration_id: 1, iteration_revision: 4 };
    service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [{ action: 'uncommit', allowed: true, blockers: [] }], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
    service.command.mockRejectedValue({ response: { status: 409, data: { detail: { message: 'Planning scope changed' } } } });
    const props = { disabled: false, draftKey: 'scoped-command', onDirty: vi.fn(), onPending: vi.fn(), onUpdated: vi.fn(), onReload: vi.fn() };
    const view = renderWithProviders(<TaskWorkPanel {...props} task={committed} />);
    await view.user.selectOptions(await screen.findByLabelText('Action'), 'uncommit');
    await view.user.type(screen.getByRole('textbox', { name: 'Reason for the action or review'  }), 'Keep this reason');
    view.rerender(<TaskWorkPanel {...props} task={{ ...committed, iteration_revision: 99 }} />);
    await view.user.click(screen.getByRole('button', { name: 'Apply action' }));
    await screen.findByText('Planning scope changed');
    expect(service.command.mock.lastCall?.[1].expected_revisions).toEqual({ 1: 4 });
    expect(screen.getByRole('textbox', { name: 'Reason for the action or review'  })).toHaveValue('Keep this reason');
    expect(JSON.parse(sessionStorage.getItem('scoped-command:progress')!).commandRevisions).toEqual({ 1: 4 });
    service.getDetail.mockResolvedValue({ task: { ...committed, iteration_revision: 99 } });
    await view.user.click(screen.getByRole('button', { name: 'Review current inputs' }));
    await waitFor(() => expect(JSON.parse(sessionStorage.getItem('scoped-command:progress')!).commandRevisions).toEqual({ 1: 99 }));
    expect(screen.getByRole('textbox', { name: 'Reason for the action or review'  })).toHaveValue('Keep this reason');
});

describe('unavailable actions', () => {
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it.each([
        ['en', 'Postpone', 'Reactivate'],
        ['ru', 'Отложить', 'Возобновить'],
    ])('names postpone and reactivate in %s', async (language, postpone, reactivate) => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [
            { action: 'postpone', allowed: false, blockers: [{ code: 'permission_denied', message: 'Project manage permission is required.' }] },
            { action: 'reactivate', allowed: false, blockers: [{ code: 'not_postponed', message: 'Only postponed work can be reactivated.' }] },
        ], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
        renderPanel();
        expect(await screen.findByText(postpone)).toBeInTheDocument();
        expect(screen.getByText(reactivate)).toBeInTheDocument();
        expect(screen.queryByText(/domain\.action_/)).not.toBeInTheDocument();
    });

    it('names the root blocker of an incomplete dependency with a link to its task', async () => {
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [
            { action: 'start_manual', allowed: false, blockers: [{
                code: 'dependencies_incomplete', message: 'Complete the prerequisites before starting.',
                root_blocker: { task_id: 77, title: 'Integrate component', code: 'execution_dates_missing', message: 'This task has no scheduled execution dates.', next_action: 'Calculate the schedule of the task\'s iteration, check the dates or reasons it shows, then apply it (Plan, Schedule).' },
            }] },
        ], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
        const { user } = renderPanel();
        const link = await screen.findByRole('link', { name: /Integrate component/ });
        expect(link).toHaveAttribute('href', expect.stringContaining('/tasks?task=77'));
        expect(link.closest('li')).toHaveTextContent('execution_dates_missing');
        expect(link.closest('li')).toHaveTextContent('Calculate the schedule of the task\'s iteration, check the dates or reasons it shows, then apply it (Plan, Schedule).');
        await user.click(link);
        expect(onNavigate).toHaveBeenCalledWith(77);
    });
});

describe('a start held for an owner\'s approval', () => {
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it.each(['en', 'ru'])('is said in the person\'s language, with no field names outside closed details, in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [
            { action: 'start_manual', allowed: false, blockers: [{ code: 'owner_approval_required', message: 'This work starts after the approval of task 9.',
                next_step: { kind: 'record_owner_approval', message: 'Read this task\'s approvals: waiting_on names each prerequisite.', authority: 'any', commands: {}, ui_action: null } }] },
        ], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
        renderPanel();
        const line = (await screen.findByText(i18n.t('domain.action_start_manual'))).closest('li')!;
        expect(line).toHaveTextContent(i18n.t('ownerApproval.startBlocked'));
        const outside = line.cloneNode(true) as HTMLElement;
        outside.querySelectorAll('details:not([open])').forEach(details => details.remove());
        expect(outside.textContent).not.toContain('waiting_on');
        expect(outside.textContent).not.toContain('This work starts after');
        expect(line.querySelector('details')).toHaveTextContent('This work starts after the approval of task 9.');
    });
});

describe('review by a person', () => {
    const resolved: Task = { ...task, status: 'resolved', assignee: { id: 7, name: 'Sam' } };
    beforeEach(() => {
        sessionStorage.clear();
        vi.clearAllMocks();
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [
            { action: 'review', allowed: true, blockers: [] }, { action: 'accept_review', allowed: true, blockers: [] },
        ], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
        service.getDetail.mockResolvedValue({ task: resolved, reviewer_name: 'Independent Verification Runtime' });
        service.review.mockResolvedValue({ ...resolved, status: 'active', version: 4 });
    });

    afterEach(async () => { await i18n.changeLanguage('en'); });

    it.each(['en', 'ru'])('names missing acceptance requirements beside Accept in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        const { user } = renderPanel2(resolved);
        const accept = screen.getByRole('button', { name: i18n.t('domain.accept') });
        await waitFor(() => expect(screen.getByLabelText(i18n.t('domain.resultFor', { criterion: 'Inspect the result' }))).toBeEnabled());
        expect(accept).toBeDisabled();
        expect(accept).toHaveAccessibleDescription(expect.stringContaining(i18n.t('domain.acceptNeedsReason')));
        expect(accept).toHaveAccessibleDescription(expect.stringContaining(i18n.t('domain.acceptNeedsResults')));
        const result = screen.getByLabelText(i18n.t('domain.resultFor', { criterion: 'Inspect the result' }));
        await user.selectOptions(result, 'pass');
        expect(accept).toHaveAccessibleDescription(i18n.t('domain.acceptNeedsReason'));
        const reason = screen.getByRole('textbox', { name: i18n.t('domain.reason') });
        expect(result.compareDocumentPosition(reason) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        await user.type(reason, '   ');
        expect(accept).toBeDisabled();
        await user.type(reason, 'Checked the result');
        expect(accept).toBeEnabled();
        expect(accept).not.toHaveAttribute('aria-describedby');
    });

    it('shows server acceptance blockers beside Accept', async () => {
        service.actions.mockResolvedValue({ actions: [
            { action: 'review', allowed: true, blockers: [] },
            { action: 'accept_review', allowed: false, blockers: [{ message: 'Only the assigned reviewer can accept.' }] },
        ] });
        renderPanel2(resolved);
        const accept = screen.getByRole('button', { name: 'Accept' });
        await waitFor(() => expect(accept).toHaveAccessibleDescription(expect.stringContaining('Only the assigned reviewer can accept.')));
        expect(accept).toBeDisabled();
    });

    it.each(['en', 'ru'])('ends every server blocker beside Accept with its own full stop in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.actions.mockResolvedValue({ actions: [
            { action: 'review', allowed: true, blockers: [] },
            { action: 'accept_review', allowed: false, blockers: [
                { message: 'Only the assigned reviewer can accept' },
                { message: 'Attach the test run!' },
                { message: 'Is the evidence complete?' },
            ] },
        ] });
        renderPanel2(resolved);
        const accept = screen.getByRole('button', { name: i18n.t('domain.accept') });
        await waitFor(() => expect(accept).toHaveAccessibleDescription(expect.stringContaining('Only the assigned reviewer can accept.')));
        expect(accept).toHaveAccessibleDescription(expect.stringContaining('Only the assigned reviewer can accept. Attach the test run. Is the evidence complete.'));
        expect(accept).not.toHaveAccessibleDescription(expect.stringMatching(/[!?]|\.\./));
        expect(accept).toBeDisabled();
    });

    it.each(['en', 'ru'])('offers Accept, awaiting merge while the delivery merge is unverified and records it in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        const hold = { code: 'delivery_merge_pending' as const, reason: 'open' as const, message: 'Open', external_key: 'example/project#39' };
        service.actions.mockResolvedValue({ actions: [
            { action: 'review', allowed: true, blockers: [] },
            { action: 'accept_review', allowed: true, blockers: [], holds_for_merge: true, merge_hold: hold },
        ] });
        const receipt = { id: 9, task_id: 42, approver_kind: 'person' as const, state: 'pending' as const, stale_reasons: [],
            close_ready: false, merge_hold: hold, reviewed_task_version: 3, brief_revision: 1, artifact_revision: 0,
            commit_sha: 'a'.repeat(40), pr_url: 'https://github.com/example/project/pull/39', hold_reason: 'open', created_at: '2026-12-08T10:00:00Z' };
        const held = { ...resolved, accepted_awaiting_merge: true, merge_approval: receipt };
        service.review.mockResolvedValue(held);
        const onUpdated = vi.fn();
        const { user } = renderWithProviders(<TaskWorkPanel task={resolved} disabled={false} draftKey={null}
            onDirty={vi.fn()} onPending={vi.fn()} onUpdated={onUpdated} onReload={vi.fn()} />);
        const accept = await screen.findByRole('button', { name: i18n.t('domain.acceptAwaitingMerge') });
        expect(screen.getByText(i18n.t('domain.acceptHoldsForMerge', { pr: 'example/project#39' }))).toBeInTheDocument();
        await user.selectOptions(screen.getByLabelText(i18n.t('domain.resultFor', { criterion: 'Inspect the result' })), 'pass');
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.reason') }), 'Checked the result');
        expect(accept).toHaveAccessibleDescription(i18n.t('domain.acceptHoldsForMerge', { pr: 'example/project#39' }));
        await user.click(accept);
        await waitFor(() => expect(onUpdated).toHaveBeenCalledWith(held));
        expect(service.review.mock.lastCall?.[1]).toEqual(expect.objectContaining({ verdict: 'accept', expected_version: 3 }));
    });

    it.each(['en', 'ru'])('shows who accepted, awaiting merge and when the task closes in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        const receipt = { id: 9, task_id: 42, approver_kind: 'operator' as const, override_reason: 'Holding for the release merge',
            state: 'pending' as const, stale_reasons: [], close_ready: false, reviewed_task_version: 3, brief_revision: 1,
            artifact_revision: 0, pr_url: 'https://github.com/example/project/pull/39', hold_reason: 'open', created_at: '2026-12-08T10:00:00Z' };
        const { unmount } = renderPanel2({ ...resolved, accepted_awaiting_merge: true, merge_approval: receipt,
            delivery_evidence: deliveryEvidence('approved') });
        expect(screen.getByText(i18n.t('domain.heldAcceptance'))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.heldBy_operator', { reason: 'Holding for the release merge' }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.heldClosesOnMerge', { pr: 'https://github.com/example/project/pull/39' }))).toBeInTheDocument();
        unmount();
        renderPanel2({ ...resolved, merge_approval: { ...receipt, approver_kind: 'person', state: 'stale', stale_reasons: ['submission_changed'] } });
        expect(screen.getByText(i18n.t('domain.heldBy_person'))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.heldStale'))).toBeInTheDocument();
    });

    it.each([['en', 'the same cause'], ['ru', 'the same cause'], ['en', 'another cause']])('explains an acceptance without a usable commit and how to resubmit, once, in %s when accepting is refused for %s', async (language, cause) => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        const step = { kind: 'resubmit_identified_delivery', authority: 'any_signed_in_member', message: 'Server sentence.',
            commands: { mcp: 'agent_submit_my_work' }, ui_action: null };
        service.actions.mockResolvedValue({ actions: [
            { action: 'review', allowed: true, blockers: [] },
            { action: 'accept_review', allowed: false, blockers: [cause === 'the same cause'
                ? { code: 'delivery_unidentified', message: 'No commit.', next_step: step } : { code: 'permission_denied', message: 'No commit access.' }] },
        ] });
        renderPanel2({ ...resolved, merge_approval: { id: 9, task_id: 42, approver_kind: 'person', state: 'stale',
            stale_reasons: ['delivery_unidentified'], next_step: step, close_ready: false, reviewed_task_version: 3, brief_revision: 1,
            artifact_revision: 0, commit_sha: null, pr_url: 'https://github.com/example/project/pull/39', hold_reason: 'open',
            created_at: '2026-12-08T10:00:00Z' } });
        expect(screen.getByText(i18n.t('domain.heldUnidentified'))).toBeInTheDocument();
        expect(screen.queryByText(i18n.t('domain.heldStale'))).not.toBeInTheDocument();
        await waitFor(() => expect(screen.getByRole('button', { name: i18n.t('domain.accept') })).toHaveAccessibleDescription(expect.stringContaining(
            i18n.t(cause === 'the same cause' ? 'deliveryRefusals.blockers.delivery_unidentified' : 'deliveryRefusals.blockers.permission_denied'))));
        const [note, ...others] = screen.getAllByTestId('refusal-next-step');
        expect(others).toEqual([]);
        expect(note).toHaveTextContent(i18n.t('domain.nextStepKinds.resubmit_identified_delivery'));
        // The server's own sentence is kept in closed technical details, and nowhere else.
        const sentence = cause === 'the same cause' ? 'No commit.' : 'No commit access.';
        const holders = screen.getAllByText(sentence);
        for (const holder of holders) {
            expect(holder.closest('details')).not.toHaveAttribute('open');
            expect(holder.closest('details')?.querySelector('summary')).toHaveTextContent(i18n.t('deliveryRefusals.technicalDetails'));
        }
        expect(document.body.textContent?.split(sentence)).toHaveLength(holders.length + 1);
    });

    it.each(['agent', 'person'] as const)('shows no accepted heading and one resubmit step for a delivery with no commit that a %s approved', async approver_kind => {
        await ensureLanguageResources('en');
        await i18n.changeLanguage('en');
        const step = { kind: 'resubmit_identified_delivery', authority: 'any_signed_in_member', message: 'Server sentence.',
            commands: { mcp: 'agent_submit_my_work' }, ui_action: null };
        service.actions.mockResolvedValue({ actions: [{ action: 'review', allowed: true, blockers: [] },
            { action: 'accept_review', allowed: false, blockers: [{ code: 'delivery_unidentified', message: 'No commit.', next_step: step }] }] });
        const pull_request = 'https://github.com/example/project/pull/39';
        // The agent's assignment is still open, so the server still calls the review assigned.
        renderPanel2({ ...resolved,
            delivery_evidence: deliveryEvidence(approver_kind === 'agent' ? 'assigned' : 'unassigned', { submission: { actor_id: 1, run_id: 41, pull_request } }),
            merge_approval: { id: 9, task_id: 42, approver_kind, state: 'stale', stale_reasons: ['delivery_unidentified'], next_step: step,
                close_ready: false, reviewed_task_version: 3, brief_revision: 1, artifact_revision: 0, commit_sha: null,
                pr_url: pull_request, hold_reason: 'open', created_at: '2026-12-08T10:00:00Z' } as never });
        expect(screen.getByText(i18n.t('domain.heldUnidentified'))).toBeInTheDocument();
        expect(screen.queryByText(i18n.t('domain.heldAcceptance'))).not.toBeInTheDocument();
        expect(screen.queryByText(i18n.t('taskList.acceptedAwaitingMerge'))).not.toBeInTheDocument();
        await waitFor(() => expect(screen.getAllByTestId('refusal-next-step')).toHaveLength(1));
    });

    it('names the reviewer and the rework owner', async () => {
        renderPanel2(resolved);
        expect(await screen.findByText('Independent Verification Runtime')).toBeInTheDocument();
        expect(screen.getByText(/Rework goes to Sam/)).toBeInTheDocument();
    });

    it('sends a result per criterion and needs a failing criterion to request changes', async () => {
        const { user } = renderPanel2(resolved);
        await user.type(await screen.findByRole('textbox', { name: 'Reason for the action or review' }), 'The output is missing a section');
        const requestChanges = screen.getByRole('button', { name: 'Request changes' });
        expect(requestChanges).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Accept' })).toBeDisabled();
        await user.selectOptions(await screen.findByLabelText('Result: Inspect the result'), 'fail');
        await user.type(screen.getByRole('textbox', { name: 'What you checked or what must change' }), 'Add the summary section');
        await user.click(requestChanges);
        await waitFor(() => expect(service.review).toHaveBeenCalled());
        const payload = service.review.mock.lastCall?.[1];
        expect(payload.verdict).toBe('reject');
        expect(JSON.parse(payload.evidence)).toEqual({ criteria: [
            { id: 'criterion', revision: 1, result: 'fail', note: 'Add the summary section' },
        ] });
    });
});

function renderPanel2(current: Task) {
    return renderWithProviders(<TaskWorkPanel task={current} disabled={false} draftKey={null}
        onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);
}

describe('acceptance requirements and who decides', () => {
    const actionsFor = (version: number) => ({ task_id: 42, version, claim_generation: 0, running_run_ids: [], live_assignment_ids: [],
        actions: [{ action: 'resolve_manual', allowed: true, blockers: [] }, { action: 'accept_review', allowed: true, blockers: [] }, { action: 'review', allowed: true, blockers: [] }] });
    const panel = (current: Task, onEditBrief = vi.fn()) => ({ onEditBrief, ...renderWithProviders(<TaskWorkPanel task={current} disabled={false} draftKey={null}
        onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} onEditBrief={onEditBrief} />) });

    beforeEach(() => { vi.clearAllMocks(); service.actions.mockResolvedValue(actionsFor(3)); });

    it('blocks submitting for review without an acceptance criterion and offers Edit brief', async () => {
        const noCriteria = { ...task, brief: { ...emptyTaskBrief(), acceptance_criteria: [] } };
        const { user, onEditBrief } = panel(noCriteria);
        expect(screen.getByRole('alert')).toHaveTextContent('Add at least one acceptance criterion before submitting for review.');
        await user.type(await screen.findByRole('textbox', { name: /Reason/ }), 'Done');
        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Action' })).toBeEnabled());
        await user.selectOptions(screen.getByRole('combobox', { name: 'Action' }), 'resolve_manual');
        expect(screen.getByRole('button', { name: 'Apply action' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Edit brief' }));
        expect(onEditBrief).toHaveBeenCalled();
        expect(service.command).not.toHaveBeenCalled();
    });

    it('does not show the block when a criterion exists', () => {
        panel(task);
        expect(screen.queryByText(/Add at least one acceptance criterion/)).not.toBeInTheDocument();
    });

    it('says anyone, including the assignee, can accept when no other reviewer is set', async () => {
        service.getDetail.mockResolvedValue({ task: task, reviewer_name: null });
        panel({ ...task, status: 'resolved', assignee: { id: 1, name: 'Sam Ortiz' } } as Task);
        expect(await screen.findByText(/Anyone, including the assignee, can accept\./)).toBeInTheDocument();
        expect(screen.queryByText(/A separate reviewer decides acceptance/)).not.toBeInTheDocument();
    });

    it('words the note from the task read when it says the assignment was canceled', async () => {
        service.getDetail.mockResolvedValue({ task: task, reviewer_name: 'Priya Nair' });
        panel({ ...task, status: 'resolved', assignee: { id: 1, name: 'Sam Ortiz' }, delivery_evidence: deliveryEvidence('unassigned') } as Task);
        expect(await screen.findByText(/Anyone, including the assignee, can accept\./)).toBeInTheDocument();
        await waitFor(() => expect(service.getDetail).toHaveBeenCalled());
        expect(screen.queryByText(/A separate reviewer decides acceptance/)).not.toBeInTheDocument();
    });

    it('says a separate reviewer decides only when the reviewer differs from the assignee', async () => {
        service.getDetail.mockResolvedValue({ task: task, reviewer_name: 'Priya Nair' });
        panel({ ...task, status: 'resolved', assignee: { id: 1, name: 'Sam Ortiz' } } as Task);
        expect(await screen.findByText(/A separate reviewer decides acceptance\./)).toBeInTheDocument();
        expect(screen.queryByText(/Anyone, including the assignee/)).not.toBeInTheDocument();
    });
});

it('shows shared submitted evidence and verifier in the Work panel', async () => {
    const fixture = (await import('../../test/fixtures/criterion-evidence-v1.json')).default;
    service.actions.mockResolvedValue({ task_id: 42, version: fixture.task.version, actions: [], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
    service.progressHistory.mockResolvedValue({ items: fixture.progress, has_more: false, next_after_id: null });
    service.reviews.mockResolvedValue(fixture.reviews);
    const displayed = { ...task, ...fixture.task, brief: { ...emptyTaskBrief(), acceptance_criteria: fixture.task.brief.acceptance_criteria.map(item => ({ ...item, text: item.id, verification: '' })) } } as Task;
    renderWithProviders(<TaskWorkPanel task={displayed} disabled={false} draftKey="workchord-draft:person:42"
        onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />);
    expect(await screen.findByText('Corrected result inspected')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: fixture.progress[1].payload.candidate.commit_url })).toBeInTheDocument();
    expect(await screen.findByText(/Review principal: 102/)).toBeInTheDocument();
    expect(screen.getByText('Changes requested')).toBeInTheDocument();
});

describe('work and review in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const renderAs = (access: 'observe' | 'full') => renderWithProviders(<TaskWorkPanel task={task} disabled={false} draftKey={null}
        onNavigate={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />, { identity: memberIdentity({ access }) });

    beforeEach(() => {
        sessionStorage.clear();
        vi.clearAllMocks();
        service.actions.mockResolvedValue({ task_id: 42, version: 3, actions: [], claim_generation: 0, running_run_ids: [], live_assignment_ids: [] });
    });

    it('shows the progress but records none of it, and says why once', async () => {
        const { user } = renderAs('observe');
        const state = screen.getByLabelText('Inspect the result');
        expect(state).toBeDisabled();
        expect(screen.getByRole('textbox', { name: 'Evidence' })).toBeDisabled();
        const save = screen.getByRole('button', { name: 'Save progress' });
        expect(save).toBeDisabled();
        expect(state.closest('fieldset')).toHaveAccessibleDescription(READ_ONLY);
        expect(screen.getByText(READ_ONLY)).toBeVisible();
        await user.click(save);
        expect(service.progress).not.toHaveBeenCalled();
    });

    it('leaves progress open in an editable session', async () => {
        renderAs('full');
        expect(screen.getByLabelText('Inspect the result')).toBeEnabled();
        expect(screen.getByRole('button', { name: 'Save progress' })).toBeEnabled();
        expect(screen.queryByText(READ_ONLY)).toBeNull();
    });
});
