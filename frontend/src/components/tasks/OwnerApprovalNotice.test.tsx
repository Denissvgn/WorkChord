import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import { useLocation } from 'react-router-dom';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { confirmedLocalIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import {
    approvalTask, approvalWait, approvalsRead, earlierRecord, gateTask, gateWait, noRecord, oneRecord, recordActions, waitsForGate,
} from '../../test/fixtures/ownerApproval';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import type { Task } from '../../types/task';
import { approvalsKey } from './ownerApproval';
import { TaskReadView } from './TaskReadView';

const service = vi.hoisted(() => ({
    actions: vi.fn(), approvals: vi.fn(), recordApproval: vi.fn(), writeBrief: vi.fn(), command: vi.fn(), getDetail: vi.fn(),
    briefHistory: vi.fn(), progressHistory: vi.fn(), reviews: vi.fn(),
}));
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('./DeliveryDependencies', () => ({ DeliveryDependencies: () => null }));
vi.mock('./GitHubReconciliationPanel', () => ({ GitHubReconciliationPanel: () => null }));
vi.mock('./TaskDiscussion', () => ({ TaskDiscussion: () => <p>Discussion</p> }));
vi.mock('./TimeEntriesPanel', () => ({ TimeEntriesPanel: () => null }));
vi.mock('./TaskTimelinePanel', () => ({ TaskTimelinePanel: () => null }));

const t = (key: string, options: Record<string, unknown> = {}) => i18n.t(`ownerApproval.${key}`, options);
const text = () => document.body.textContent ?? '';
const notice = () => document.querySelector<HTMLElement>('aside');
const inNotice = () => within(notice()!);
const Location = () => <p data-testid="location">{useLocation().search}</p>;
const never = () => new Promise<never>(() => undefined);
const serverError = () => Object.assign(new Error('failed'), { response: { status: 500, data: {} } });
/** A read the test answers when it chooses. */
const held = <T,>() => {
    let answer!: (value: T) => void;
    let fail!: (error: unknown) => void;
    const promise = new Promise<T>((resolve, reject) => { answer = resolve; fail = reject; });
    return { promise, answer, fail };
};

interface ViewOptions { identity?: WorkspaceIdentity; part?: 'work' | 'activity'; cached?: ReturnType<typeof approvalsRead>; onOpenTask?: (id: number, part?: 'work') => void }
const view = (task: Task, { identity = memberIdentity(), part, cached, onOpenTask }: ViewOptions = {}) => {
    const queryClient = createTestQueryClient();
    // Kept from before the task was opened.
    if (cached) queryClient.setQueryData(approvalsKey(task.id), cached, { updatedAt: Date.now() - 60_000 });
    return renderWithProviders(<>
        <TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} onOpenTask={onOpenTask} />
        <Location />
    </>, { queryClient, identity, initialEntries: [`/tasks?task=${task.id}${part ? `&part=${part}` : ''}`] });
};
const openPart = async (user: ReturnType<typeof view>['user'], part: 'partBrief' | 'partWork' | 'partActivity') => {
    const name = i18n.t(`taskView.${part}`);
    await user.click(within(screen.getByRole('navigation', { name: i18n.t('taskView.parts') })).getByRole('button', { name: new RegExp(`^${name}`) }));
};
const gone = (...keys: string[]) => { for (const key of keys) expect(text()).not.toContain(t(key)); };
const recordButton = () => screen.queryByRole('button', { name: t('recordButton') });

beforeEach(() => {
    vi.clearAllMocks();
    service.actions.mockResolvedValue(recordActions(false));
    service.approvals.mockResolvedValue(noRecord());
    for (const read of [service.briefHistory, service.progressHistory]) read.mockResolvedValue({ items: [], has_more: false, next_after_id: null });
    service.reviews.mockResolvedValue([]);
});
afterEach(async () => { await changeAppLanguage('en'); });

describe('a gate on its own task view', () => {
    it.each(['en', 'ru'])('says on every part, once, that a closed and accepted gate has no approval, in %s', async language => {
        await changeAppLanguage(language);
        const { user } = view(gateTask());
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        for (const part of ['partBrief', 'partWork', 'partActivity'] as const) {
            await openPart(user, part);
            if (part === 'partWork') await screen.findByRole('heading', { name: i18n.t('domain.approvalsHeading') });
            expect(screen.getAllByText(t('gateMissing'))).toHaveLength(1);
            expect(screen.getAllByText(t('who'))).toHaveLength(1);
            gone('gateRecorded', 'gateEarlier');
            expect(recordButton()).not.toBeInTheDocument();
        }
    });

    it.each(['en', 'ru'])('says that a recorded approval is recorded, in %s', async language => {
        await changeAppLanguage(language);
        service.approvals.mockResolvedValue(oneRecord());
        view(gateTask());
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        expect(screen.getAllByText(t('gateRecorded'))).toHaveLength(1);
        gone('gateMissing', 'who');
    });

    it('says that a record of an earlier revision is one', async () => {
        service.approvals.mockResolvedValue(earlierRecord());
        view(gateTask());
        expect(await screen.findByText(t('gateEarlier'))).toBeInTheDocument();
        gone('gateRecorded', 'gateMissing');
    });

    it.each((['canceled', 'superseded'] as const).flatMap(state => [[state, 0], [state, 1]] as const))(
        'says that a %s gate holds no work, with %s records', async (state, records) => {
            service.approvals.mockResolvedValue(records ? oneRecord() : noRecord());
            view(gateTask({ status: 'planned', displayed_state: state, accepted_at: null, canceled_at: '2026-12-09T10:00:00Z' }), { part: 'work' });
            await screen.findByRole('heading', { name: i18n.t('domain.approvalsHeading') });
            await waitFor(() => expect(service.approvals).toHaveBeenCalled());
            expect(await screen.findByText(t('gateCanceled'))).toBeInTheDocument();
            gone('gateMissing', 'gateRecorded', 'who');
        });

    it('says that a gate with subtasks still holds work, unless an approval is recorded on it', async () => {
        const summary = gateTask({ is_composite: true, status: 'planned', displayed_state: 'planned', accepted_at: null });
        const open = view(summary, { identity: localIdentity() });
        expect(await screen.findByText(t('gateSummary'))).toBeInTheDocument();
        await waitFor(() => expect(service.approvals).toHaveBeenCalled());
        expect(recordButton()).not.toBeInTheDocument();
        gone('who', 'localHint', 'gateMissing');
        open.unmount();
        service.approvals.mockResolvedValue(oneRecord());
        const recorded = view(summary, { identity: localIdentity() });
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        gone('gateSummary');
        recorded.unmount();
        service.approvals.mockResolvedValue(earlierRecord());
        view(summary, { identity: localIdentity() });
        expect(await screen.findByText(t('gateEarlier'))).toBeInTheDocument();
        gone('gateSummary');
    });

    it('takes who may record to the form under Work & review', async () => {
        service.actions.mockResolvedValue(recordActions(true));
        const open = view(gateTask({ status: 'active', displayed_state: 'active', accepted_at: null }));
        await open.user.click(await screen.findByRole('button', { name: t('recordButton') }));
        const section = (await screen.findByRole('heading', { name: i18n.t('domain.approvalsHeading') })).closest('section')!;
        expect(screen.getByTestId('location')).toHaveTextContent('part=work');
        await waitFor(() => expect(section).toContainElement(document.activeElement as HTMLElement));
        expect(await within(section).findByRole('button', { name: i18n.t('domain.approvalRecordOpen') })).toBeInTheDocument();
        // Pressed again where the section already is, it moves there again.
        (document.activeElement as HTMLElement).blur();
        await open.user.click(screen.getByRole('button', { name: t('recordButton') }));
        expect(section).toContainElement(document.activeElement as HTMLElement);
        open.unmount();
        service.actions.mockResolvedValue(recordActions(false));
        view(gateTask({ status: 'active', displayed_state: 'active', accepted_at: null }));
        expect(await screen.findByText(t('who'))).toBeInTheDocument();
        await waitFor(() => expect(service.actions).toHaveBeenCalled());
        expect(recordButton()).not.toBeInTheDocument();
    });

    it('does not offer the form while a brief draft is open', async () => {
        service.actions.mockResolvedValue(recordActions(true));
        const { user } = view(gateTask({ status: 'active', displayed_state: 'active', accepted_at: null }));
        const button = await screen.findByRole('button', { name: t('recordButton') });
        expect(button).toBeEnabled();
        await user.click(screen.getByRole('button', { name: i18n.t('taskView.editBrief') }));
        expect(button).toBeDisabled();
    });

    it.each([
        ['a trusted-local browser that may not record', localIdentity(), false, true],
        ['a signed-in member', memberIdentity(), false, false],
        ['a trusted-local browser that may record', localIdentity(), true, false],
        ['a read-only session', localIdentity({ access: 'observe' }), false, false],
    ] as const)('tells %s how to get there only when that helps', async (_who, identity, allowed, hint) => {
        service.actions.mockResolvedValue(recordActions(allowed));
        view(gateTask(), { identity });
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        await waitFor(() => expect(service.actions).toHaveBeenCalled());
        await act(async () => undefined);
        expect(screen.queryAllByText(t('localHint'))).toHaveLength(hint ? 1 : 0);
        expect(recordButton() !== null).toBe(allowed);
    });

    it('offers neither the form nor the hint until who may record is known', async () => {
        for (const actions of [never, () => Promise.reject(serverError())]) {
            service.actions.mockImplementation(actions);
            const open = view(gateTask(), { identity: localIdentity() });
            expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
            expect(screen.getByText(t('who'))).toBeInTheDocument();
            await act(async () => undefined);
            expect(recordButton()).not.toBeInTheDocument();
            gone('localHint');
            open.unmount();
        }
    });

    it('says that it is checking, then that the read failed, and reads again on Retry', async () => {
        const first = held<unknown>();
        service.approvals.mockReturnValue(first.promise);
        const { user } = view(gateTask());
        expect(screen.getByText(t('checking'))).toBeInTheDocument();
        gone('gateRecorded', 'gateMissing');
        await act(async () => first.fail(serverError()));
        expect(await screen.findByText(t('readFailed'))).toBeInTheDocument();
        gone('gateRecorded', 'gateMissing', 'checking');
        const second = held<unknown>();
        service.approvals.mockReturnValue(second.promise);
        const retry = inNotice().getByRole('button', { name: i18n.t('queryFeedback.retry') });
        await user.click(retry);
        // While it reads again the sentence stays and the button keeps the focus.
        expect(screen.getByText(t('readFailed'))).toBeInTheDocument();
        expect(retry).toHaveFocus();
        expect(retry).toHaveAttribute('aria-busy', 'true');
        await act(async () => second.answer(oneRecord()));
        expect(await screen.findByText(t('gateRecorded'))).toBeInTheDocument();
        gone('readFailed');
    });

    it('keeps what it showed and says that it may be out of date when a later read fails', async () => {
        const { queryClient } = view(gateTask());
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        gone('outOfDate');
        service.approvals.mockRejectedValue(serverError());
        await act(async () => { await queryClient.refetchQueries({ queryKey: approvalsKey(9) }); });
        expect(await screen.findByText(t('outOfDate'))).toBeInTheDocument();
        expect(screen.getByText(t('gateMissing'))).toBeInTheDocument();
        expect(inNotice().getByRole('button', { name: i18n.t('queryFeedback.retry') })).toBeInTheDocument();
    });

    it('neither reads nor says anything for a task without a gate or a wait', async () => {
        view(approvalTask({ status: 'active', dependencies: [] }));
        await act(async () => undefined);
        expect(notice()).not.toBeInTheDocument();
        expect(service.approvals).not.toHaveBeenCalled();
    });

    it('follows a gate that is switched on or off while the view is open', async () => {
        const on = view(gateTask({ brief: undefined }), { part: 'work' });
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        expect(screen.getByText(t('who'))).toBeInTheDocument();
        on.unmount();
        const off = held<unknown>();
        service.approvals.mockReturnValue(off.promise);
        view(gateTask(), { part: 'work' });
        await act(async () => off.answer(approvalsRead({ approval_gate: false })));
        await waitFor(() => expect(notice()).not.toBeInTheDocument());
        gone('gateMissing', 'who');
    });

    it('does not show a record kept from before as approval of the brief that is open now', async () => {
        const read = held<unknown>();
        service.approvals.mockReturnValue(read.promise);
        view(gateTask({ brief_revision: 3 }), { part: 'work', cached: approvalsRead({ approvals: [{ ...oneRecord().approvals[0], brief_revision: 2 }] }) });
        await act(async () => read.fail(serverError()));
        expect(await inNotice().findByText(t('outOfDate'))).toBeInTheDocument();
        expect(screen.getByText(t('gateEarlier'))).toBeInTheDocument();
        gone('gateRecorded');
        expect(await screen.findByText(i18n.t('domain.approvalEarlierRevision'))).toBeInTheDocument();
    });

    it('says both that a gate has no approval and what its own start waits for', async () => {
        service.approvals.mockResolvedValue(approvalsRead({ waiting_on: [{ task_id: 7, title: 'Agree the data model' }] }));
        view(gateTask({ status: 'planned', displayed_state: 'planned', accepted_at: null,
            owner_approval_wait: approvalWait([gateWait({ task_id: 7, title: 'Agree the data model' })]) }));
        expect(await screen.findByText(t('gateMissing'))).toBeInTheDocument();
        expect(screen.getByText(t('waiting', { count: 1 }))).toBeInTheDocument();
        expect(screen.getByRole('link', { name: '#7 · Agree the data model' })).toBeInTheDocument();
        expect(screen.getAllByText(t('who'))).toHaveLength(1);
    });
});

describe('work that waits for an approval', () => {
    const dependent = (overrides: Partial<Task> = {}) => approvalTask({ owner_approval_wait: approvalWait(), ...overrides });
    const link = () => screen.queryByRole('link', { name: '#9 · Design export' });

    it.each(['en', 'ru'])('names what it waits for, links it and says who records, in %s', async language => {
        await changeAppLanguage(language);
        service.approvals.mockResolvedValue(waitsForGate());
        view(dependent());
        expect(await screen.findByText(t('waiting', { count: 1 }))).toBeInTheDocument();
        const href = new URL(link()!.getAttribute('href')!, 'http://app.test');
        expect([href.searchParams.get('task'), href.searchParams.get('part')]).toEqual(['9', 'work']);
        expect(screen.getByText(t('notGiven'))).toBeInTheDocument();
        expect(screen.getByText(t('who'))).toBeInTheDocument();
        gone('gateRecorded');
    });

    it('opens a prerequisite at its Work & review in place', async () => {
        const onOpenTask = vi.fn();
        service.approvals.mockResolvedValue(waitsForGate());
        const { user } = view(dependent(), { onOpenTask });
        await user.click(await screen.findByRole('link', { name: '#9 · Design export' }));
        expect(onOpenTask).toHaveBeenCalledWith(9, 'work');
    });

    it('shows nothing of a prerequisite the reader cannot see', async () => {
        service.approvals.mockResolvedValue(waitsForGate([{ task_id: 9, title: null }]));
        view(dependent({ owner_approval_wait: approvalWait([gateWait({ title: null, status: null, accepted: null })]) }));
        await waitFor(() => expect(service.approvals).toHaveBeenCalled());
        expect(await screen.findByText(t('hiddenGate', { id: 9 }))).toBeInTheDocument();
        expect(inNotice().queryByRole('link')).not.toBeInTheDocument();
        for (const word of ['Design export', i18n.t('statuses.closed'), i18n.t('taskList.accepted')]) expect(notice()!.textContent).not.toContain(word);
    });

    it('lists every prerequisite and drops the one that was approved', async () => {
        const both = [{ task_id: 9, title: 'Design export' }, { task_id: 10, title: 'Agree the columns' }];
        service.approvals.mockResolvedValue(waitsForGate(both));
        const { queryClient } = view(dependent({ owner_approval_wait: approvalWait([gateWait(), gateWait({ task_id: 10, title: 'Agree the columns' })]) }));
        await waitFor(() => expect(service.approvals).toHaveBeenCalled());
        expect(await screen.findByText(t('waiting', { count: 2 }))).toBeInTheDocument();
        expect(inNotice().getAllByRole('link').map(item => item.textContent)).toEqual(['#9 · Design export', '#10 · Agree the columns']);
        service.approvals.mockResolvedValue(waitsForGate([both[1]]));
        await act(async () => { await queryClient.refetchQueries({ queryKey: approvalsKey(12) }); });
        expect(await screen.findByText(t('waiting', { count: 1 }))).toBeInTheDocument();
        expect(inNotice().getAllByRole('link').map(item => item.textContent)).toEqual(['#10 · Agree the columns']);
    });

    it('counts the prerequisites beyond the ten the task names until all are read', async () => {
        const gates = Array.from({ length: 12 }, (_, index) => ({ task_id: 20 + index, title: `Prerequisite ${index + 1}` }));
        const read = held<unknown>();
        service.approvals.mockReturnValue(read.promise);
        view(dependent({ owner_approval_wait: approvalWait(gates.slice(0, 10).map(gate => gateWait(gate)), 12) }));
        expect(screen.getByText(t('waiting', { count: 12 }))).toBeInTheDocument();
        expect(inNotice().getAllByRole('link')).toHaveLength(10);
        expect(screen.getByText(t('moreGates', { count: 2 }))).toBeInTheDocument();
        await act(async () => read.answer(waitsForGate(gates)));
        await waitFor(() => expect(inNotice().getAllByRole('link')).toHaveLength(12));
        expect(screen.queryByText(t('moreGates', { count: 2 }))).not.toBeInTheDocument();
    });

    it('drops the wait when the read finds none, and claims no approval', async () => {
        const read = held<unknown>();
        service.approvals.mockReturnValue(read.promise);
        view(dependent());
        expect(notice()).toBeInTheDocument();
        await act(async () => read.answer(waitsForGate([])));
        await waitFor(() => expect(notice()).not.toBeInTheDocument());
        gone('gateRecorded', 'gateEarlier');
    });

    it('keeps the wait the task was opened with when the read fails', async () => {
        service.approvals.mockRejectedValue(serverError());
        view(dependent());
        expect(await screen.findByText(t('outOfDate'))).toBeInTheDocument();
        expect(link()).toBeInTheDocument();
        expect(inNotice().getByRole('button', { name: i18n.t('queryFeedback.retry') })).toBeInTheDocument();
    });

    it('shows a wait that is set while the view is open', async () => {
        service.approvals.mockResolvedValue(waitsForGate());
        view(approvalTask(), { part: 'work' });
        expect(await screen.findByText(t('waiting', { count: 1 }))).toBeInTheDocument();
        expect(link()).toBeInTheDocument();
        expect(screen.getByText(t('who'))).toBeInTheDocument();
    });

    it('does not let an older empty answer remove the wait the task was opened with', async () => {
        const read = held<unknown>();
        service.approvals.mockReturnValue(read.promise);
        view(dependent(), { cached: waitsForGate([]) });
        expect(screen.getByText(t('waiting', { count: 1 }))).toBeInTheDocument();
        expect(link()).toBeInTheDocument();
        await act(async () => read.fail(serverError()));
        expect(await screen.findByText(t('outOfDate'))).toBeInTheDocument();
        expect(link()).toBeInTheDocument();
        expect(inNotice().getByRole('button', { name: i18n.t('queryFeedback.retry') })).toBeInTheDocument();
    });

    it('does not name who records for a prerequisite nobody can record on', async () => {
        const summary = gateWait({ record_blocker: 'approval_requires_leaf_work' });
        service.approvals.mockResolvedValue(waitsForGate());
        const only = view(dependent({ owner_approval_wait: approvalWait([summary]) }), { identity: confirmedLocalIdentity() });
        await waitFor(() => expect(service.approvals).toHaveBeenCalled());
        expect(within(link()!.closest('li')!).getByText(t('planSummaryGate'))).toBeInTheDocument();
        await act(async () => undefined);
        gone('who');
        only.unmount();
        service.approvals.mockResolvedValue(waitsForGate([{ task_id: 9, title: 'Design export' }, { task_id: 10, title: 'Agree the columns' }]));
        view(dependent({ owner_approval_wait: approvalWait([summary, gateWait({ task_id: 10, title: 'Agree the columns', can_record: true, record_blocker: null })]) }),
            { identity: confirmedLocalIdentity() });
        expect(await screen.findByText(t('who'))).toBeInTheDocument();
        expect(screen.getAllByText(t('planSummaryGate'))).toHaveLength(1);
        expect(within(link()!.closest('li')!).getByText(t('planSummaryGate'))).toBeInTheDocument();
    });
});
