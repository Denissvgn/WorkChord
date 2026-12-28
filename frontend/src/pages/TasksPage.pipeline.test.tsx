import { beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../test/adminAccessMock';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { Route, Routes, useLocation } from 'react-router-dom';
import { renderWithProviders } from '../test/renderWithProviders';
import { expectPageChrome } from '../test/pageChrome';
import { ScopeBar } from '../components/layout/ScopeBar';
import { LegacyRedirect } from '../navigation/LegacyRedirect';
import { useScopeStore } from '../features/scope/scopeStore';
import type { Task } from '../types/task';
import { type AgentPipeline, type AgentPipelineColumn, type AgentPipelinePage, PIPELINE_COLUMNS } from '../types/agent';
import TasksPage from './TasksPage';
import i18n, { ensureLanguageResources } from '../i18n/i18n';
import { localIdentity } from '../test/identityFixtures';

const api = vi.hoisted(() => ({ pipeline: vi.fn(), iterations: vi.fn(), task: vi.fn(), snapshot: vi.fn() }));
const access = vi.hoisted(() => ({ hasAdminAccess: true }));
const readerAccess = vi.hoisted(() => ({ workViews: true }));
vi.mock('../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess(access), useKeylessReader: () => keylessReader(readerAccess) }));
vi.mock('../hooks/useAgentAccess', () => ({ useAgentAccess: () => ({ hasAgentKey: false }) }));
vi.mock('../services/agentService', () => ({ agentService: {
    getPipelinePage: async (params: PageRequest) => fixturePage(await api.pipeline(params), params),
    getTaskTimeline: vi.fn().mockResolvedValue({ items: [] }),
} }));
vi.mock('../services/iterationService', () => ({ iterationService: { getAll: api.iterations } }));
vi.mock('../services/taskService', () => ({ taskService: { getById: api.task, lookup: vi.fn().mockResolvedValue({ items: [], has_more: false }) } }));
vi.mock('../services/savedViewService', () => ({ savedViewService: { getAll: vi.fn().mockResolvedValue([]) } }));
vi.mock('../services/labelService', () => ({ labelService: { getGroups: vi.fn().mockResolvedValue([]) } }));
vi.mock('../services/sessionService', () => ({ sessionService: { getWhoAmI: vi.fn().mockResolvedValue({ id: 3 }) } }));
vi.mock('../services/projectService', () => ({ projectService: { getAll: vi.fn().mockResolvedValue([
    { id: 3, name: 'Orchard', sort_order: 0 }, { id: 4, name: 'Harbor', sort_order: 1 },
]), getRoadmapMilestones: vi.fn().mockResolvedValue({ items: [], next_cursor: null }) } }));
vi.mock('../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('../components/tasks/taskEditorSnapshot', () => ({ readTaskEditorSnapshot: api.snapshot, keepNewestTaskSnapshot: (_old: unknown, next: unknown) => next }));
vi.mock('../components/tasks/TaskReadView', () => ({ TASK_PART_PARAM: 'part', TaskReadView: ({ task }: { task: Task }) => <p>Shared task view: {task.title}</p> }));
vi.mock('../components/agent/TaskRoutingPanel', () => ({ TaskRoutingPanel: () => <p>Task routing</p> }));

const stages: (keyof AgentPipeline)[] = ['needs_definition', 'ready_to_assign', 'assigned_waiting', 'start_ready', 'executing', 'active_outside_run', 'verification_required', 'recovery_required'];
const task = (id: number, overrides: Partial<Task> = {}): Task => ({
    id, title: `Work item ${id}`, description: 'Delivery work', iteration_id: 1, project_id: 3,
    priority: 2, effort_days: null, effort_hours: null, status: 'planned', is_overdue: false,
    is_delayed: false, is_composite: false, is_optional: false, is_deferred: false,
    tags: [], sort_order: id, external_links: [], request_count: 0, version: 1,
    children: [], dependencies: [],
    agent_readiness: { is_ready: false, blockers: ['Add acceptance criteria.'], warnings: [], criteria: [] },
    ...overrides,
});
const pipeline = (tasks: Task[] = []): AgentPipeline => ({
    needs_definition: tasks, ready_to_assign: [], assigned_waiting: [], start_ready: [],
    executing: [], active_outside_run: [], verification_required: [], recovery_required: [],
});

type PageRequest = {
    stage?: AgentPipelineColumn;
    cursor?: string;
    project_id?: number;
    iteration_id?: number;
    backlog?: boolean;
    search?: string;
    agent?: string;
    label_slugs?: string[];
};

function fixturePage(data: AgentPipeline, params: PageRequest): AgentPipelinePage {
    const names = (row: Task) => [row.assignee?.name, row.claimed_by?.display_name];
    const matchesScope = (row: Task) => (
        (!params.project_id || params.project_id === row.project_id)
        && (!params.iteration_id || params.iteration_id === row.iteration_id)
        && (!params.backlog || row.iteration_id === null)
        && (!params.search || `${row.title} ${row.description ?? ''}`.toLowerCase().includes(params.search.toLowerCase()))
        && (!params.label_slugs?.length || row.tags.some(tag => params.label_slugs?.includes(tag)))
    );
    const scoped = PIPELINE_COLUMNS.map(stage => (data[stage] ?? []).filter(matchesScope));
    const columns = scoped.map(rows => rows.filter(row => !params.agent || names(row).includes(params.agent)));
    const stage = params.stage ?? PIPELINE_COLUMNS[columns.findIndex(rows => rows.length)] ?? PIPELINE_COLUMNS[0];
    const rows = columns[PIPELINE_COLUMNS.indexOf(stage)];
    const offset = Number(params.cursor ?? 0);
    const next = offset + 30;
    return {
        stage, items: rows.slice(offset, next), next_cursor: rows.length > next ? String(next) : null,
        counts: Object.fromEntries(PIPELINE_COLUMNS.map((column, i) => [column, columns[i].length])) as AgentPipelinePage['counts'],
        agents: [...new Set(scoped.flat().flatMap(names).filter((name): name is string => Boolean(name)))],
    };
}
const LocationProbe = () => { const location = useLocation(); return <output data-testid="pipeline-location">{location.pathname}{location.search}{location.hash}</output>; };
const renderTasks = (url = '/tasks?layout=pipeline&project=all&iteration=1') => renderWithProviders(<>
    <ScopeBar />
    <Routes>
        <Route path="/tasks" element={<TasksPage />} />
        <Route path="/agent-pipeline" element={<LegacyRedirect><p>Old pipeline page</p></LegacyRedirect>} />
    </Routes>
    <LocationProbe />
</>, { initialEntries: [url], identity: localIdentity() });
const strip = () => screen.findByRole('navigation', { name: i18n.t('agentPipeline.stagesLabel') });

const backlogTasks = [
    task(41, { title: 'Orchard release', description: 'Searchable delivery evidence', iteration_id: null, assignee: { id: 7, name: 'Builder' } }),
    task(42, { title: 'Harbor release', description: 'Searchable delivery evidence', project_id: 4, iteration_id: null, claimed_by: { id: 8, name: 'runner', display_name: 'Runner' } }),
    task(43, { title: 'Orchard cleanup', iteration_id: null, assignee: { id: 7, name: 'Builder' } }),
    task(44, { title: 'Iteration work' }),
];

describe('Tasks pipeline view', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        access.hasAdminAccess = true;
        access.hasAdminAccess = true;
        readerAccess.workViews = true;
        useScopeStore.setState({ project: null, iteration: null });
        api.iterations.mockResolvedValue([
            { id: 1, project_id: 3, name: 'Orchard iteration', start_date: '2026-11-01', end_date: '2026-11-30' },
            { id: 2, project_id: 4, name: 'Harbor iteration', start_date: '2026-11-01', end_date: '2026-11-30' },
        ]);
        api.pipeline.mockResolvedValue(pipeline([task(1)]));
        api.task.mockImplementation(async (id: number) => task(id));
        api.snapshot.mockImplementation(async (id: number) => task(id));
        Element.prototype.scrollIntoView = vi.fn();
    });

    it('stops polling an oversized pipeline and loads it after an explicit retry', async () => {
        vi.useFakeTimers();
        api.pipeline.mockRejectedValueOnce({
            response: { status: 413, data: { detail: { code: 'collection_limit_exceeded' } } },
        });
        const view = renderTasks();
        try {
            await act(async () => { await vi.advanceTimersByTimeAsync(20000); });
            expect(api.pipeline).toHaveBeenCalledTimes(1);
            expect(screen.getByRole('alert')).toHaveTextContent(i18n.t('agentPipeline.collectionLimit'));
            fireEvent.click(screen.getByRole('button', { name: i18n.t('queryFeedback.retry') }));
            await act(async () => { await vi.advanceTimersByTimeAsync(10); });
            expect(api.pipeline).toHaveBeenCalledTimes(2);
            expect(screen.getByTestId('task-card-1')).toBeInTheDocument();
        } finally {
            view.unmount();
            vi.useRealTimers();
        }
    });

    it('offers three Tasks views and shows all eight response stage counts with human decision marks', async () => {
        const response = Object.fromEntries(stages.map((stage, index) => [stage, Array.from({ length: index + 1 }, (_, n) => task(index * 10 + n + 1))])) as unknown as AgentPipeline;
        api.pipeline.mockResolvedValue(response);
        const { container, user } = renderTasks();
        const nav = await strip();
        expectPageChrome(container.querySelector<HTMLElement>('.tasks-workbench')!);
        expect(within(screen.getByRole('group', { name: 'Task layout' })).getAllByRole('button')).toHaveLength(3);
        expect(screen.getAllByTestId('page-toolbar')).toHaveLength(1);
        expect(within(nav).getAllByRole('button')).toHaveLength(8);
        expect(within(nav).getAllByText(i18n.t('agentPipeline.needsDecision'))).toHaveLength(3);
        for (const stage of stages) {
            expect(screen.getByTestId(`column-${stage}`)).toHaveTextContent(String(response[stage]?.length));
        }
        await user.click(screen.getByTestId('column-executing'));
        expect(await screen.findAllByTestId(/^task-card-/)).toHaveLength(5);
        expect(screen.getAllByText('Why it is here: Add acceptance criteria.')).toHaveLength(5);
        expect(screen.getAllByText('Estimate unknown')).toHaveLength(5);
    });

    it('shows active work outside a run with its assignee as the next accountable person and no recovery action', async () => {
        api.pipeline.mockResolvedValue({ ...pipeline(), active_outside_run: [task(61, { status: 'active', assignee: { id: 9, name: 'Capacity Agent', kind: 'agent' } })] });
        const { user } = renderTasks();
        await strip();
        expect(screen.getByTestId('column-active_outside_run')).toHaveTextContent(i18n.t('agentPipeline.columns.active_outside_run.title'));
        await user.click(screen.getByTestId('column-active_outside_run'));
        expect(await screen.findByTestId('task-card-61')).toBeInTheDocument();
        expect(screen.getByText(i18n.t('agentPipeline.nextAccountable', { name: 'Capacity Agent' }))).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: i18n.t('agentPipeline.actions.recover') })).not.toBeInTheDocument();
        expect(within(screen.getByTestId('column-active_outside_run')).queryByText(i18n.t('agentPipeline.needsDecision'))).not.toBeInTheDocument();
    });

    it('shows the accountable PM and the reason for a held rejection', async () => {
        const held = {
            ...task(62, { status: 'active', assignee: { id: 9, name: 'Capacity Agent', kind: 'agent' } }),
            rework_handoff: {
                state: 'held', owner_role: 'pm', owner_actor_id: 4, worker_actor_id: 8,
                effective_mode: 'shadow', reason_codes: ['rework_worker_project_execution_denied'],
                rejected_candidates: 1, failed_run_limit: 2,
            },
        } satisfies AgentPipeline['recovery_required'][number];
        api.pipeline.mockResolvedValue({ ...pipeline(), recovery_required: [held] });
        renderTasks('/tasks?layout=pipeline&project=all&iteration=1&stage=recovery_required');
        const row = (await screen.findByTestId('task-card-62')).closest('li')!;
        expect(within(row).getByText('Next accountable: PM actor #4')).toBeInTheDocument();
        expect(within(row).getByText('Why it is here: The submitting worker lacks permission to execute work in this project.')).toBeInTheDocument();
        expect(within(row).getByRole('button', { name: 'Recover' })).toBeInTheDocument();
    });

    it('shows why Implemented work waits for its pull request merge before it can be accepted', async () => {
        const waiting = task(63, {
            status: 'resolved',
            merge_hold: {
                code: 'delivery_merge_pending', reason: 'open', external_key: 'example/project#39',
                pull_request: 'https://github.com/example/project/pull/39',
                message: 'Pull request example/project#39 is open and not merged yet.',
            },
        });
        api.pipeline.mockResolvedValue({ ...pipeline(), verification_required: [waiting, task(64, { status: 'resolved' })] });
        renderTasks('/tasks?layout=pipeline&project=all&iteration=1&stage=verification_required');
        const row = (await screen.findByTestId('task-card-63')).closest('li')!;
        expect(within(row).getByTestId('merge-hold-63')).toHaveTextContent(
            'Stays Implemented until WorkChord verifies the merge of example/project#39: the pull request is open and not merged.');
        expect(screen.queryByTestId('merge-hold-64')).not.toBeInTheDocument();
    });

    it('says in Russian that the submission names no commit, although its merge was observed, and what to do', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        const waiting = task(63, {
            status: 'resolved',
            merge_hold: {
                code: 'delivery_merge_pending', reason: 'unconfirmed', external_key: 'example/project#39', message: 'Server sentence.',
                next_step: { kind: 'wait_for_delivery_merge', authority: 'any_signed_in_member', message: 'Server step.', commands: {},
                    ui_action: null, remedy: 'commit_unknown' },
            },
        });
        api.pipeline.mockResolvedValue({ ...pipeline(), verification_required: [waiting] });
        renderTasks('/tasks?layout=pipeline&project=all&iteration=1&stage=verification_required');
        const row = (await screen.findByTestId('task-card-63')).closest('li')!;
        expect(within(row).getByTestId('merge-hold-63')).toHaveTextContent(
            'Остаётся в статусе «Реализовано», пока WorkChord не подтвердит слияние example/project#39: в отправке не указан один коммит.');
        expect(within(row).getByTestId('refusal-next-step')).toHaveTextContent(i18n.t('deliveryRefusals.mergeNext.commit_unknown'));
        expect(row).not.toHaveTextContent('Server');
        await i18n.changeLanguage('en');
    });

    it('filters pipeline work by project and iteration scope, Agent chip and text in the shared toolbar', async () => {
        api.pipeline.mockResolvedValue(pipeline(backlogTasks));
        const { user } = renderTasks('/tasks?layout=pipeline&project=all&iteration=backlog');
        await strip();
        expect(screen.getAllByTestId(/^task-card-/)).toHaveLength(3);
        const toolbar = screen.getByTestId('page-toolbar');
        expect(within(toolbar).queryByRole('combobox', { name: 'Project' })).not.toBeInTheDocument();
        // Agent follows the five quick filters, so it is chosen under More filters.
        expect(within(toolbar).queryByRole('combobox', { name: 'Needs attention' })).toBeInTheDocument();
        await user.click(within(toolbar).getByRole('button', { name: /More filters/ }));
        await user.selectOptions(within(screen.getByRole('dialog', { name: 'More filters' })).getByRole('combobox', { name: 'Agent' }), 'Builder');
        await user.keyboard('{Escape}');
        expect(await screen.findAllByTestId(/^task-card-/)).toHaveLength(2);
        expect(screen.getByRole('list', { name: 'Active filters' })).toHaveTextContent('Agent: Builder');
        await user.type(within(toolbar).getByRole('searchbox'), 'searchable');
        expect(await screen.findAllByTestId(/^task-card-/)).toHaveLength(1);
        expect(screen.getByTestId('task-card-41')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Remove filter Agent: Builder' }));
        expect(await screen.findAllByTestId(/^task-card-/)).toHaveLength(2);
        await user.click(screen.getByRole('combobox', { name: 'Project' }));
        await user.click(screen.getByRole('option', { name: 'Orchard' }));
        await waitFor(() => expect(screen.queryByTestId('task-card-42')).not.toBeInTheDocument());
        expect(screen.getByTestId('pipeline-location')).toHaveTextContent('project=3');
        expect(screen.getByTestId('pipeline-location')).toHaveTextContent('iteration=1');
        expect(within(toolbar).getByRole('searchbox')).toHaveValue('');
        expect(await screen.findByTestId('task-card-44')).toBeVisible();
        await user.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await user.click(screen.getByRole('option', { name: /^Backlog/ }));
        expect(screen.getByTestId('pipeline-location')).toHaveTextContent('iteration=backlog');
        expect(await screen.findByTestId('task-card-41')).toBeVisible();
        expect(screen.getByTestId('task-card-43')).toBeVisible();
        expect(screen.queryByTestId('task-card-42')).not.toBeInTheDocument();
        await user.click(within(toolbar).getByRole('button', { name: /More filters/ }));
        await user.selectOptions(within(screen.getByRole('dialog', { name: 'More filters' })).getByRole('combobox', { name: 'Agent' }), 'Builder');
        await user.keyboard('{Escape}');
        await user.click(screen.getByRole('button', { name: 'Clear' }));
        expect(screen.getByTestId('pipeline-location')).not.toHaveTextContent('agent=');
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
        await user.clear(within(toolbar).getByRole('searchbox'));
        await user.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await user.click(screen.getByRole('option', { name: /Orchard iteration/ }));
        expect(await screen.findByTestId('task-card-44')).toBeVisible();
        expect(screen.queryByTestId('task-card-41')).not.toBeInTheDocument();
    });

    it('redirects the legacy pipeline path preserving project, iteration, agent, text and stage filters', async () => {
        api.pipeline.mockResolvedValue({ ...pipeline(), executing: backlogTasks });
        const { user } = renderTasks('/agent-pipeline?project=4&iteration=backlog&agent=Runner&q=searchable&stage=executing#work');
        await strip();
        const url = screen.getByTestId('pipeline-location');
        for (const part of ['/tasks?', 'layout=pipeline', 'project=4', 'iteration=backlog', 'agent=Runner', 'q=searchable', 'stage=executing', '#work']) expect(url).toHaveTextContent(part);
        expect(screen.queryByText('Old pipeline page')).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Pipeline' })).toHaveAttribute('aria-pressed', 'true');
        expect(screen.getByRole('list', { name: 'Active filters' })).toHaveTextContent('Agent: Runner');
        expect(screen.getByRole('combobox', { name: 'Needs attention' })).toBeInTheDocument();
        expect(screen.getByRole('searchbox')).toHaveValue('searchable');
        expect(screen.getAllByTestId(/^task-card-/)).toHaveLength(1);
        await user.click(screen.getByTestId('task-card-42'));
        expect(await screen.findByText('Shared task view: Work item 42')).toBeInTheDocument();
        expect(screen.getAllByRole('dialog')).toHaveLength(1);
        expect(screen.getByText('Task routing')).toBeInTheDocument();
        expect(url).toHaveTextContent('task=42');
        expect(url).toHaveTextContent('layout=pipeline');
        await user.keyboard('{Escape}');
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        for (const part of ['layout=pipeline', 'project=4', 'iteration=backlog', 'agent=Runner', 'q=searchable', 'stage=executing']) expect(url).toHaveTextContent(part);
        expect(url).not.toHaveTextContent('task=42');
    });

    it('keeps Pipeline reachable when switching to List or Board in Backlog', async () => {
        api.pipeline.mockResolvedValue(pipeline(backlogTasks));
        const { user } = renderTasks('/tasks?layout=pipeline&project=all&iteration=backlog');
        await strip();
        for (const layout of ['List', 'Board']) {
            await user.click(screen.getByRole('button', { name: layout }));
            expect(screen.getAllByTestId('page-toolbar')).toHaveLength(1);
            expect(within(screen.getByRole('group', { name: 'Task layout' })).getAllByRole('button')).toHaveLength(3);
            await user.click(screen.getByRole('button', { name: 'Pipeline' }));
            await strip();
            expect(screen.getByTestId('pipeline-location')).toHaveTextContent('iteration=backlog');
            expect(screen.getAllByTestId(/^task-card-/)).toHaveLength(3);
        }
    });

    it('applies shared label filters to pipeline rows and stage counts', async () => {
        api.pipeline.mockResolvedValue(pipeline([task(1, { tags: ['delivery'] }), task(2)]));
        const { user } = renderTasks('/tasks?layout=pipeline&project=all&iteration=1&label=delivery');
        await strip();
        expect(screen.getByTestId('task-card-1')).toBeVisible();
        expect(screen.queryByTestId('task-card-2')).not.toBeInTheDocument();
        expect(screen.getByTestId('column-needs_definition')).toHaveTextContent('1');
        await user.click(screen.getByRole('button', { name: 'Clear' }));
        expect(await screen.findAllByTestId(/^task-card-/)).toHaveLength(2);
        expect(screen.getByTestId('column-needs_definition')).toHaveTextContent('2');
    });

    it('keeps the stage strip when the response is empty and removes cached rows after authorization fails', async () => {
        const { queryClient } = renderTasks();
        await strip();
        expect(screen.getByTestId('task-card-1')).toBeVisible();
        api.pipeline.mockRejectedValue({ response: { status: 403, data: { detail: 'private upstream error' } } });
        await queryClient.invalidateQueries({ queryKey: ['agent-pipeline'] });
        expect(await screen.findByText(i18n.t('agentPipeline.pipelineUnavailable'))).toBeVisible();
        expect(screen.queryByTestId('task-card-1')).not.toBeInTheDocument();
        expect(document.body).not.toHaveTextContent('private upstream error');
        api.pipeline.mockResolvedValue(pipeline());
        await userRetry();
        expect(within(await strip()).getAllByRole('button')).toHaveLength(8);
        expect(screen.getByText(i18n.t('agentPipeline.emptyTitle'))).toBeVisible();
    });

    it('shows pipeline work to a keyless reader and leaves the key note beneath the toolbar', async () => {
        access.hasAdminAccess = false;
        renderTasks();
        await strip();
        expect(screen.getByTestId('task-card-1')).toBeVisible();
        expect(screen.getByRole('heading', { name: 'Hidden: Run logs and run actions' })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Unlock admin view' })).toBeVisible();
    });

    it('opens a task beyond page one and refreshes the counts after a stage change', async () => {
        const tasks = Array.from({ length: 501 }, (_, i) => task(i + 1));
        api.pipeline.mockResolvedValue(pipeline(tasks));
        const { user } = renderTasks();
        await strip();
        expect(screen.getByTestId('column-needs_definition')).toHaveTextContent('501');
        expect(screen.queryByTestId('task-card-31')).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: i18n.t('agentPipeline.loadMore') }));
        await user.click(await screen.findByTestId('task-card-31'));
        expect(await screen.findByText('Shared task view: Work item 31')).toBeVisible();
        await user.keyboard('{Escape}');
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        api.pipeline.mockResolvedValue({ ...pipeline(tasks.slice(1)), executing: [tasks[0]] });
        await user.click(screen.getByRole('button', { name: i18n.t('agentPipeline.refresh') }));
        await waitFor(() => expect(screen.getByTestId('column-needs_definition')).toHaveTextContent('500'));
        await user.click(screen.getByTestId('column-executing'));
        expect(await screen.findByTestId('task-card-1')).toBeVisible();
    });

    it('offers one unlock, not two, when the pipeline itself cannot be read', async () => {
        access.hasAdminAccess = false;
        readerAccess.workViews = false;
        renderTasks();
        await screen.findByTestId('admin-locked-surface');
        expect(screen.getAllByRole('button', { name: 'Unlock admin view' })).toHaveLength(1);
        expect(screen.getAllByTestId('admin-locked-surface')).toHaveLength(1);
    });
});

async function userRetry() {
    const { default: userEvent } = await import('@testing-library/user-event');
    await userEvent.click(screen.getByRole('button', { name: /retry/i }));
}
