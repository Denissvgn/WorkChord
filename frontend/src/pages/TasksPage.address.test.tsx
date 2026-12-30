import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { notifyManager } from '@tanstack/react-query';
import { Route, Routes } from 'react-router-dom';
import { adminAccess, keylessReader } from '../test/adminAccessMock';
import { CommandMenu } from '../components/layout/CommandMenu';
import { OPEN_COMMAND_MENU_EVENT } from '../components/layout/commandMenuEvents';
import { ScopeBar } from '../components/layout/ScopeBar';
import { createTestQueryClient, renderWithDataRouter } from '../test/renderWithProviders';
import { useScopeStore } from '../features/scope/scopeStore';
import type { SavedView } from '../types/savedView';
import type { Task } from '../types/task';
import TasksPage from './TasksPage';

// The page changes its address from effects, animation frames and clicks, and the router shows a new
// address in a transition. These tests hold the answers and the frames, deliver them before the page
// shows an address that was just written, and check that every change of the address stays.

const api = vi.hoisted(() => ({ iterations: vi.fn(), views: vi.fn(), update: vi.fn(), remove: vi.fn() }));
const tasksApi = await vi.hoisted(async () => (await import('../test/taskServiceMock')).createTaskServiceMock());
vi.mock('../services/iterationService', () => ({ iterationService: { getAll: api.iterations, getById: vi.fn() } }));
vi.mock('../services/taskService', () => ({ taskService: tasksApi }));
vi.mock('../services/githubService', () => ({ githubService: { getReconciliation: vi.fn().mockResolvedValue({ pull_requests: [] }) } }));
vi.mock('../components/tasks/TaskTimelinePanel', () => ({ TaskTimelinePanel: () => null }));
vi.mock('../components/tasks/TaskDiscussion', () => ({ TaskDiscussion: () => null }));
vi.mock('../services/savedViewService', () => ({ savedViewService: { getAll: api.views, update: api.update, delete: api.remove } }));
vi.mock('../services/sessionService', () => ({ sessionService: { getWhoAmI: vi.fn().mockResolvedValue({ id: 3, principal_id: null }) } }));
vi.mock('../services/labelService', () => ({ labelService: { getGroups: vi.fn().mockResolvedValue([{
    id: 1, key: 'topic', name: 'Topic', labels: [{ id: 1, slug: 'alpha', name: 'Alpha' }, { id: 2, slug: 'beta', name: 'Beta' }],
}]) } }));
vi.mock('../services/projectService', () => ({ projectService: { getAll: vi.fn().mockResolvedValue([]), getRoadmapMilestones: vi.fn().mockResolvedValue({ items: [], next_cursor: null }) } }));
vi.mock('../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([{ id: 7, name: 'Ana' }]) } }));
vi.mock('../services/agentService', () => ({ agentService: {
    getPipelinePage: vi.fn().mockResolvedValue({
        stage: 'needs_definition', items: [], next_cursor: null, agents: ['Ana'],
        counts: { needs_definition: 0, ready_to_assign: 0, assigned_waiting: 0, start_ready: 0, executing: 0, active_outside_run: 0, verification_required: 0, recovery_required: 0 },
    }),
    getTaskTimeline: vi.fn().mockResolvedValue({ items: [] }),
} }));
vi.mock('../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess({ hasAdminAccess: true }), useKeylessReader: () => keylessReader({ workViews: true }) }));
vi.mock('../components/tasks/TaskAgentReadinessBadge', () => ({ TaskAgentReadinessBadge: () => null }));

const task = (id: number, title: string, overrides: Partial<Task> = {}) => ({
    id, iteration_id: 1, project_id: null, parent_id: null, title, description: '', priority: id, effort_days: 1, effort_hours: 8,
    project: null, milestone: null, assignee: null, status: 'planned', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: id, external_links: [], request_count: 0, version: 1,
    agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] }, children: [], dependencies: [],
    ...overrides,
}) as unknown as Task;

const ana = { id: 7, name: 'Ana' } as Task['assignee'];
const TASKS = [
    task(1, 'Write launch notes'),
    task(2, 'Fix login bug', { assignee: ana, status: 'active' }),
    task(3, 'Ship release build', { assignee: ana }),
];
const ITERATIONS = [{ id: 1, name: 'Iteration one', start_date: '2026-11-01', end_date: '2026-11-30' }];
const VIEW = {
    id: 12, name: 'Ana planned', description: null, seed_key: null, view_type: 'tasks', scope: 'personal',
    filters_json: { assigneeId: 7, status: 'planned' }, sort_json: { sortKey: 'priority' }, columns_json: {},
    created_by_session_id: 3, owner_principal_id: null, schema_version: 1, is_valid: true, invalid_reason: null,
} as unknown as SavedView;

const taskTitles = () => screen.queryAllByRole('button', { name: /^(Write launch notes|Fix login bug|Ship release build)$/ })
    .map(button => button.textContent);

let frames = new Map<number, FrameRequestCallback>();
let nextFrame = 0;
const runFrames = () => {
    const due = [...frames.values()];
    frames.clear();
    due.forEach(frame => frame(0));
};

const tick = () => new Promise(done => setTimeout(done, 10));
/** Lets the page render, answering the frames it asks for. */
const settle = async () => {
    for (let round = 0; round < 6; round += 1) {
        await tick();
        runFrames();
    }
};

const actEnvironment = globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean };
let actBefore: boolean | undefined;

const setWidth = (width: number) => vi.stubGlobal('matchMedia', (media: string) => ({
    media,
    matches: media === '(max-width: 639px)' && width < 640,
    addEventListener: () => undefined,
    removeEventListener: () => undefined,
}));

beforeEach(() => {
    // The router and React schedule as in a browser, not all at once at the end of an act() call.
    actBefore = actEnvironment.IS_REACT_ACT_ENVIRONMENT;
    actEnvironment.IS_REACT_ACT_ENVIRONMENT = false;
    // The default iteration follows the date; only the date is held.
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date('2026-11-16T12:00:00Z'));
    notifyManager.setScheduler(callback => queueMicrotask(callback));
    frames = new Map();
    vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => { frames.set(++nextFrame, callback); return nextFrame; });
    vi.stubGlobal('cancelAnimationFrame', (id: number) => { frames.delete(id); });
    setWidth(1280);
    useScopeStore.setState({ project: null, iteration: null });
    api.iterations.mockReset().mockResolvedValue(ITERATIONS);
    api.views.mockReset().mockResolvedValue([VIEW]);
    tasksApi.getByIteration.mockReset().mockResolvedValue(TASKS);
    // No task can be read unless a test opens one.
    tasksApi.getById.mockReset().mockRejectedValue(new Error('Not found'));
    tasksApi.getDetail.mockReset().mockRejectedValue(new Error('Not found'));
    tasksApi.lookup.mockReset().mockResolvedValue({ items: [], has_more: false, next_after_id: null });
    tasksApi.actions.mockResolvedValue({ task_id: 3, version: 1, claim_generation: 0, running_run_ids: [], live_assignment_ids: [], actions: [] });
    api.update.mockReset();
    api.remove.mockReset().mockResolvedValue(undefined);
});

afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.useRealTimers();
    notifyManager.setScheduler(callback => setTimeout(callback, 0));
    actEnvironment.IS_REACT_ACT_ENVIRONMENT = actBefore;
});

// As the app is built: one data route, the shell in a route nested under it and the pages in routes nested under
// that, so a change of the address is resolved against the route of the component that writes it. The scope bar
// and the command menu stand where the shell has them, outside the pages.
const shell = (
    <>
        <ScopeBar />
        <CommandMenu />
        <Routes>
            <Route path="/tasks" element={<TasksPage />} />
            <Route path="*" element={<p>Another page</p>} />
        </Routes>
    </>
);
const app = <Routes><Route path="*" element={shell} /></Routes>;
const renderApp = (initialEntries: string[], queryClient = createTestQueryClient()) => (
    renderWithDataRouter([{ path: '*', element: app }], { initialEntries, queryClient })
);
const renderTasks = (...entries: string[]) => renderApp(entries);
type Router = ReturnType<typeof renderTasks>['router'];
const addressOf = (router: Router) => new URLSearchParams(router.state.location.search);

const held = <T,>(answer: T) => {
    let release!: () => void;
    const promise = new Promise<T>(resolve => { release = () => resolve(answer); });
    return { promise, release };
};

const ANSWERS = ['iterations', 'views', 'tasks'] as const;
type Answer = typeof ANSWERS[number];
const ORDERS: Answer[][] = ANSWERS.flatMap(first => ANSWERS.filter(second => second !== first)
    .map(second => [first, second, ANSWERS.find(third => third !== first && third !== second)!]));

/** When the next answer and the frames the page asked for arrive. */
const TIMINGS = [
    'each after the page has settled',
    'the next one before the page shows a changed address',
    'all at once',
] as const;

describe('a link to a saved view with the filter panel open', () => {
    const cases = [390, 1280].flatMap(width => ORDERS.flatMap(order => TIMINGS.map(timing => ({
        width, timing, order, name: order.join(', '),
    }))));

    it.each(cases)('at $width px, answers $name, $timing', async ({ width, order, timing }) => {
        setWidth(width);
        const answers = { iterations: held(ITERATIONS), views: held([VIEW]), tasks: held(TASKS) };
        api.iterations.mockReturnValue(answers.iterations.promise);
        api.views.mockReturnValue(answers.views.promise);
        tasksApi.getByIteration.mockReturnValue(answers.tasks.promise);
        const { router } = renderTasks('/tasks?view=12&panel=filters');

        const waiting = [...order];
        const releaseNext = () => { const next = waiting.shift(); if (next) answers[next].release(); };
        if (timing === 'the next one before the page shows a changed address') {
            // Runs right after the router takes a new address and before React renders it.
            router.subscribe(() => queueMicrotask(() => { runFrames(); releaseNext(); }));
        }
        if (timing === 'all at once') while (waiting.length) releaseNext();
        while (waiting.length) {
            releaseNext();
            await settle();
        }
        await settle();

        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        await waitFor(() => expect(addressOf(router).has('panel')).toBe(false));
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ view: '12', assignee: '7', status: 'planned', project: 'all', iteration: '1' });
        const assignee = screen.getByRole('combobox', { name: 'Assignee' });
        expect(assignee).toHaveFocus();
        expect(assignee).toHaveValue('7');
        expect(screen.getByRole('combobox', { name: 'Status' })).toHaveDisplayValue('Planned');
        if (width < 640) {
            expect(screen.getByRole('button', { name: 'Filters (2 active)' })).toHaveAttribute('aria-expanded', 'true');
        }
    });
});

/** Starts another change of the address and returns before the page has shown it. */
const changeElsewhere = (router: Router, name: string, value: string) => {
    const next = addressOf(router);
    next.set(name, value);
    void router.navigate(`/tasks?${next}`, { replace: true });
};

const SCOPED = '/tasks?project=all&iteration=1';

const opened = async (address: string, ready: () => unknown) => {
    const view = renderTasks(address);
    await waitFor(() => expect(ready()).toBeTruthy());
    await settle();
    return view;
};
const list = () => screen.queryByRole('button', { name: 'Ship release build' });
const stays = async (router: Router, expected: Record<string, string>) => {
    await settle();
    await waitFor(() => expect(Object.fromEntries(addressOf(router))).toMatchObject(expected));
};

describe('a change on the page and another change of the address at the same moment', () => {
    it('keeps both for the layout', async () => {
        const { router } = await opened(SCOPED, list);
        const board = screen.getByRole('button', { name: 'Board' });
        changeElsewhere(router, 'q', 'i');
        fireEvent.click(board);
        await stays(router, { layout: 'board', q: 'i' });
    });

    it('keeps both for the filters', async () => {
        const { router } = await opened(SCOPED, list);
        const status = screen.getByRole('combobox', { name: 'Status' });
        changeElsewhere(router, 'q', 'i');
        fireEvent.change(status, { target: { value: 'planned' } });
        await stays(router, { status: 'planned', q: 'i' });
    });

    it('keeps both for the search', async () => {
        const { router } = await opened(SCOPED, list);
        const search = screen.getByRole('searchbox', { name: 'Search this list' });
        changeElsewhere(router, 'group', 'none');
        fireEvent.change(search, { target: { value: 'ship' } });
        await stays(router, { q: 'ship', group: 'none' });
    });

    it.each([
        ['the grouping', 'Group by', 'none', { group: 'none' }],
        ['the order', 'Sort by', 'title', { sort: 'title' }],
    ])('keeps both for %s', async (_what, field, value, written) => {
        const { router } = await opened(SCOPED, list);
        fireEvent.click(screen.getByRole('button', { name: 'View options' }));
        await settle();
        const select = screen.getByRole('combobox', { name: field });
        changeElsewhere(router, 'q', 'i');
        fireEvent.change(select, { target: { value } });
        await stays(router, { ...written, q: 'i' });
    });

    it('keeps both for an opened task', async () => {
        const { router } = await opened(SCOPED, list);
        const title = screen.getByRole('button', { name: 'Ship release build' });
        changeElsewhere(router, 'group', 'none');
        fireEvent.click(title);
        await stays(router, { task: '3', group: 'none' });
    });

    it('keeps both for a closed task', async () => {
        const { router } = await opened(`${SCOPED}&task=3`, () => screen.queryByRole('dialog'));
        const close = within(screen.getByRole('dialog')).getAllByRole('button', { name: 'Close task editor' })[0];
        changeElsewhere(router, 'group', 'none');
        fireEvent.click(close);
        await stays(router, { group: 'none' });
        expect(addressOf(router).has('task')).toBe(false);
    });

    it('keeps both for a successor opened from the list', async () => {
        tasksApi.getByIteration.mockResolvedValue([...TASKS, task(4, 'Old plan', { displayed_state: 'superseded', successor_task_id: 3 })]);
        const successor = () => screen.queryByRole('button', { name: /Superseded by #3/ });
        const { router } = await opened(`${SCOPED}&group=none`, successor);
        const button = successor()!;
        changeElsewhere(router, 'q', 'i');
        fireEvent.click(button);
        await stays(router, { task: '3', q: 'i' });
    });

    it('keeps both for a task chosen where the iteration is too large to list', async () => {
        tasksApi.getByIteration.mockRejectedValue({ response: { data: { detail: { code: 'collection_limit_exceeded' } } } });
        tasksApi.lookup.mockResolvedValue({ items: [{ id: 3, title: 'Ship release build', status: 'planned' }], has_more: false, next_after_id: null });
        const row = () => screen.queryByRole('button', { name: '#3 · Ship release build' });
        const { router } = await opened(SCOPED, row);
        const button = row()!;
        changeElsewhere(router, 'group', 'none');
        fireEvent.click(button);
        await stays(router, { task: '3', group: 'none' });
    });

    const readable = (overrides: Partial<Task> = {}, ancestors: Task[] = []) => {
        const shown = task(3, 'Ship release build', overrides);
        const none = { items: [], has_more: false, next_after_id: null, limit: 50 };
        tasksApi.getById.mockResolvedValue(shown);
        tasksApi.getDetail.mockResolvedValue({
            task: shown, ancestors, ancestors_complete: true, execution_context_complete: true, reviewer_name: null,
            children: none, dependencies: none,
        });
    };

    it.each([
        ['a part of the open task', {}, [], /Work & review/, { part: 'work' }],
        ['a successor of the open task', { displayed_state: 'superseded', successor_task_id: 2 }, [], /Superseded by #2/, { task: '2' }],
        ['a parent of the open task', {}, [task(1, 'Parent plan')], /^Parent plan$/, { task: '1' }],
    ])('keeps both for %s', async (_what, overrides, ancestors, name, written) => {
        readable(overrides as Partial<Task>, ancestors);
        const control = () => screen.queryByRole('dialog')
            && (within(screen.getByRole('dialog')).queryByRole('button', { name }) ?? within(screen.getByRole('dialog')).queryByRole('link', { name }));
        const { router } = await opened(`${SCOPED}&task=3`, control);
        const found = control()!;
        changeElsewhere(router, 'group', 'none');
        fireEvent.click(found);
        await stays(router, { ...written, group: 'none' });
    });

    it('keeps both for a pipeline stage', async () => {
        const { router } = await opened(`${SCOPED}&layout=pipeline`, () => screen.queryByTestId('column-executing'));
        const stage = screen.getByTestId('column-executing');
        changeElsewhere(router, 'q', 'i');
        fireEvent.click(stage);
        await stays(router, { stage: 'executing', q: 'i' });
    });

    it('removes the filters, the search and the agent with one Clear filters in the pipeline', async () => {
        const { router } = await opened(`${SCOPED}&layout=pipeline&status=planned&q=ship&agent=Ana`, () => screen.queryByTestId('column-executing'));
        // One click makes two changes: the filters and the search, then the agent.
        fireEvent.click(screen.getByRole('button', { name: 'Clear filters' }));
        await settle();
        await waitFor(() => expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', layout: 'pipeline' }));
    });

    it('keeps a filter chosen while the changes of a view are being saved', async () => {
        const saved = held(VIEW);
        api.update.mockReturnValue(saved.promise);
        const { router } = await opened(`${SCOPED}&view=12&assignee=7`, () => screen.queryByRole('button', { name: 'Save changes' }));
        fireEvent.click(screen.getByRole('button', { name: 'Save changes' }));
        await settle();
        fireEvent.change(screen.getByRole('combobox', { name: 'Status' }), { target: { value: 'active' } });
        await settle();
        saved.release();
        // The page reads the views again once the change is saved.
        await waitFor(() => expect(api.views).toHaveBeenCalledTimes(2));
        await stays(router, { view: '12', assignee: '7', status: 'active' });
    });

    it('keeps All tasks chosen while the changes of a view are being saved', async () => {
        const saved = held(VIEW);
        api.update.mockReturnValue(saved.promise);
        const { router } = await opened(`${SCOPED}&view=12&assignee=7`, () => screen.queryByRole('button', { name: 'Save changes' }));
        fireEvent.click(screen.getByRole('button', { name: 'Save changes' }));
        await settle();
        void router.navigate(SCOPED, { replace: true });
        await settle();
        saved.release();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1' });
    });

    it.each([
        ['All tasks', SCOPED],
        ['a filter of one’s own', `${SCOPED}&view=12&status=closed`],
        ['another view', `${SCOPED}&view=13`],
    ])('leaves %s as chosen when the view answers before the page shows the choice', async (_what, chosen) => {
        const views = held([VIEW]);
        api.views.mockReturnValue(views.promise);
        const { router } = await opened(`${SCOPED}&view=12`, list);
        void router.navigate(chosen, { replace: true });
        views.release();
        await settle();
        expect(router.state.location.search).toBe(chosen.slice('/tasks'.length));
    });

    it.each([
        ['before the iterations are read', false],
        ['with the iterations already read', true],
    ])('keeps the Backlog of an older link while the project is added to the address, %s', async (_when, alreadyRead) => {
        const queryClient = createTestQueryClient();
        if (alreadyRead) queryClient.setQueryData(['iterations'], ITERATIONS);
        const { router } = renderApp(['/tasks?scope=backlog'], queryClient);
        await settle();
        await waitFor(() => expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: 'backlog' }));
    });
});

const ELSEWHERE = '/projects?tab=releases';
const SECOND = { id: 2, name: 'Iteration two', start_date: '2027-01-01', end_date: '2027-01-31' };
/** The person follows a link to another page; the router holds it, and this page has not yet shown it. */
const leave = (router: Router) => { void router.navigate(ELSEWHERE); };
const addressNow = (router: Router) => `${router.state.location.pathname}${router.state.location.search}`;

describe('what the page does on its own after another page was chosen', () => {
    it('leaves that page alone when the frame to close the filters link comes late', async () => {
        setWidth(390);
        const { router } = renderTasks(`${SCOPED}&panel=filters`);
        await waitFor(() => expect(frames.size).toBeGreaterThan(0), { interval: 1 });
        leave(router);
        runFrames();
        await settle();
        expect(addressNow(router)).toBe(ELSEWHERE);
        expect(screen.getByText('Another page')).toBeInTheDocument();
    });

    it.each([
        ['the saved views answer', 'views', `${SCOPED}&view=12`],
        ['the iterations answer and the scope is still to be added', 'iterations', '/tasks?view=12'],
        ['the iterations answer and a planning link names one that is gone', 'iterations', `${SCOPED}&iterationId=99`],
    ] as const)('leaves that page alone when %s late', async (_when, late, address) => {
        const answer = late === 'views' ? held<unknown>([VIEW]) : held<unknown>(ITERATIONS);
        api[late].mockReturnValue(answer.promise);
        const { router } = renderTasks(address);
        await settle();
        leave(router);
        answer.release();
        await settle();
        expect(addressNow(router)).toBe(ELSEWHERE);
        expect(screen.getByText('Another page')).toBeInTheDocument();
    });

    it('leaves that page alone when the task of a task link answers late', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const answer = held(task(3, 'Ship release build', { iteration_id: 2 }));
        tasksApi.getById.mockReturnValue(answer.promise);
        const { router } = renderTasks('/tasks?task=3');
        await settle();
        leave(router);
        answer.release();
        await settle();
        expect(addressNow(router)).toBe(ELSEWHERE);
    });

    it('leaves that page alone when the shown iteration is gone from a late answer', async () => {
        const queryClient = createTestQueryClient();
        const { router } = renderApp([`${SCOPED}&q=ship`], queryClient);
        await settle();
        leave(router);
        queryClient.setQueryData(['iterations'], [SECOND]);
        await settle();
        expect(addressNow(router)).toBe(ELSEWHERE);
    });
});

describe('a command given on the page after another page was chosen', () => {
    // As before this page's changes were composed: the command wins, on this page's own address.
    it('takes a layout', async () => {
        const { router } = await opened(SCOPED, list);
        const board = screen.getByRole('button', { name: 'Board' });
        leave(router);
        fireEvent.click(board);
        await settle();
        expect(addressNow(router)).toBe(`${SCOPED}&layout=board`);
    });

    it('takes a choice of iteration', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const { router } = await opened(SCOPED, list);
        fireEvent.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await settle();
        const choice = screen.getByRole('option', { name: /Iteration two/ });
        leave(router);
        fireEvent.click(choice);
        await settle();
        expect(addressNow(router)).toBe('/tasks?project=all&iteration=2');
    });

    it('closes the open task and opens the next one', async () => {
        const none = { items: [], has_more: false, next_after_id: null, limit: 50 };
        const shown = task(3, 'Ship release build');
        tasksApi.getById.mockResolvedValue(shown);
        tasksApi.getDetail.mockResolvedValue({
            task: shown, ancestors: [task(1, 'Parent plan')], ancestors_complete: true, execution_context_complete: true,
            reviewer_name: null, children: none, dependencies: none,
        });
        const parent = () => screen.queryByRole('link', { name: 'Parent plan' });
        const { router } = await opened(`${SCOPED}&task=3`, parent);
        const link = parent()!;
        leave(router);
        fireEvent.click(link);
        await settle();
        expect(addressNow(router)).toBe('/tasks?project=all&iteration=1&task=1');
    });
});

describe('Back, Forward and reload after a link to a saved view', () => {
    it.each([390, 1280])('keeps one history entry for the link and one for an opened task at %i px', async width => {
        setWidth(width);
        const { router, unmount } = renderTasks('/tasks?q=release', '/tasks?view=12&panel=filters');
        await settle();
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        await waitFor(() => expect(addressOf(router).has('panel')).toBe(false));
        const shown = router.state.location.search;

        fireEvent.click(screen.getByRole('button', { name: 'Ship release build' }));
        await settle();
        const withTask = router.state.location.search;
        expect(addressOf(router).get('task')).toBe('3');

        await router.navigate(-1);
        await settle();
        expect(router.state.location.search).toBe(shown);
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        await router.navigate(1);
        await settle();
        expect(router.state.location.search).toBe(withTask);
        await router.navigate(-2);
        await settle();
        // The entry before the link is reached in two steps: the link added none of its own.
        expect(addressOf(router).get('q')).toBe('release');
        expect(addressOf(router).has('view')).toBe(false);

        unmount();
        renderTasks(`/tasks${shown}`);
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        expect(screen.getByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
    });
});

// Two changes made by a person before the page shows the first: each control below is read from the same screen, so
// what it knows is as old as that screen. Both changes stay; where they contradict each other the later one wins.
const FILTER_PARAMS = ['assignee', 'status', 'attention', 'label'];

/** A change of the filters or order: while a saved view is shown with none left, the address says so. */
const markCleared = (address: URLSearchParams) => {
    address.delete('filters');
    const namesOwn = [...FILTER_PARAMS, 'sort'].some(name => address.has(name));
    if (address.has('view') && !namesOwn) address.set('filters', 'none');
};

/** Gives a field a value as a browser does, without letting the page render before the next line. */
const choose = (field: HTMLElement, value: string) => {
    const setValue = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(field), 'value')!.set!;
    setValue.call(field, value);
    field.dispatchEvent(new Event(field instanceof HTMLSelectElement ? 'change' : 'input', { bubbles: true }));
};
const press = (control: HTMLElement) => control.click();

interface Control {
    find: () => HTMLElement;
    use: (control: HTMLElement) => void;
    /** What this change writes to the address it finds. */
    writes: (address: URLSearchParams) => void;
}
const picks = (field: string, value: string, param: string, written = value): Control => ({
    find: () => screen.getByRole('combobox', { name: field }),
    use: control => choose(control, value),
    writes: address => { address.set(param, written); markCleared(address); },
});
const adds = (slug: string): Control => ({
    find: () => screen.getByRole('combobox', { name: 'Label' }),
    use: control => choose(control, slug),
    writes: address => { if (!address.getAll('label').includes(slug)) address.append('label', slug); markCleared(address); },
});
const unchips = (chip: RegExp, param: string): Control => ({
    find: () => screen.getByRole('button', { name: chip }),
    use: press,
    writes: address => { address.delete(param); markCleared(address); },
});

const CONTROLS: Record<string, Control> = {
    'another status': picks('Status', 'active', 'status'),
    'a needs-attention choice': picks('Needs attention', 'no', 'attention'),
    'one label': adds('alpha'),
    'another label': adds('beta'),
    'the assignee chip removed': unchips(/^Remove .*Assignee/, 'assignee'),
    'the status chip removed': unchips(/^Remove .*Status/, 'status'),
    'Clear': {
        find: () => screen.getByRole('button', { name: 'Clear' }),
        use: press,
        writes: address => { FILTER_PARAMS.forEach(name => address.delete(name)); markCleared(address); },
    },
    'the search': {
        find: () => screen.getByRole('searchbox', { name: 'Search this list' }),
        use: control => choose(control, 'ship'),
        writes: address => address.set('q', 'ship'),
    },
    'the board layout': {
        find: () => screen.getByRole('button', { name: 'Board' }),
        use: press,
        writes: address => address.set('layout', 'board'),
    },
    'the grouping': {
        find: () => screen.getByRole('combobox', { name: 'Group by' }),
        use: control => choose(control, 'none'),
        writes: address => address.set('group', 'none'),
    },
    'the order': picks('Sort by', 'title', 'sort'),
    'an opened task': {
        find: () => screen.getByRole('button', { name: 'Ship release build' }),
        use: press,
        writes: address => address.set('task', '3'),
    },
    'a saved view': {
        find: () => screen.getByRole('menuitemradio', { name: /Ana planned/ }),
        use: press,
        writes: address => {
            [...FILTER_PARAMS, 'sort', 'filters'].forEach(name => address.delete(name));
            address.set('view', '12');
            address.set('assignee', '7');
            address.set('status', 'planned');
        },
    },
};

const pairsOf = (names: string[]) => names.flatMap(first => names.filter(second => second !== first)
    .map(second => ({ first, second })));
const entries = (address: URLSearchParams) => [...address].map(([name, value]) => `${name}=${value}`).sort();

/** The list with both of its filters on and the two popovers open, so every control is on the screen. */
const openControls = async (address: string) => {
    const view = await opened(address, list);
    fireEvent.click(screen.getByRole('button', { name: 'View options' }));
    fireEvent.click(screen.getByRole('button', { name: /All tasks|Ana planned/, expanded: false }));
    await settle();
    return view;
};
const BOTH_FILTERS = `${SCOPED}&assignee=7&status=planned`;

describe('two changes of the address made at the same moment on the page', () => {
    it.each(pairsOf(Object.keys(CONTROLS)))('keeps $first, then $second', async ({ first, second }) => {
        const { router } = await openControls(BOTH_FILTERS);
        const one = CONTROLS[first];
        const two = CONTROLS[second];
        const firstControl = one.find();
        const secondControl = two.find();
        const expected = addressOf(router);
        one.writes(expected);
        two.writes(expected);

        one.use(firstControl);
        two.use(secondControl);
        await settle();
        await settle();

        expect(entries(addressOf(router))).toEqual(entries(expected));
    });

    it('removes both chips of a saved view and says the view has none left', async () => {
        const { router } = await opened(`${BOTH_FILTERS}&view=12`, list);
        const chips = [/^Remove .*Assignee/, /^Remove .*Status/].map(name => screen.getByRole('button', { name }));
        chips.forEach(press);
        await settle();
        expect(entries(addressOf(router))).toEqual(entries(new URLSearchParams(`${SCOPED.slice(7)}&view=12&filters=none`)));
    });

    it('keeps a filter chosen after a view wrote its filters and before they were shown', async () => {
        const views = held([VIEW]);
        api.views.mockReturnValue(views.promise);
        const { router } = await opened(`${SCOPED}&view=12`, list);
        const attention = screen.getByRole('combobox', { name: 'Needs attention' });
        const stop = router.subscribe(() => { stop(); choose(attention, 'no'); });
        views.release();
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({
            project: 'all', iteration: '1', view: '12', assignee: '7', status: 'planned', attention: 'no',
        });
    });

    // The person has not seen the view's filters: the address now names conditions of its own, as a link can.
    it('keeps a filter chosen before the view answered, without the view’s own filters', async () => {
        const views = held([VIEW]);
        api.views.mockReturnValue(views.promise);
        const { router } = await opened(`${SCOPED}&view=12`, list);
        choose(screen.getByRole('combobox', { name: 'Needs attention' }), 'no');
        await settle();
        views.release();
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', view: '12', attention: 'no' });
    });

    it('keeps a filter chosen while a deleted view is being read again', async () => {
        const { router } = await opened(`${BOTH_FILTERS}&view=12`, list);
        fireEvent.click(screen.getByRole('button', { name: 'Ana planned', expanded: false }));
        await settle();
        fireEvent.click(screen.getByRole('menuitem', { name: 'Delete' }));
        await settle();
        const again = held<SavedView[]>([]);
        api.views.mockReturnValue(again.promise);
        fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete' }));
        await settle();
        choose(screen.getByRole('combobox', { name: 'Status' }), 'active');
        await settle();
        again.release();
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', status: 'active' });
    });

    it('removes the filters and the agent with Clear on the pipeline, after a filter chosen at that moment', async () => {
        const { router } = await opened(`${BOTH_FILTERS}&layout=pipeline&agent=Ana`, () => screen.queryByTestId('column-executing'));
        const attention = screen.getByRole('combobox', { name: 'Needs attention' });
        const clear = screen.getByRole('button', { name: 'Clear' });
        choose(attention, 'no');
        press(clear);
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', layout: 'pipeline' });
    });
});

// Another iteration starts with no filters, search or saved view. That removes what was there before it was chosen,
// not what a person chose after it and before it was shown.
describe('a choice made after another iteration was chosen and before it is shown', () => {
    const iterationChosen = async (address: string) => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const view = await openControls(address);
        fireEvent.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await settle();
        return { ...view, choice: screen.getByRole('option', { name: /Iteration two/ }) };
    };
    const OLD = `${BOTH_FILTERS}&q=release`;

    it.each(['another status', 'one label', 'the search', 'the order', 'a saved view', 'the board layout'])(
        'keeps %s and drops what the old iteration showed', async name => {
            const { router, choice } = await iterationChosen(OLD);
            const control = CONTROLS[name];
            const found = control.find();
            const expected = new URLSearchParams('project=all&iteration=2');
            control.writes(expected);
            press(choice);
            control.use(found);
            await settle();
            await settle();
            expect(entries(addressOf(router))).toEqual(entries(expected));
        },
    );

    const chooseIteration = async (name: RegExp) => {
        fireEvent.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await settle();
        fireEvent.click(screen.getByRole('option', { name }));
        await settle();
        await settle();
    };

    it('starts clean again at the next choice of either iteration', async () => {
        const { router, choice } = await iterationChosen(OLD);
        const status = screen.getByRole('combobox', { name: 'Status' });
        press(choice);
        choose(status, 'active');
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '2', status: 'active' });

        await chooseIteration(/Iteration one/);
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1' });
        choose(screen.getByRole('combobox', { name: 'Needs attention' }), 'no');
        await settle();
        await chooseIteration(/Iteration two/);
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '2' });
    });

    it('starts clean in an iteration whose choice was taken back before it was shown', async () => {
        const { router, choice } = await iterationChosen(OLD);
        const status = screen.getByRole('combobox', { name: 'Status' });
        press(choice);
        choose(status, 'active');
        changeElsewhere(router, 'iteration', '1');
        await settle();
        await settle();
        choose(screen.getByRole('combobox', { name: 'Needs attention' }), 'no');
        await settle();

        await chooseIteration(/Iteration two/);
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '2' });
    });

    it('drops a filter chosen before the iteration', async () => {
        const { router, choice } = await iterationChosen(OLD);
        const attention = screen.getByRole('combobox', { name: 'Needs attention' });
        choose(attention, 'no');
        press(choice);
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '2' });
    });
});

describe('a change made from what the page shows while another change is pending', () => {
    it('keeps a project just chosen when the backlog is chosen', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const { router } = await opened(SCOPED, list);
        fireEvent.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await settle();
        const backlog = screen.getByRole('option', { name: /Backlog/ });
        changeElsewhere(router, 'project', '2');
        press(backlog);
        await settle();
        expect(Object.fromEntries(addressOf(router))).toMatchObject({ project: '2', iteration: 'backlog' });
    });

    it('keeps an iteration just chosen when a parent of the open task is opened', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const shown = task(3, 'Ship release build');
        const none = { items: [], has_more: false, next_after_id: null, limit: 50 };
        tasksApi.getById.mockResolvedValue(shown);
        tasksApi.getDetail.mockResolvedValue({
            task: shown, ancestors: [task(1, 'Parent plan')], ancestors_complete: true, execution_context_complete: true,
            reviewer_name: null, children: none, dependencies: none,
        });
        const parent = () => screen.queryByRole('link', { name: 'Parent plan' });
        const { router } = await opened(`${SCOPED}&task=3`, parent);
        const link = parent()!;
        changeElsewhere(router, 'iteration', '2');
        press(link);
        await settle();
        expect(Object.fromEntries(addressOf(router))).toMatchObject({ task: '1', iteration: '2' });
    });

    it('closes the filter panel of a link whose path ends with a doubled slash', async () => {
        const { router } = renderTasks('/tasks//?view=12&panel=filters');
        await settle();
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        await waitFor(() => expect(Object.fromEntries(addressOf(router)))
            .toEqual({ view: '12', assignee: '7', status: 'planned', project: 'all', iteration: '1' }));
    });
});

// The command menu and its single keys stand in the shell. What a command writes is applied to the address the page
// has when the command runs, whatever the screen still shows.
/** The states a command ends when it sets another one. The layout ends none. */
const ONE_TIME = ['create', 'mode', 'fullscreen'];
const commandWrites = (name: string, value: string) => (address: URLSearchParams) => {
    if (name !== 'layout') ONE_TIME.filter(other => other !== name).forEach(other => address.delete(other));
    address.set(name, value);
};
/** The page takes this one back itself once it has opened the filters. */
const consumed = (address: URLSearchParams) => { address.delete('panel'); return address; };

const key = (name: string) => document.body.dispatchEvent(new KeyboardEvent('keydown', { key: name, bubbles: true }));
const openMenu = async () => {
    window.dispatchEvent(new Event(OPEN_COMMAND_MENU_EVENT));
    await settle();
    fireEvent.click(screen.getByRole('button', { name: 'All commands' }));
    await settle();
};
const option = (id: string) => document.getElementById(`workchord-command-option-${id}`)!;

interface Command {
    /** Puts the command within reach and returns what runs it. */
    ready: () => Promise<() => void>;
    writes: (address: URLSearchParams) => void;
}
const WRITTEN = {
    'N': { id: 'new-task', letter: 'n', name: 'create', value: '1' },
    'F': { id: 'task-filters', letter: 'f', name: 'panel', value: 'filters' },
    'R': { id: 'reorder-tasks', letter: 'r', name: 'sort', value: 'manual' },
    'B': { id: 'bulk-edit', letter: 'b', name: 'mode', value: 'bulk' },
    'M': { id: 'merge-tasks', letter: 'm', name: 'mode', value: 'merge' },
    'Board': { id: 'task-layout', letter: undefined, name: 'layout', value: 'board' },
    'Full screen': { id: 'task-fullscreen', letter: undefined, name: 'fullscreen', value: '1' },
};
type CommandName = keyof typeof WRITTEN;
const COMMAND_NAMES = Object.keys(WRITTEN) as CommandName[];
const KEYS = COMMAND_NAMES.filter(name => WRITTEN[name].letter);
const writesOf = (name: CommandName) => commandWrites(WRITTEN[name].name, WRITTEN[name].value);
const byKey = (name: CommandName): Command => ({
    ready: async () => () => { key(WRITTEN[name].letter!); },
    writes: writesOf(name),
});
const byMenu = (name: CommandName): Command => ({
    ready: async () => {
        await openMenu();
        const found = option(WRITTEN[name].id);
        return () => press(found);
    },
    writes: writesOf(name),
});
const foundBySearch: Command = {
    ready: async () => {
        tasksApi.lookup.mockResolvedValue({
            items: [{ id: 3, title: 'Ship release build', status: 'planned' }], has_more: false, next_after_id: null,
        });
        window.dispatchEvent(new Event(OPEN_COMMAND_MENU_EVENT));
        await settle();
        choose(within(screen.getByRole('dialog')).getByRole('combobox'), 'ship');
        await waitFor(() => expect(option('task-result-3')).toBeTruthy());
        const found = option('task-result-3');
        return () => press(found);
    },
    writes: commandWrites('task', '3'),
};
const COMMANDS: Record<string, Command> = {
    ...Object.fromEntries(KEYS.map(name => [`the key ${name}`, byKey(name)])),
    ...Object.fromEntries(COMMAND_NAMES.map(name => [`the menu’s ${name}`, byMenu(name)])),
    'a task found by search': foundBySearch,
};

const PAGE_CHANGES: Record<string, Control> = { 'a filter': CONTROLS['another status'], 'the search': CONTROLS['the search'] };
const COMMAND_CASES = Object.keys(COMMANDS).flatMap(command => Object.keys(PAGE_CHANGES).map(change => ({ command, change })));

/** F leaves no parameter behind, so the address alone does not show that it took effect: the focus does. */
const expectFiltersOpened = (command: string) => {
    if (command.endsWith(' F')) expect(screen.getByRole('combobox', { name: 'Assignee' })).toHaveFocus();
};

describe('a command and a change made at the same moment', () => {
    it.each(COMMAND_CASES)('keeps $change, then $command', async ({ command, change }) => {
        const { router } = await opened(SCOPED, list);
        const control = PAGE_CHANGES[change].find();
        const run = await COMMANDS[command].ready();
        const expected = addressOf(router);
        PAGE_CHANGES[change].writes(expected);
        COMMANDS[command].writes(expected);

        PAGE_CHANGES[change].use(control);
        run();
        await settle();
        await settle();

        expect(entries(addressOf(router))).toEqual(entries(consumed(expected)));
        expectFiltersOpened(command);
    });

    it.each(COMMAND_CASES)('keeps $command, then $change', async ({ command, change }) => {
        const { router } = await opened(SCOPED, list);
        const control = PAGE_CHANGES[change].find();
        const run = await COMMANDS[command].ready();
        const expected = addressOf(router);
        COMMANDS[command].writes(expected);
        PAGE_CHANGES[change].writes(expected);

        run();
        PAGE_CHANGES[change].use(control);
        await settle();
        await settle();

        expect(entries(addressOf(router))).toEqual(entries(consumed(expected)));
        expectFiltersOpened(command);
    });

    const VIEW_ADDRESS = `${SCOPED}&view=12`;
    const VIEW_FILTERS = { project: 'all', iteration: '1', view: '12', assignee: '7', status: 'planned' };

    it.each(Object.keys(COMMANDS))('keeps the filters a view just wrote when %s follows', async command => {
        const views = held([VIEW]);
        api.views.mockReturnValue(views.promise);
        const { router } = await opened(VIEW_ADDRESS, list);
        const run = await COMMANDS[command].ready();
        const expected = new URLSearchParams(VIEW_FILTERS);
        COMMANDS[command].writes(expected);
        // Runs after the router took the view's filters and before the page shows them.
        const stop = router.subscribe(() => { stop(); queueMicrotask(run); });
        views.release();
        await settle();
        await settle();
        await settle();

        expect(entries(addressOf(router))).toEqual(entries(consumed(expected)));
        expectFiltersOpened(command);
    });

    it.each(Object.keys(COMMANDS))('keeps %s when the view answers before the page shows it', async command => {
        const views = held([VIEW]);
        api.views.mockReturnValue(views.promise);
        const { router } = await opened(VIEW_ADDRESS, list);
        const run = await COMMANDS[command].ready();
        // An order of its own makes the address one that shows its own conditions, as a link can.
        const expected = command.endsWith(' R')
            ? new URLSearchParams({ project: 'all', iteration: '1', view: '12' })
            : new URLSearchParams(VIEW_FILTERS);
        COMMANDS[command].writes(expected);

        run();
        views.release();
        await settle();
        await settle();
        await settle();

        expect(entries(addressOf(router))).toEqual(entries(consumed(expected)));
        expectFiltersOpened(command);
    });

    it('adds one history entry for a command, after the change it follows', async () => {
        const { router } = await opened(SCOPED, list);
        choose(screen.getByRole('combobox', { name: 'Status' }), 'planned');
        key('r');
        await settle();
        await router.navigate(-1);
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', status: 'planned' });
    });

    it('carries an iteration just chosen to the page a command opens', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const { router } = await opened(SCOPED, list);
        await openMenu();
        const gantt = option('gantt');
        changeElsewhere(router, 'iteration', '2');
        press(gantt);
        await settle();
        expect(addressNow(router)).toBe('/gantt?project=all&iteration=2');
    });

    it('keeps the later of two iterations chosen in the menu, the one still shown included', async () => {
        api.iterations.mockResolvedValue([...ITERATIONS, SECOND]);
        const { router } = await opened(SCOPED, list);
        await openMenu();
        fireEvent.click(option('switch-iteration'));
        await settle();
        const second = option('scope-iteration-2');
        const first = option('scope-iteration-1');
        press(second);
        press(first);
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1' });
    });

    it('keeps a request to open the filters that still waits for the iterations', async () => {
        const answer = held(ITERATIONS);
        api.iterations.mockReturnValue(answer.promise);
        const { router } = renderTasks('/tasks?panel=filters');
        await settle();
        key('r');
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ panel: 'filters', sort: 'manual' });
        answer.release();
        await settle();
        await settle();
        expect(Object.fromEntries(addressOf(router))).toEqual({ project: 'all', iteration: '1', sort: 'manual' });
        expect(screen.getByRole('combobox', { name: 'Assignee' })).toHaveFocus();
    });
});

// Two commands given quickly end like the same two given one after the other, where the page has shown the first
// before the second comes. The table is that slow way: the address is the second command applied to what the first
// left, a new task's form and full screen are open while the address says so, and the filters that F opened stay.
describe('two commands given one after the other', () => {
    const endOf = (names: CommandName[]) => {
        const address = new URLSearchParams(SCOPED.slice('/tasks?'.length));
        names.forEach(name => writesOf(name)(address));
        consumed(address);
        return { address: entries(address), form: address.has('create'), full: address.has('fullscreen') };
    };
    const newTaskForm = () => screen.queryByRole('dialog', { name: 'Create new task' });
    const fullScreen = () => document.querySelector('[data-fullscreen-workspace="true"]');

    const expectEnd = (router: Router, width: number, names: CommandName[]) => {
        const end = endOf(names);
        expect({ address: entries(addressOf(router)), form: Boolean(newTaskForm()), full: Boolean(fullScreen()) }).toEqual(end);
        const filters = names.includes('F');
        if (width < 640) {
            const toggle = document.querySelector('.tasks-filter-toggle')!;
            expect(toggle).toHaveAttribute('aria-expanded', String(filters));
        }
        // What opened last has the focus; the filters have it when nothing lies over them.
        if (end.form) expect(newTaskForm()).toContainElement(document.activeElement as HTMLElement);
        else if (end.full) expect(fullScreen()).toContainElement(document.activeElement as HTMLElement);
        else if (filters) expect(screen.getByRole('combobox', { name: 'Assignee' })).toHaveFocus();
    };

    const pairs = pairsOf(COMMAND_NAMES) as { first: CommandName; second: CommandName }[];
    const cases = [390, 1280].flatMap(width => pairs.map(pair => ({ ...pair, width })));

    // The menu stays on the screen until the page shows the first choice, so a second can be chosen in it.
    it.each(cases)('at $width px ends $first and $second given quickly as given slowly', async ({ width, first, second }) => {
        setWidth(width);
        const { router } = await opened(SCOPED, list);
        await openMenu();
        const one = option(WRITTEN[first].id);
        const two = option(WRITTEN[second].id);

        press(one);
        press(two);
        await settle();
        await settle();
        await settle();

        expectEnd(router, width, [first, second]);
    });

    it.each(cases)('at $width px ends $first and then $second as the table says', async ({ width, first, second }) => {
        setWidth(width);
        const { router } = await opened(SCOPED, list);
        await openMenu();
        press(option(WRITTEN[first].id));
        await settle();
        await settle();
        await openMenu();

        press(option(WRITTEN[second].id));
        await settle();
        await settle();
        await settle();

        expectEnd(router, width, [first, second]);
    });

    const keyCases = cases.filter(pair => KEYS.includes(pair.first) && KEYS.includes(pair.second));

    it.each(keyCases)('at $width px ends the keys $first and $second as given slowly', async ({ width, first, second }) => {
        setWidth(width);
        const { router } = await opened(SCOPED, list);

        key(WRITTEN[first].letter!);
        key(WRITTEN[second].letter!);
        await settle();
        await settle();
        await settle();

        expectEnd(router, width, [first, second]);
    });
});

// A backlog row is a link to its task on the address the page has when it is clicked.
describe('a backlog row and a change made at the same moment', () => {
    const BACKLOG = '/tasks?project=all&iteration=backlog';
    const ROW = { id: 3, title: 'Ship release build', status: 'planned', project_name: 'Project' };
    const rows = () => screen.queryByRole('link', { name: '#3 · Ship release build' });
    const openBacklog = async () => {
        tasksApi.lookup.mockResolvedValue({ items: [ROW], has_more: false, next_after_id: null });
        return opened(BACKLOG, rows);
    };

    it.each([
        ['the layout chosen on the page', () => press(screen.getByRole('button', { name: 'Board' })), { layout: 'board' }],
        ['another change of the address', (router: Router) => changeElsewhere(router, 'q', 'i'), { q: 'i' }],
        ['a change of the project', (router: Router) => changeElsewhere(router, 'project', '2'), { project: '2' }],
        ['a command', () => key('r'), { sort: 'manual' }],
    ] as const)('keeps %s when the row is clicked', async (_what, change, written) => {
        const { router } = await openBacklog();
        const row = rows()!;
        change(router);
        press(row);
        await settle();
        expect(Object.fromEntries(addressOf(router))).toMatchObject({ task: '3', iteration: 'backlog', ...written });
    });

    it.each([
        ['the layout', () => screen.getByRole('button', { name: 'Board' }), { layout: 'board' }],
        ['the key R', () => null, { sort: 'manual' }],
    ])('keeps the task of the row when %s is chosen next', async (_what, find, written) => {
        const { router } = await openBacklog();
        const row = rows()!;
        const control = find();
        press(row);
        if (control) press(control);
        else key('r');
        await settle();
        expect(Object.fromEntries(addressOf(router))).toMatchObject({ task: '3', ...written });
    });

    it.each(['ctrlKey', 'metaKey', 'shiftKey', 'altKey'])('leaves a click with %s to the browser', async modifier => {
        const { router } = await openBacklog();
        const stay = (event: Event) => event.preventDefault();
        document.addEventListener('click', stay);
        const row = rows()!;
        fireEvent.click(row, { [modifier]: true });
        await settle();
        document.removeEventListener('click', stay);
        expect(router.state.location.search).toBe(BACKLOG.slice('/tasks'.length));
        expect(row.getAttribute('href')).toBe(`${BACKLOG}&task=3`);
    });

    // The row's click chooses between replacing and adding a history entry by the address on the screen, as its link
    // does on its own.
    it('adds an entry for each of two clicks made before the page shows the first', async () => {
        const { router } = await openBacklog();
        const row = rows()!;
        press(row);
        press(row);
        await settle();
        await router.navigate(-1);
        await settle();
        expect(addressOf(router).get('task')).toBe('3');
        await router.navigate(-1);
        await settle();
        expect(router.state.location.search).toBe(BACKLOG.slice('/tasks'.length));
    });

    it('replaces the entry for a row whose task the shown address already names', async () => {
        tasksApi.lookup.mockResolvedValue({ items: [ROW], has_more: false, next_after_id: null });
        const { router } = renderTasks(BACKLOG, `${BACKLOG}&task=3`);
        // The open task lies over the list; the row is still on the page.
        const row = () => screen.queryByRole('link', { name: '#3 · Ship release build', hidden: true });
        await waitFor(() => expect(row()).toBeTruthy());
        await settle();
        press(row()!);
        await settle();
        await router.navigate(-1);
        await settle();
        expect(router.state.location.search).toBe(BACKLOG.slice('/tasks'.length));
    });

    it('adds one history entry for a clicked row, and Back returns to the list', async () => {
        const { router } = await openBacklog();
        fireEvent.click(rows()!);
        await settle();
        expect(addressOf(router).get('task')).toBe('3');
        await router.navigate(-1);
        await settle();
        expect(router.state.location.search).toBe(BACKLOG.slice('/tasks'.length));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
});
