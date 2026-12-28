import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityContext } from '../../features/identity/identityContext';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import type { Task, TaskActionAvailability } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import { OwnerApprovalNotice } from './OwnerApprovalNotice';
import { useOwnerApproval } from './ownerApproval';
import { TaskWorkPanel } from './TaskWorkPanel';

const service = await vi.hoisted(async () => (await import('../../test/taskServiceMock')).createTaskServiceMock());
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]) } }));

const criteria = ['Which database the report uses', 'Who may open the report'].map((text, index) => ({ id: `decision-${index}`, revision: 1, text, verification: '' }));
const evidence = (count: number) => ({ artifacts: [], brief_revision: 1, artifact_revision: 1, criteria: criteria.slice(0, count).map(item => ({
    criterion_id: item.id, criterion_revision: 1, state: 'completed' as const, evidence: `Decided: ${item.text}` })) });
const decision = {
    id: 42, iteration_id: null, project_id: 2, title: 'Decide the report', priority: 5, effort_days: null, effort_hours: null,
    status: 'resolved', execution_mode: 'manual', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 3, children: [], dependencies: [],
    brief_revision: 1, artifact_revision: 1, assignee: { id: 7, name: 'Olga' }, progress: evidence(2),
    brief: { ...emptyTaskBrief(), acceptance_criteria: criteria },
} as unknown as Task;

const step = (kind: string, uiAction: 'accept_as_owner' | null = null) => ({ kind, authority: 'workspace_owner_or_operator', message: `Step ${kind}.`, commands: {}, ui_action: uiAction });
const ownReview = { code: 'independent_review_required', message: 'You did this work yourself.', next_step: step('accept_own_work_as_owner', 'accept_as_owner') };
const response = (...own: TaskActionAvailability['blockers']) => ({ task_id: 42, version: 3, claim_generation: 0, running_run_ids: [], live_assignment_ids: [], actions: [
    { action: 'review', allowed: false, blockers: [ownReview] }, { action: 'accept_review', allowed: false, blockers: [ownReview] },
    { action: 'accept_as_owner', allowed: own.length === 0, blockers: own }, { action: 'record_provenance', allowed: true, blockers: [] },
    { action: 'record_approval', allowed: true, blockers: [] },
] });
const ordinary = (blockers: TaskActionAvailability['blockers']) => ({ ...response(), actions: [
    { action: 'review', allowed: !blockers.length, blockers }, { action: 'accept_review', allowed: !blockers.length, blockers },
    { action: 'record_approval', allowed: true, blockers: [] },
] });

const owner: WorkspaceIdentity = { mode: 'managed', authenticated: true, configured: true, principal: { id: 9, kind: 'human', display_name: 'Olga' },
    profile: null, workspace_role: 'owner', projects: {}, csrf_token: 'x', access: 'full' };
/** The statement about approvals that the task view puts above the work panel. */
const Statement = ({ task }: { task: Task }) => {
    const approval = useOwnerApproval(task);
    return <OwnerApprovalNotice task={task} approval={approval} onRecord={() => undefined} />;
};
const renderPanel = (task: Task = decision, onReload = vi.fn(), viewClass = '') => {
    const onUpdated = vi.fn();
    return { onUpdated, onReload, ...renderWithProviders(<IdentityContext.Provider value={{ identity: owner, refresh: vi.fn(), signOut: vi.fn() }}>
        <div className={viewClass}><header data-testid="view-header" />
            <Statement task={task} />
            <TaskWorkPanel task={task} disabled={false} draftKey={null} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={onUpdated} onReload={onReload} /></div>
    </IdentityContext.Provider>) };
};

describe.each(['en', 'ru'])('an owner closing their own work in %s', language => {
    beforeEach(async () => {
        vi.clearAllMocks();
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.actions.mockResolvedValue(response());
        service.getDetail.mockResolvedValue({ task: decision, reviewer_name: null });
        service.reviews.mockResolvedValue([]);
        service.approvals.mockResolvedValue({ task_id: 42, approval_gate: false, approvals: [], waiting_on: [], advisory: true });
        service.ownerAccept.mockResolvedValue({ ...decision, status: 'closed', version: 4 });
    });
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it('offers one way to close and sends the reason', async () => {
        const { user, onUpdated } = renderPanel();
        const button = await screen.findByRole('button', { name: i18n.t('domain.ownerAccept') });
        expect(screen.getByRole('region', { name: i18n.t('domain.ownWork.heading') })).toContainElement(button);
        expect(screen.getByText(i18n.t('domain.ownWork.help'))).toBeInTheDocument();
        // The refused review, its reason, the policy text and the provenance form would only lead away from it.
        expect(screen.queryByRole('button', { name: i18n.t('domain.accept') })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: i18n.t('domain.requestRework') })).not.toBeInTheDocument();
        expect(screen.queryByText(i18n.t('domain.ownerAcceptHelp'))).not.toBeInTheDocument();
        expect(screen.queryByText(i18n.t('domain.acceptAnyone'), { exact: false })).not.toBeInTheDocument();
        expect(screen.queryByRole('heading', { name: i18n.t('domain.recordProvenance') })).not.toBeInTheDocument();
        expect(screen.queryByTestId('refusal-next-step')).not.toBeInTheDocument();
        expect(button).toBeDisabled();
        expect(button).toHaveAccessibleDescription(i18n.t('domain.ownerAcceptNeedsReason'));
        await user.type(screen.getByRole('textbox', { name: new RegExp(i18n.t('domain.ownerAcceptReason')) }), 'I decided both');
        await user.click(button);
        await waitFor(() => expect(service.ownerAccept).toHaveBeenCalledWith(42, { expected_version: 3, brief_revision: 1, artifact_revision: 1, reason: 'I decided both' }));
        await waitFor(() => expect(onUpdated).toHaveBeenCalled());
        expect(service.review).not.toHaveBeenCalled();
    });

    it('stays disabled and names each decision without evidence', async () => {
        service.actions.mockResolvedValue(response({ code: 'criterion_evidence_missing', message: 'Every criterion.', next_step: step('record_own_evidence') }));
        const { user } = renderPanel({ ...decision, progress: evidence(1) } as Task);
        const button = await screen.findByRole('button', { name: i18n.t('domain.ownerAccept') });
        await user.type(screen.getByRole('textbox', { name: new RegExp(i18n.t('domain.ownerAcceptReason')) }), 'I decided both');
        expect(button).toBeDisabled();
        expect(button).toHaveAccessibleDescription(i18n.t('domain.ownWork.evidenceMissing', { criteria: language === 'ru' ? '«Who may open the report»' : '“Who may open the report”' }));
    });

    it('names the step of any other hold in the person\'s language', async () => {
        service.actions.mockResolvedValue(response({ code: 'task_blocked', message: 'This task is blocked: price.', next_step: step('unblock_task') }));
        renderPanel();
        const button = await screen.findByRole('button', { name: i18n.t('domain.ownerAccept') });
        expect(button).toHaveAccessibleDescription(expect.stringContaining(i18n.t('domain.nextStepKinds.unblock_task')));
    });

    it('shows the step of a refusal and lets the person load the current task', async () => {
        service.ownerAccept.mockRejectedValue({ response: { status: 422, data: { detail: { code: 'criterion_evidence_missing', message: 'Evidence is missing.', next_step: step('record_own_evidence') } } } });
        const { user, onReload } = renderPanel();
        await user.type(await screen.findByRole('textbox', { name: new RegExp(i18n.t('domain.ownerAcceptReason')) }), 'I decided both');
        await user.click(screen.getByRole('button', { name: i18n.t('domain.ownerAccept') }));
        expect(await screen.findByRole('alert')).toHaveTextContent(i18n.t('deliveryRefusals.blockers.criterion_evidence_missing'));
        // The server's own sentence is kept in the closed technical details, and nowhere else.
        const holder = screen.getByText('Evidence is missing.');
        expect(holder.closest('details')).not.toHaveAttribute('open');
        expect(holder.closest('details')?.querySelector('summary')).toHaveTextContent(i18n.t('deliveryRefusals.technicalDetails'));
        expect(document.body.textContent?.split('Evidence is missing.')).toHaveLength(2);
        expect(screen.getByTestId('refusal-next-step')).toHaveTextContent(i18n.t('domain.nextStepKinds.record_own_evidence'));
        await user.click(screen.getByRole('button', { name: i18n.t('domain.reloadReview') }));
        expect(onReload).toHaveBeenCalled();
    });

    it.each([
        ['accept_as_owner', () => response(), 'resolved', () => screen.getByRole('region', { name: i18n.t('domain.ownWork.heading') })],
        ['accept', () => ordinary([]), 'resolved', () => screen.getByRole('group', { name: i18n.t('domain.reviewDecision') })],
        ['finish', () => ordinary([]), 'active', () => screen.getByRole('region', { name: i18n.t('domain.workAndReview') })],
    ])('says before saving that an approval does not close the task and links to what does (%s)', async (action, actions, status, target) => {
        service.actions.mockResolvedValue(actions());
        const { user } = renderPanel({ ...decision, status } as Task);
        await user.click(await screen.findByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        expect(screen.getByText(i18n.t('domain.ownWork.approvalDoesNotClose'), { exact: false })).toBeInTheDocument();
        await user.click(screen.getByRole('link', { name: i18n.t(`domain.ownWork.goTo_${action}`) }));
        expect(target()).toHaveFocus();
        expect(service.recordApproval).not.toHaveBeenCalled();
    });

    it('stops the link below the header that stays on top of the task view', async () => {
        const { user } = renderPanel(decision, vi.fn(), 'task-read-view');
        vi.spyOn(screen.getByTestId('view-header'), 'getBoundingClientRect').mockReturnValue({ height: 140 } as DOMRect);
        await user.click(await screen.findByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        await user.click(screen.getByRole('link', { name: i18n.t('domain.ownWork.goTo_accept_as_owner') }));
        expect(screen.getByRole('region', { name: i18n.t('domain.ownWork.heading') })).toHaveStyle({ scrollMarginTop: '148px' });
    });

    it.each([
        ['another reviewer has to accept', () => ordinary([{ code: 'independent_review_required', message: 'No.', next_step: step('use_another_reviewer') }])],
        ['the policy keeps the owner out as well', () => ({ ...response({ code: 'independent_review_required', message: 'No.' }), actions: response({ code: 'independent_review_required', message: 'No.' }).actions
            .map(item => item.action === 'accept_review' ? { ...item, blockers: [{ code: 'verified_publisher_review_required', message: 'No.' }] } : item).filter(item => item.action !== 'review') })],
    ])('does not send a person to an Accept that is closed to them: %s', async (_case, actions) => {
        service.actions.mockResolvedValue(actions());
        const { user } = renderPanel();
        await user.click(await screen.findByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        expect(screen.getByText(i18n.t('domain.ownWork.goTo_unavailable'), { exact: false })).toHaveTextContent(i18n.t('domain.ownWork.approvalDoesNotClose'));
        for (const link of ['accept', 'accept_as_owner', 'finish']) expect(screen.queryByRole('link', { name: i18n.t(`domain.ownWork.goTo_${link}`) })).not.toBeInTheDocument();
    });

    it.each([[true, 0, true], [true, 1, false], [false, 0, false]])('says that an approval gate without an approval keeps work waiting (gate %s, approvals %s)', async (gate, count, shown) => {
        service.approvals.mockResolvedValue({ task_id: 42, approval_gate: gate, waiting_on: [], advisory: true, approvals: Array.from({ length: count }, () => ({
            id: 1, task_id: 42, approver_name: 'Olga', approved_on: '2026-12-08', task_version: 3, brief_revision: 1, artifact_revision: 1, note: null, reason: 'Said so',
            recorded_by_kind: 'person', recorded_by_name: 'Olga', created_at: '2026-12-08T10:00:00Z', current: true })) });
        const open = renderPanel();
        await screen.findByText(i18n.t('domain.approvalsAdvisory'));
        expect(screen.queryAllByText(i18n.t('ownerApproval.gateMissing'))).toHaveLength(shown ? 1 : 0);
        open.unmount();
        renderPanel({ ...decision, status: 'closed', accepted_at: '2026-12-08T10:00:00Z' } as Task);
        await screen.findByText(i18n.t('domain.approvalsAdvisory'));
        // One sentence holds for the open and the closed task.
        expect(screen.queryAllByText(i18n.t('ownerApproval.gateMissing'))).toHaveLength(shown ? 1 : 0);
        // The decisions stay readable on the closed task.
        for (const criterion of criteria) expect(screen.getByText(`Decided: ${criterion.text}`, { exact: false })).toBeInTheDocument();
    });

    it('is not offered to a person whose own work needs another reviewer, and does not say that anyone may accept', async () => {
        service.actions.mockResolvedValue(ordinary([{ code: 'independent_review_required', message: 'Another reviewer must review this work.', next_step: step('use_another_reviewer') }]));
        renderPanel();
        expect(await screen.findByTestId('refusal-next-step')).toHaveTextContent(i18n.t('domain.nextStepKinds.use_another_reviewer'));
        expect(screen.getByRole('button', { name: i18n.t('domain.accept') })).toBeDisabled();
        expect(screen.queryByRole('button', { name: i18n.t('domain.ownerAccept') })).not.toBeInTheDocument();
        expect(screen.queryByText(i18n.t('domain.acceptAnyone'), { exact: false })).not.toBeInTheDocument();
    });
});
