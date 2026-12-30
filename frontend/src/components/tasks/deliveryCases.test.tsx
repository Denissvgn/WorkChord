import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor } from '@testing-library/react';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { taskDetailResponse } from '../../test/fixtures/taskDetail';
import { memberIdentity, localIdentity } from '../../test/identityFixtures';
import { changeAppLanguage, default as i18n } from '../../i18n/i18n';
import { DELIVERY_STATE_LABEL_KEY } from '../../features/deliveryState';
import type { usePipelineBoard } from './usePipelineBoard';
import type { Task, TaskDeliveryEvidence } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import type { TaskFilters } from './TaskFiltersBar';
import { TaskList } from './TaskList';
import { TaskReadView } from './TaskReadView';
import { TaskReviewer } from './TaskReviewer';
import { TaskHeldAcceptance } from './TaskHeldAcceptance';
import { TaskEditorDrawer } from './TaskEditorDrawer';
import { KanbanBoard } from './KanbanBoard/KanbanBoard';
import { PipelineView } from './PipelineView';
import { ProjectTaskTree } from '../projects/ProjectTaskTree';
import { GanttChart } from '../gantt/GanttChart';

const tasksApi = vi.hoisted(() => ({ getByIteration: vi.fn(), getDetail: vi.fn(), getById: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: tasksApi }));
vi.mock('../../services/teamService', () => ({ teamService: {
    getByIteration: vi.fn().mockResolvedValue([{ id: 7, name: 'Builder', profile_id: 9, profile: { profile_kind: 'agent', agent_connected: true } }]),
    getProfiles: vi.fn().mockResolvedValue([]), getWorkload: vi.fn().mockResolvedValue([]),
} }));
vi.mock('../../services/labelService', () => ({ labelService: { getGroups: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../services/projectService', () => ({ projectService: { getAll: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../services/iterationService', () => ({ iterationService: {
    getById: vi.fn().mockResolvedValue({ id: 2, name: 'Iteration', project_id: null }), getAll: vi.fn().mockResolvedValue([]),
} }));
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: () => null }));
vi.mock('./DeliveryDependencies', () => ({ DeliveryDependencies: () => null }));
vi.mock('./GitHubReconciliationPanel', () => ({ GitHubReconciliationPanel: () => null }));
vi.mock('./TaskDiscussion', () => ({ TaskDiscussion: () => null }));
vi.mock('./TimeEntriesPanel', () => ({ TimeEntriesPanel: () => null }));
vi.mock('./TaskTimelinePanel', () => ({ TaskTimelinePanel: () => null }));
vi.mock('./TaskForm', () => ({ TaskForm: () => <p>Edit form</p> }));
vi.mock('../gantt/TaskEditDrawer', () => ({ TaskEditDrawer: () => null }));
vi.mock('@tanstack/react-virtual', () => ({ useVirtualizer: (options: { count: number; horizontal?: boolean }) => ({
    getTotalSize: () => options.count * 50,
    getVirtualItems: () => options.horizontal ? [] : Array.from({ length: options.count }, (_, index) => ({ index, key: index, start: index * 50, size: 50 })),
    measureElement: () => undefined, scrollToIndex: () => undefined, measure: () => undefined,
}) }));

const agent = { id: 7, name: 'Builder' };
const base = {
    id: 101, title: 'Import holidays', version: 3, iteration_id: 2, project_id: 1, status: 'resolved', assignee: agent,
    owner_profile_id: 9, start_date: '2026-11-17', end_date: '2026-11-21', priority: 3, effort_days: 2, sort_order: 1,
    dependencies: [], children: [], tags: [], external_links: [], request_count: 0,
    is_composite: false, is_optional: false, is_deferred: false, is_overdue: false, is_delayed: false,
    agent_working: false, claimed_by: null, agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
} as unknown as Task;
const task = (overrides: Partial<Task> = {}) => ({ ...base, ...overrides }) as Task;
const submitted = (evidence: TaskDeliveryEvidence | undefined, overrides: Partial<Task> = {}) => task({ delivery_evidence: evidence, ...overrides });
/** A task whose row still carries the server's held flag. */
const held = (evidence: TaskDeliveryEvidence | undefined, overrides: Partial<Task> = {}) => submitted(evidence, { accepted_awaiting_merge: true, ...overrides });
const passed = () => deliveryEvidence('approved');
const lapsed = () => deliveryEvidence('unassigned');
const claim = { id: 4, name: 'runtime', display_name: 'Runtime connection' };
const retained = { run_id: 12, kind: 'local_commit' as const };
const working = () => task({ status: 'active', claimed_by: claim, agent_working: true });

/** What the Gantt read carries for a task and its subtasks: no dispatch, claim or evidence facts. */
const ganttRow = (source: Task): GanttTask => {
    const row: Partial<Task> = { ...source };
    delete row.agent_readiness;
    delete row.agent_working;
    delete row.claimed_by;
    delete row.retained_work;
    delete row.delivery_evidence;
    return { ...row, children: source.children.map(ganttRow) } as unknown as GanttTask;
};
const gantt = (rows: Task[]) => <GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={rows.map(ganttRow)} weekends={[]} holidays={[]} memberVacations={{}} />;
/** A pipeline card: no evidence, no claim and no live assignment. */
const card = (source: Task) => {
    const row: Partial<Task> = { ...source };
    delete row.agent_working;
    delete row.claimed_by;
    delete row.delivery_evidence;
    delete row.accepted_awaiting_merge;
    return row as Task;
};
const pipeline = (rows: Task[]) => <PipelineView onOpenTask={vi.fn()} query={{
    page: { stage: 'verification_required', items: rows.map(card), counts: { verification_required: rows.length } }, canRead: true, isPending: false, isError: false,
} as unknown as ReturnType<typeof usePipelineBoard>} />;
const PIPELINE_ROUTE = { initialEntries: ['/tasks?stage=verification_required'] };
const panel = (current: Task) => <TaskReadView task={current} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} />;
const list = (filters?: TaskFilters, sortKey: 'priority' | 'title' = 'priority') => <TaskList iterationId={2} sortKey={sortKey} groupByStatus={false} filters={filters} />;
const tree = (rows: Task[]) => <ProjectTaskTree sections={[{ key: 'all', tasks: rows }]} />;

const chips = () => Array.from(document.querySelectorAll('[data-state-chip]'), chip => chip.textContent);
const lines = () => Array.from(document.querySelectorAll('[data-agent-dispatch]'), line => line.textContent!.replace(/^[^:]+:\s*/, ''));
const reviewers = () => Array.from(document.querySelectorAll('[data-reviewer-cell]'), cell => cell.textContent);
const marked = () => Array.from(document.querySelectorAll('[data-gantt-accepted-awaiting-merge]'), mark => Number(mark.getAttribute('data-gantt-accepted-awaiting-merge')));
/** The Gantt rows whose accessible name says a pass. */
const namedPassed = () => Array.from(document.querySelectorAll('[aria-label]'), node => node.getAttribute('aria-label')!)
    .filter(name => /Accepted, awaiting merge|Принято, ждёт слияния/.test(name));
const chipOf = (title: string) => {
    const row = Array.from(document.querySelectorAll<HTMLElement>('[data-task-row]')).find(item => item.textContent!.includes(title));
    return row?.querySelector('[data-state-chip]')?.textContent ?? null;
};
const expectNoPass = () => {
    expect(marked()).toEqual([]);
    expect(namedPassed()).toEqual([]);
};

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
    let refuse!: (error: Error) => void;
    const promise = new Promise((resolve, reject) => { answer = resolve; refuse = reject; });
    return { promise, answer: (value: unknown) => answer(value), refuse: () => refuse(new Error('Read failed')) };
};
const failed = () => Promise.reject(new Error('Read failed'));
const settled = () => act(async () => { await new Promise(resolve => setTimeout(resolve, 20)); });

beforeEach(() => {
    tasksApi.getByIteration.mockReset();
    tasksApi.getById.mockReset();
    tasksApi.getDetail.mockReset();
    tasksApi.getDetail.mockImplementation(async (id: number) => taskDetailResponse(task({ id }), null));
});
afterEach(async () => { await act(async () => { await changeAppLanguage('en'); }); });

describe('an active row that has no claim facts of its own', () => {
    const views = { Gantt: () => [gantt([task({ status: 'active' })]), undefined] as const,
        pipeline: () => [pipeline([task({ status: 'active' })]), PIPELINE_ROUTE] as const };
    const kept = { 'a claim': [working(), 'Working'], 'a retained commit': [task({ status: 'active', retained_work: retained }), 'Retained work awaiting delivery'],
        'a queued assignment': [task({ status: 'active', agent_working: true }), 'Queued'] } as const;

    describe.each(['Gantt', 'pipeline'] as const)('on the %s', surface => {
        it.each(Object.keys(kept) as (keyof typeof kept)[])('says nothing from a task read kept from an earlier view, which holds %s', async name => {
            const [cached, label] = kept[name];
            for (const outcome of ['slow', 'failed'] as const) {
                const read = later();
                tasksApi.getById.mockReset();
                tasksApi.getById.mockReturnValue(read.promise);
                const [view, route] = views[surface]();
                const rendered = renderWithProviders(view, { ...route, queryClient: holding(['tasks', 'assignee-detail', 101], cached) });
                await settled();
                expect(lines(), outcome).toEqual(['Agent status unknown']);
                expect(tasksApi.getById, outcome).toHaveBeenCalled();
                await act(async () => { if (outcome === 'slow') read.answer(cached); else read.refuse(); });
                await settled();
                expect(lines(), outcome).toEqual([outcome === 'slow' ? label : 'Agent status unknown']);
                rendered.unmount();
            }
        });
    });

    it.each(['Gantt', 'pipeline'] as const)('drops what it read on the %s when a later refresh fails', async surface => {
        tasksApi.getById.mockResolvedValue(working());
        const client = createTestQueryClient();
        const [view, route] = views[surface]();
        renderWithProviders(view, { ...route, queryClient: client });
        await waitFor(() => expect(lines()).toEqual(['Working']));
        tasksApi.getById.mockImplementation(failed);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 'assignee-detail', 101] }); });
        await waitFor(() => expect(lines()).toEqual(['Agent status unknown']));
    });

    it('names a retained commit on a pipeline card from a current read', async () => {
        const saved = task({ status: 'active', retained_work: retained });
        tasksApi.getById.mockResolvedValue(saved);
        renderWithProviders(pipeline([saved]), PIPELINE_ROUTE);
        await waitFor(() => expect(lines()).toEqual(['Retained work awaiting delivery']));
    });
});

describe('a submitted pipeline card', () => {
    it.each(['slow on its first read', 'failed on its first read', 'kept from an earlier view'] as const)('reads as Implemented and names nobody while the list is %s', async state => {
        tasksApi.getByIteration.mockImplementation(state === 'failed on its first read' ? failed : () => later().promise);
        const queryClient = state === 'kept from an earlier view' ? holding(['tasks', 2], [submitted(deliveryEvidence('assigned'))]) : createTestQueryClient();
        renderWithProviders(pipeline([task()]), { ...PIPELINE_ROUTE, queryClient });
        await settled();
        expect(lines()).toEqual(['Implemented']);
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
    });
});

describe('a pass recorded for work that no run submitted', () => {
    // A person's or an operator's pass has no verification assignment. An agent's pass counts through
    // its live one. The server reports no submitted run for either.
    const personPass = () => deliveryEvidence('approved', { submission: null, review: { assignment_id: undefined, actor_id: undefined, reviewer_name: undefined, approver_kind: 'person' } });
    const agentPass = () => deliveryEvidence('approved', { submission: null, review: { assignment_id: 71, actor_id: 8, reviewer_name: 'Morgan', approver_kind: 'agent' } });

    describe.each([['a person or operator', personPass], ['an agent with a live assignment', agentPass]] as const)('by %s', (_who, evidence) => {
        const current = () => held(evidence());

        it.each(['list', 'board', 'project tree', 'panel', 'Gantt', 'pipeline'] as const)('reads as accepted, awaiting merge on the %s', async surface => {
            tasksApi.getByIteration.mockResolvedValue([current()]);
            const view = { list: () => list(), board: () => <KanbanBoard iterationId={2} />, 'project tree': () => tree([current()]),
                panel: () => panel(current()), Gantt: () => gantt([current()]), pipeline: () => pipeline([current()]) }[surface];
            renderWithProviders(view(), surface === 'pipeline' ? PIPELINE_ROUTE : {});
            await waitFor(() => expect(lines()).toEqual(['Accepted, awaiting merge']));
            if (surface === 'Gantt') {
                expect(marked()).toEqual([101]);
                expect(namedPassed()).toHaveLength(1);
            } else if (surface !== 'pipeline') expect(chips()).toEqual(['Accepted, awaiting merge']);
        });
    });

    it.each(['person', 'operator', 'agent'] as const)('names a %s as the one who accepted in the held block', approver => {
        renderWithProviders(<TaskHeldAcceptance task={held(approver === 'agent' ? agentPass() : personPass(), { merge_approval: { id: 8, task_id: 101, approver_kind: approver, state: 'pending', stale_reasons: [] } as never })} />);
        expect(screen.getByRole('status')).toHaveTextContent('Accepted, awaiting merge');
        expect(screen.getByRole('status')).toHaveTextContent(i18n.t(`domain.heldBy_${approver}`, { reason: '' }));
    });

    const verified = () => held(deliveryEvidence('approved', { merge: { state: 'merged' } }));

    it.each(['list', 'board', 'project tree', 'panel', 'Gantt', 'pipeline'] as const)('waits for its closure, not for a merge, once the merge is verified, on the %s', async surface => {
        tasksApi.getByIteration.mockResolvedValue([verified()]);
        const view = { list: () => list(), board: () => <KanbanBoard iterationId={2} />, 'project tree': () => tree([verified()]),
            panel: () => panel(verified()), Gantt: () => gantt([verified()]), pipeline: () => pipeline([verified()]) }[surface];
        renderWithProviders(view(), surface === 'pipeline' ? PIPELINE_ROUTE : {});
        await waitFor(() => expect(lines()).toEqual(['Accepted, awaiting closure']));
        expect(document.body.textContent).not.toMatch(/awaiting merge/);
        if (surface === 'Gantt') expect(marked()).toEqual([101]);
        else if (surface !== 'pipeline') expect(chips()).toEqual(['Accepted, awaiting closure']);
    });

    it('waits for its closure in the badge of the details a list row opens', async () => {
        const WAITS = 'Work is accepted and waits only for its delivery merge';
        tasksApi.getByIteration.mockResolvedValue([held(deliveryEvidence('approved', { merge: { state: 'merged' } }), {
            agent_readiness: { is_ready: false, stage: 'waiting_on_merge', stage_reason: WAITS, blockers: [], warnings: [], criteria: [] } as never })]);
        const { user } = renderWithProviders(list());
        const title = await screen.findByRole('button', { name: 'Import holidays' });
        fireEvent.mouseEnter(title.closest('[data-task-row]')!);
        await user.click(screen.getByRole('button', { name: 'Actions for Import holidays' }));
        await user.click(screen.getByRole('menuitem', { name: /^Details/ }));
        const badge = screen.getByRole('button', { name: /Accepted, awaiting closure/ });
        await user.click(badge);
        expect(screen.queryByText(WAITS)).toBeNull();
        expect(document.body.textContent).not.toMatch(/awaiting merge/);
    });

    it('waits for its closure in the held block, which no longer names the merge as pending', () => {
        renderWithProviders(<TaskHeldAcceptance task={held(agentPass(), { delivery_evidence: deliveryEvidence('approved', { submission: null, merge: { state: 'merged' } }),
            merge_approval: { id: 8, task_id: 101, approver_kind: 'agent', state: 'pending', stale_reasons: [] } as never })} />);
        expect(screen.getByRole('status')).toHaveTextContent('Accepted, awaiting closure');
        expect(screen.getByRole('status')).toHaveTextContent('is verified; only closing the task is left');
        expect(screen.getByRole('status')).not.toHaveTextContent(/awaiting merge|review behind this acceptance/);
    });
});

describe('held subtasks below parents', () => {
    const parent = (id: number, children: Task[]) => task({ id, title: `Parent ${id}`, status: 'planned', is_composite: true, assignee: undefined, children });
    const sub = (id: number, evidence: TaskDeliveryEvidence) => held(evidence, { id, title: `Held ${id}`, sort_order: id });
    const rows = [parent(1, [parent(2, [
        sub(3, deliveryEvidence('approved', { merge: { state: 'head_changed' } })), sub(4, passed()),
        parent(5, [sub(6, lapsed())]),
    ]), sub(7, deliveryEvidence('stale'))])];
    const expected = { 'Held 3': 'Implemented', 'Held 4': 'Accepted, awaiting merge', 'Held 6': 'Awaiting review', 'Held 7': 'Awaiting review' };

    it.each(['list', 'project tree'] as const)('keeps only the current pass on the %s', async surface => {
        tasksApi.getByIteration.mockResolvedValue(rows);
        renderWithProviders(surface === 'list' ? list() : tree(rows));
        await waitFor(() => expect(Object.fromEntries(Object.keys(expected).map(title => [title, chipOf(title)]))).toEqual(expected));
    });
});

describe('a held Gantt row without current review evidence', () => {
    const row = held(undefined);

    it.each(['slow on its first read', 'failed on its first read', 'kept with a pass and slow', 'kept with a pass and failed'] as const)(
        'shows no pass while the list is %s', async state => {
            tasksApi.getByIteration.mockImplementation(state.endsWith('failed') || state.startsWith('failed') ? failed : () => later().promise);
            const queryClient = state.startsWith('kept') ? holding(['tasks', 2], [held(passed())]) : createTestQueryClient();
            renderWithProviders(gantt([row]), { queryClient });
            await waitFor(() => expect(tasksApi.getByIteration).toHaveBeenCalled());
            await settled();
            expect(lines()).toEqual(['Implemented']);
            expectNoPass();
        });

    it('keeps the mark off when the refresh after a lapse fails, and shows a later pass', async () => {
        tasksApi.getByIteration.mockResolvedValue([held(lapsed())]);
        const client = createTestQueryClient();
        renderWithProviders(gantt([row]), { queryClient: client });
        await waitFor(() => expect(lines()).toEqual(['Awaiting review']));
        expectNoPass();
        tasksApi.getByIteration.mockImplementation(failed);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
        await waitFor(() => expect(lines()).toEqual(['Implemented']));
        expectNoPass();
        tasksApi.getByIteration.mockResolvedValue([held(passed())]);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
        await waitFor(() => expect(marked()).toEqual([101]));
        expect(lines()).toEqual(['Accepted, awaiting merge']);
        expect(namedPassed()).toHaveLength(1);
    });

    it.each([['a lapse', lapsed, 'Awaiting review', []], ['a current pass', passed, 'Accepted, awaiting merge', [101]]] as const)(
        'keeps %s on the Gantt and the pipeline while the next refresh is slow', async (_name, evidence, label, mark) => {
            for (const surface of ['Gantt', 'pipeline'] as const) {
                tasksApi.getByIteration.mockReset();
                tasksApi.getByIteration.mockResolvedValue([held(evidence())]);
                const client = createTestQueryClient();
                const rendered = renderWithProviders(surface === 'Gantt' ? gantt([row]) : pipeline([row]),
                    { ...(surface === 'Gantt' ? {} : PIPELINE_ROUTE), queryClient: client });
                await waitFor(() => expect(lines(), surface).toEqual([label]));
                tasksApi.getByIteration.mockReturnValue(later().promise);
                await act(async () => { void client.refetchQueries({ queryKey: ['tasks', 2] }); });
                await settled();
                expect(lines(), surface).toEqual([label]);
                if (surface === 'Gantt') expect(marked()).toEqual(mark);
                rendered.unmount();
            }
        });

    it.each([
        ['the other hold flag', submitted(passed(), { accepted_awaiting_merge: false })],
        ['a newer active task', held(passed(), { status: 'active', version: 4 })],
        ['an older version', held(passed(), { version: 2 })],
    ] as const)('shows no pass while the list has %s, then follows the list', async (_name, other) => {
        tasksApi.getByIteration.mockResolvedValue([other]);
        const client = createTestQueryClient();
        renderWithProviders(gantt([row]), { queryClient: client });
        await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('success'));
        await settled();
        expect(lines()).toEqual(['Implemented']);
        expectNoPass();
        tasksApi.getByIteration.mockResolvedValue([held(passed())]);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
        await waitFor(() => expect(marked()).toEqual([101]));
    });

    it.each([['a newer active task', { status: 'active', version: 4 }], ['an older version', { version: 2 }]] as const)(
        'is Implemented on a pipeline card while the list has %s', async (_name, other) => {
            tasksApi.getByIteration.mockResolvedValue([held(passed(), other as Partial<Task>)]);
            const client = createTestQueryClient();
            renderWithProviders(pipeline([row]), { ...PIPELINE_ROUTE, queryClient: client });
            await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('success'));
            await settled();
            expect(lines()).toEqual(['Implemented']);
            expect(reviewers().join('')).toBe('');
            tasksApi.getByIteration.mockResolvedValue([held(passed())]);
            await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
            await waitFor(() => expect(lines()).toEqual(['Accepted, awaiting merge']));
        });

    it('uses the same words for the mark and the accessible name in Russian, or neither', async () => {
        await act(async () => { await changeAppLanguage('ru'); });
        tasksApi.getByIteration.mockImplementation(failed);
        const client = createTestQueryClient();
        renderWithProviders(gantt([row]), { queryClient: client });
        await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('error'));
        expect(lines()).toEqual(['Реализовано']);
        expectNoPass();
        expect(screen.queryByText('Принято, ждёт слияния', { selector: '[data-gantt-accepted-awaiting-merge]' })).not.toBeInTheDocument();
        tasksApi.getByIteration.mockResolvedValue([held(passed())]);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
        await waitFor(() => expect(document.querySelector('[data-gantt-accepted-awaiting-merge]')).toHaveTextContent('Принято, ждёт слияния'));
        expect(lines()).toEqual(['Принято, ждёт слияния']);
        expect(namedPassed()).toEqual([expect.stringContaining('Принято, ждёт слияния.')]);
    });
});

describe('forty submitted rows whose list cannot be read', () => {
    const rows = Array.from({ length: 40 }, (_, index) => held(undefined, { id: index + 1, title: `Task ${index + 1}` }));
    const readable = rows.map(row => ({ ...row, delivery_evidence: deliveryEvidence('assigned') }) as Task);

    it.each(['Gantt', 'pipeline', 'list'] as const)('starts no read per task on the %s', async surface => {
        tasksApi.getByIteration.mockResolvedValue(readable);
        const client = createTestQueryClient();
        renderWithProviders(surface === 'Gantt' ? gantt(rows) : surface === 'list' ? list() : pipeline(rows),
            { ...(surface === 'pipeline' ? PIPELINE_ROUTE : {}), queryClient: client });
        await waitFor(() => expect(reviewers().filter(text => text === 'Reviewer: Morgan').length).toBeGreaterThanOrEqual(40));
        expect(tasksApi.getByIteration).toHaveBeenCalledTimes(1);
        tasksApi.getByIteration.mockImplementation(failed);
        await act(async () => { await client.refetchQueries({ queryKey: ['tasks', 2] }); });
        await settled();
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
    });

    it.each(['Gantt', 'pipeline'] as const)('starts no read per task on the %s when the first read fails', async surface => {
        tasksApi.getByIteration.mockImplementation(failed);
        const client = createTestQueryClient();
        renderWithProviders(surface === 'Gantt' ? gantt(rows) : pipeline(rows), { ...(surface === 'pipeline' ? PIPELINE_ROUTE : {}), queryClient: client });
        await waitFor(() => expect(client.getQueryState(['tasks', 2])?.status).toBe('error'));
        await settled();
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
        expect(reviewers().join('')).toBe('');
    });
});

describe('the task panel and two reads of one task', () => {
    const detailKey = ['tasks', 'assignee-detail', 101];
    const active = () => task({ status: 'active' });

    it('does not count a read of a submitted task that was on its way when the panel got the row', async () => {
        const read = later();
        tasksApi.getById.mockReturnValue(read.promise);
        const client = createTestQueryClient();
        const first = renderWithProviders(panel(active()), { queryClient: client });
        await waitFor(() => expect(tasksApi.getById).toHaveBeenCalled());
        first.unmount();
        renderWithProviders(panel(submitted(lapsed(), { version: 4 })), { queryClient: client });
        await act(async () => read.answer(submitted(deliveryEvidence('assigned'), { version: 4 })));
        await settled();
        expect(chips()).toEqual(['Awaiting review']);
        expect(lines()).toEqual(['Awaiting review']);
    });

    it('keeps the newer version it has seen when the next read fails', async () => {
        tasksApi.getById.mockResolvedValue(submitted(lapsed(), { version: 4 }));
        const client = createTestQueryClient();
        renderWithProviders(panel(working()), { queryClient: client });
        await waitFor(() => expect(chips()).toEqual(['Awaiting review']));
        tasksApi.getById.mockImplementation(failed);
        await act(async () => { await client.refetchQueries({ queryKey: detailKey }); });
        await settled();
        expect(chips()).toEqual(['Awaiting review']);
        expect(lines()).toEqual(['Awaiting review']);
    });

    it('keeps a claim gone at the same version when the next read fails', async () => {
        const client = createTestQueryClient();
        const read = later();
        tasksApi.getById.mockReturnValue(read.promise);
        renderWithProviders(panel(working()), { queryClient: client });
        await waitFor(() => expect(chips()).toEqual(['Working']));
        await settled();
        await act(async () => read.answer(active()));
        await waitFor(() => expect(chips()).toEqual([]));
        tasksApi.getById.mockImplementation(failed);
        await act(async () => { await client.refetchQueries({ queryKey: detailKey }); });
        await settled();
        expect(chips()).toEqual([]);
        expect(lines()).not.toContain('Working');
    });

    it.each(['kept', 'dropped'] as const)('keeps a claim gone after the edit form and back, with the task read %s', async cache => {
        tasksApi.getDetail.mockResolvedValue(taskDetailResponse(working(), null));
        const read = later();
        tasksApi.getById.mockReturnValue(read.promise);
        const client = createTestQueryClient();
        const { user } = renderWithProviders(<TaskEditorDrawer taskId={101} open onClose={vi.fn()} />, { queryClient: client, initialEntries: ['/tasks?task=101'] });
        await waitFor(() => expect(chips()).toEqual(['Working']));
        await settled();
        await act(async () => read.answer(active()));
        await waitFor(() => expect(chips()).toEqual([]));
        await user.click(screen.getByRole('button', { name: 'Edit all fields' }));
        expect(await screen.findByText('Edit form')).toBeInTheDocument();
        if (cache === 'dropped') {
            tasksApi.getById.mockReturnValue(later().promise);
            act(() => { client.removeQueries({ queryKey: detailKey }); });
        }
        await user.click(screen.getByRole('button', { name: 'Back to the task' }));
        expect(await screen.findByRole('button', { name: 'Edit all fields' })).toBeInTheDocument();
        await settled();
        expect(chips()).toEqual([]);
        expect(lines()).not.toContain('Working');
    });

    it('names the reviewer of the newer task it shows', async () => {
        tasksApi.getById.mockResolvedValue(submitted(deliveryEvidence('assigned'), { version: 4 }));
        renderWithProviders(panel(working()));
        await waitFor(() => expect(chips()).toEqual(['In review']));
        expect(lines()).toEqual(['In review']);
        expect(reviewers()).toEqual(['Reviewer: Morgan']);
    });

    const receipt = { id: 8, task_id: 101, approver_kind: 'person', state: 'pending', stale_reasons: [] } as never;

    it.each([['no evidence', undefined], ['an unknown review', deliveryEvidence('unknown')]] as const)(
        'claims neither a pass nor a lapse for a held task with %s', async (_name, evidence) => {
            const current = held(evidence, { merge_approval: receipt });
            renderWithProviders(<>{panel(current)}<TaskHeldAcceptance task={current} /></>);
            await waitFor(() => expect(lines()).toEqual(['Implemented']));
            expect(chips()).toEqual(['Implemented']);
            expect(screen.queryByText(/Accepted, awaiting merge/)).not.toBeInTheDocument();
            expect(screen.queryByText(/no longer counts/)).not.toBeInTheDocument();
            expect(screen.queryByText(/closes when the merge/)).not.toBeInTheDocument();
        });

    it('still says why a receipt the server calls stale lapsed, without evidence', () => {
        renderWithProviders(<TaskHeldAcceptance task={held(undefined, { merge_approval: { ...receipt as object, state: 'stale' } as never })} />);
        expect(screen.getByRole('status')).toHaveTextContent('no longer describes the work');
    });
});

describe('a reviewer read kept from an earlier view', () => {
    const cached = taskDetailResponse(submitted(deliveryEvidence('assigned')), 'Morgan');

    it.each(['slow', 'failed'] as const)('names nobody while the new read is %s', async outcome => {
        tasksApi.getDetail.mockImplementation(outcome === 'slow' ? () => later().promise : failed);
        const client = holding(['taskReviewer', 101, 3], cached);
        renderWithProviders(<TaskReviewer task={task()} />, { queryClient: client });
        await settled();
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
        expect(tasksApi.getDetail).toHaveBeenCalled();
    });

    it.each(['slow', 'failed'] as const)('leaves a row without evidence unnamed while the new read is %s', async outcome => {
        tasksApi.getByIteration.mockResolvedValue([task()]);
        tasksApi.getDetail.mockImplementation(outcome === 'slow' ? () => later().promise : failed);
        const client = holding(['tasks', 'reviewers', '101'], [[101, 'Morgan']]);
        renderWithProviders(list(), { queryClient: client });
        await waitFor(() => expect(chips()).toEqual(['Implemented']));
        await settled();
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
        expect(tasksApi.getDetail).toHaveBeenCalled();
    });
});

describe('a view that shows its own list kept from an earlier view', () => {
    const before = [submitted(passed())];
    const after = [submitted(lapsed())];
    const views = { list: () => list(), board: () => <KanbanBoard iterationId={2} /> };

    describe.each(['list', 'board'] as const)('the %s', surface => {
        it.each([['younger than the fresh window', 1_000], ['older', 60_000]] as const)('asks again at once when it is %s and follows the new read', async (_name, age) => {
            const read = later();
            tasksApi.getByIteration.mockReturnValue(read.promise);
            renderWithProviders(views[surface](), { queryClient: holding(['tasks', 2], before, age) });
            await waitFor(() => expect(tasksApi.getByIteration).toHaveBeenCalledTimes(1));
            await waitFor(() => expect(chips()).toEqual(['Accepted, awaiting merge']));
            await act(async () => read.answer(after));
            await waitFor(() => expect(chips()).toEqual(['Awaiting review']));
        });

        it('says so when the new read fails', async () => {
            tasksApi.getByIteration.mockImplementation(failed);
            renderWithProviders(views[surface](), { queryClient: holding(['tasks', 2], before) });
            if (surface === 'list') {
                expect(await screen.findByText('Refresh failed. Showing the last loaded data.')).toBeInTheDocument();
                expect(chips()).toEqual(['Accepted, awaiting merge']);
            } else {
                expect(await screen.findByRole('alert')).toBeInTheDocument();
                expect(chips()).toEqual([]);
            }
        });
    });
});

describe('the label beside filters, order and permissions', () => {
    const rows = (evidence: TaskDeliveryEvidence | undefined) => [
        submitted(evidence, { id: 1, title: 'Bravo', priority: 2 }),
        task({ id: 2, title: 'Alpha', status: 'planned', priority: 1, dependencies: [1], delivery_evidence: undefined,
            agent_readiness: { is_ready: false, start_ready: false, definition_ready: true, blockers: [], warnings: [], criteria: [] } }),
        submitted(evidence, { id: 3, title: 'Charlie', priority: 3 }),
    ];
    const filters = { planningIssue: null, assigneeId: null, projectId: null, milestoneId: null, needsAttention: null, priority: null,
        status: 'resolved', hasDependency: null, isOverdue: null, agentReady: null, startDateFrom: '', startDateTo: '', endDateFrom: '', endDateTo: '',
        labelSlugs: [], labelGroupKeys: [] } as unknown as TaskFilters;
    const titles = () => Array.from(document.querySelectorAll('[data-task-row]'), row => ['Alpha', 'Bravo', 'Charlie'].find(title => row.textContent!.includes(title)));
    const actions = () => Array.from(document.querySelectorAll<HTMLButtonElement>('[data-task-row] button, [data-task-row] select, [data-task-row] input'),
        control => `${control.getAttribute('aria-label')?.split(':')[0]}:${control.disabled || control.getAttribute('aria-disabled') === 'true'}`);

    it.each(['member', 'read-only'] as const)('keeps order, filters and controls for a %s session when facts are missing', async session => {
        const identity = session === 'member' ? memberIdentity() : localIdentity({ access: 'observe' });
        const seen: unknown[] = [];
        for (const evidence of [deliveryEvidence('assigned'), passed(), undefined]) {
            tasksApi.getByIteration.mockResolvedValue(rows(evidence));
            const result: Record<string, unknown> = {};
            for (const [name, view] of [['all', list()], ['by title', list(undefined, 'title')], ['resolved', list(filters)]] as const) {
                const rendered = renderWithProviders(view, { identity });
                await waitFor(() => expect(titles().length).toBeGreaterThan(0));
                await settled();
                result[name] = titles();
                result[`${name} controls`] = actions();
                result[`${name} dependant`] = chipOf('Alpha');
                rendered.unmount();
            }
            seen.push(result);
        }
        expect(seen[0]).toMatchObject({ all: ['Alpha', 'Bravo', 'Charlie'], 'by title': ['Alpha', 'Bravo', 'Charlie'], resolved: ['Bravo', 'Charlie'] });
        expect(seen[1]).toEqual(seen[0]);
        expect(seen[2]).toEqual(seen[0]);
    });
});

describe('the state labels', () => {
    it.each(['en', 'ru'] as const)('are eight different texts in %s', async language => {
        await act(async () => { await changeAppLanguage(language); });
        const texts = Object.values(DELIVERY_STATE_LABEL_KEY).map(key => i18n.t(key));
        expect(texts).toHaveLength(8);
        expect(new Set(texts).size).toBe(8);
        expect(texts.every(text => text && !text.startsWith('taskList.'))).toBe(true);
    });
});

describe('the delivery line of a list row and of the task view', () => {
    const MERGED = { state: 'merged' as const, merge_commit_sha: 'e'.repeat(40) };
    const submission = { actor_id: 1, run_id: 41, commit_sha: 'a'.repeat(40), pull_request: 'https://github.com/example/project/pull/39' };
    const environment = (status: 'failed' | 'rolled_back' | 'deployed' | 'unknown') => ({
        state: status === 'deployed' ? 'deployed' as const : 'unknown' as const, environments: [{ environment: 'production', status,
            acceptance_decision: 'accepted' as const, source_revision: 'e'.repeat(40), deployed_at: '2026-12-16T07:57:00Z' }],
    });
    const shapes: Record<string, [Partial<TaskDeliveryEvidence>, string]> = {
        'never read': [{ merge: { state: 'unknown' } }, 'Merge unknown · checks unknown'],
        'open, a check running': [{ merge: { state: 'open' }, checks: { state: 'pending' } }, 'Not merged · checks running'],
        'a check failed': [{ merge: { state: 'open' }, checks: { state: 'failure' } }, 'Not merged · checks not passed'],
        'head changed': [{ merge: { state: 'head_changed' } }, 'Head changed · checks unknown'],
        'merged, not read': [{ merge: MERGED, post_merge_checks: { state: 'not_read' } }, 'Merged · after-merge checks unknown'],
        'merged, checks failed': [{ merge: MERGED, post_merge_checks: { state: 'failure' } }, 'Merged · after-merge checks not passed'],
        deployed: [{ merge: MERGED, post_merge_checks: { state: 'success' }, deployment: environment('deployed') }, 'Deployed: production'],
        'deployment failed': [{ merge: MERGED, post_merge_checks: { state: 'success' }, deployment: environment('failed') },
            'Deployment failed: production · after-merge checks passed'],
        'rolled back': [{ merge: MERGED, post_merge_checks: { state: 'failure' }, deployment: environment('rolled_back') },
            'Rolled back: production · after-merge checks not passed'],
    };
    const lineText = () => Array.from(document.querySelectorAll('[data-delivery-line] [aria-hidden="true"]'), node => node.textContent);

    it.each(Object.keys(shapes))('says the same when %s', async name => {
        const [facts, words] = shapes[name];
        const current = submitted(deliveryEvidence('assigned', { submission, ...facts }));
        tasksApi.getByIteration.mockResolvedValue([current]);
        const first = renderWithProviders(list());
        await waitFor(() => expect(lineText()).toEqual([words]));
        first.unmount();
        renderWithProviders(panel(current));
        await waitFor(() => expect(lineText()).toEqual([words]));
    });

    it('starts with the review state on a blocked row, whose chip names the blocker', async () => {
        tasksApi.getByIteration.mockResolvedValue([submitted(deliveryEvidence('assigned', { submission, merge: { state: 'open' }, checks: { state: 'pending' } }),
            { blocked_reason: 'A supplier is missing' })]);
        renderWithProviders(list());
        await waitFor(() => expect(lineText()).toEqual(['In review · Not merged · checks running']));
        expect(chips()).toEqual(['Blocked']);
    });
});
