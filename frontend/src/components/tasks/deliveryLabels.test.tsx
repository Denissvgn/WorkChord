import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { useQuery } from '@tanstack/react-query';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { taskDetailResponse } from '../../test/fixtures/taskDetail';
import { changeAppLanguage } from '../../i18n/i18n';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { TaskList } from './TaskList';
import { TaskReadView } from './TaskReadView';
import { KanbanCard } from './KanbanBoard/KanbanCard';
import { ProjectTaskTree } from '../projects/ProjectTaskTree';
import { GanttChart } from '../gantt/GanttChart';
import { TaskHeldAcceptance } from './TaskHeldAcceptance';
import { TaskReviewer } from './TaskReviewer';

const tasksApi = vi.hoisted(() => ({ getByIteration: vi.fn(), getDetail: vi.fn(), getById: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: tasksApi }));
vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([
    { id: 7, name: 'Builder', profile_id: 9, profile: { profile_kind: 'agent', agent_connected: true } },
]) } }));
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

const agent = { id: 7, name: 'Builder' };
const base = {
    id: 101, title: 'Import holidays', version: 3, iteration_id: 2, project_id: 1, status: 'planned', assignee: agent,
    owner_profile_id: 9, start_date: '2026-11-17', end_date: '2026-11-21', priority: 3, effort_days: 2,
    dependencies: [], children: [], tags: [], external_links: [], request_count: 0,
    is_composite: false, is_optional: false, is_deferred: false, is_overdue: false, is_delayed: false,
    agent_working: false, claimed_by: null, agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
} as unknown as Task;

/** What the Gantt read carries for a task: no dispatch, claim or evidence facts. */
const ganttRow = (task: Task) => {
    const row: Partial<Task> = { ...task };
    delete row.agent_readiness;
    delete row.agent_working;
    delete row.claimed_by;
    delete row.retained_work;
    delete row.delivery_evidence;
    return row as unknown as GanttTask;
};

/** Every view of one task fed by the reads the pages use. */
const Views = () => {
    const { data } = useQuery({ queryKey: ['tasks', 2], queryFn: () => tasksApi.getByIteration(2) as Promise<Task[]> });
    const task = data?.[0];
    if (!task) return null;
    return <>
        <section aria-label="List"><TaskList iterationId={2} sortKey="priority" groupByStatus={false} /></section>
        <section aria-label="Board"><KanbanCard task={task} context={{ taskMap: new Map(data.map(item => [item.id, item])), readOnlyReason: null } as never} /></section>
        <section aria-label="Detail"><TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} /></section>
        <section aria-label="Project tree"><ProjectTaskTree sections={[{ key: 'all', tasks: [task] }]} /></section>
        <section aria-label="Gantt"><GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={[ganttRow(task)]} weekends={[]} holidays={[]} memberVacations={{}} /></section>
    </>;
};

const ROWS = ['List', 'Board', 'Detail', 'Project tree'];
const region = (name: string) => screen.getByRole('region', { name });
const chipsIn = (name: string) => Array.from(region(name).querySelectorAll('[data-state-chip]'), chip => chip.textContent);
const linesIn = (name: string) => Array.from(region(name).querySelectorAll('[data-agent-dispatch]'), line => line.textContent!.replace(/^[^:]+:\s*/, ''));

interface Step {
    name: string;
    task: Partial<Task>;
    /** Index into the labels of the language: the chip, or null for none. */
    chip: Label | null;
    /** The agent status line, when it differs from the chip. */
    line?: Label | null;
    held?: boolean;
}

type Label = 'retained' | 'saved' | 'working' | 'implemented' | 'awaiting' | 'inReview' | 'awaitingMerge' | 'accepted';

const LABELS: Record<'en' | 'ru', Record<Label, string>> = {
    en: {
        retained: 'Retained work awaiting delivery', saved: 'Saved pending delivery', working: 'Working', implemented: 'Implemented',
        awaiting: 'Awaiting review', inReview: 'In review', awaitingMerge: 'Accepted, awaiting merge', accepted: 'Accepted',
    },
    ru: {
        retained: 'Результат сохранён и ждёт передачи', saved: 'Сохранено, ждёт передачи', working: 'Работает', implemented: 'Реализовано',
        awaiting: 'Ждёт проверки', inReview: 'На проверке', awaitingMerge: 'Принято, ждёт слияния', accepted: 'Принято',
    },
};

const claim = { id: 4, name: 'runtime', display_name: 'Runtime connection' };
const retained = { run_id: 12, kind: 'local_commit' as const, evidence_revision: 'a1b2c3' };
const headChanged = { state: 'head_changed' as const };

/** One task through a retained commit, submission, review, rejection, resubmission, a moved head and closure. */
const STEPS: Step[] = [
    { name: 'a retained commit nobody holds', task: { status: 'active', retained_work: retained }, chip: 'saved', line: 'retained' },
    { name: 'a live claim on the retained work', task: { status: 'active', claimed_by: claim, agent_working: true }, chip: 'working' },
    { name: 'submitted with no assignment', task: { status: 'resolved', delivery_evidence: deliveryEvidence('unassigned') }, chip: 'awaiting' },
    { name: 'a verifier assignment', task: { status: 'resolved', delivery_evidence: deliveryEvidence('assigned') }, chip: 'inReview' },
    { name: 'the assignment gone stale', task: { status: 'resolved', delivery_evidence: deliveryEvidence('stale') }, chip: 'awaiting' },
    { name: 'the assignment canceled', task: { status: 'resolved', delivery_evidence: deliveryEvidence('unassigned') }, chip: 'awaiting' },
    { name: 'assigned again', task: { status: 'resolved', delivery_evidence: deliveryEvidence('assigned') }, chip: 'inReview' },
    { name: 'a rejection', task: { status: 'active', retained_work: retained, delivery_evidence: deliveryEvidence('unassigned', { submission: null }) }, chip: 'saved', line: 'retained' },
    { name: 'a resubmission', task: { status: 'resolved', delivery_evidence: deliveryEvidence('unassigned', { artifact_revision: 2 }) }, chip: 'awaiting' },
    // The withdrawn pass stays in the history of the task.
    { name: 'a resubmission after a pass that no longer counts', task: { status: 'resolved', merge_approval: { id: 8, task_id: 101, approver_kind: 'agent', state: 'stale', stale_reasons: ['submission_changed'] } as never,
        delivery_evidence: deliveryEvidence('unassigned', { artifact_revision: 3 }) }, chip: 'awaiting' },
    { name: 'a new assignment after that resubmission', task: { status: 'resolved', merge_approval: { id: 8, task_id: 101, approver_kind: 'agent', state: 'stale', stale_reasons: ['submission_changed'] } as never,
        delivery_evidence: deliveryEvidence('assigned', { artifact_revision: 3 }) }, chip: 'inReview' },
    { name: 'a current pass', task: { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('approved') }, chip: 'awaitingMerge', held: true },
    { name: 'a superseded head', task: { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('approved', { merge: headChanged }) }, chip: 'implemented' },
    { name: 'the pass canceled with its assignment', task: { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('unassigned') }, chip: 'awaiting' },
    { name: 'a stale review of a held task with no submitted run', task: { status: 'resolved', accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('stale', { submission: null }) }, chip: 'implemented' },
    // The server calls the old approval stale: the submission names its pull request and no commit.
    { name: 'an approval of a delivery with no commit', task: { status: 'resolved', accepted_awaiting_merge: false,
        delivery_evidence: deliveryEvidence('assigned', { submission: { actor_id: 1, run_id: 41, pull_request: 'https://github.com/example/project/pull/39' } }) }, chip: 'implemented' },
    { name: 'verified closure', task: { status: 'closed', delivery_evidence: deliveryEvidence('accepted') }, chip: 'accepted', line: null },
    { name: 'a cancellation', task: { status: 'resolved', canceled_at: '2026-11-20T10:00:00Z', displayed_state: 'canceled' }, chip: null, line: null },
];

beforeEach(() => {
    tasksApi.getDetail.mockReset();
    tasksApi.getDetail.mockImplementation(async (id: number) => taskDetailResponse({ ...base, id }, null));
    tasksApi.getById.mockReset();
    tasksApi.getByIteration.mockReset();
});

afterEach(async () => { await act(async () => { await changeAppLanguage('en'); }); });

describe('delivery labels across list, board, detail, project tree and Gantt', () => {
    // A claim, an assignment or a verdict changes these facts without a new task version, so the second
    // run keeps one version throughout.
    it.each([['en', 1], ['ru', 1], ['en', 0]] as const)('follows one task through every transition in %s, version step %d', async (language, step_) => {
        await changeAppLanguage(language);
        const labels = LABELS[language];
        const queryClient = createTestQueryClient();
        let version = base.version;
        const set = (step: Step) => {
            const task = { ...base, ...step.task, version: version += step_ } as Task;
            tasksApi.getByIteration.mockResolvedValue([task]);
            tasksApi.getById.mockResolvedValue(task);
        };
        set(STEPS[0]);
        renderWithProviders(<Views />, { queryClient });

        for (const [index, step] of STEPS.entries()) {
            if (index > 0) {
                set(step);
                await act(async () => { await queryClient.invalidateQueries({ queryKey: ['tasks'] }); });
            }
            const chip = step.chip ? labels[step.chip] : null;
            const line = step.line === undefined ? chip : step.line ? labels[step.line] : null;
            await waitFor(() => {
                for (const name of ROWS) expect(chipsIn(name), `${step.name}: ${name} chip`).toEqual(chip ? [chip] : []);
                for (const name of [...ROWS, 'Gantt']) {
                    const lines = linesIn(name);
                    expect(lines, `${step.name}: ${name} status line`).toEqual(line ? lines.map(() => line) : []);
                    if (line) expect(lines.length, `${step.name}: ${name} status line`).toBeGreaterThan(0);
                }
                expect(Boolean(region('Gantt').querySelector('[data-gantt-accepted-awaiting-merge]')), `${step.name}: Gantt hold`).toBe(Boolean(step.held));
            });
        }
    }, 30_000);

    it('ignores a cached list row that describes another version of a Gantt row', async () => {
        const task = { ...base, status: 'resolved', delivery_evidence: deliveryEvidence('assigned') } as Task;
        tasksApi.getByIteration.mockResolvedValue([task]);
        renderWithProviders(<GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={[{ ...ganttRow(task), version: task.version! + 1 }]} weekends={[]} holidays={[]} memberVacations={{}} />);
        await waitFor(() => expect(tasksApi.getByIteration).toHaveBeenCalled());
        await waitFor(() => document.querySelectorAll('[data-agent-dispatch]').forEach(line => expect(line).toHaveTextContent('Implemented')));
        expect(document.querySelectorAll('[data-agent-dispatch]').length).toBeGreaterThan(0);
        expect(screen.queryByText(/In review/)).not.toBeInTheDocument();
    });

    it('reads a list of many submitted tasks once, with no read per task', async () => {
        const submitted = Array.from({ length: 60 }, (_, index) => ({
            ...base, id: index + 1, title: `Task ${index + 1}`, status: 'resolved', assignee: index % 2 ? agent : null,
            delivery_evidence: deliveryEvidence(index % 2 ? 'assigned' : 'unassigned'),
        }) as Task);
        tasksApi.getByIteration.mockResolvedValue(submitted);
        renderWithProviders(<TaskList iterationId={2} sortKey="priority" groupByStatus={false} />);
        await waitFor(() => expect(screen.getAllByText('In review', { selector: 'span.rounded-full' })).toHaveLength(30));
        expect(screen.getAllByText('Awaiting review', { selector: 'span.rounded-full' })).toHaveLength(30);
        expect(screen.getAllByText('Reviewer: Morgan')).toHaveLength(30);
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
        expect(tasksApi.getById).not.toHaveBeenCalled();
        expect(tasksApi.getByIteration).toHaveBeenCalledTimes(1);
    });

    it('serves every submitted Gantt row from one list read', async () => {
        const submitted = Array.from({ length: 40 }, (_, index) => ({
            ...base, id: index + 1, title: `Task ${index + 1}`, status: 'resolved', delivery_evidence: deliveryEvidence('assigned'),
        }) as Task);
        tasksApi.getByIteration.mockResolvedValue(submitted);
        renderWithProviders(<GanttChart iterationId={2} startDate="2026-11-16" endDate="2026-11-30" tasks={submitted.map(ganttRow)} weekends={[]} holidays={[]} memberVacations={{}} />);
        await waitFor(() => expect(document.querySelectorAll('[data-agent-dispatch]').length).toBeGreaterThanOrEqual(40));
        await waitFor(() => document.querySelectorAll('[data-agent-dispatch]').forEach(line => expect(line).toHaveTextContent('In review')));
        expect(tasksApi.getDetail).not.toHaveBeenCalled();
        expect(tasksApi.getById).not.toHaveBeenCalled();
        expect(tasksApi.getByIteration).toHaveBeenCalledTimes(1);
    });
});

describe('the review panel beside the labels', () => {
    const receipt = { id: 8, task_id: 101, approver_kind: 'person', state: 'pending', stale_reasons: [] };
    const held = (overrides: Partial<Task>) => ({ ...base, status: 'resolved', merge_approval: receipt, ...overrides }) as unknown as Task;

    it('keeps the awaiting merge heading only for a pass that still covers the work', () => {
        const { rerender } = renderWithProviders(<TaskHeldAcceptance task={held({ delivery_evidence: deliveryEvidence('approved') })} />);
        expect(screen.getByRole('status')).toHaveTextContent('Accepted, awaiting merge');
        rerender(<TaskHeldAcceptance task={held({ delivery_evidence: deliveryEvidence('approved', { merge: { state: 'head_changed' } }) })} />);
        expect(screen.getByRole('status')).not.toHaveTextContent('Accepted, awaiting merge');
        expect(screen.getByRole('status')).toHaveTextContent('moved past the submitted commit');
        rerender(<TaskHeldAcceptance task={held({ delivery_evidence: deliveryEvidence('unassigned') })} />);
        expect(screen.getByRole('status')).not.toHaveTextContent('Accepted, awaiting merge');
        expect(screen.getByRole('status')).toHaveTextContent('no longer counts');
        rerender(<TaskHeldAcceptance task={held({ merge_approval: { ...receipt, state: 'stale' } as never })} />);
        expect(screen.getByRole('status')).not.toHaveTextContent('Accepted, awaiting merge');
        expect(screen.getByRole('status')).toHaveTextContent('no longer describes the work');
    });

    it('names no reviewer for an assignment that went stale', async () => {
        tasksApi.getDetail.mockImplementation(async () => taskDetailResponse(held({ delivery_evidence: deliveryEvidence('stale') }), 'Morgan'));
        renderWithProviders(<TaskReviewer task={held({})} />);
        expect(await screen.findByText(/assignment out of date, assign the review again/)).toBeInTheDocument();
        expect(screen.queryByText(/Morgan/)).not.toBeInTheDocument();
    });
});
