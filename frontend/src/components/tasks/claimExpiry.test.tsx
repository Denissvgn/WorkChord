import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, waitFor } from '@testing-library/react';
import { useQuery } from '@tanstack/react-query';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import type { usePipelineBoard } from './usePipelineBoard';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { TaskList } from './TaskList';
import { TaskReadView } from './TaskReadView';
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
vi.mock('../../services/iterationService', () => ({ iterationService: { getById: vi.fn().mockResolvedValue({ id: 2, name: 'Iteration', project_id: null }) } }));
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

const start = Date.parse('2026-11-17T10:00:00Z');
let now = start;

const claimed = {
    id: 101, title: 'Import holidays', version: 3, iteration_id: 2, project_id: 1, status: 'active', assignee: { id: 7, name: 'Builder' },
    owner_profile_id: 9, start_date: '2026-11-17', end_date: '2026-11-21', priority: 3, effort_days: 2,
    dependencies: [], children: [], tags: [], external_links: [], request_count: 0,
    is_composite: false, is_optional: false, is_deferred: false, is_overdue: false, is_delayed: false,
    agent_working: true, claimed_by: { id: 4, name: 'runtime', display_name: 'Runtime connection' },
    claim_expires_at: new Date(start + 60_000).toISOString(),
    agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
} as unknown as Task;
const retained = { run_id: 12, kind: 'local_commit' as const, evidence_revision: 'a1b2c3' };

/** What the Gantt read carries for a task: no dispatch or claim facts. */
const ganttRow = (task: Task) => {
    const row: Partial<Task> = { ...task };
    delete row.agent_readiness;
    delete row.agent_working;
    delete row.claimed_by;
    delete row.claim_expires_at;
    delete row.retained_work;
    return row as unknown as GanttTask;
};
/** Every read answers with a new copy of the same facts. */
const copy = <T,>(value: T): T => JSON.parse(JSON.stringify(value)) as T;

// Each surface under an owner that looks at nothing but its data, so only the surface itself decides to redraw.
const Gantt = () => {
    const { data } = useQuery({ queryKey: ['gantt', 2], queryFn: async () => [ganttRow(copy(current))] });
    return data ? <GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={data} weekends={[]} holidays={[]} memberVacations={{}} /> : null;
};
const Pipeline = () => {
    const { data } = useQuery({ queryKey: ['agent-pipeline', 'column'], queryFn: async () => {
        const card: Partial<Task> = { ...copy(current) };
        delete card.agent_working;
        delete card.claimed_by;
        delete card.claim_expires_at;
        return { stage: 'executing' as const, items: [card as Task], counts: { executing: 1 } };
    } });
    const query = { page: data, canRead: true, isPending: !data, isError: false } as unknown as ReturnType<typeof usePipelineBoard>;
    return <PipelineView query={query} onOpenTask={vi.fn()} />;
};
const Tree = () => {
    const { data } = useQuery({ queryKey: ['projectTasks', 1], queryFn: async () => [copy(current)] });
    return data ? <ProjectTaskTree sections={[{ key: 'all', tasks: data }]} /> : null;
};
const panel = (task: Task) => <TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} />;

let current: Task = claimed;

const SURFACES: [string, () => React.ReactElement, boolean][] = [
    ['list', () => <TaskList iterationId={2} sortKey="priority" groupByStatus={false} />, true],
    ['board', () => <KanbanBoard iterationId={2} />, true],
    ['project tree', () => <Tree />, true],
    ['panel', () => panel(current), true],
    ['Gantt', () => <Gantt />, false],
    ['pipeline', () => <Pipeline />, false],
];

const chips = () => Array.from(document.querySelectorAll('[data-state-chip]'), chip => chip.textContent);
const lines = () => Array.from(document.querySelectorAll('[data-agent-dispatch]'), line => line.textContent!.replace(/^[^:]+:\s*/, ''));

beforeEach(() => {
    now = start;
    vi.spyOn(Date, 'now').mockImplementation(() => now);
    tasksApi.getByIteration.mockImplementation(async () => [copy(current)]);
    tasksApi.getById.mockImplementation(async () => copy(current));
    tasksApi.getDetail.mockReset();
});
afterEach(() => { vi.restoreAllMocks(); });

describe('a claim that runs out while the reads stay the same', () => {
    describe.each([['', claimed], [' over retained work', { ...claimed, retained_work: retained } as Task]] as const)('a live claim%s', (_name, task) => {
        it.each(SURFACES)('stops reading as Working after the next refresh: %s', async (_surface, view, chip) => {
            current = task;
            const client = createTestQueryClient();
            renderWithProviders(view(), { queryClient: client });
            await waitFor(() => {
                expect(lines()).toEqual(['Working']);
                expect(chips()).toEqual(chip ? ['Working'] : []);
            });
            now = start + 120_000;
            await act(async () => { await client.refetchQueries(); });
            await waitFor(() => {
                expect(lines()).toEqual(['Claim expired']);
                expect(chips()).toEqual([]);
            });
        });
    });
});
