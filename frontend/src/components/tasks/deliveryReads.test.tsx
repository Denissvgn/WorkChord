import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { taskDetailResponse } from '../../test/fixtures/taskDetail';
import type { usePipelineBoard } from './usePipelineBoard';
import type { Task, TaskDeliveryEvidence } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { TaskReadView } from './TaskReadView';
import { TaskReviewer } from './TaskReviewer';
import { PipelineView } from './PipelineView';
import { GanttChart } from '../gantt/GanttChart';

const tasksApi = vi.hoisted(() => ({ getByIteration: vi.fn(), getDetail: vi.fn(), getById: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: tasksApi }));
vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([
    { id: 7, name: 'Builder', profile_id: 9, profile: { profile_kind: 'agent', agent_connected: true } },
]) } }));
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: () => null }));
vi.mock('./DeliveryDependencies', () => ({ DeliveryDependencies: () => null }));
vi.mock('./GitHubReconciliationPanel', () => ({ GitHubReconciliationPanel: () => null }));
vi.mock('./TaskDiscussion', () => ({ TaskDiscussion: () => null }));
vi.mock('./TimeEntriesPanel', () => ({ TimeEntriesPanel: () => null }));
vi.mock('./TaskTimelinePanel', () => ({ TaskTimelinePanel: () => null }));
vi.mock('../gantt/TaskEditDrawer', () => ({ TaskEditDrawer: () => null }));
vi.mock('@tanstack/react-virtual', () => ({ useVirtualizer: (options: { count: number; horizontal?: boolean }) => ({
    getTotalSize: () => options.count * 50,
    getVirtualItems: () => options.horizontal ? [] : Array.from({ length: options.count }, (_, index) => ({ index, key: index, start: index * 50, size: 50 })),
    measureElement: () => undefined, scrollToIndex: () => undefined, measure: () => undefined,
}) }));

const base = {
    id: 101, title: 'Import holidays', version: 3, iteration_id: 2, project_id: 1, status: 'resolved', assignee: { id: 7, name: 'Builder' },
    owner_profile_id: 9, start_date: '2026-11-17', end_date: '2026-11-21', priority: 3, effort_days: 2,
    dependencies: [], children: [], tags: [], external_links: [], request_count: 0,
    is_composite: false, is_optional: false, is_deferred: false, is_overdue: false, is_delayed: false,
    agent_working: false, claimed_by: null, agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
} as unknown as Task;
const task = (overrides: Partial<Task> = {}) => ({ ...base, ...overrides }) as Task;
const submitted = (evidence: TaskDeliveryEvidence, overrides: Partial<Task> = {}) => task({ delivery_evidence: evidence, ...overrides });
const claim = { id: 4, name: 'runtime', display_name: 'Runtime connection' };

/** What the Gantt read carries for a task and its subtasks: no dispatch, claim or evidence facts. */
const ganttRow = (source: Task): GanttTask => {
    const row: Partial<Task> = { ...source };
    delete row.agent_readiness;
    delete row.agent_working;
    delete row.claimed_by;
    delete row.delivery_evidence;
    return { ...row, children: source.children.map(ganttRow) } as unknown as GanttTask;
};
const gantt = (rows: Task[]) => <GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={rows.map(ganttRow)} weekends={[]} holidays={[]} memberVacations={{}} />;
const panel = (current: Task) => <TaskReadView task={current} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} />;

/** A client that already holds `data` under `queryKey`, read `age` milliseconds ago by an earlier view. */
const holding = (queryKey: unknown[], data: unknown, age = 1_000) => {
    const client = createTestQueryClient();
    // As in the app, a task read stays fresh for a while, so only a view that asks reads it again.
    client.setQueryDefaults(['tasks'], { staleTime: 15_000 });
    client.setQueryData(queryKey, data, { updatedAt: Date.now() - age });
    return client;
};
/** A read that is answered when the test says so, or never. */
const later = () => {
    let answer!: (value: unknown) => void;
    return { promise: new Promise(resolve => { answer = resolve; }), answer: (value: unknown) => answer(value) };
};
const refused = () => Promise.reject(new Error('Read failed'));

const chips = () => Array.from(document.querySelectorAll('[data-state-chip]'), chip => chip.textContent);
const lines = () => Array.from(document.querySelectorAll('[data-agent-dispatch]'), line => line.textContent!.replace(/^[^:]+:\s*/, ''));
const line = (id: number) => document.querySelector(`[data-task-people="${id}"] [data-agent-dispatch]`);
const marked = () => Array.from(document.querySelectorAll('[data-gantt-accepted-awaiting-merge]'), mark => Number(mark.getAttribute('data-gantt-accepted-awaiting-merge')));

beforeEach(() => {
    tasksApi.getByIteration.mockReset();
    tasksApi.getById.mockReset();
    tasksApi.getDetail.mockReset();
    tasksApi.getDetail.mockImplementation(async (id: number) => taskDetailResponse(task({ id }), null));
});

describe('a held row below a parent on the Gantt', () => {
    const held = (id: number, evidence: TaskDeliveryEvidence) => submitted(evidence, { id, title: `Held ${id}`, accepted_awaiting_merge: true });
    const parent = (id: number, children: Task[]) => task({ id, title: `Parent ${id}`, status: 'planned', is_composite: true, children });
    const rows = [parent(1, [
        parent(2, [
            held(3, deliveryEvidence('approved', { merge: { state: 'head_changed' } })),
            held(4, deliveryEvidence('approved')),
            parent(5, [held(6, deliveryEvidence('unassigned'))]),
        ]),
        held(7, deliveryEvidence('stale', { submission: null })),
    ])];

    it('drops the mark and renames the line at every depth where the pass no longer stands', async () => {
        tasksApi.getByIteration.mockResolvedValue(rows);
        renderWithProviders(gantt(rows));
        await waitFor(() => expect(marked()).toEqual([4]));
        expect(line(3)).toHaveTextContent('Implemented');
        expect(line(4)).toHaveTextContent('Accepted, awaiting merge');
        expect(line(6)).toHaveTextContent('Awaiting review');
        expect(line(7)).toHaveTextContent('Implemented');
        // The row's accessible name carries the same mark.
        expect(screen.getAllByRole('button', { name: /^Open Held .*Accepted, awaiting merge/ })).toHaveLength(1);
        expect(tasksApi.getByIteration).toHaveBeenCalledTimes(1);
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
    });
});

describe('a list kept from an earlier view', () => {
    const kept = submitted(deliveryEvidence('assigned'));
    const current = submitted(deliveryEvidence('unassigned'));

    it('is not believed on the Gantt while it is read again', async () => {
        const read = later();
        tasksApi.getByIteration.mockReturnValue(read.promise);
        renderWithProviders(gantt([kept]), { queryClient: holding(['tasks', 2], [kept]) });
        await waitFor(() => expect(lines()).toEqual(['Implemented']));
        await waitFor(() => expect(tasksApi.getByIteration).toHaveBeenCalled());
        expect(screen.queryByText(/In review/)).not.toBeInTheDocument();
        await act(async () => read.answer([current]));
        await waitFor(() => expect(lines()).toEqual(['Awaiting review']));
    });

    it('is not believed on the Gantt after the new read fails', async () => {
        tasksApi.getByIteration.mockImplementation(refused);
        const client = holding(['tasks', 2], [kept]);
        renderWithProviders(gantt([kept]), { queryClient: client });
        await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('error'));
        expect(lines()).toEqual(['Implemented']);
    });

    it('leaves out a list row that disagrees with a Gantt row about the hold', async () => {
        // The Gantt was read after the pass was withdrawn, the list before.
        tasksApi.getByIteration.mockResolvedValue([submitted(deliveryEvidence('approved'), { accepted_awaiting_merge: true })]);
        const client = createTestQueryClient();
        renderWithProviders(gantt([task({ accepted_awaiting_merge: false })]), { queryClient: client });
        await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('success'));
        expect(lines()).toEqual(['Implemented']);
        expect(marked()).toEqual([]);
    });

    it('names no Reviewer on a pipeline card while it is read again', async () => {
        const read = later();
        tasksApi.getByIteration.mockReturnValue(read.promise);
        const card = task({ id: 101 });
        const query = { page: { stage: 'verification_required', items: [card], counts: { verification_required: 1 } }, canRead: true, isPending: false, isError: false } as unknown as ReturnType<typeof usePipelineBoard>;
        renderWithProviders(<PipelineView query={query} onOpenTask={vi.fn()} />, {
            queryClient: holding(['tasks', 2], [kept]), initialEntries: ['/tasks?stage=verification_required'],
        });
        await waitFor(() => expect(tasksApi.getByIteration).toHaveBeenCalled());
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
        // The card's task is a subtask in the list.
        await act(async () => read.answer([task({ id: 1, status: 'planned', is_composite: true, children: [submitted(deliveryEvidence('assigned', { review: { reviewer_name: 'Priya' } }))] })]));
        expect(await screen.findByText('Reviewer: Priya')).toBeInTheDocument();
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
    });
});

describe('a panel opened again beside a cached read of the same task version', () => {
    const LABEL = { assigned: 'In review', unassigned: 'Awaiting review', approved: 'Accepted, awaiting merge' } as const;
    const key = ['tasks', 'assignee-detail', 101];

    it.each([['assigned', 'unassigned'], ['unassigned', 'assigned'], ['approved', 'unassigned']] as const)(
        'keeps the newer evidence of the row: cached %s, now %s', async (before, now) => {
            tasksApi.getById.mockResolvedValue(submitted(deliveryEvidence(before), { version: 4 }));
            // The first panel opens while the agent still works, and its own read sees the submission.
            const client = createTestQueryClient();
            const first = renderWithProviders(panel(task({ status: 'active' })), { queryClient: client });
            await waitFor(() => expect(lines()).toEqual([LABEL[before]]));
            expect(chips()).toEqual([LABEL[before]]);
            first.unmount();
            renderWithProviders(panel(submitted(deliveryEvidence(now), { version: 4 })), { queryClient: client });
            await waitFor(() => expect(lines()).toEqual([LABEL[now]]));
            expect(chips()).toEqual([LABEL[now]]);
        });

    it('does not bring back a claim the row no longer has, until a later read says so', async () => {
        const claimed = task({ status: 'active', claimed_by: claim, agent_working: true });
        const client = holding(key, claimed);
        tasksApi.getById.mockResolvedValue(claimed);
        renderWithProviders(panel(task({ status: 'active' })), { queryClient: client });
        await waitFor(() => expect(lines()).not.toHaveLength(0));
        expect(chips()).toEqual([]);
        expect(lines()).not.toContain('Working');
        await act(async () => { await client.refetchQueries({ queryKey: key }); });
        await waitFor(() => expect(chips()).toEqual(['Working']));
        expect(lines()).toEqual(['Working']);
    });

    it.each(['slow', 'failed'] as const)('shows the row while the new read is %s', async outcome => {
        const client = holding(key, submitted(deliveryEvidence('assigned')), 60_000);
        tasksApi.getById.mockImplementation(outcome === 'slow' ? () => later().promise : refused);
        renderWithProviders(panel(task({ status: 'active', claimed_by: claim, agent_working: true })), { queryClient: client });
        await waitFor(() => expect(tasksApi.getById).toHaveBeenCalled());
        await waitFor(() => expect(client.getQueryState(key)?.fetchStatus).toBe(outcome === 'slow' ? 'fetching' : 'idle'));
        await waitFor(() => expect(lines()).toEqual(['Working']));
        expect(chips()).toEqual(['Working']);
    });
});

describe('the reviewer named beside a label', () => {
    const cached = taskDetailResponse(submitted(deliveryEvidence('assigned')), 'Morgan');
    const shown = (current: Task) => renderWithProviders(<TaskReviewer task={current} />, { queryClient: holding(['taskReviewer', 101, 3], cached) });

    it('follows the assignment the task read reports canceled, not a cached reviewer read', () => {
        shown(submitted(deliveryEvidence('unassigned')));
        expect(screen.getByText(/Any authorized person/)).toBeInTheDocument();
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
    });

    it('follows the new assignment the task read reports, not a cached reviewer read', () => {
        shown(submitted(deliveryEvidence('assigned', { review: { reviewer_name: 'Priya' } })));
        expect(screen.getByText(/Priya/)).toBeInTheDocument();
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
    });
});
