import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../../features/workspaceQueryPolicy';
import { renderWithProviders } from '../../test/renderWithProviders';
import { memberIdentity } from '../../test/identityFixtures';
import { approvalRecord, gateTask, noRecord, oneRecord, recordActions, waitsForGate } from '../../test/fixtures/ownerApproval';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { formatDate } from '../../utils/formatDate';
import type { Task, TaskApprovalRecord, TaskApprovals } from '../../types/task';
import { OwnerApprovalNotice } from './OwnerApprovalNotice';
import { useOwnerApproval } from './ownerApproval';
import { TaskApprovalsPanel } from './TaskApprovalsPanel';

const service = vi.hoisted(() => ({ approvals: vi.fn(), recordApproval: vi.fn(), actions: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: service }));

const task = {
    id: 42, iteration_id: null, project_id: 2, title: 'Design the export screen', priority: 5, effort_days: null, effort_hours: null,
    status: 'resolved', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 5, children: [], dependencies: [],
    brief_revision: 2, artifact_revision: 3,
} as Task;

const approval = (overrides: Partial<TaskApprovalRecord> = {}): TaskApprovalRecord => ({
    id: 7, task_id: 42, approver_name: 'Olga', approved_on: '2026-12-08', task_version: 5, brief_revision: 2, artifact_revision: 3,
    note: 'The export layout as drawn', reason: 'The owner approved it in chat', recorded_by_kind: 'pm_agent',
    recorded_by_name: 'Planning PM', created_at: '2026-12-08T10:00:00Z', current: true, ...overrides,
});

const read = (overrides: Partial<TaskApprovals> = {}): TaskApprovals => ({
    task_id: 42, approval_gate: true, approvals: [], waiting_on: [], advisory: true, ...overrides,
});

const renderPanel = (canRecord: boolean) => renderWithProviders(
    <TaskApprovalsPanel task={task} canRecord={canRecord} disabled={false} onPending={vi.fn()} />);

describe('owner approvals', () => {
    beforeEach(() => { vi.clearAllMocks(); });
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it.each(['en', 'ru'])('shows who approved, who recorded it on the owner\'s instruction and the start gate in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.approvals.mockResolvedValue(read({
            approvals: [approval(), approval({ id: 6, recorded_by_kind: 'person', recorded_by_name: 'Ivan', current: false, note: null })],
            waiting_on: [{ task_id: 9, title: 'Agree the data model' }],
        }));
        renderPanel(false);
        expect(await screen.findByText(i18n.t('domain.approvalRecordedBy_pm_agent', { name: 'Planning PM' }))).toBeInTheDocument();
        const date = formatDate('2026-12-08', language);
        expect(screen.getAllByText(i18n.t('domain.approvalApprovedBy', { name: 'Olga', date }))).toHaveLength(2);
        expect(screen.getByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalNote', { note: 'The export layout as drawn' }))).toBeInTheDocument();
        expect(screen.getAllByText(i18n.t('domain.approvalReason', { reason: 'The owner approved it in chat' }))).toHaveLength(2);
        expect(screen.getByText(i18n.t('domain.approvalEarlierRevision'))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('ownerApproval.notRecordedFor'))).toBeInTheDocument();
        expect(screen.getByText('#9 · Agree the data model')).toBeInTheDocument();
        // What the records mean for the gate is said at the top of the task, not in this section.
        for (const statement of ['gateRecorded', 'gateEarlier', 'gateMissing']) expect(screen.queryByText(i18n.t(`ownerApproval.${statement}`))).not.toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalsAdvisory'))).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: i18n.t('domain.approvalRecordOpen') })).not.toBeInTheDocument();
    });

    it('stays hidden with nothing to show for someone who cannot record', async () => {
        service.approvals.mockResolvedValue(read({ approval_gate: false }));
        renderPanel(false);
        await waitFor(() => expect(service.approvals).toHaveBeenCalledWith(42));
        await waitFor(() => expect(screen.queryByText(i18n.t('domain.approvalsHeading'))).not.toBeInTheDocument());
        expect(screen.queryByText(i18n.t('domain.approvalsNone'))).not.toBeInTheDocument();
    });

    it.each(['en', 'ru'])('records the owner\'s approval with the task\'s current revisions in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.approvals.mockResolvedValue(read({ approval_gate: false }));
        service.recordApproval.mockResolvedValue(approval());
        const { user } = renderPanel(true);
        expect(await screen.findByText(i18n.t('domain.approvalsNone'))).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        const submit = screen.getByRole('button', { name: i18n.t('domain.approvalRecord') });
        expect(submit).toBeDisabled();
        expect(screen.getByText(`${i18n.t('domain.approvalNeedsApprover')} ${i18n.t('domain.approvalNeedsReason')}`)).toBeInTheDocument();
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalApprover') }), 'Olga');
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalNoteLabel') }), 'The export layout as drawn');
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalReasonLabel') }), 'Решение владельца в чате');
        await user.click(submit);
        await waitFor(() => expect(service.recordApproval).toHaveBeenCalledWith(42, expect.objectContaining({
            approver_name: 'Olga', brief_revision: 2, artifact_revision: 3, note: 'The export layout as drawn',
            reason: 'Решение владельца в чате',
        })));
        await waitFor(() => expect(screen.getByRole('button', { name: i18n.t('domain.approvalRecordOpen') })).toBeInTheDocument());
    });
});

const t = (key: string, options: Record<string, unknown> = {}) => i18n.t(`ownerApproval.${key}`, options);
const text = () => document.body.textContent ?? '';
const serverError = () => Object.assign(new Error('failed'), { response: { status: 500, data: {} } });
const noAnswer = () => Object.assign(new Error('Network Error'), { code: 'ERR_NETWORK', request: {} });
const held = <T,>() => {
    let answer!: (value: T) => void;
    const promise = new Promise<T>(resolve => { answer = resolve; });
    return { promise, answer };
};

/** The statement at the top of the task and the section with the form, as the task view puts them together. */
const Gate = () => {
    const gate = gateTask();
    const approval = useOwnerApproval(gate);
    return <>
        <OwnerApprovalNotice task={gate} approval={approval} onRecord={() => undefined} />
        <TaskApprovalsPanel task={gate} canRecord disabled={false} onPending={() => undefined} />
    </>;
};

const stops: (() => void)[] = [];
/** The page's own client, whose policy re-reads the work after a command; without retries. */
const pageClient = () => {
    const client = createWorkspaceQueryClient('test');
    stops.push(installWorkspaceQueryPolicy(client));
    for (const root of ['taskActions', 'planning-navigation-summary']) client.setQueryDefaults([root], { ...client.getQueryDefaults([root]), retry: false });
    return client;
};

const renderGate = () => renderWithProviders(<Gate />, { queryClient: pageClient(), identity: memberIdentity() });

const record = async (user: ReturnType<typeof renderGate>['user']) => {
    await user.click(screen.getByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
    await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalApprover') }), 'Olga');
    await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalReasonLabel') }), 'The owner approved it in chat');
    await user.click(screen.getByRole('button', { name: i18n.t('domain.approvalRecord') }));
};
const listed = () => screen.queryByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }));
const none = () => screen.queryByText(i18n.t('domain.approvalsNone'));

describe('the gate before and after the owner\'s approval is recorded', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        service.actions.mockResolvedValue(recordActions(true));
        service.approvals.mockResolvedValue(noRecord());
        service.recordApproval.mockResolvedValue(approvalRecord());
    });
    afterEach(async () => {
        stops.splice(0).forEach(stop => stop());
        await i18n.changeLanguage('en');
    });

    it.each(['en', 'ru'])('turns from missing to recorded and reads the dependants again, in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        const { user, queryClient } = renderGate();
        queryClient.setQueryData(['taskActions', 12, 'approvals'], waitsForGate());
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        expect(none()).toBeInTheDocument();
        expect(service.approvals).toHaveBeenCalledTimes(1);
        service.approvals.mockResolvedValue(oneRecord());
        await record(user);
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        expect(listed()).toBeInTheDocument();
        expect(none()).not.toBeInTheDocument();
        expect(text()).not.toContain(t('gateMissing'));
        await waitFor(() => expect(service.approvals.mock.calls.length).toBeGreaterThan(1));
        expect(queryClient.getQueryState(['taskActions', 12, 'approvals'])?.isInvalidated).toBe(true);
        expect(text()).not.toContain(t('savedNotRefreshed'));
    });

    it.each(['en', 'ru'].flatMap(language => [[language, 'a server failure', serverError] as const, [language, 'no answer', noAnswer] as const]))(
        'keeps the saved record on screen when every later read fails, in %s with %s', async (language, _failure, failure) => {
            await ensureLanguageResources(language);
            await i18n.changeLanguage(language);
            const { user } = renderGate();
            expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
            service.approvals.mockImplementation(() => Promise.reject(failure()));
            await record(user);
            expect(await screen.findByText(t('savedNotRefreshed'))).toBeInTheDocument();
            expect(listed()).toBeInTheDocument();
            expect(screen.getByText(t('gateRecorded'))).toBeInTheDocument();
            expect(text()).not.toContain(t('gateMissing'));
            expect(none()).not.toBeInTheDocument();
            expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        });

    const lostAnswer = async (reread: () => Promise<unknown>) => {
        service.recordApproval.mockRejectedValue(noAnswer());
        const view = renderGate();
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        service.approvals.mockImplementation(reread);
        await record(view.user);
        expect(await screen.findByText(t('saveUnknown'))).toBeInTheDocument();
        expect(text()).not.toContain(i18n.t('domain.approvalRecordFailed'));
        await waitFor(() => expect(service.approvals).toHaveBeenCalledTimes(2));
        await act(async () => undefined);
    };

    it('says the outcome is not known and shows the record a later read finds', async () => {
        await lostAnswer(async () => oneRecord());
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        expect(listed()).toBeInTheDocument();
    });

    it('says the outcome is not known and claims nothing when a later read finds no record', async () => {
        await lostAnswer(async () => noRecord());
        expect(screen.getByText(t('gateMissing'))).toBeInTheDocument();
        expect(listed()).not.toBeInTheDocument();
    });

    it('says the outcome is not known and that the list may be old when it cannot be read again', async () => {
        await lostAnswer(() => Promise.reject(serverError()));
        expect((await screen.findAllByText(t('outOfDate'))).length).toBeGreaterThan(0);
        expect(screen.getByText(t('gateMissing'))).toBeInTheDocument();
        expect(screen.getAllByRole('button', { name: i18n.t('queryFeedback.retry') }).length).toBeGreaterThan(0);
        expect(listed()).not.toBeInTheDocument();
    });

    it('gives the server\'s reason for a refused record and claims nothing', async () => {
        service.recordApproval.mockRejectedValue(Object.assign(new Error('refused'), { response: { status: 409,
            data: { detail: { code: 'approval_revision_stale', message: 'The task is at brief revision 2.' } } } }));
        const { user } = renderGate();
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        await record(user);
        expect(await screen.findByText('The task is at brief revision 2.')).toBeInTheDocument();
        expect(text()).not.toContain(t('saveUnknown'));
        expect(listed()).not.toBeInTheDocument();
        expect(screen.getByText(t('gateMissing'))).toBeInTheDocument();
    });

    it('does not let a read begun before the save take the saved record away', async () => {
        const first = held<unknown>();
        const second = held<unknown>();
        service.approvals.mockReturnValueOnce(first.promise).mockReturnValue(second.promise);
        const { user } = renderGate();
        let claimedMissing = false;
        const watch = new MutationObserver(() => { claimedMissing ||= text().includes(t('gateMissing')); });
        watch.observe(document.body, { subtree: true, childList: true, characterData: true });
        await record(user);
        await waitFor(() => expect(service.approvals.mock.calls.length).toBeGreaterThan(1));
        await act(async () => first.answer(noRecord()));
        await act(async () => second.answer(oneRecord()));
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        expect(listed()).toBeInTheDocument();
        watch.disconnect();
        expect(claimedMissing).toBe(false);
    });

    it('says the save is kept when no list was ever read', async () => {
        service.approvals.mockImplementation(() => Promise.reject(serverError()));
        const { user } = renderGate();
        expect(await screen.findByText(t('readFailed'))).toBeInTheDocument();
        await record(user);
        expect(await screen.findByText(t('savedNotRefreshed'))).toBeInTheDocument();
        expect(screen.getByText(t('readFailed'))).toBeInTheDocument();
        expect(screen.getAllByRole('button', { name: i18n.t('queryFeedback.retry') }).length).toBeGreaterThan(0);
        expect(text()).not.toContain(t('gateMissing'));
        expect(text()).not.toContain(t('saveUnknown'));
        expect(none()).not.toBeInTheDocument();
    });
});

describe('a task that waits and has already started or stopped', () => {
    beforeEach(() => { vi.clearAllMocks(); });

    it.each(['active', 'closed', 'postponed'] as const)('lists the missing approvals of a %s task without saying it waits to start', async status => {
        service.approvals.mockResolvedValue(waitsForGate());
        renderWithProviders(<TaskApprovalsPanel task={{ ...task, id: 12, status }} canRecord={false} disabled={false} onPending={vi.fn()} />);
        expect(await screen.findByText(t('notRecordedFor'))).toBeInTheDocument();
        expect(screen.getByText('#9 · Design export')).toBeInTheDocument();
        expect(text()).not.toContain('This work starts after');
        expect(text()).not.toContain(t('waiting', { count: 1 }));
    });

    it('leaves the wait of work that has not started to the top of the task', async () => {
        service.approvals.mockResolvedValue(waitsForGate());
        renderWithProviders(<TaskApprovalsPanel task={{ ...task, id: 12, status: 'planned' }} canRecord={false} disabled={false} onPending={vi.fn()} />);
        await screen.findByText(i18n.t('domain.approvalsAdvisory'));
        expect(text()).not.toContain(t('notRecordedFor'));
    });
});

describe('the approval line in Russian', () => {
    it.each([['2026-05-05', '5 мая 2026 г.'], ['2026-12-28', '28 дек. 2026 г.']])('ends with one stop for %s', async (approved_on, date) => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        service.approvals.mockResolvedValue(read({ approvals: [approval({ approved_on })] }));
        renderPanel(false);
        expect(await screen.findByText(`Одобрено ${date}: Olga.`)).toBeInTheDocument();
        await i18n.changeLanguage('en');
    });
});
