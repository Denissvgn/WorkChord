import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../../features/workspaceQueryPolicy';
import { renderWithProviders } from '../../test/renderWithProviders';
import { memberIdentity } from '../../test/identityFixtures';
import { approvalRecord, approvalWait, gateTask, gateWait, noRecord, oneRecord, recordActions } from '../../test/fixtures/ownerApproval';
import type { IterationPlanningReadinessSummary } from '../../types/iteration';
import type { OwnerApprovalGate } from '../../types/task';
import { TaskApprovalsPanel } from '../tasks/TaskApprovalsPanel';
import { PlanBlockersSection } from './PlanBlockersSection';

const api = vi.hoisted(() => ({ getPlanningReadiness: vi.fn(), approvals: vi.fn(), recordApproval: vi.fn(), actions: vi.fn() }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getPlanningReadiness: api.getPlanningReadiness } }));
vi.mock('../../services/taskService', () => ({ taskService: api }));

const t = (key: string, options: Record<string, unknown> = {}) => i18n.t(`ownerApproval.${key}`, options);
const text = () => document.body.textContent ?? '';
const serverError = () => Object.assign(new Error('failed'), { response: { status: 500, data: {} } });

type Waits = NonNullable<IterationPlanningReadinessSummary['owner_approval_waits']>;
const waitFor12 = (gates: OwnerApprovalGate[] = [gateWait()], total?: number): Waits[number] => ({
    task_id: 12, task_title: 'Build export', wait: approvalWait(gates, total ?? gates.length),
});
const readiness = (count: number, waits: Waits = [waitFor12()]) => ({
    iteration_id: 1, tasks_waiting_on_owner_approval: count, owner_approval_waits: waits,
}) as unknown as IterationPlanningReadinessSummary;

const section = () => <PlanBlockersSection iterationId={1} tasks={[]} members={[]} unassignedCount={0} effortCount={0} />;
const show = () => renderWithProviders(section(), { identity: memberIdentity() });
const heading = (count: number) => screen.findByRole('heading', { name: t('planCount', { count }) });
const region = (count: number) => screen.getByRole('region', { name: t('planCount', { count }) });
const link = (name: string) => screen.getByRole('link', { name });
const target = (name: string) => {
    const url = new URL(link(name).getAttribute('href')!, 'http://app.test');
    return [url.pathname, url.searchParams.get('task'), url.searchParams.get('part'), url.searchParams.get('fromPlanStep')];
};

beforeEach(() => { vi.clearAllMocks(); });
afterEach(async () => { await changeAppLanguage('en'); });

describe('the plan\'s list of tasks that wait for an owner\'s approval', () => {
    it.each(['en', 'ru'].flatMap(language => ([
        [language, 'closed and accepted', 'closed', true, false, 'accepted'],
        [language, 'closed and accepted, for a recorder', 'closed', true, true, 'accepted'],
        [language, 'implemented', 'resolved', false, false, 'implemented'],
        [language, 'closed without acceptance', 'closed', false, false, 'closed'],
    ] as const)))('names the gate and its state, in %s: %s', async (language, _case, status, accepted, canRecord, state) => {
        await changeAppLanguage(language);
        api.getPlanningReadiness.mockResolvedValue(readiness(1, [waitFor12([gateWait({ status, accepted, can_record: canRecord, record_blocker: canRecord ? null : 'approval_recorder_required' })])]));
        show();
        expect(await heading(1)).toBeInTheDocument();
        expect(screen.getByText(t('planHelp'))).toBeInTheDocument();
        expect(screen.getByText(t('who'))).toBeInTheDocument();
        expect(target('#12 · Build export')).toEqual(['/tasks', '12', null, 'blockers']);
        const word = i18n.t(state === 'closed' ? 'statuses.closed' : `taskList.${state}`);
        expect(word).not.toMatch(/^(statuses|taskList)\./);
        expect(target(t('planGate', { id: 9, title: 'Design export', state: word }))).toEqual(['/tasks', '9', 'work', 'blockers']);
        if (canRecord) expect(target(t('planRecord', { id: 9 }))).toEqual(['/tasks', '9', 'work', 'blockers']);
        else expect(screen.queryByRole('link', { name: t('planRecord', { id: 9 }) })).not.toBeInTheDocument();
    });

    it('shows nothing of a gate the reader cannot see', async () => {
        api.getPlanningReadiness.mockResolvedValue(readiness(1, [waitFor12([gateWait({ title: null, status: null, accepted: null })])]));
        show();
        await heading(1);
        expect(screen.getByText(t('hiddenGate', { id: 9 }))).toBeInTheDocument();
        expect(within(region(1)).getAllByRole('link').map(item => item.textContent)).toEqual(['#12 · Build export']);
        for (const word of ['Design export', i18n.t('statuses.closed'), i18n.t('taskList.accepted')]) expect(region(1).textContent).not.toContain(word);
    });

    it('sends nobody to a form on a gate with subtasks', async () => {
        api.getPlanningReadiness.mockResolvedValue(readiness(1, [waitFor12([gateWait({ record_blocker: 'approval_requires_leaf_work' })])]));
        show();
        await heading(1);
        expect(screen.getByText(t('planSummaryGate'))).toBeInTheDocument();
        expect(screen.queryByRole('link', { name: t('planRecord', { id: 9 }) })).not.toBeInTheDocument();
    });

    it('counts the tasks and the gates it does not list', async () => {
        const gates = Array.from({ length: 10 }, (_, index) => gateWait({ task_id: 20 + index, title: `Prerequisite ${index + 1}` }));
        const waits = Array.from({ length: 20 }, (_, index) => ({ ...waitFor12(index ? [gateWait()] : gates, index ? 1 : 12), task_id: 100 + index }));
        api.getPlanningReadiness.mockResolvedValue(readiness(25, waits));
        show();
        expect(await heading(25)).toBeInTheDocument();
        expect(screen.getByText(t('planMoreTasks', { count: 5 }))).toBeInTheDocument();
        expect(screen.getAllByText(t('moreGates', { count: 2 }))).toHaveLength(1);
    });

    it.each([
        ['none waits', () => Promise.resolve(readiness(0, [])), 'success'],
        ['the server gives no such facts', () => Promise.resolve({ iteration_id: 1 }), 'success'],
        ['the read has not answered', () => new Promise(() => undefined), 'pending'],
    ])('says nothing of approvals when %s', async (_case, answer, state) => {
        api.getPlanningReadiness.mockImplementation(answer);
        const { queryClient } = show();
        // Judged once the read stands where the case says, so the section has had its answer.
        await waitFor(() => expect(queryClient.getQueryState(['planning-navigation-summary', 1])?.status).toBe(state));
        await act(async () => new Promise(resolve => { setTimeout(resolve, 0); }));
        expect(api.getPlanningReadiness).toHaveBeenCalledWith(1);
        expect(text()).not.toMatch(/approv|одобрен/i);
    });
});

describe('the plan\'s list before and after the approval is recorded', () => {
    const stops: (() => void)[] = [];
    afterEach(() => { stops.splice(0).forEach(stop => stop()); });

    const recordBeside = async (after: () => Promise<unknown>) => {
        const client = createWorkspaceQueryClient('test');
        stops.push(installWorkspaceQueryPolicy(client));
        for (const root of ['taskActions', 'planning-navigation-summary']) client.setQueryDefaults([root], { ...client.getQueryDefaults([root]), retry: false });
        api.getPlanningReadiness.mockResolvedValue(readiness(1));
        api.actions.mockResolvedValue(recordActions(true));
        api.approvals.mockResolvedValue(noRecord());
        api.recordApproval.mockResolvedValue(approvalRecord());
        const view = renderWithProviders(<>
            {section()}
            <TaskApprovalsPanel task={gateTask()} canRecord disabled={false} onPending={vi.fn()} />
        </>, { queryClient: client, identity: memberIdentity() });
        await heading(1);
        api.getPlanningReadiness.mockImplementation(after);
        api.approvals.mockResolvedValue(oneRecord());
        await view.user.click(await screen.findByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        await view.user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalApprover') }), 'Olga');
        await view.user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalReasonLabel') }), 'The owner approved it in chat');
        await view.user.click(screen.getByRole('button', { name: i18n.t('domain.approvalRecord') }));
        await screen.findByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }));
        return view;
    };

    it('drops the task once the plan is read again', async () => {
        await recordBeside(async () => readiness(0, []));
        await waitFor(() => expect(screen.queryByRole('heading', { name: t('planCount', { count: 1 }) })).not.toBeInTheDocument());
        expect(screen.getByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }))).toBeInTheDocument();
    });

    it('says that the list may be old when the plan cannot be read again', async () => {
        await recordBeside(() => Promise.reject(serverError()));
        expect(await screen.findByText(t('outOfDate'))).toBeInTheDocument();
        expect(screen.getByRole('heading', { name: t('planCount', { count: 1 }) })).toBeInTheDocument();
        expect(link('#12 · Build export')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: i18n.t('queryFeedback.retry') })).toBeInTheDocument();
        expect(text()).not.toContain(i18n.t('domain.approvalRecordFailed'));
        expect(text()).not.toContain(t('saveUnknown'));
        expect(screen.getByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }))).toBeInTheDocument();
    });
});
