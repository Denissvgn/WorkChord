import { screen, waitFor, within } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import i18n from '../i18n/i18n';
import { renderWithProviders } from '../test/renderWithProviders';
import { useIterationStore } from '../store/iterationStore';
import type { GanttResponse, GanttTask } from '../types/gantt';
import type { Iteration } from '../types/iteration';
import GanttPage from './GanttPage';
import { memberIdentity } from '../test/identityFixtures';

import { Button } from '../components/common/Button';
const ganttServiceMock = vi.hoisted(() => ({
    getChart: vi.fn(),
    previewSchedule: vi.fn(),
    explainSchedule: vi.fn(),
}));
const iterationServiceMock = vi.hoisted(() => ({
    getAll: vi.fn(),
}));
const taskServiceMock = vi.hoisted(() => ({
    batchUpdate: vi.fn(),
}));

vi.mock('../services/ganttService', () => ({ ganttService: ganttServiceMock }));
const snapshotServiceMock = vi.hoisted(() => ({ list: vi.fn(), restore: vi.fn() }));
vi.mock('../services/snapshotService', () => ({ snapshotService: snapshotServiceMock }));
vi.mock('../services/iterationService', () => ({ iterationService: iterationServiceMock }));
vi.mock('../services/taskService', () => ({ taskService: taskServiceMock }));
vi.mock('../components/gantt/GanttChart', () => ({
    GanttChart: ({
        sandboxMode,
        onSaveSandbox,
    }: {
        sandboxMode: boolean;
        onSaveSandbox: (taskId: number, changes: Partial<GanttTask>) => void;
    }) => (
        <div>
            <p>Gantt chart</p>
            {sandboxMode && (
                <Button type="button" onClick={() => onSaveSandbox(1, { title: 'Draft task' })} variant="secondary">
                    Make draft edit
                </Button>
            )}
        </div>
    ),
}));

const iterationFixture: Iteration = {
    id: 1,
    name: 'Iteration 1',
    calendar_id: 1,
    start_date: '2026-01-05',
    end_date: '2026-01-16',
    working_days: 10,
};

const taskFixture: GanttTask = {
    id: 1,
    title: 'Task one',
    start_date: '2026-01-05',
    end_date: '2026-01-06',
    effort_days: 1,
    calculated_effort_days: 1,
    progress: 0,
    priority: 5,
    status: 'planned',
    is_composite: false,
    is_overdue: false,
    is_delayed: false,
    is_optional: false,
    is_outside_constraints: false,
    tags: [],
    assignees: [],
    children: [],
    dependencies: [],
    version: 1,
};

const ganttFixture: GanttResponse = {
    iteration: iterationFixture,
    tasks: [taskFixture],
    overdue_task_ids: [],
    holidays: [],
    weekends: [],
    member_vacations: {},
    schedule_result: null,
};

describe('GanttPage hardening', () => {
    beforeEach(() => {
        useIterationStore.setState({ selectedIterationId: 1 });
        iterationServiceMock.getAll.mockResolvedValue([iterationFixture]);
        ganttServiceMock.getChart.mockResolvedValue(ganttFixture);
        ganttServiceMock.previewSchedule.mockReset();
        ganttServiceMock.explainSchedule.mockReset();
        taskServiceMock.batchUpdate.mockReset();
    });

    it('keeps failed sandbox previews recoverable and prevents applying unvalidated edits', async () => {
        ganttServiceMock.previewSchedule.mockRejectedValue(new Error('Preview unavailable'));
        const { user } = renderWithProviders(<GanttPage />);

        await screen.findByText('Gantt chart');
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') }));
        await user.click(screen.getByRole('button', { name: 'Make draft edit' }));
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.previewResult') }));

        const previewAlert = await screen.findByRole('alert');
        expect(previewAlert).toHaveTextContent(i18n.t('gantt.simulationWarning'));
        expect(previewAlert).toHaveTextContent(i18n.t('gantt.simulationFailedDescription'));
        expect(screen.getByRole('button', { name: i18n.t('gantt.applyChangesCount', { count: 1 }) })).toBeDisabled();
        expect(taskServiceMock.batchUpdate).not.toHaveBeenCalled();

        await user.click(screen.getByRole('button', { name: i18n.t('gantt.retrySimulation') }));
        await waitFor(() => expect(ganttServiceMock.previewSchedule).toHaveBeenCalledTimes(2));

        await user.click(within(previewAlert).getByRole('button', { name: i18n.t('gantt.discardEdits') }));
        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
        expect(screen.getByRole('button', { name: i18n.t('gantt.applyChanges') })).toBeDisabled();
    });

    it('previews current edits before applying and can discard them', async () => {
        ganttServiceMock.previewSchedule.mockResolvedValue({ tasks: [taskFixture], input_revision: 4, input_planning_revision: 8 });
        taskServiceMock.batchUpdate.mockResolvedValue({});
        const { user } = renderWithProviders(<GanttPage />);
        await screen.findByText('Gantt chart');
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') }));
        expect(screen.getByText(new RegExp(i18n.t('gantt.sandboxBody')))).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Make draft edit' }));
        const apply = screen.getByRole('button', { name: i18n.t('gantt.applyChangesCount', { count: 1 }) });
        expect(apply).toBeDisabled();
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.previewResult') }));
        await waitFor(() => expect(apply).toBeEnabled());
        await user.click(apply);
        await waitFor(() => expect(taskServiceMock.batchUpdate).toHaveBeenCalledWith(1, expect.objectContaining({ expected_revision: 4, expected_planning_revision: 8 })));
        await waitFor(() => expect(screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') })).toBeVisible());
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') }));
        await user.click(screen.getByRole('button', { name: 'Make draft edit' }));
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.discardEdits') }));
        expect(screen.getByRole('button', { name: i18n.t('gantt.applyChanges') })).toBeDisabled();
        expect(taskServiceMock.batchUpdate).toHaveBeenCalledTimes(1);
    });

    it('prevents another apply when saving is unconfirmed', async () => {
        ganttServiceMock.previewSchedule.mockResolvedValue({ tasks: [taskFixture], input_revision: 4, input_planning_revision: 8 });
        taskServiceMock.batchUpdate.mockRejectedValue(new Error('Connection lost'));
        const { user } = renderWithProviders(<GanttPage />);
        await screen.findByText('Gantt chart');
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') }));
        await user.click(screen.getByRole('button', { name: 'Make draft edit' }));
        await user.click(screen.getByRole('button', { name: i18n.t('gantt.previewResult') }));
        const apply = screen.getByRole('button', { name: i18n.t('gantt.applyChangesCount', { count: 1 }) });
        await waitFor(() => expect(apply).toBeEnabled());
        await user.click(apply);
        await waitFor(() => expect(apply).toBeDisabled());
        expect(taskServiceMock.batchUpdate).toHaveBeenCalledTimes(1);
    });

    it('offers retry and an explicit safe exit when a schedule explanation fails', async () => {
        ganttServiceMock.explainSchedule.mockRejectedValue(new Error('Explanation unavailable'));
        const { user } = renderWithProviders(<GanttPage />);

        await screen.findByText('Gantt chart');
        await user.click(screen.getByRole('button', { name: i18n.t('actions.moreActions') }));
        await user.click(screen.getByRole('menuitem', { name: i18n.t('gantt.explainSchedule') }));

        const explanationAlert = await screen.findByRole('alert');
        expect(explanationAlert).toHaveTextContent(i18n.t('gantt.explanationFailed'));
        expect(explanationAlert).toHaveTextContent(i18n.t('gantt.explanationUnavailableDescription'));

        await user.click(screen.getByRole('button', { name: i18n.t('gantt.retryExplanation') }));
        await waitFor(() => expect(ganttServiceMock.explainSchedule).toHaveBeenCalledTimes(2));

        await user.click(screen.getByRole('button', { name: i18n.t('gantt.continueWithoutExplanation') }));
        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
        expect(screen.getByText('Gantt chart')).toBeVisible();
    });
});

describe('GanttPage in a read-only session', () => {
    beforeEach(() => {
        useIterationStore.setState({ selectedIterationId: 1 });
        iterationServiceMock.getAll.mockResolvedValue([iterationFixture]);
        ganttServiceMock.getChart.mockResolvedValue(ganttFixture);
        ganttServiceMock.previewSchedule.mockReset();
        ganttServiceMock.explainSchedule.mockReset();
    });

    it('keeps Try changes and Explain schedule off and says why', async () => {
        const { user } = renderWithProviders(<GanttPage />, { identity: memberIdentity({ access: 'observe' }) });
        await screen.findByText('Gantt chart');

        const tryChanges = screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') });
        expect(tryChanges).toBeDisabled();
        expect(tryChanges).toHaveAccessibleDescription(expect.stringContaining('This session is read-only.'));
        expect(screen.getByText('This session is read-only.')).toBeVisible();
        await user.click(tryChanges);
        expect(screen.queryByRole('button', { name: 'Make draft edit' })).not.toBeInTheDocument();

        await user.click(screen.getByRole('button', { name: i18n.t('actions.moreActions') }));
        const explain = screen.getByRole('menuitem', { name: i18n.t('gantt.explainSchedule') });
        expect(explain).toHaveAttribute('aria-disabled', 'true');
        expect(explain).toHaveAccessibleDescription('This session is read-only.');
        await user.click(explain);
        expect(ganttServiceMock.explainSchedule).not.toHaveBeenCalled();
    });

    it('lists the snapshots but keeps Restore off with the reason', async () => {
        snapshotServiceMock.list.mockResolvedValue([{ filename: 'before-plan.json', created_at: null, reason: 'Before planning', size_bytes: 10 }]);
        const { user } = renderWithProviders(<GanttPage />, { identity: memberIdentity({ access: 'observe' }) });
        await screen.findByText('Gantt chart');
        await user.click(screen.getByRole('button', { name: i18n.t('actions.moreActions') }));
        await user.click(screen.getByRole('menuitem', { name: i18n.t('snapshots.open') }));
        const dialog = await screen.findByRole('dialog', { name: i18n.t('snapshots.title') });
        expect(await within(dialog).findByText('before-plan.json')).toBeVisible();
        const restore = within(dialog).getByRole('button', { name: i18n.t('snapshots.restore') });
        expect(restore).toBeDisabled();
        expect(restore).toHaveAccessibleDescription('This session is read-only.');
        expect(snapshotServiceMock.restore).not.toHaveBeenCalled();
    });

    it('leaves Try changes open to an editable session', async () => {
        const { user } = renderWithProviders(<GanttPage />, { identity: memberIdentity({ access: 'full' }) });
        await screen.findByText('Gantt chart');
        const tryChanges = screen.getByRole('button', { name: i18n.t('gantt.sandboxMode') });
        expect(tryChanges).toBeEnabled();
        expect(screen.queryByText('This session is read-only.')).not.toBeInTheDocument();
        await user.click(tryChanges);
        expect(screen.getByRole('button', { name: 'Make draft edit' })).toBeVisible();
    });
});
