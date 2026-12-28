import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import { Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import { LegacyRedirect } from '../navigation/LegacyRedirect';
import { expectPageChrome } from '../test/pageChrome';
import { renderWithProviders } from '../test/renderWithProviders';
import { memberIdentity } from '../test/identityFixtures';
import { useScopeStore } from '../features/scope/scopeStore';
import { useSetWorkScope } from '../features/scope/useWorkScope';
import type { TeamMember, TeamMemberCreate, TeamMemberProfile } from '../types/team';
import type { IterationPlanningReadinessSummary, PlanCheckpoint } from '../types/iteration';
import PlanPage from './PlanPage';
import type { Task, TaskBulkOperationRequest } from '../types/task';
import type { CapacityIssue, GanttTask, RowDays, SchedulePreviewResponse } from '../types/gantt';
import type { QuotaUtilization } from '../types/quota';
import type { QuotaObservation } from '../types/supplierQuota';
import planPageSource from './PlanPage.tsx?raw';

const services = vi.hoisted(() => ({
    operating: { roster: vi.fn(), list: vi.fn() },
    projects: { getById: vi.fn() },
    iterations: { getAll: vi.fn(), getPlanningReadiness: vi.fn(), getById: vi.fn(), close: vi.fn() },
    team: { getByIteration: vi.fn(), getProfiles: vi.fn(), create: vi.fn(), getWorkload: vi.fn(), addVacation: vi.fn(), getProfileCapacity: vi.fn() },
    tasks: { getByIteration: vi.fn(), getAssigneeRecommendations: vi.fn(), runBulkOperation: vi.fn(), update: vi.fn(), lookup: vi.fn(), move: vi.fn(), importFromText: vi.fn() },
    labels: { getLabels: vi.fn() },
    gantt: { getChart: vi.fn(), previewSchedule: vi.fn(), schedule: vi.fn() },
    triage: { getAll: vi.fn() },
    share: { getCurrent: vi.fn(), create: vi.fn(), revoke: vi.fn() },
}));

vi.mock('../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../services/operatingTeamService')>();
    return { ...original, operatingTeamService: { ...original.operatingTeamService, ...services.operating } };
});
vi.mock('../services/projectService', async importOriginal => {
    const original = await importOriginal<typeof import('../services/projectService')>();
    return { ...original, projectService: { ...original.projectService, ...services.projects } };
});
vi.mock('../services/iterationService', () => ({ iterationService: services.iterations }));
vi.mock('../services/teamService', () => ({ teamService: services.team }));
vi.mock('../services/taskService', () => ({ taskService: services.tasks }));
vi.mock('../services/labelService', () => ({ labelService: services.labels }));
vi.mock('../services/ganttService', () => ({ ganttService: services.gantt }));
vi.mock('../services/triageService', () => ({ triageService: services.triage }));
vi.mock('../services/planShareService', () => ({ planShareService: services.share }));
vi.mock('../services/calendarService', () => ({ calendarService: { getAll: async () => [{ id: 1, name: 'Working calendar' }] } }));
const planning = vi.hoisted(() => ({ readInitial: vi.fn() }));
vi.mock('../services/planningInputService', () => ({ planningInputService: planning }));

const ITERATION = {
    id: 1, name: 'August plan', calendar_id: 1, project: null, project_id: 1,
    start_date: '2026-08-03', end_date: '2026-08-14', working_days: 10,
};
const PLAN_ENTRY = '/plan?project=1&iteration=1';

const checkpoint = (
    id: PlanCheckpoint['id'],
    state: PlanCheckpoint['state'],
    reason_codes: string[] = [],
    counts: Record<string, number> = {},
): PlanCheckpoint => ({ id, state, reason_codes, counts });

const summary = (
    checkpoints: PlanCheckpoint[],
    overrides: Partial<IterationPlanningReadinessSummary> = {},
): IterationPlanningReadinessSummary => ({
    iteration_id: 1, team_member_count: 0, team_capacity_hours: 0, team_members_no_capacity: 0,
    task_count: 0, tasks_without_assignee: 0, tasks_without_effort: 0, has_schedule: false, risk_count: 0,
    checkpoints, checkpoints_done: checkpoints.filter(item => item.state === 'done').length, checkpoints_total: 6,
    ...overrides,
});

// The server's response for each fixture, as app/services/plan_checkpoints.py derives it.
const FIXTURES = {
    empty: summary([
        checkpoint('iteration', 'done'),
        checkpoint('team', 'todo', ['no_people']),
        checkpoint('work', 'todo', ['no_tasks']),
        checkpoint('blockers', 'blocked', ['add_work_first']),
        checkpoint('schedule', 'blocked', ['complete_earlier_checkpoints']),
        checkpoint('review', 'blocked', ['build_schedule_first']),
    ]),
    twoOfSix: summary([
        checkpoint('iteration', 'done'),
        checkpoint('team', 'warn', ['people_without_capacity'], { people_without_capacity: 1 }),
        checkpoint('work', 'done', [], { tasks: 4 }),
        checkpoint('blockers', 'warn', ['unassigned_tasks'], { unassigned_tasks: 2 }),
        checkpoint('schedule', 'blocked', ['complete_earlier_checkpoints']),
        checkpoint('review', 'blocked', ['build_schedule_first']),
    ], { team_member_count: 2, team_members_no_capacity: 1, task_count: 4, tasks_without_assignee: 2 }),
    sixOfSix: summary([
        checkpoint('iteration', 'done'),
        checkpoint('team', 'done', [], { people: 2 }),
        checkpoint('work', 'done', [], { tasks: 4 }),
        checkpoint('blockers', 'done'),
        checkpoint('schedule', 'done'),
        checkpoint('review', 'done'),
    ], { team_member_count: 2, team_capacity_hours: 128, task_count: 4, has_schedule: true }),
};

const TITLES = ['Iteration', 'Capacity', 'Work', 'Blockers', 'Schedule', 'Review'] as const;
const IDS = ['iteration', 'team', 'work', 'blockers', 'schedule', 'review'] as const;

const LocationProbe = () => {
    const location = useLocation();
    return <output data-testid="location">{`${location.pathname}${location.search}`}</output>;
};

const section = (id: typeof IDS[number]) => screen.getByTestId(`plan-section-${id}`);
const toggle = (title: string) => screen.getByRole('button', { name: new RegExp(`${title}$`) });
const stateText = (id: typeof IDS[number]) => within(section(id)).getByText((_, element) => (
    element?.classList.contains('pill') ?? false
)).textContent;

const renderPlan = (entry = PLAN_ENTRY) => renderWithProviders(<><PlanPage /><LocationProbe /></>, { initialEntries: [entry] });

beforeEach(() => {
    vi.resetAllMocks();
    useScopeStore.setState({ project: 1, iteration: 1 });
    services.iterations.getAll.mockResolvedValue([ITERATION]);
    services.iterations.getPlanningReadiness.mockResolvedValue(FIXTURES.empty);
    // The browser's own inputs disagree with the server on purpose: the page must show the server's states.
    services.team.getByIteration.mockResolvedValue([]);
    services.team.getProfiles.mockResolvedValue([]);
    services.tasks.getByIteration.mockResolvedValue([]);
    services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [], holidays: [], weekends: [] });
    services.triage.getAll.mockResolvedValue([]);
    services.share.getCurrent.mockResolvedValue(null);
});

afterEach(() => {
    useScopeStore.setState({ project: null, iteration: null });
});

describe('Plan is one page of six checkpoints', () => {
    it('shows the calendar coverage reason and edit action before calculation', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValue(summary([
            checkpoint('iteration', 'warn', ['calendar_outside_year']),
            checkpoint('team', 'done'), checkpoint('work', 'done'), checkpoint('blockers', 'done'),
            checkpoint('schedule', 'blocked', ['complete_earlier_checkpoints']),
            checkpoint('review', 'blocked', ['build_schedule_first']),
        ]));
        renderPlan();
        expect(await screen.findByText(/The calendar Working calendar does not cover the iteration dates/)).toBeVisible();
        expect(screen.getByRole('link', { name: /Create a calendar in Settings/ })).toHaveAttribute('href', '/settings?tab=work_calendar&create=1&year=2026');
        expect(within(section('iteration')).getByRole('button', { name: 'Edit iteration' })).toBeVisible();
        expect(stateText('schedule')).toMatch(/Waiting/);
    });

    it('lists the six checkpoints once, in order, with the first incomplete one open and no launcher content', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValue(FIXTURES.twoOfSix);
        const { container } = renderPlan();

        const list = await screen.findByRole('list', { name: 'Checkpoints' });
        expect(within(list).getAllByRole('heading', { level: 2 }).map(heading => heading.textContent?.replace(/^Checkpoint \d+: /, '')))
            .toEqual([...TITLES]);
        expect(screen.getByRole('heading', { level: 1, name: 'Plan' })).toBeVisible();
        expect(screen.getByText('August plan')).toBeVisible();
        expect(screen.getByText('2 of 6')).toBeVisible();

        // Capacity is the first checkpoint that is not done.
        expect(toggle('Capacity')).toHaveAttribute('aria-expanded', 'true');
        for (const title of TITLES.filter(item => item !== 'Capacity')) {
            expect(toggle(title)).toHaveAttribute('aria-expanded', 'false');
        }
        expect(section('team').querySelector('.plan-section-body')).toBeVisible();

        for (const gone of ['Planning checkpoints', 'Direct planning tools', 'Recommended', 'Plan readiness']) {
            expect(screen.queryByText(new RegExp(gone))).not.toBeInTheDocument();
        }
        expect(screen.queryByRole('heading', { name: 'Needs attention' })).not.toBeInTheDocument();
        expect(planPageSource).not.toMatch(/plan-hub|STEP_DEFS|directTools|attentionJobs/);
        expectPageChrome(container, { status: 'migrated' });
    });

    it('names the checkpoint a waiting one waits for, offers no action there, and uses no red or amber', async () => {
        const { user } = renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        // Blockers waits for Work, Schedule for the first earlier incomplete one, Review for Schedule.
        expect(stateText('blockers')).toBe('Waiting on checkpoint 3');
        expect(stateText('schedule')).toBe('Waiting on checkpoint 2');
        expect(stateText('review')).toBe('Waiting on checkpoint 5');
        expect(within(section('blockers')).getByText('Starts when Work is done.')).toBeVisible();

        await user.click(toggle('Blockers'));
        const blockers = section('blockers');
        const body = blockers.querySelector<HTMLElement>('.plan-section-body')!;
        expect(body).toHaveTextContent('This checkpoint waits for checkpoint 3, Work.');
        expect(within(body).queryAllByRole('link')).toEqual([]);
        expect(within(body).queryAllByRole('button')).toEqual([]);
        // The only control in a waiting section is its own expand toggle.
        expect(within(blockers).getAllByRole('button')).toEqual([toggle('Blockers')]);

        for (const id of ['blockers', 'schedule', 'review'] as const) {
            const waiting = section(id);
            const marked = [waiting, ...Array.from(waiting.querySelectorAll('*'))];
            expect(marked.filter(element => /\b(warn|blocked|danger|exception|error)\b/.test(element.getAttribute('class') ?? '')))
                .toEqual([]);
            expect(waiting.querySelector('.pill')).toHaveClass('opt');
        }
    });

    it('opens /plan/master?step=team as /plan with the Capacity section open', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValue(FIXTURES.sixOfSix);
        renderWithProviders(<>
            <Routes>
                <Route path="/plan" element={<PlanPage />} />
                <Route path="/plan/master" element={<LegacyRedirect><p>Old checkpoint page</p></LegacyRedirect>} />
            </Routes>
            <LocationProbe />
        </>, { initialEntries: ['/plan/master?step=team&project=1&iteration=1'] });

        await screen.findByRole('list', { name: 'Checkpoints' });
        expect(screen.queryByText('Old checkpoint page')).not.toBeInTheDocument();
        expect(screen.getByTestId('location')).toHaveTextContent(/^\/plan\?step=team&project=1&iteration=1$/);
        expect(toggle('Capacity')).toHaveAttribute('aria-expanded', 'true');
        expect(TITLES.filter(title => toggle(title).getAttribute('aria-expanded') === 'true')).toEqual(['Capacity']);
    });

    it.each([
        ['an empty iteration', FIXTURES.empty, '1 of 6',
            ['Done', 'Next', 'Next', 'Waiting on checkpoint 3', 'Waiting on checkpoint 2', 'Waiting on checkpoint 5'], 'Capacity'],
        ['2 of 6', FIXTURES.twoOfSix, '2 of 6',
            ['Done', 'Needs attention', 'Done', 'Needs attention', 'Waiting on checkpoint 2', 'Waiting on checkpoint 5'], 'Capacity'],
        ['6 of 6', FIXTURES.sixOfSix, '6 of 6',
            ['Done', 'Done', 'Done', 'Done', 'Done', 'Done'], 'Review'],
    ])('shows the states of the planning-readiness response for %s', async (_name, response, progress, labels, openTitle) => {
        services.iterations.getPlanningReadiness.mockResolvedValue(response);
        renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        expect(services.iterations.getPlanningReadiness).toHaveBeenCalledWith(1);
        expect(IDS.map(id => section(id).getAttribute('data-state'))).toEqual(response.checkpoints!.map(item => item.state));
        expect(IDS.map(stateText)).toEqual(labels);
        expect(screen.getByText(progress)).toBeVisible();
        expect(TITLES.filter(title => toggle(title).getAttribute('aria-expanded') === 'true')).toEqual([openTitle]);
    });

    it('keeps the at-risk signals in the Review section with a link to the filtered tasks', async () => {
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask({ is_delayed: true })], holidays: [], weekends: [] });
        services.iterations.getPlanningReadiness.mockResolvedValue(summary(
            FIXTURES.sixOfSix.checkpoints!.map(item => (item.id === 'review'
                ? checkpoint('review', 'warn', ['risks_to_acknowledge'], { risks: 1 })
                : item)),
            { team_member_count: 2, task_count: 4, has_schedule: true, risk_count: 1 },
        ));
        renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        const review = section('review');
        expect(within(review).getByText('Needs attention')).toBeVisible();
        expect(within(review).getAllByText('1 planning exception to review')[0]).toBeVisible();
        expect(within(review).getByText('At-risk signals')).toBeVisible();
        expect(await within(review).findByRole('link', { name: 'At-risk signals: 1' }))
            .toHaveAttribute('href', '/tasks?planningIssue=at-risk&fromPlanStep=review&project=1&iteration=1');
    });

    it('names the reason beside each at-risk task in Review', async () => {
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [
            scheduledTask({ is_delayed: true }),
            scheduledTask({ id: 12, title: 'Ship notes', is_overdue: true, is_outside_constraints: true }),
        ], holidays: [], weekends: [] });
        services.iterations.getPlanningReadiness.mockResolvedValue(summary(
            FIXTURES.sixOfSix.checkpoints!.map(item => (item.id === 'review'
                ? checkpoint('review', 'warn', ['risks_to_acknowledge'], { risks: 2 })
                : item)),
            { team_member_count: 2, task_count: 4, has_schedule: true, risk_count: 2 },
        ));
        renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        const list = await within(section('review')).findByRole('region', { name: 'Tasks at risk' });
        const first = within(list).getByRole('link', { name: 'Prepare release' }).closest('li')!;
        expect(first).toHaveTextContent('Not started by its planned start');
        const second = within(list).getByRole('link', { name: 'Ship notes' }).closest('li')!;
        expect(second).toHaveTextContent('Past its end date; Outside its date limits');
        // A task link opens the Tasks list filtered to at-risk work, where the same reasons are shown.
        const href = new URL(within(second).getByRole('link', { name: 'Ship notes' }).getAttribute('href')!, 'http://localhost');
        expect(href.pathname).toBe('/tasks');
        expect(href.searchParams.get('planningIssue')).toBe('at-risk');
        expect(href.searchParams.get('task')).toBe('12');
        expect(href.searchParams.get('fromPlanStep')).toBe('review');
    });

    it('names a missed planned start in Review when the server flags a task whose current start is still ahead', async () => {
        const ahead = new Date(Date.now() + 7 * 86_400_000).toISOString().slice(0, 10);
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [
            scheduledTask({ is_delayed: true, start_date: ahead, end_date: ahead }),
        ], holidays: [], weekends: [] });
        services.iterations.getPlanningReadiness.mockResolvedValue(summary(
            FIXTURES.sixOfSix.checkpoints!.map(item => (item.id === 'review'
                ? checkpoint('review', 'warn', ['risks_to_acknowledge'], { risks: 1 })
                : item)),
            { team_member_count: 2, task_count: 4, has_schedule: true, risk_count: 1 },
        ));
        renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        const list = await within(section('review')).findByRole('region', { name: 'Tasks at risk' });
        const row = within(list).getByRole('link', { name: 'Prepare release' }).closest('li')!;
        expect(row).toHaveTextContent('Not started by its planned start');
        expect(row).not.toHaveTextContent(/before today/i);
    });

    it('re-reads readiness on return and opens the next checkpoint once the returned one is done', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValueOnce(FIXTURES.empty).mockResolvedValue(FIXTURES.twoOfSix);
        renderPlan('/plan?step=work&returned=1&project=1&iteration=1');

        await waitFor(() => expect(services.iterations.getPlanningReadiness).toHaveBeenCalledTimes(2));
        await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent(/^\/plan\?project=1&iteration=1$/));
        expect(stateText('work')).toBe('Done');
        expect(toggle('Capacity')).toHaveAttribute('aria-expanded', 'true');
        expect(toggle('Work')).toHaveAttribute('aria-expanded', 'false');
    });

    it('opens one section at a time and keeps it in the link', async () => {
        const { user } = renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });

        await user.click(toggle('Iteration'));
        expect(toggle('Iteration')).toHaveAttribute('aria-expanded', 'true');
        expect(toggle('Capacity')).toHaveAttribute('aria-expanded', 'false');
        expect(screen.getByTestId('location')).toHaveTextContent('step=iteration');
        // Iterations are managed in place: no link leaves the page for them.
        expect(within(section('iteration')).queryByRole('link', { name: /Open iterations/ })).not.toBeInTheDocument();
        expect(within(section('iteration')).getByRole('button', { name: 'Edit iteration' })).toBeVisible();
        expect(within(section('iteration')).getByRole('button', { name: 'New iteration' })).toBeVisible();
        expect(within(section('iteration')).getByRole('button', { name: 'All iterations' })).toBeVisible();
    });

    it('starts another iteration from its first incomplete checkpoint after a section was opened by hand', async () => {
        const next = { ...ITERATION, id: 2, name: 'September plan', start_date: '2026-09-07', end_date: '2026-09-18' };
        services.iterations.getAll.mockResolvedValue([ITERATION, next]);
        services.iterations.getPlanningReadiness.mockImplementation(async (id: number) => (id === 2 ? FIXTURES.empty : FIXTURES.sixOfSix));
        // The scope bar's own command, so the section opened by hand stays in the link while the iteration changes.
        const ScopeNext = () => {
            const { setIteration } = useSetWorkScope();
            return <button type="button" onClick={() => setIteration(2)}>Scope the next iteration</button>;
        };
        const { user } = renderWithProviders(<><PlanPage /><ScopeNext /><LocationProbe /></>, { initialEntries: [PLAN_ENTRY] });
        await screen.findByRole('list', { name: 'Checkpoints' });
        await waitFor(() => expect(stateText('review')).toBe('Done'));

        await user.click(toggle('Iteration'));
        expect(toggle('Iteration')).toHaveAttribute('aria-expanded', 'true');
        expect(screen.getByTestId('location')).toHaveTextContent('step=iteration');
        // A new iteration comes into scope: its own first incomplete checkpoint opens, and the
        // section chosen for the previous iteration leaves the link.
        await user.click(screen.getByRole('button', { name: 'Scope the next iteration' }));
        await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent(/^\/plan\?project=1&iteration=2$/));
        await waitFor(() => expect(toggle('Capacity')).toHaveAttribute('aria-expanded', 'true'));
        expect(toggle('Iteration')).toHaveAttribute('aria-expanded', 'false');
    });

    it('keeps the section a link names together with another iteration', async () => {
        const next = { ...ITERATION, id: 2, name: 'September plan', start_date: '2026-09-07', end_date: '2026-09-18' };
        services.iterations.getAll.mockResolvedValue([ITERATION, next]);
        services.iterations.getPlanningReadiness.mockImplementation(async (id: number) => (id === 2 ? FIXTURES.empty : FIXTURES.sixOfSix));
        const OpenNext = () => {
            const navigate = useNavigate();
            return <button type="button" onClick={() => navigate('/plan?step=work&project=1&iteration=2')}>Open the next work</button>;
        };
        const { user } = renderWithProviders(<><PlanPage /><OpenNext /><LocationProbe /></>, { initialEntries: [PLAN_ENTRY] });
        await screen.findByRole('list', { name: 'Checkpoints' });
        await user.click(toggle('Iteration'));

        await user.click(screen.getByRole('button', { name: 'Open the next work' }));
        await waitFor(() => expect(toggle('Work')).toHaveAttribute('aria-expanded', 'true'));
        expect(screen.getByTestId('location')).toHaveTextContent('step=work');
    });

    it('opens the All iterations drawer over the checkpoints when the link asks for it', async () => {
        renderPlan('/plan?panel=iterations&project=1&iteration=1');
        expect(await screen.findByRole('dialog', { name: 'All iterations' })).toBeVisible();
        expect(await screen.findByRole('list', { name: 'Checkpoints' })).toBeInTheDocument();
    });

    it('says the checkpoints are unavailable when the readiness response fails, and retries', async () => {
        services.iterations.getPlanningReadiness.mockRejectedValueOnce(new Error('offline')).mockResolvedValue(FIXTURES.empty);
        const { user } = renderPlan();

        expect(await screen.findByRole('heading', { name: 'Checkpoint states are unavailable' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: /Retry/ }));
        expect(await screen.findByRole('list', { name: 'Checkpoints' })).toBeVisible();
    });

    it('has English and Russian copy for the page', async () => {
        await changeAppLanguage('ru');
        try {
            renderPlan();
            expect(await screen.findByRole('list', { name: 'Контрольные точки' })).toBeVisible();
            expect(screen.getByText('1 из 6')).toBeVisible();
            expect(stateText('blockers')).toBe('Ждёт контрольную точку 3');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it.each([
        ['en', '1 agent row without a dispatchable agent', 'Agent rows no agent can be dispatched for · 1',
            'Builder row · Claude builder', 'No agent is connected to this profile · 2 open tasks', 'Connect an agent in Team'],
        ['ru', '1 строка агента без агента для запуска', 'Строки агентов, для которых нельзя запустить агента · 1',
            'Builder row · Claude builder', 'К профилю не подключён агент · 2 открытые задачи', 'Подключить агента в разделе «Команда»'],
    ])('names agent rows no agent can be dispatched for on Capacity in %s, with the next action', async (
        language, result, title, row, reason, action,
    ) => {
        services.iterations.getPlanningReadiness.mockResolvedValue(summary([
            checkpoint('iteration', 'done'),
            checkpoint('team', 'warn', ['agent_rows_not_dispatchable'], { agent_rows_not_dispatchable: 1 }),
            checkpoint('work', 'done', [], { tasks: 2 }),
            checkpoint('blockers', 'done'),
            checkpoint('schedule', 'todo', ['schedule_not_built']),
            checkpoint('review', 'blocked', ['build_schedule_first']),
        ], {
            team_member_count: 1, team_agent_count: 1, task_count: 2, agent_rows_undispatchable: 1,
            undispatchable_agent_rows: [{ team_member_id: 5, row_name: 'Builder row', profile_id: 8,
                profile_name: 'Claude builder', reason: 'no_agent', open_task_count: 2 }],
        }));
        await changeAppLanguage(language);
        try {
            renderPlan();
            await screen.findByRole('list', { name: language === 'ru' ? 'Контрольные точки' : 'Checkpoints' });
            const capacity = section('team');
            expect(capacity).toHaveTextContent(result);
            expect(within(capacity).getByRole('heading', { level: 3, name: title })).toBeVisible();
            expect(within(capacity).getByText(row)).toBeVisible();
            expect(within(capacity).getByText(reason)).toBeVisible();
            expect(within(capacity).getByRole('link', { name: action })).toHaveAttribute('href', expect.stringMatching(/^\/team\?tab=connect/));
            // Reported, not enforced: the schedule is the next step, not waiting on Capacity.
            expect(stateText('schedule')).not.toMatch(/Waiting|Ждёт/);
        } finally {
            await changeAppLanguage('en');
        }
    });
});

const profile = (id: number, kind: 'human' | 'agent'): TeamMemberProfile => ({
    id, display_name: kind === 'human' ? `Person ${id}` : `Agent ${id}`, profile_kind: kind,
    automation_enabled: false, assignment_modes: [], skills: [], created_at: '', updated_at: '',
});
const capacityRow = (id: number, kind: 'human' | 'agent'): TeamMember => ({
    id, iteration_id: 1, profile_id: id, name: profile(id, kind).display_name, position: 'Developer',
    availability_percent: 100, professionalism_coefficient: 1, operational_utilization: kind === 'agent' ? 0 : 20,
    profile: profile(id, kind), vacations: [],
});
const capacityReady = (rows: TeamMember[], hours: number) => summary([
    checkpoint('iteration', 'done'), checkpoint('team', 'done', [], { people: rows.length }),
    ...FIXTURES.empty.checkpoints!.slice(2),
], { team_member_count: rows.length, team_agent_count: rows.filter(row => row.profile?.profile_kind === 'agent').length, team_capacity_hours: hours });

// Stateful service doubles return new server responses after writes; checkpoint states are never derived by the page.
const capacityWorkspace = (initial: TeamMember[] = []) => {
    const rows = [...initial];
    const profiles = [profile(1, 'human'), profile(2, 'agent'), profile(3, 'human')];
    let revision = 1;
    services.team.getProfiles.mockResolvedValue(profiles);
    services.projects.getById.mockResolvedValue({ id: 1, effective_team_id: 7, team_revision: 'reviewed' });
    services.operating.list.mockResolvedValue([{ id: 7, name: 'Plan operating team' }]);
    services.operating.roster.mockResolvedValue({
        required: true, roster_complete: true, items: profiles.map(row => ({
            id: row.profile_kind === 'agent' ? row.id + 100 : row.id, profile_id: row.id,
            kind: row.profile_kind === 'agent' ? 'agent' : 'person', display_name: row.display_name, available: true,
        })),
    });
    services.team.getByIteration.mockImplementation(async () => [...rows]);
    services.team.getWorkload.mockImplementation(async (id: number) => ({
        team_member_id: id, capacity_hours: rows.find(row => row.id === id)?.vacations.length ? 57.6 : 64,
    }));
    services.iterations.getPlanningReadiness.mockImplementation(async () => rows.length
        ? capacityReady(rows, rows.reduce((hours, row) => hours + (row.vacations.length ? 57.6 : 64), 0))
        : FIXTURES.empty);
    planning.readInitial.mockImplementation(async (_kind: string, id: number, creating: boolean) => ({
        resource: creating ? { id } : rows.find(row => row.id === id), expected_revisions: { 1: revision++ },
    }));
    services.team.create.mockImplementation(async (_id: number, data: TeamMemberCreate) => {
        const row: TeamMember = { ...data, id: rows.length + 1, iteration_id: 1, vacations: [], profile: profiles.find(profile => profile.id === data.profile_id) };
        rows.push(row);
        return row;
    });
    services.team.addVacation.mockImplementation(async (id: number, dates: { start_date: string; end_date: string }) => {
        const vacation = { id: 8, ...dates };
        const index = rows.findIndex(row => row.id === id);
        rows[index] = { ...rows[index], vacations: [...rows[index].vacations, vacation] };
        return vacation;
    });
    return rows;
};

describe('capacity inside Plan', () => {
    it('adds three people and agents to an empty iteration in one action and shows the server Done checkpoint', async () => {
        capacityWorkspace();
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Add capacity' }));
        await user.click(await screen.findByRole('checkbox', { name: /Person 1/ }));
        await user.click(screen.getByRole('checkbox', { name: /Agent 2/ }));
        await user.click(screen.getByRole('checkbox', { name: /Person 3/ }));
        await user.click(screen.getByRole('button', { name: 'Add selected' }));
        await waitFor(() => expect(stateText('team')).toBe('Done'));
        expect(services.team.create).toHaveBeenCalledTimes(3);
        expect(services.team.create.mock.calls.map(call => call[1].operational_utilization)).toEqual([20, 0, 20]);
        expect(services.team.create.mock.calls.map(call => call[2])).toEqual([{ 1: 1 }, { 1: 2 }, { 1: 3 }]);
        expect(toggle('Work')).toHaveAttribute('aria-expanded', 'true');
        await user.click(toggle('Capacity'));
        expect(within(await screen.findByRole('table')).getAllByRole('row')).toHaveLength(4);
        expect(screen.getByTestId('location')).toHaveTextContent('/plan?project=1&iteration=1');
        const profiles = within(section('team')).getAllByRole('link');
        expect(profiles.map(link => link.getAttribute('href'))).toEqual([1, 2, 3].map(id =>
            `/team?project=1&iteration=1&fromPlanStep=team&profileId=${id}`));
    });

    it('copies every previous iteration row with its availability and skips existing members on repeat', async () => {
        const rows = capacityWorkspace();
        const previous = { ...ITERATION, id: 2, start_date: '2026-07-20', end_date: '2026-07-31' };
        services.iterations.getAll.mockResolvedValue([ITERATION, previous,
            { ...previous, id: 99, project_id: 8, end_date: '2026-08-01' },
            { ...previous, id: 98, end_date: '2026-09-01' }]);
        const source = [capacityRow(1, 'human'), capacityRow(2, 'agent'), capacityRow(3, 'human')]
            .map((row, index) => ({ ...row, availability_percent: [75, 50, 90][index], operational_utilization: index === 1 ? 5 : 20, professionalism_coefficient: 1.2 }));
        services.team.getByIteration.mockImplementation(async (id: number) => id === 2 ? source : [...rows]);
        const { user } = renderPlan('/plan?step=team&project=1&iteration=1');
        await user.click(await screen.findByRole('button', { name: 'Copy from previous iteration' }));
        await waitFor(() => expect(services.team.create).toHaveBeenCalledTimes(3));
        await screen.findByText('Previous capacity copied. Existing members were kept.');
        for (const [index, row] of source.entries()) {
            expect(services.team.create.mock.calls[index][1]).toEqual(expect.objectContaining({
                availability_percent: row.availability_percent, operational_utilization: row.operational_utilization,
                professionalism_coefficient: row.professionalism_coefficient, profile_id: row.profile_id,
            }));
        }
        await user.click(screen.getByRole('button', { name: 'Copy from previous iteration' }));
        await waitFor(() => expect(screen.getByRole('button', { name: 'Copy from previous iteration' })).toBeEnabled());
        expect(services.team.create).toHaveBeenCalledTimes(3);
        expect(services.team.getByIteration).not.toHaveBeenCalledWith(99);
        expect(services.team.getByIteration).not.toHaveBeenCalledWith(98);
        expect(stateText('team')).toBe('Done');
    });

    it('pauses copy when a previous row lacks an existing actor', async () => {
        capacityWorkspace();
        const previous = { ...ITERATION, id: 2, start_date: '2026-07-20', end_date: '2026-07-31' };
        services.iterations.getAll.mockResolvedValue([ITERATION, previous]);
        services.team.getByIteration.mockImplementation(async (id: number) => id === 2
            ? [capacityRow(1, 'human'), { ...capacityRow(3, 'human'), profile_id: null, profile: null }] : []);
        const { user } = renderPlan('/plan?step=team&project=1&iteration=1');
        await user.click(await screen.findByRole('button', { name: 'Copy from previous iteration' }));
        expect(await screen.findByText('Match Person 3 to an existing actor before copying capacity.')).toBeVisible();
        expect(services.team.create).not.toHaveBeenCalled();
    });

    it('adds time off in Plan and refreshes the member row and its hours', async () => {
        capacityWorkspace([capacityRow(1, 'human')]);
        const { user } = renderPlan('/plan?step=team&project=1&iteration=1');
        const table = await screen.findByRole('table');
        expect(await within(table).findByText('64 h')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Actions for Person 1' }));
        await user.click(screen.getByRole('menuitem', { name: 'Time off' }));
        const dialog = await screen.findByRole('dialog');
        await user.type(await within(dialog).findByLabelText('Start date'), '2026-08-05');
        await user.type(within(dialog).getByLabelText('End date'), '2026-08-05');
        await user.click(within(dialog).getByRole('button', { name: 'Add vacation' }));
        expect(await within(table).findByText('57.6 h')).toBeInTheDocument();
        expect(within(table).getByText('Aug 5, 2026 – Aug 5, 2026')).toBeInTheDocument();
        expect(services.team.addVacation).toHaveBeenCalledWith(1, { start_date: '2026-08-05', end_date: '2026-08-05' }, { 1: 1 });
        expect(await screen.findByText('1 person, 0 agents, 57.6 h')).toBeInTheDocument();
    });

    it('reports people and agents separately with the total hours from the server', async () => {
        capacityWorkspace([capacityRow(1, 'human'), capacityRow(2, 'human'), capacityRow(3, 'agent'), capacityRow(4, 'agent'), capacityRow(5, 'agent')]);
        services.iterations.getPlanningReadiness.mockResolvedValue(capacityReady([
            capacityRow(1, 'human'), capacityRow(2, 'human'), capacityRow(3, 'agent'), capacityRow(4, 'agent'), capacityRow(5, 'agent'),
        ], 412));
        renderPlan();
        expect(await screen.findByText('2 people, 3 agents, 412 h')).toBeVisible();
    });
});

// The supplier reading the plan and an agent row carry: taken ten minutes before it is served, valid for an hour more.
const supplierReading = (): QuotaObservation => ({
    state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured',
    observed_at: new Date(Date.now() - 10 * 60_000).toISOString(), age_seconds: 600,
    expires_at: new Date(Date.now() + 60 * 60_000).toISOString(), resets_at: new Date(Date.now() + 3 * 86_400_000).toISOString(),
    window_key: 'weekly', revision: 3, next_action: 'none',
});
const plannedQuota = (observation: QuotaObservation, rowIds: number[]): QuotaUtilization => ({
    account_id: 3, account_key: 'sub', account_name: 'Team subscription', account_kind: 'subscription', quota_unit: 'percent',
    currency: null, catalog_entry_id: 11, catalog_key: 'code.suite', team_member_ids: rowIds, status: 'available', reason: null,
    target_percent: '100', target_source: 'default', target_revision: null, utilization_percent: '80', binding_window: 'weekly',
    capacity_hours: '20', available_hours: '16', planned_hours: '8', unknown_effort_task_count: 0, pace_hours: '40', limited_by: 'quota',
    observation,
});
const modelReading = async () => within(await screen.findByTestId('plan-section-team')).findByRole('group', { name: 'Supplier quota reading: Team subscription · code.suite' });

describe('supplier readings inside Plan', () => {
    afterEach(() => vi.useRealTimers());

    it('counts a reading’s age from the answer that brought the plan, also after the iteration is closed', async () => {
        vi.useFakeTimers({ shouldAdvanceTime: true });
        const closure = { revision: 1, can_manage: true, blocking_tasks: {}, closed_on: null, released_hours: null };
        services.iterations.getPlanningReadiness.mockResolvedValueOnce({ ...capacityReady([capacityRow(1, 'human')], 64),
            closure, quota_utilization: [plannedQuota(supplierReading(), [])] })
            // No later answer arrives, so the age can only be counted from the first one.
            .mockImplementation(() => new Promise(() => undefined));
        services.iterations.close.mockResolvedValue({ ...closure, revision: 2, closed_on: '2026-08-05', released_hours: 0 });
        const { user } = renderPlan('/plan?step=team&project=1&iteration=1');
        expect(await modelReading()).toHaveTextContent('Reading current');
        expect(await modelReading()).toHaveTextContent('10 minutes ago');
        await act(async () => { await vi.advanceTimersByTimeAsync(30 * 60_000); });
        expect(await modelReading()).toHaveTextContent('40 minutes ago');

        await user.click(toggle('Iteration'));
        await user.click(await screen.findByRole('button', { name: 'Close iteration' }));
        await waitFor(() => expect(screen.queryByRole('button', { name: 'Close iteration' })).not.toBeInTheDocument());
        await user.click(toggle('Capacity'));
        expect(await modelReading()).toHaveTextContent('40 minutes ago');
    });

    it('reads the agent rows again on Refresh', async () => {
        const rows = [capacityRow(2, 'agent')];
        const observation = supplierReading();
        services.team.getByIteration.mockResolvedValue(rows);
        services.team.getWorkload.mockResolvedValue({ team_member_id: 2, capacity_hours: 64 });
        services.iterations.getPlanningReadiness.mockResolvedValue({ ...capacityReady(rows, 64),
            quota_utilization: [plannedQuota(observation, [2])] });
        services.team.getProfileCapacity.mockResolvedValue({ calendar_year: 2026, days: [], capacity_basis: 'supplier_quota',
            supplier_quota: { actor_id: 12, account_id: 3, catalog_key: 'code.suite', observation } });
        const { user } = renderPlan('/plan?step=team&project=1&iteration=1');
        await screen.findByRole('group', { name: 'Supplier quota reading: Agent 2 · code.suite' });
        expect(services.team.getProfileCapacity).toHaveBeenCalledTimes(1);
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        await screen.findByText('Planning data updated.');
        expect(services.team.getProfileCapacity).toHaveBeenCalledTimes(2);
    });
});

const plannedTask = (id: number, overrides: Partial<Task> = {}): Task => ({
    id, title: `Work item ${id}`, iteration_id: 1, project_id: 1, status: 'planned', version: 1,
    effort_hours: 2, effort_days: 0.25, nominal_day_hours: 8, tags: ['cap:code'], assignee: null,
    is_composite: false, is_deferred: false, children: [], ...overrides,
} as Task);

const workWorkspace = (initial: Task[]) => {
    const tasks = [...initial];
    let revision = 7;
    const rows = [capacityRow(1, 'human'), capacityRow(2, 'agent')];
    services.iterations.getById.mockImplementation(async () => ({ ...ITERATION, revision }));
    services.team.getByIteration.mockResolvedValue(rows);
    services.labels.getLabels.mockResolvedValue([{ slug: 'cap:code', name: 'Code' }, { slug: 'cap:test', name: 'Test' }]);
    services.tasks.getByIteration.mockImplementation(async () => [...tasks]);
    services.tasks.getAssigneeRecommendations.mockImplementation(async (id: number) => [{ team_member_id: tasks.find(task => task.id === id)?.tags.includes('cap:test') ? 2 : 1, score: 90 }]);
    services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 20 : 8, capacity_hours: 60 }));
    services.iterations.getPlanningReadiness.mockImplementation(async () => {
        const eligible = tasks.filter(task => task.status === 'planned' && !task.is_composite && !task.is_deferred && !task.children?.length);
        const unassigned = eligible.filter(task => !task.assignee && !task.agent_working).length;
        const effort = eligible.filter(task => !task.effort_days).length;
        return summary([
            checkpoint('iteration', 'done'), checkpoint('team', 'done'), checkpoint('work', 'done', [], { tasks: tasks.length }),
            checkpoint('blockers', unassigned || effort ? 'warn' : 'done', [], { unassigned_tasks: unassigned, tasks_without_effort: effort }),
            checkpoint('schedule', 'todo'), checkpoint('review', 'blocked'),
        ], { task_count: tasks.length, tasks_without_assignee: unassigned, tasks_without_effort: effort });
    });
    services.tasks.runBulkOperation.mockImplementation(async (request: TaskBulkOperationRequest) => {
        expect(request.expected_revisions).toEqual({ 1: revision });
        const before = revision;
        if (!request.dry_run) revision++;
        const results = request.task_ids.map(id => {
            const index = tasks.findIndex(task => task.id === id);
            expect(request.expected_versions?.[id]).toBe(tasks[index].version);
            if (!request.dry_run) tasks[index] = { ...tasks[index], assignee: rows.find(row => row.id === request.payload?.assignee_id), version: tasks[index].version + 1, iteration_revision: revision };
            return { task_id: id, outcome: request.dry_run ? 'would_update' : 'updated', warnings: [], changes: {}, task: request.dry_run ? null : tasks[index] };
        });
        return { requested_count: request.task_ids.length, succeeded_count: request.task_ids.length, failed_count: 0, dry_run: request.dry_run,
            task_versions: request.expected_versions, input_revisions: { 1: before }, results };
    });
    services.tasks.update.mockImplementation(async (id: number, update: Partial<Task>) => {
        const index = tasks.findIndex(task => task.id === id);
        tasks[index] = { ...tasks[index], effort_hours: update.effort_hours!, effort_days: update.effort_hours! / 8, version: tasks[index].version + 1 };
        revision++;
        return tasks[index];
    });
    return tasks;
};
const BLOCKERS_ENTRY = '/plan?step=blockers&project=1&iteration=1';

describe('work and blockers inside Plan', () => {
    it('assigns all 48 unassigned tasks from Plan in one preview and apply', async () => {
        const tasks = workWorkspace(Array.from({ length: 48 }, (_, index) => plannedTask(index + 1, { tags: [index < 24 ? 'cap:code' : 'cap:test'] })));
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        expect(screen.getByLabelText('Assignee for Code')).toHaveValue('1');
        expect(screen.getByLabelText('Assignee for Test')).toHaveValue('2');
        await user.click(preview);
        await user.click(await screen.findByRole('button', { name: 'Assign 48 tasks' }));
        await screen.findByText('48 tasks assigned.');
        expect(tasks.every(task => task.assignee)).toBe(true);
        expect(new Set(services.tasks.getAssigneeRecommendations.mock.calls.map(call => call[0])).size).toBe(48);
        const requests = services.tasks.runBulkOperation.mock.calls.map(call => call[0] as TaskBulkOperationRequest);
        expect(requests.filter(request => request.dry_run).flatMap(request => request.task_ids)).toHaveLength(48);
        expect(requests.filter(request => !request.dry_run).flatMap(request => request.task_ids)).toEqual(Array.from({ length: 48 }, (_, i) => i + 1));
        expect(requests.filter(request => !request.dry_run).map(request => request.expected_revisions)).toEqual([{ 1: 7 }, { 1: 8 }]);
        await waitFor(() => expect(stateText('blockers')).toBe('Done'));
        expect(screen.getByTestId('location')).toHaveTextContent('/plan?step=blockers&project=1&iteration=1');
    });

    it('lists the tasks that need a new reviewer in the preview and assigns them with the suggested reviewers in one step', async () => {
        const tasks = workWorkspace([plannedTask(1), plannedTask(2)]);
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        const check = (taskId: number, applied: boolean) => ({
            task_id: taskId, assignee_id: 1, assignee_publishers: ['gamma'], assignee_catalog_keys: [], different_publisher_required: true,
            conflict_mode: 'refuse', structured: true, text_routing: false, consistent: applied, applied,
            issues: applied ? [] : [{ code: 'reviewer_shares_assignee_publisher', severity: 'conflict', field: 'reviewer', message: 'Same publisher.' }],
            routing: { schema_version: 1, escalation: [], escalate_after_failed_runs: 2, reviewer: { catalog_key: 'gamma-review', publisher_key: 'gamma' } },
            suggestion: { schema_version: 1, escalation: [], escalate_after_failed_runs: 2, reviewer: { catalog_key: 'alpha-review', publisher_key: 'alpha' } },
            suggested_reviewer: { catalog_key: 'alpha-review', publisher_key: 'alpha' },
        });
        services.tasks.runBulkOperation.mockImplementation(async request => {
            const response = await original(request);
            const resolved = request.payload?.routing_resolution === 'apply_suggestion';
            response.results = response.results.map((result: { task_id: number; outcome: string }) => result.task_id !== 1 ? result
                : resolved ? { ...result, changes: { routing: { old: check(1, false).routing, new: check(1, false).suggestion } }, routing_check: check(1, true) }
                    : { ...result, outcome: 'failed', error: 'The routing conflicts', routing_check: check(1, false) });
            response.failed_count = response.results.filter((result: { outcome: string }) => result.outcome === 'failed').length;
            // Using the suggestion also rewrites the routing of a task that does not conflict.
            if (resolved) response.results = response.results.map((result: { task_id: number }) => result.task_id === 2
                ? { ...result, changes: { routing: { old: check(1, false).routing, new: check(1, false).suggestion } } } : result);
            return response;
        });
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        await user.click(preview);
        const region = await screen.findByRole('region', { name: '2 tasks need a new reviewer' });
        expect(within(region).getByText('Work item 1')).toBeVisible();
        expect(within(region).getByText('Work item 2')).toBeVisible();
        expect(within(region).getAllByText('Reviewer: gamma-review (gamma) → alpha-review (alpha)')).toHaveLength(2);
        expect(screen.queryByRole('button', { name: 'Assign 2 tasks' })).not.toBeInTheDocument();
        expect(services.tasks.runBulkOperation.mock.calls.every(call => call[0].dry_run)).toBe(true);
        await user.click(screen.getByRole('button', { name: 'Assign 2 tasks and use the suggested routing' }));
        await screen.findByText('2 tasks assigned.');
        expect(tasks.every(task => task.assignee)).toBe(true);
        const writes = services.tasks.runBulkOperation.mock.calls.map(call => call[0] as TaskBulkOperationRequest).filter(request => !request.dry_run);
        expect(writes.every(request => request.payload?.routing_resolution === 'apply_suggestion')).toBe(true);
    });

    it('uses planning-readiness counts and lists no finished, active, deferred or composite task', async () => {
        workWorkspace([plannedTask(1, { effort_days: null, effort_hours: null }),
            plannedTask(2, { title: 'Finished work', status: 'resolved', effort_days: null }),
            plannedTask(3, { title: 'Closed work', status: 'closed' }),
            plannedTask(4, { title: 'Active work', status: 'active' }),
            plannedTask(5, { title: 'Deferred work', is_deferred: true }),
            plannedTask(6, { title: 'Composite work', is_composite: true }),
            plannedTask(7, { title: 'Agent held work', agent_working: true }),
        ]);
        services.iterations.getPlanningReadiness.mockResolvedValue(summary([
            checkpoint('iteration', 'done'), checkpoint('team', 'done'), checkpoint('work', 'done', [], { tasks: 99 }),
            checkpoint('blockers', 'warn', [], { unassigned_tasks: 48, tasks_without_effort: 12 }),
            checkpoint('schedule', 'blocked'), checkpoint('review', 'blocked'),
        ], { task_count: 99, tasks_without_assignee: 48, tasks_without_effort: 12 }));
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByRole('heading', { name: 'Needs an assignee · 48' })).toBeVisible();
        expect(screen.getByRole('heading', { name: 'Needs effort · 12' })).toBeVisible();
        await screen.findByLabelText('Assignee for Code');
        for (const title of ['Finished work', 'Closed work', 'Active work', 'Deferred work', 'Composite work', 'Agent held work']) expect(screen.queryByText(title)).not.toBeInTheDocument();
        expect(screen.getAllByRole('link', { name: 'Open in Tasks selection mode' }).every(link => link.getAttribute('href')?.includes('mode=bulk'))).toBe(true);
        await user.click(toggle('Work'));
        expect(await screen.findByText(/99 tasks · .* h total effort/)).toBeVisible();
    });

    it('shows the recommended current load and warns when selecting an overloaded row', async () => {
        workWorkspace([plannedTask(1)]);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 80, capacity_hours: 60 }));
        services.tasks.getAssigneeRecommendations.mockResolvedValue([{ team_member_id: 1, score: 90 }, { team_member_id: 2, score: 20 }]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        expect(screen.getByText('Current load: 0 h of 60 h')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        const first = await screen.findByRole('region', { name: 'Preview assignments' });
        expect(within(first).queryByText('Exceeds capacity')).not.toBeInTheDocument();
        await user.selectOptions(screen.getByLabelText('Assignee for Code'), '2');
        expect(screen.getByText('Current load: 80 h of 60 h')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        const second = await screen.findByRole('region', { name: 'Preview assignments' });
        expect(within(second).getByText('Exceeds capacity')).toBeVisible();
    });

    it('previews hours per row and marks the row that exceeds capacity before applying', async () => {
        workWorkspace(Array.from({ length: 48 }, (_, i) => plannedTask(i + 1, { tags: [i < 24 ? 'cap:code' : 'cap:test'] })));
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        await user.click(preview);
        const region = await screen.findByRole('region', { name: 'Preview assignments' });
        const rows = within(region).getAllByRole('row');
        expect(rows[1]).toHaveTextContent('Person 120 h48 h68 hExceeds capacity60 h');
        expect(rows[2]).toHaveTextContent('Agent 28 h48 h56 h60 h');
        expect(within(rows[2]).queryByText('Exceeds capacity')).not.toBeInTheDocument();
        expect(services.tasks.runBulkOperation.mock.calls.every(call => call[0].dry_run)).toBe(true);
        await user.selectOptions(screen.getByLabelText('Assignee for Code'), '2');
        expect(screen.queryByRole('region', { name: 'Preview assignments' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Assign 48 tasks' })).not.toBeInTheDocument();
    });

    it('saves effort as hours with a day hint and refreshes the server count', async () => {
        workWorkspace([plannedTask(1, { effort_days: null, effort_hours: null })]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        await user.type(await screen.findByRole('spinbutton', { name: /Work item 1.*Effort \(hours\)/ }), '12');
        expect(screen.getByText('1.5 days at 8 h/day')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(services.tasks.update).toHaveBeenCalledWith(1, { effort_hours: 12, expected_version: 1, expected_revision: 7 }));
        expect(await screen.findByRole('heading', { name: 'Needs effort · 0' })).toBeVisible();
    });

    it.each([
        { language: 'en', hints: ['1 day at 8 h/day', '2 days at 8 h/day', '5 days at 8 h/day'] },
        { language: 'ru', hints: ['1 день при 8 ч/день', '2 дня при 8 ч/день', '5 дней при 8 ч/день'] },
    ])('pluralizes the inline effort hint for 1, 2 and 5 days in $language', async ({ language, hints }) => {
        await changeAppLanguage(language);
        try {
            workWorkspace([plannedTask(1, { effort_days: null, effort_hours: null })]);
            const { user } = renderPlan(BLOCKERS_ENTRY);
            const input = await screen.findByRole('spinbutton', { name: /Work item 1/ });
            for (const [index, hours] of [8, 16, 40].entries()) {
                await user.clear(input);
                await user.type(input, String(hours));
                expect(screen.getByText(hints[index])).toBeVisible();
            }
        } finally {
            await changeAppLanguage('en');
        }
    });

    it.each([
        // A day of 7.5 h: the fraction and the day length both take the comma.
        { day: 7.5, typed: '8', hint: '1,07 дня при 7,5 ч/день' },
        // Two hours are the quarter day the saved task will show.
        { day: 8, typed: '2', hint: '0,25 дня при 8 ч/день' },
        // 1.00375 days is written as 1, so the word agrees with 1.
        { day: 8, typed: '8.03', hint: '1 день при 8 ч/день' },
        { day: 8, typed: '0.02', hint: '<0,01 дня при 8 ч/день' },
    ])('writes the inline effort hint $hint in Russian and saves the typed hours', async ({ day, typed, hint }) => {
        await changeAppLanguage('ru');
        try {
            workWorkspace([plannedTask(1, { effort_days: null, effort_hours: null, nominal_day_hours: day })]);
            const { user } = renderPlan(BLOCKERS_ENTRY);
            await user.type(await screen.findByRole('spinbutton', { name: /Work item 1/ }), typed);
            expect(screen.getByText(hint)).toBeVisible();
            await user.click(screen.getByRole('button', { name: i18n.t('actions.save') }));
            await waitFor(() => expect(services.tasks.update).toHaveBeenCalledWith(1, expect.objectContaining({ effort_hours: Number(typed) })));
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('writes the hours a closed iteration released with a decimal comma in Russian', async () => {
        await changeAppLanguage('ru');
        try {
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...FIXTURES.sixOfSix,
                closure: { revision: 5, can_manage: true, blocking_tasks: {}, closed_on: '2026-08-05', released_hours: 37 / 3 } });
            renderPlan('/plan?step=iteration&project=1&iteration=1');
            expect(await screen.findByText(/освобождено часов: 12,33\./)).toBeInTheDocument();
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('stops after a partial assignment and reports the applied count without retrying stale batches', async () => {
        workWorkspace([plannedTask(1), plannedTask(2, { tags: ['cap:test'] })]);
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        let rejectSecondBatch = true;
        services.tasks.runBulkOperation.mockImplementation(async request => {
            if (!request.dry_run && request.payload.assignee_id === 2 && rejectSecondBatch) throw new Error('The iteration changed.');
            return original(request);
        });
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        await user.click(preview);
        await user.click(await screen.findByRole('button', { name: 'Assign 2 tasks' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('1 task assigned. Assignment stopped');
        expect(services.tasks.runBulkOperation).toHaveBeenCalledTimes(4);
        expect(screen.queryByRole('button', { name: 'Assign 2 tasks' })).not.toBeInTheDocument();
        await screen.findByRole('heading', { name: 'Needs an assignee · 1' });
        rejectSecondBatch = false;
        const retryPreview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(retryPreview).toBeEnabled());
        await user.click(retryPreview);
        await user.click(await screen.findByRole('button', { name: 'Assign 1 task' }));
        await screen.findByRole('heading', { name: 'Needs an assignee · 0' });
        expect(services.tasks.runBulkOperation).toHaveBeenCalledTimes(6);
    });

    it('adds project backlog selections across pages with observed versions', async () => {
        const tasks = workWorkspace([]);
        services.tasks.lookup.mockImplementation(async ({ after_id }) => ({ items: after_id ? [plannedTask(12)] : [plannedTask(11)], has_more: !after_id, next_after_id: after_id ? null : 11 }));
        services.tasks.move.mockImplementation(async (id: number) => { tasks.push(plannedTask(id)); return { iteration_revision: id === 11 ? 8 : 9 }; });
        const { user } = renderPlan('/plan?step=work&project=1&iteration=1');
        await user.click(await screen.findByRole('button', { name: 'Add from backlog' }));
        await user.click(await screen.findByRole('checkbox', { name: 'Work item 11' }));
        await user.click(screen.getByRole('checkbox', { name: 'Work item 12' }));
        await user.click(screen.getByRole('button', { name: 'Add 2 tasks' }));
        await waitFor(() => expect(services.tasks.move).toHaveBeenCalledTimes(2));
        expect(services.tasks.lookup).toHaveBeenCalledWith(expect.objectContaining({ project_id: 1, backlog_only: true, after_id: 11 }));
        expect(services.tasks.move.mock.calls).toEqual([
            [11, { iteration_id: 1, expected_version: 1, expected_revisions: { 1: 7 } }],
            [12, { iteration_id: 1, expected_version: 1, expected_revisions: { 1: 8 } }],
        ]);
        expect(await screen.findByText('2 tasks · 4 h total effort')).toBeVisible();
    });

    it('creates a new task inside Plan for the iteration in scope', async () => {
        workWorkspace([]);
        const { user } = renderPlan('/plan?step=work&project=1&iteration=1');
        await user.click(await screen.findByRole('button', { name: 'New task' }));
        const drawer = await screen.findByRole('dialog', { name: 'Create new task' });
        expect(within(drawer).getByRole('textbox', { name: /Task title/ })).toBeVisible();
        // The work is created here; the page still offers the full Tasks page only as a link.
        expect(screen.getByTestId('location')).toHaveTextContent(/^\/plan\?/);
    });

    it('imports tasks inside Plan using the existing version-bound import dialog', async () => {
        workWorkspace([]);
        services.tasks.importFromText.mockResolvedValue({ task_count: 1, triage_count: 0 });
        const { user } = renderPlan('/plan?step=work&project=1&iteration=1');
        await user.click(await screen.findByRole('button', { name: 'Import tasks' }));
        const dialog = await screen.findByRole('dialog');
        const editor = within(dialog).getByPlaceholderText('Or paste text here…');
        await waitFor(() => expect(editor).not.toHaveAttribute('readonly'));
        await user.type(editor, '- New work');
        await user.click(within(dialog).getByRole('button', { name: 'Import tasks' }));
        await waitFor(() => expect(services.tasks.importFromText).toHaveBeenCalledWith(1, '- New work', { destination: 'tasks', expectedRevision: 7 }));
    });
});

const scheduledTask = (overrides: Partial<GanttTask> = {}): GanttTask => ({
    id: 11, title: 'Prepare release', start_date: '2026-08-03', end_date: '2026-08-10',
    effort_hours: 40, effort_days: 5, calculated_effort_days: 5, progress: 0, priority: 2, status: 'planned',
    is_composite: false, is_overdue: false, is_delayed: false, is_optional: false,
    is_outside_constraints: false, tags: [], assignee: { id: 1, name: 'Person 1' },
    assignees: [{ id: 1, name: 'Person 1' }], children: [], dependencies: [], ...overrides,
});
/** A task as the iteration task list returns it (deferred tasks included, unlike the Gantt response). */
const listedTask = (overrides: Partial<Task> = {}): Task => plannedTask(11, {
    title: 'Prepare release', start_date: '2026-08-03', end_date: '2026-08-10', effort_hours: 40, effort_days: 5,
    assignee: { id: 1, name: 'Person 1' }, effective_is_deferred: false, ...overrides,
} as Partial<Task>);
const scheduleReady = summary([
    ...FIXTURES.sixOfSix.checkpoints!.slice(0, 4), checkpoint('schedule', 'todo', ['schedule_not_built']),
    checkpoint('review', 'blocked', ['build_schedule_first']),
], { team_member_count: 1, team_capacity_hours: 64, task_count: 1 });
const scheduleWorkspace = (end = '2026-08-10') => {
    let applied = false;
    const task = scheduledTask({ end_date: end });
    const result = { success: true, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
    const preview: SchedulePreviewResponse = { input_revision: 7, input_planning_revision: 19, tasks: [task], overdue_task_ids: [], schedule_result: result };
    services.team.getByIteration.mockResolvedValue([capacityRow(1, 'human')]);
    services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 40, capacity_hours: 64 });
    services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 7 }]);
    services.gantt.getChart.mockImplementation(async () => ({ iteration: { ...ITERATION, revision: 7 }, tasks: applied ? [task] : [], schedule_result: applied ? result : null }));
    services.gantt.previewSchedule.mockResolvedValue(preview);
    services.gantt.schedule.mockImplementation(async () => { applied = true; return result; });
    services.tasks.getByIteration.mockImplementation(async () => [listedTask(applied ? { end_date: end } : { start_date: null, end_date: null })]);
    services.iterations.getPlanningReadiness.mockImplementation(async () => !applied ? scheduleReady : summary([
        ...scheduleReady.checkpoints!.slice(0, 4), checkpoint('schedule', 'done'),
        end > ITERATION.end_date ? checkpoint('review', 'warn', ['risks_to_acknowledge'], { risks: 1 }) : checkpoint('review', 'done'),
    ], { team_member_count: 1, team_capacity_hours: 64, task_count: 1,
        has_schedule: true, risk_count: end > ITERATION.end_date ? 1 : 0,
    }));
    return { preview, result };
};

describe('schedule and review inside Plan', () => {
    const rowDays = (occupied_days: number | null, over: Partial<RowDays> = {}): RowDays =>
        ({ member_id: 1, task_count: 22, occupied_days, tasks_without_days: 0, ...over });
    /** The schedule workspace with a saved plan and a calculation that give different days for the one row. */
    const rowDaysWorkspace = (saved: RowDays[], calculated: RowDays[]) => {
        const { preview, result } = scheduleWorkspace();
        let applied = false;
        let revision = 7;
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 68, capacity_hours: 80 });
        services.gantt.getChart.mockImplementation(async () => ({ iteration: { ...ITERATION, revision }, tasks: [], row_days: applied ? calculated : saved }));
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: { ...result, row_days: calculated } });
        services.gantt.schedule.mockImplementation(async () => { applied = true; revision = 8; return result; });
        // A built schedule: the saved plan shows its result before anything is calculated.
        services.iterations.getPlanningReadiness.mockResolvedValue(summary([
            ...scheduleReady.checkpoints!.slice(0, 4), checkpoint('schedule', 'done'), checkpoint('review', 'done'),
        ], { team_member_count: 1, team_capacity_hours: 80, task_count: 22, has_schedule: true }));
        return { edit: () => { revision = 8; } };
    };
    const openSchedule = () => renderPlan(`${PLAN_ENTRY}&step=schedule`);
    const loadsTable = () => screen.findByRole('table', { name: 'Hours against capacity per assignee' });

    it('shows each row’s tasks and occupied days beside its hours, saved first and calculated after Calculate', async () => {
        rowDaysWorkspace([rowDays(0, { tasks_without_days: 22 })], [rowDays(22)]);
        const { user } = openSchedule();
        const table = await loadsTable();
        expect(await within(table).findByText('Saved plan · Tasks: 22 · Occupied working days: 0 · Tasks without occupied days: 22')).toBeVisible();
        expect(screen.queryByText(/Effort hours and capacity come from the saved tasks/)).not.toBeInTheDocument();
        await user.click(screen.getByText('Why days and hours differ'));
        expect(screen.getByText(/When the scheduler places planned work, it reserves whole days and gives each row one task per day/)).toBeVisible();
        expect(screen.getByText('Counted: planned, in progress, and implemented until it is accepted. Implemented work keeps its days.')).toBeVisible();
        expect(screen.getByText('Not counted: accepted, postponed, deferred and canceled.')).toBeVisible();
        expect(screen.getByText(/Planned work occupies only days on which its row has capacity, its own or by supplier quota; absences before the iteration starts are not taken into account\./)).toBeVisible();

        await user.click(screen.getByRole('button', { name: 'Calculate schedule' }));
        expect(await within(table).findByText('Calculated, not saved · Tasks: 22 · Occupied working days: 22')).toBeVisible();
        expect(within(table).queryByText(/Saved plan/)).not.toBeInTheDocument();
        // The hours are effort, not days, and stay what they were.
        expect(within(table).getByText('68 h')).toBeVisible();
        expect(screen.getByText('Effort hours and capacity come from the saved tasks, not from this calculation.')).toBeVisible();
    });

    it('drops the calculated days once they are applied and shows no old saved figure while the plan is read back', async () => {
        rowDaysWorkspace([rowDays(3)], [rowDays(22)]);
        const { user } = openSchedule();
        const table = await loadsTable();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await within(table).findByText(/Calculated, not saved/);
        let release: () => void = () => {};
        const read = services.gantt.getChart.getMockImplementation()!;
        services.gantt.getChart.mockImplementation(async (id: number) => { await new Promise<void>(resolve => { release = resolve; }); return read(id); });
        await user.click(screen.getByRole('button', { name: 'Apply schedule' }));
        await waitFor(() => expect(screen.getByText('Schedule applied.')).toBeVisible());
        expect(within(table).queryByText(/Occupied working days/)).not.toBeInTheDocument();
        release();
        expect(await within(table).findByText('Saved plan · Tasks: 22 · Occupied working days: 22')).toBeVisible();
    });

    it('shows no saved figure and says so when the plan cannot be read after an apply, until a later read succeeds', async () => {
        rowDaysWorkspace([rowDays(3)], [rowDays(22)]);
        const { user } = openSchedule();
        const table = await loadsTable();
        await within(table).findByText('Saved plan · Tasks: 22 · Occupied working days: 3');
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await within(table).findByText(/Calculated, not saved/);
        const read = services.gantt.getChart.getMockImplementation()!;
        services.gantt.getChart.mockRejectedValue(new Error('offline'));
        await user.click(screen.getByRole('button', { name: 'Apply schedule' }));
        const failure = await screen.findByText('Tasks and occupied days could not be loaded.');
        expect(within(table).queryByText(/Occupied working days/)).not.toBeInTheDocument();
        // Closing and opening the checkpoint again does not bring the figures from before the apply back.
        await user.click(toggle('Schedule'));
        await user.click(toggle('Schedule'));
        expect(await screen.findByText('Tasks and occupied days could not be loaded.')).toBeVisible();
        expect(within(await loadsTable()).queryByText(/Occupied working days/)).not.toBeInTheDocument();
        expect(failure).not.toBeInTheDocument();
        services.gantt.getChart.mockImplementation(read);
        await user.click(within(screen.getByText('Tasks and occupied days could not be loaded.').closest('[role="alert"]') as HTMLElement)
            .getByRole('button', { name: 'Retry' }));
        expect(await within(await loadsTable()).findByText('Saved plan · Tasks: 22 · Occupied working days: 22')).toBeVisible();
        expect(screen.queryByText('Tasks and occupied days could not be loaded.')).not.toBeInTheDocument();
    });

    it('shows the applied figures once another part of the page reads the plan again', async () => {
        rowDaysWorkspace([rowDays(3)], [rowDays(22)]);
        const { user, queryClient } = openSchedule();
        const table = await loadsTable();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await within(table).findByText(/Calculated, not saved/);
        const read = services.gantt.getChart.getMockImplementation()!;
        services.gantt.getChart.mockRejectedValue(new Error('offline'));
        await user.click(screen.getByRole('button', { name: 'Apply schedule' }));
        await screen.findByText('Tasks and occupied days could not be loaded.');
        services.gantt.getChart.mockImplementation(read);
        await act(() => queryClient.refetchQueries({ queryKey: ['gantt'] }));
        expect(await within(table).findByText('Saved plan · Tasks: 22 · Occupied working days: 22')).toBeVisible();
        expect(screen.queryByText('Tasks and occupied days could not be loaded.')).not.toBeInTheDocument();
    });

    it('returns to the saved figures when the plan changes after the calculation', async () => {
        const { edit } = rowDaysWorkspace([rowDays(3)], [rowDays(22)]);
        const { user, queryClient } = openSchedule();
        const table = await loadsTable();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await within(table).findByText(/Calculated, not saved/);
        expect(screen.queryByText(/The plan changed after this calculation/)).not.toBeInTheDocument();
        edit();
        await act(() => queryClient.invalidateQueries({ queryKey: ['gantt'] }));
        expect(await within(table).findByText('Saved plan · Tasks: 22 · Occupied working days: 3')).toBeVisible();
        expect(within(table).queryByText(/Calculated, not saved/)).not.toBeInTheDocument();
        expect(screen.getByText(/The plan changed after this calculation/)).toBeVisible();
    });

    it('says in Russian what a row without tasks and a row without a calendar hold', async () => {
        rowDaysWorkspace([rowDays(0, { task_count: 0 })], [rowDays(null, { task_count: 4, tasks_without_days: null })]);
        await changeAppLanguage('ru');
        try {
            const { user } = openSchedule();
            expect(await screen.findByText('Сохранённый план · Задач: 0 · Занятых рабочих дней: 0')).toBeVisible();
            await user.click(screen.getByRole('button', { name: 'Рассчитать расписание' }));
            expect(await screen.findByText('Расчёт, не сохранён · Задач: 4 · Занятых рабочих дней: неизвестно')).toBeVisible();
            expect(screen.getByText('Трудозатраты в часах и мощность взяты из сохранённых задач, а не из этого расчёта.')).toBeVisible();
            await user.click(screen.getByText('Почему дни и часы различаются'));
            expect(screen.getByText(/даёт каждой строке одну задачу в день.*дни ожидания; они не считаются занятыми/)).toBeVisible();
            expect(screen.getByText('Не считаются: принятые, приостановленные, отложенные и отменённые.')).toBeVisible();
            expect(screen.getByText(/Запланированная работа занимает только те дни, в которые у строки есть мощность, своя или по квоте поставщика; отсутствия до начала итерации при этом не учитываются\./)).toBeVisible();
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('tells the PM to preview when saved dates start work before its prerequisites end', async () => {
        scheduleWorkspace();
        services.iterations.getPlanningReadiness.mockResolvedValue(summary([
            ...scheduleReady.checkpoints!.slice(0, 4),
            checkpoint('schedule', 'todo', ['saved_dependencies_inverted'], { inverted_dependencies: 2 }),
            checkpoint('review', 'blocked', ['build_schedule_first']),
        ], { team_member_count: 1, team_capacity_hours: 64, task_count: 1, has_schedule: true }));
        renderPlan();
        expect((await screen.findAllByText(/Saved dates start 2 tasks before their prerequisites end/)).length).toBeGreaterThan(0);
        expect(stateText('schedule')).toBe('Next');
    });

    it('calculates and applies assigned work without leaving Plan and reads Schedule Done from the server', async () => {
        scheduleWorkspace();
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(services.gantt.previewSchedule).toHaveBeenCalledWith(1, [], 7);
        expect(stateText('schedule')).toBe('Next');
        expect(screen.getByText('Calculated schedule · not saved')).toBeVisible();
        const table = await screen.findByRole('table', { name: 'Hours against capacity per assignee' });
        expect(within(table).getByText('40 h')).toBeVisible();
        expect(within(table).getByText('64 h')).toBeVisible();
        expect(screen.getByText('Calculated end')).toBeVisible();
        expect(screen.getByText('Iteration end')).toBeVisible();
        expect(screen.getAllByText('Dates are calculated. To move a task, change who does it, its effort, what it waits for, or its earliest start.')).toHaveLength(1);
        expect(screen.getByRole('link', { name: 'Open in Gantt' })).toHaveAttribute('href', '/gantt?fromPlanStep=schedule&project=1&iteration=1');
        await user.click(screen.getByRole('button', { name: 'Apply schedule' }));
        expect(services.gantt.schedule).toHaveBeenCalledWith(1, 7, 19);
        await waitFor(() => expect(stateText('schedule')).toBe('Done'));
        expect(screen.getByText('6 of 6')).toBeVisible();
        expect(screen.getByTestId('location')).toHaveTextContent(PLAN_ENTRY);
    });

    it('words a refused apply from its capacity issues in Russian, not with the server sentence', async () => {
        scheduleWorkspace();
        const serverSentence = 'The forecast exceeds its allocation dates. Extend the iteration or move the work before committing.';
        services.gantt.schedule.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'schedule_outside_allocation', message: serverSentence,
            capacity_issues: [{ profile_id: null, code: 'schedule_outside_allocation', task_ids: [11], message: serverSentence }] } } } });
        await changeAppLanguage('ru');
        try {
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: 'Рассчитать расписание' }));
            await user.click(await screen.findByRole('button', { name: 'Применить расписание' }));
            const alert = await screen.findByRole('alert');
            expect(alert).toHaveTextContent('Расписание не применено. Устраните проблемы с мощностью ниже и рассчитайте расписание заново.');
            const issues = await screen.findByRole('region', { name: 'Мощность требует внимания' });
            expect(issues).toHaveTextContent('Прогноз выходит за даты распределения.');
            expect(issues).toHaveTextContent('Задачи за пределами дат: #11.');
            expect(document.body).not.toHaveTextContent(serverSentence);
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('keeps the server message for a refused apply without capacity issues', async () => {
        scheduleWorkspace();
        services.gantt.schedule.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'planning_conflict', message: 'The iteration changed.' } } } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('The iteration changed.');
    });

    const commitmentIssue = (code: string) => ({ profile_id: 4, code, profile_name: 'Sam Rivera', dates: ['2026-08-05'],
        date_ranges: [{ start_date: '2026-08-05', end_date: '2026-08-05' }], tasks: [], message: 'Server sentence.' });

    it('disables Apply with its reason while the preview lists a blocking capacity issue, and Calculate again re-enables it', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValueOnce({ ...preview, schedule_result: {
            ...preview.schedule_result, capacity_issues: [{ profile_id: null, code: 'capacity_profile_required', message: 'Link a profile.' }] } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const apply = await screen.findByRole('button', { name: 'Apply schedule' });
        expect(apply).toBeDisabled();
        expect(apply).toHaveAccessibleDescription('Apply is unavailable while the calculated schedule lists capacity issues that would refuse it. Resolve them, then calculate again.');
        expect(screen.getByText('Apply is unavailable while the calculated schedule lists capacity issues that would refuse it. Resolve them, then calculate again.')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Calculate schedule' }));
        await waitFor(() => expect(screen.getByRole('button', { name: 'Apply schedule' })).toBeEnabled());
        expect(screen.queryByText(/Apply is unavailable/)).not.toBeInTheDocument();
    });

    it('disables Apply for a supplier quota overcommit and says why in Russian', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: { ...preview.schedule_result,
            capacity_issues: [{ profile_id: 4, code: 'supplier_quota_overcommitted', message: 'Quota overcommitted.' }] } });
        await changeAppLanguage('ru');
        try {
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: 'Рассчитать расписание' }));
            const apply = await screen.findByRole('button', { name: 'Применить расписание' });
            expect(apply).toBeDisabled();
            expect(apply).toHaveAccessibleDescription('Применить нельзя, пока в рассчитанном расписании есть проблемы с мощностью, из-за которых его отклонят. Устраните их и рассчитайте заново.');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('keeps Apply enabled when the preview lists only advisory capacity issues', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: { ...preview.schedule_result, capacity_issues: [
            commitmentIssue('committed_capacity_preexisting'),
            { profile_id: 4, code: 'supplier_quota_drift', message: 'Quota drift.' },
            { profile_id: 4, code: 'supplier_quota_unknown', message: 'Quota unknown.' },
        ] } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const apply = await screen.findByRole('button', { name: 'Apply schedule' });
        expect(apply).toBeEnabled();
        const notes = screen.getByRole('region', { name: 'Notes that do not stop Apply' });
        expect(notes).toHaveTextContent('Quota drift.');
        expect(notes).toHaveTextContent('Quota unknown.');
        expect(notes).toHaveTextContent('Sam Rivera’s saved commitments already exceed productive capacity');
        expect(screen.queryByRole('region', { name: 'Capacity needs attention' })).not.toBeInTheDocument();
        expect(screen.queryByRole('textbox', { name: 'Rebaseline reason' })).not.toBeInTheDocument();
        expect(screen.queryByText(/Apply is unavailable/)).not.toBeInTheDocument();
        await user.click(apply);
        expect(services.gantt.schedule).toHaveBeenCalledWith(1, 7, 19);
        await waitFor(() => expect(stateText('schedule')).toBe('Done'));
    });

    const needsReason = 'Apply is unavailable while this schedule adds to saved commitments. Write a rebaseline reason of at least 8 characters in the field below, then calculate the schedule again.';

    it('offers a rebaseline reason under a saved-commitment overflow and sends it with the apply', async () => {
        const { preview } = scheduleWorkspace();
        const overflow = { ...preview, schedule_result: { ...preview.schedule_result,
            capacity_issues: [commitmentIssue('committed_capacity_exceeded')] } };
        services.gantt.previewSchedule.mockImplementation(async (_id, _changes, _revision, rebaseline) => rebaseline ? preview : overflow);
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const issues = await screen.findByRole('region', { name: 'Capacity needs attention' });
        expect(issues).toHaveTextContent('or give a rebaseline reason in the field below so this iteration’s committed tasks take their new dates; the apply can still be refused while other work holds those days.');
        const field = within(issues).getByRole('textbox', { name: 'Rebaseline reason' });
        expect(field).toHaveAccessibleDescription(/Write at least 8 characters/);
        const apply = screen.getByRole('button', { name: 'Apply schedule' });
        expect(apply).toBeDisabled();
        expect(apply).toHaveAccessibleDescription(needsReason);
        await user.type(field, 'short');
        expect(apply).toBeDisabled();
        await user.type(field, '   ');
        expect(apply).toBeDisabled();
        await user.clear(field);
        await user.type(field, 'Customer moved the launch');
        // The reason alone unlocks nothing: the server has not judged the plan with it yet.
        expect(apply).toBeDisabled();
        expect(apply).toHaveAccessibleDescription('This reason has not been checked yet. Calculate the schedule to check it before applying.');
        await user.click(screen.getByRole('button', { name: 'Calculate schedule' }));
        await waitFor(() => expect(screen.getByRole('button', { name: 'Apply schedule' })).toBeEnabled());
        expect(screen.queryByText(needsReason)).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Apply schedule' }));
        expect(services.gantt.schedule).toHaveBeenCalledWith(1, 7, 19, 'Customer moved the launch');
        await waitFor(() => expect(stateText('schedule')).toBe('Done'));
    });

    it('says in Russian that a rebaseline reason moves this iteration’s committed tasks and does not promise the apply', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: { ...preview.schedule_result,
            capacity_issues: [commitmentIssue('committed_capacity_exceeded')] } });
        await changeAppLanguage('ru');
        try {
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: 'Рассчитать расписание' }));
            const apply = await screen.findByRole('button', { name: 'Применить расписание' });
            expect(apply).toBeDisabled();
            expect(apply).toHaveAccessibleDescription('Применить нельзя, пока это расписание увеличивает сохранённые обязательства. Напишите в поле ниже причину пересмотра базового плана не короче 8 символов и рассчитайте расписание заново.');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it.each(['supplier_quota_overcommitted', 'future_capacity_issue'])('keeps Apply disabled for %s with a valid rebaseline reason', async code => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: { ...preview.schedule_result, capacity_issues: [
            commitmentIssue('committed_capacity_exceeded'),
            { profile_id: 4, code, message: 'Additional capacity issue.' },
        ] } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByRole('button', { name: 'Apply schedule' })).toBeDisabled();
        await user.type(await screen.findByRole('textbox', { name: 'Rebaseline reason' }), 'Customer moved the launch');
        const apply = screen.getByRole('button', { name: 'Apply schedule' });
        expect(apply).toBeDisabled();
        expect(apply).toHaveAccessibleDescription('Apply is unavailable while the calculated schedule lists capacity issues that would refuse it. Resolve them, then calculate again.');
        await user.click(apply);
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('offers the rebaseline reason after a refused apply names a saved-commitment overflow, in Russian too, and keeps it for the next apply', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.schedule.mockRejectedValueOnce({ response: { status: 409, data: { detail: { code: 'committed_capacity_exceeded', message: 'Server sentence.',
            capacity_issues: [commitmentIssue('committed_capacity_exceeded')] } } } });
        await changeAppLanguage('ru');
        try {
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: 'Рассчитать расписание' }));
            const first = await screen.findByRole('button', { name: 'Применить расписание' });
            // The read of the plan that follows the refusal stays open until the test lets it go.
            let release!: () => void;
            services.gantt.getChart.mockImplementationOnce(() => new Promise(resolve => {
                release = () => resolve({ iteration: { ...ITERATION, revision: 7 }, tasks: [], schedule_result: null });
            }));
            await user.click(first);
            const issues = await screen.findByRole('region', { name: 'Мощность требует внимания' });
            expect(issues).toHaveTextContent('или укажите причину пересмотра базового плана в поле ниже, чтобы зафиксированные задачи этой итерации получили новые даты; применение всё равно могут отклонить, если эти дни занимает другая работа.');
            const field = within(issues).getByRole('textbox', { name: 'Причина пересмотра базового плана' });
            expect(field).toHaveAccessibleDescription(/Напишите не меньше 8 символов/);
            expect(field).toBeDisabled();
            expect(field).toHaveValue('');
            await act(async () => release());
            await waitFor(() => expect(field).toBeEnabled());
            await user.type(field, 'Заказчик перенёс запуск');
            expect(field).toHaveValue('Заказчик перенёс запуск');
            const overflow = { ...preview, schedule_result: { ...preview.schedule_result,
                capacity_issues: [commitmentIssue('committed_capacity_exceeded')] } };
            services.gantt.previewSchedule.mockImplementation(async (_id, _changes, _revision, rebaseline) => rebaseline ? preview : overflow);
            await user.click(screen.getByRole('button', { name: 'Рассчитать расписание' }));
            await waitFor(() => expect(screen.getByRole('button', { name: 'Применить расписание' })).toBeEnabled());
            expect(screen.getByRole('textbox', { name: 'Причина пересмотра базового плана' })).toHaveValue('Заказчик перенёс запуск');
            expect(services.gantt.previewSchedule).toHaveBeenLastCalledWith(1, [], 7, { reason: 'Заказчик перенёс запуск', expectedPlanningRevision: 19 });
            await user.click(screen.getByRole('button', { name: 'Применить расписание' }));
            expect(services.gantt.schedule).toHaveBeenNthCalledWith(2, 1, 7, 19, 'Заказчик перенёс запуск');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('lists a task without dates with the exact reason text returned by the server', async () => {
        const { preview } = scheduleWorkspace();
        const message = 'Waiting for prerequisite “Review access” to finish before this task can be placed.';
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, tasks: [scheduledTask({ start_date: null, end_date: null })], schedule_result: {
            ...preview.schedule_result, unscheduled: [{ task_id: 11, task_title: 'Prepare release', reason: 'prerequisites_pending', message }],
        } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByText(message)).toBeVisible();
        expect(screen.getByRole('link', { name: 'Prepare release' })).toHaveAttribute('href', '/tasks?task=11&fromPlanStep=schedule&project=1&iteration=1');
        expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
    });

    it('lists the tasks the schedule could not place with the dates they keep and the rule their dates break', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: {
            ...preview.schedule_result, kept_dates: [
                { task_id: 11, task_title: 'Prepare release', reason: 'no_assignee', message: 'No assignee.', start_date: '2026-08-03', end_date: '2026-08-10' },
                { task_id: 12, task_title: 'Late import', reason: 'no_estimate', message: 'No estimate.', start_date: '2026-09-20', end_date: '2026-09-21', date_rule: 'outside_iteration' },
            ],
        } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const section = await screen.findByRole('region', { name: 'Tasks that keep their saved dates' });
        expect(within(section).getByRole('link', { name: 'Prepare release' })).toHaveAttribute('href', '/tasks?task=11&fromPlanStep=schedule&project=1&iteration=1');
        expect(within(section).getByText('No assignee. Assign it to a capacity row in this iteration (a person or an agent profile), then schedule again.')).toBeVisible();
        expect(within(section).getByText('The saved dates fall outside the iteration.')).toBeVisible();
        const dated = within(section).getAllByRole('listitem');
        expect(dated).toHaveLength(2);
        expect(dated[0]).toHaveTextContent(/2026.* to .*2026/);
    });

    it('lists each assignee\'s idle working days with the task that waits after them', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, schedule_result: {
            ...preview.schedule_result, idle_days: [{ member_id: 7, member_name: 'Ada', idle_working_days: 2, gaps: [{
                start_date: '2026-08-06', end_date: '2026-08-07', working_days: 2, task_id: 11, task_title: 'Prepare release',
                reason: 'waits_for_prerequisite', waiting_on: { task_id: 10, task_title: 'Build package' }, message: '2 working days idle.',
            }] }, { member_id: 8, member_name: 'Grace', idle_working_days: 2, gaps: [{
                start_date: '2026-08-03', end_date: '2026-08-03', working_days: 1, task_id: 12, task_title: 'Launch',
                reason: 'earliest_start', earliest_start: '2026-08-04', message: '1 working day idle.',
            }, {
                start_date: '2026-08-10', end_date: '2026-08-10', working_days: 1, task_id: 13, task_title: 'Follow-up',
                reason: 'waits_for_prerequisite', message: 'Server says it waits.',
            }] }],
        } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const section = await screen.findByRole('region', { name: 'Idle working days' });
        expect(within(section).getByText(/It cannot start before its earliest start date, .*2026\./)).toBeVisible();
        // Without the prerequisite's name the server's message is shown instead of a sentence with a blank.
        expect(within(section).getByText(/Server says it waits\./)).toBeVisible();
        expect(within(section).getByText('Ada')).toBeVisible();
        expect(within(section).getAllByText(/2 idle working days/)).toHaveLength(2);
        expect(within(section).getByRole('link', { name: 'Prepare release' })).toHaveAttribute('href', '/tasks?task=11&fromPlanStep=schedule&project=1&iteration=1');
        expect(within(section).getByText(/It waits for its prerequisite Build package\./)).toBeVisible();
        expect(within(section).getByText(/\(2 days\) before/)).toBeVisible();
    });

    it('says every task has dates after Apply schedule when the saved result lists no unscheduled tasks', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [] };
        let applied = false;
        services.gantt.schedule.mockImplementation(async () => { applied = true; return result; });
        services.gantt.getChart.mockImplementation(async () => ({ iteration: { ...ITERATION, revision: 7 }, tasks: applied ? [scheduledTask()] : [], schedule_result: applied ? saved : null }));
        services.tasks.getByIteration.mockImplementation(async () => [listedTask(applied ? {} : { start_date: null, end_date: null })]);
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        expect(await screen.findByText('Schedule applied.')).toBeVisible();
        expect(await screen.findByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText('Calculate the schedule to see why tasks have no dates.')).not.toBeInTheDocument();
    });

    it('says every task has dates right after Calculate schedule when the calculated schedule dates every task', async () => {
        scheduleWorkspace();
        services.tasks.getByIteration.mockResolvedValue([
            listedTask({ start_date: null, end_date: null }),
            listedTask({ id: 12, title: 'Later work', is_deferred: true, effective_is_deferred: true, start_date: null, end_date: null }),
        ]);
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByText('Calculated schedule · not saved')).toBeVisible();
        expect(screen.getByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText('Calculate the schedule to see why tasks have no dates.')).not.toBeInTheDocument();
    });

    it('does not claim every task has dates while an active task in the task list is undated', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([listedTask(), listedTask({ id: 12, title: 'Running work', status: 'active', start_date: null, end_date: null })]);
        renderPlan();
        expect(await screen.findByText('Calculate the schedule to see why tasks have no dates.')).toBeVisible();
        expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
    });

    it('does not claim every task has dates while the task list cannot be read', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockRejectedValue(new Error('Task list unavailable'));
        renderPlan();
        expect(await screen.findByText('Calculate the schedule to see why tasks have no dates.')).toBeVisible();
        expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
    });

    it('does not claim every task has dates while a finished task in the task list is undated', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([listedTask(), listedTask({ id: 12, title: 'Old work', status: 'resolved', start_date: null, end_date: null })]);
        renderPlan();
        expect(await screen.findByText('Calculate the schedule to see why tasks have no dates.')).toBeVisible();
        expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
    });

    it('says every task has dates when every task is finished and dated', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [
            scheduledTask({ status: 'resolved' }), scheduledTask({ id: 12, title: 'Old work', status: 'closed' }),
        ], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([
            listedTask({ status: 'resolved' }), listedTask({ id: 12, title: 'Old work', status: 'closed' }),
        ]);
        renderPlan();
        expect(await screen.findByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText('Calculate the schedule to see why tasks have no dates.')).not.toBeInTheDocument();
    });

    it('says every task has dates while only a deferred task is undated, since deferred work is backlog', async () => {
        const { result } = scheduleWorkspace();
        const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
        // The Gantt response omits deferred tasks; only the task list shows the undated deferred one.
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([
            listedTask(),
            listedTask({ id: 12, title: 'Later work', is_deferred: true, effective_is_deferred: true, start_date: null, end_date: null }),
        ]);
        renderPlan();
        expect(await screen.findByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText('Calculate the schedule to see why tasks have no dates.')).not.toBeInTheDocument();
    });

    it('does not list a deferred task the saved result calls unscheduled, and still says every task has dates', async () => {
        const { result } = scheduleWorkspace();
        const message = 'Deferred work is left out of scheduling. Undefer it to schedule it.';
        const saved = { ...result, unscheduled: [{ task_id: 12, task_title: 'Later work', reason: 'deferred', message }] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([
            listedTask(),
            listedTask({ id: 12, title: 'Later work', is_deferred: true, effective_is_deferred: true, start_date: null, end_date: null }),
        ]);
        renderPlan();
        expect(await screen.findByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText(message)).not.toBeInTheDocument();
        expect(screen.queryByRole('link', { name: 'Later work' })).not.toBeInTheDocument();
    });

    it('keeps saying every task has dates when a schedule preview reports a dated deferred task as unscheduled', async () => {
        const { preview } = scheduleWorkspace();
        const message = 'Deferred work is left out of scheduling. Undefer it to schedule it.';
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, tasks: [scheduledTask()], schedule_result: {
            ...preview.schedule_result, unscheduled: [{ task_id: 12, task_title: 'Later work', reason: 'deferred', message }],
        } });
        services.tasks.getByIteration.mockResolvedValue([
            listedTask(),
            listedTask({ id: 12, title: 'Later work', is_deferred: true, effective_is_deferred: true }),
        ]);
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByText('Calculated schedule · not saved')).toBeVisible();
        expect(screen.getByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText(message)).not.toBeInTheDocument();
        expect(screen.queryByRole('link', { name: 'Later work' })).not.toBeInTheDocument();
    });

    it('lists only the non-deferred task when the saved result calls both a deferred and an undated task unscheduled', async () => {
        const { result } = scheduleWorkspace();
        const saved = { ...result, unscheduled: [
            { task_id: 11, task_title: 'Prepare release', reason: 'prerequisites_pending', message: 'Waiting for a prerequisite.' },
            { task_id: 12, task_title: 'Later work', reason: 'deferred', message: 'Deferred work is left out of scheduling.' },
        ] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([
            listedTask({ start_date: null, end_date: null }),
            listedTask({ id: 12, title: 'Later work', is_deferred: true, effective_is_deferred: true, start_date: null, end_date: null }),
        ]);
        renderPlan();
        expect(await screen.findByText('Waiting for a prerequisite.')).toBeVisible();
        expect(screen.getByRole('link', { name: 'Prepare release' })).toBeVisible();
        expect(screen.queryByText('Deferred work is left out of scheduling.')).not.toBeInTheDocument();
        expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
    });

    it('says every task has dates when the task list is all dated, even if an older saved result lists unscheduled tasks', async () => {
        const { result } = scheduleWorkspace();
        const saved = { ...result, unscheduled: [{ task_id: 11, task_title: 'Prepare release', reason: 'prerequisites_pending', message: 'Waiting for a prerequisite.' }] };
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
        services.tasks.getByIteration.mockResolvedValue([listedTask()]);
        renderPlan();
        expect(await screen.findByText('Every task has dates.')).toBeVisible();
        expect(screen.queryByText('Waiting for a prerequisite.')).not.toBeInTheDocument();
    });

    describe('judges "Every task has dates" for every kind of task', () => {
        const undated = { start_date: null, end_date: null };
        const deferred = { is_deferred: true, effective_is_deferred: true };
        const subtask = (id: number, overrides: Partial<Task> = {}) => listedTask({ id, title: `Step ${id}`, parent_id: 20, ...overrides });
        const parent = (overrides: Partial<Task> = {}) => listedTask({ id: 20, title: 'Parent work', is_composite: true, ...overrides });
        const cases: Array<[string, Task[], boolean]> = [
            ['a dated task', [listedTask()], true],
            ['an undated task', [listedTask(undated)], false],
            ['a dated parent task whose subtasks are all dated',
                [parent({ children: [subtask(21), subtask(22)] })], true],
            ['a parent task without dates of its own, though all its subtasks are dated',
                [parent({ ...undated, children: [subtask(21), subtask(22)] })], false],
            ['a parent task with an undated subtask, though it has dates of its own',
                [parent({ children: [subtask(21), subtask(22, undated)] })], false],
            ['a dated parent task without subtasks', [parent()], true],
            ['an undated parent task without subtasks beside a dated task', [listedTask(), parent(undated)], false],
            ['a dated finished task', [listedTask({ status: 'closed' })], true],
            ['an undated finished task beside a dated task', [listedTask(), listedTask({ id: 12, status: 'resolved', ...undated })], false],
            ['a dated deferred task beside a dated task',
                [listedTask(), listedTask({ id: 12, ...deferred })], true],
            ['an undated deferred task beside a dated task',
                [listedTask(), listedTask({ id: 12, ...deferred, ...undated })], true],
            ['an undated deferred subtask of a dated parent task',
                [parent({ children: [subtask(21), subtask(22, { ...undated, ...deferred })] })], true],
            ['an undated subtask of a deferred parent task, beside a dated task',
                [listedTask(), parent({ ...deferred, children: [subtask(21, undated)] })], true],
            ['an undated parent task without dates of its own beside a dated deferred task',
                [listedTask({ id: 12, ...deferred }), parent({ ...undated, children: [subtask(21)] })], false],
            ['an undated task beside a dated deferred task',
                [listedTask({ id: 12, ...deferred }), listedTask(undated)], false],
            ['only deferred tasks', [listedTask(deferred)], false],
        ];
        it.each(cases)('with %s', async (_label, tasks, claimed) => {
            const { result } = scheduleWorkspace();
            const saved = { success: result.success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [] };
            services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: saved, holidays: [], weekends: [] });
            services.tasks.getByIteration.mockResolvedValue(tasks);
            renderPlan();
            if (claimed) {
                expect(await screen.findByText('Every task has dates.')).toBeVisible();
                expect(screen.queryByText('Calculate the schedule to see why tasks have no dates.')).not.toBeInTheDocument();
            } else {
                expect(await screen.findByText('Calculate the schedule to see why tasks have no dates.')).toBeVisible();
                expect(screen.queryByText('Every task has dates.')).not.toBeInTheDocument();
            }
        });

        it('says every task has dates after Apply schedule dates the only task, a parent task without subtasks', async () => {
            const { result } = scheduleWorkspace();
            let applied = false;
            const empty = scheduledTask({ id: 20, title: 'Parent work', is_composite: true });
            services.gantt.previewSchedule.mockResolvedValue({ input_revision: 7, input_planning_revision: 19, tasks: [empty], overdue_task_ids: [], schedule_result: result });
            services.gantt.schedule.mockImplementation(async () => { applied = true; return result; });
            services.gantt.getChart.mockImplementation(async () => ({ iteration: { ...ITERATION, revision: 7 }, tasks: applied ? [empty] : [], schedule_result: applied ? result : null }));
            services.tasks.getByIteration.mockImplementation(async () => [parent(applied ? {} : undated)]);
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
            await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
            expect(await screen.findByText('Schedule applied.')).toBeVisible();
            expect(await screen.findByText('Every task has dates.')).toBeVisible();
        });
    });

    it('does not mark Schedule Done from a successful apply when readiness still says it is incomplete', async () => {
        scheduleWorkspace();
        services.iterations.getPlanningReadiness.mockResolvedValue(scheduleReady);
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        expect(await screen.findByText('Schedule applied.')).toBeVisible();
        await waitFor(() => expect(services.iterations.getPlanningReadiness).toHaveBeenCalledTimes(2));
        expect(stateText('schedule')).toBe('Next');
        expect(stateText('review')).toBe('Waiting on checkpoint 5');
        expect(screen.getByText('4 of 6')).toBeVisible();
    });

    it('lists an end after the iteration as a Review risk and shows the server’s 5 of 6 after applying', async () => {
        scheduleWorkspace('2026-08-20');
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        await waitFor(() => expect(stateText('schedule')).toBe('Done'));
        expect(screen.getByText('5 of 6')).toBeVisible();
        expect(stateText('review')).toBe('Needs attention');
        expect(toggle('Review')).toHaveAttribute('aria-expanded', 'true');
        expect(within(section('review')).getByRole('link', { name: /End after the iteration.*: 1/ }))
            .toHaveAttribute('href', '/tasks?overflow=true&fromPlanStep=review&project=1&iteration=1');
        expect(await screen.findByRole('button', { name: 'Create share link' })).toBeVisible();
    });

    it('keeps Apply unavailable after a failed preview and allows calculation to be retried', async () => {
        scheduleWorkspace();
        services.gantt.previewSchedule.mockRejectedValueOnce(new Error('Scheduler unavailable'));
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('The schedule could not be calculated. Try calculating again.');
        expect(screen.queryByRole('button', { name: 'Apply schedule' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Calculate schedule' }));
        expect(await screen.findByRole('button', { name: 'Apply schedule' })).toBeEnabled();
    });

    it('discards a conflicting preview and requires calculation again instead of replaying Apply', async () => {
        const { preview } = scheduleWorkspace();
        services.gantt.schedule.mockRejectedValueOnce({ response: { status: 409, data: { detail: { code: 'stale_planning_revision', message: 'Planning inputs changed' } } } });
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Planning inputs changed');
        await waitFor(() => expect(screen.getByRole('button', { name: 'Calculate schedule' })).toBeEnabled());
        expect(screen.queryByRole('button', { name: 'Apply schedule' })).not.toBeInTheDocument();
        expect(stateText('schedule')).toBe('Next');
        expect(services.gantt.schedule).toHaveBeenCalledTimes(1);
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, input_planning_revision: 20 });
        await user.click(screen.getByRole('button', { name: 'Calculate schedule' }));
        await user.click(await screen.findByRole('button', { name: 'Apply schedule' }));
        expect(services.gantt.schedule).toHaveBeenLastCalledWith(1, 7, 20);
        await waitFor(() => expect(stateText('schedule')).toBe('Done'));
    });

    it('refreshes an outdated revision after a preview conflict so Calculate can be retried', async () => {
        const { preview } = scheduleWorkspace();
        const { user } = renderPlan();
        const calculate = await screen.findByRole('button', { name: 'Calculate schedule' });
        services.gantt.getChart.mockResolvedValue({ iteration: { ...ITERATION, revision: 8 }, tasks: [] });
        services.gantt.previewSchedule.mockRejectedValueOnce({ response: { status: 409, data: { detail: 'Iteration changed. Calculate again.' } } });
        await user.click(calculate);
        expect(await screen.findByRole('alert')).toHaveTextContent('Iteration changed. Calculate again.');
        await waitFor(() => expect(calculate).toBeEnabled());
        // The server answers for the revision it was asked about.
        services.gantt.previewSchedule.mockResolvedValue({ ...preview, input_revision: 8 });
        await user.click(calculate);
        expect(services.gantt.previewSchedule).toHaveBeenNthCalledWith(1, 1, [], 7);
        expect(services.gantt.previewSchedule).toHaveBeenNthCalledWith(2, 1, [], 8);
        expect(await screen.findByRole('button', { name: 'Apply schedule' })).toBeEnabled();
    });

    it('refreshes Review overload as current work closes and reopens', async () => {
        const { result } = scheduleWorkspace();
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask()], schedule_result: result });
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 80, capacity_hours: 64 });
        const { user } = renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });
        await user.click(toggle('Review'));
        expect(await screen.findByRole('link', { name: 'Person 1' })).toBeVisible();
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 0, capacity_hours: 64 });
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        await waitFor(() => expect(screen.queryByRole('link', { name: 'Person 1' })).not.toBeInTheDocument());
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 80, capacity_hours: 64 });
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(await screen.findByRole('link', { name: 'Person 1' })).toBeVisible();
    });

    it('links over-capacity rows and undated work to their filtered task lists even while Review waits for dates', async () => {
        const { result } = scheduleWorkspace();
        services.gantt.getChart.mockResolvedValue({ iteration: ITERATION, tasks: [scheduledTask({ start_date: null, end_date: null })], schedule_result: result });
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 80, capacity_hours: 64 });
        const { user } = renderPlan();
        await screen.findByRole('list', { name: 'Checkpoints' });
        await user.click(toggle('Review'));
        expect(await screen.findByRole('link', { name: 'Person 1' })).toHaveAttribute('href', '/tasks?assignee=1&fromPlanStep=review&project=1&iteration=1');
        expect(screen.getByRole('link', { name: 'Tasks without dates: 1' })).toHaveAttribute('href', '/tasks?planningIssue=unscheduled&fromPlanStep=review&project=1&iteration=1');
        expect(stateText('review')).toBe('Waiting on checkpoint 5');
        expect(screen.getByText('4 of 6')).toBeVisible();
    });
});

describe('Apply follows the latest calculation inside Plan', () => {
    const REASON = 'Customer moved the launch';
    const OVERFLOW = 'committed_capacity_exceeded';
    const NEEDS_REASON = 'Apply is unavailable while this schedule adds to saved commitments. Write a rebaseline reason of at least 8 characters in the field below, then calculate the schedule again.';
    const UNCHECKED = 'This reason has not been checked yet. Calculate the schedule to check it before applying.';
    const REMOVED = 'The reason was removed or is now too short. Calculate the schedule again.';
    const STILL_BLOCKED = 'Even with this reason the schedule adds to saved commitments on the days listed below. Move work to other days or raise availability, then calculate the schedule again.';
    const BLOCKED = 'Apply is unavailable while the calculated schedule lists capacity issues that would refuse it. Resolve them, then calculate again.';
    const PLAN_CHANGED = 'Apply is unavailable because the plan changed after this calculation. Calculate the schedule again.';
    const PLAN_UNREAD = 'The plan could not be confirmed as unchanged. Calculate the schedule again to read it.';
    const CHECK_FAILED = 'The reason could not be checked. Calculate the schedule again.';
    const FORBIDDEN = 'You may not save new commitments for some of these tasks. Ask someone who can edit their project to apply the schedule.';
    const MOVED = 'Something this schedule depends on has changed. Calculate the schedule again.';
    const CHECKED = 'Calculated with this reason.';
    const CALCULATING = 'Calculating the schedule…';
    const ATTENTION = 'Capacity needs attention';
    const NOTES = 'Notes that do not stop Apply';
    const WITH_REMEDY = 'give a rebaseline reason';
    const REMEDY_WITHOUT_REASON = 'Move the new work to other days, accept resolved work that still holds those days, or raise this person’s availability on them.';

    const finding = (code: string, over: Partial<CapacityIssue> = {}): CapacityIssue => ({ profile_id: 4, code, profile_name: 'Sam Rivera',
        dates: ['2026-08-05'], date_ranges: [{ start_date: '2026-08-05', end_date: '2026-08-05' }], tasks: [], message: 'Server sentence.', ...over });
    const overflow = () => [finding(OVERFLOW)];
    const refusal = (status: number, code: string, message = 'No.') => () => Promise.reject({ response: { status, data: { detail: { code, message } } } });
    const failure = (status: number) => () => Promise.reject({ response: { status, data: {} } });
    const held = <T,>(value: T) => {
        let release!: () => void;
        const promise = new Promise<T>(resolve => { release = () => resolve(value); });
        return { promise, release: () => act(async () => release()) };
    };

    type Answer = SchedulePreviewResponse | Promise<SchedulePreviewResponse> | (() => Promise<SchedulePreviewResponse>);
    /** The schedule workspace with one answer for a calculation without a reason and one for a calculation with it. */
    const workspace = ({ base = [], checked = [] }: { base?: CapacityIssue[]; checked?: CapacityIssue[] } = {}) => {
        const { preview } = scheduleWorkspace();
        const answer = (issues: CapacityIssue[] = [], over: Partial<SchedulePreviewResponse> = {}): SchedulePreviewResponse => (
            { ...preview, ...over, schedule_result: { ...preview.schedule_result!, capacity_issues: issues } });
        const answers: { base: Answer; checked: Answer } = { base: answer(base), checked: answer(checked) };
        services.gantt.previewSchedule.mockImplementation(async (_id, _changes, _revision, rebaseline) => {
            const next = rebaseline ? answers.checked : answers.base;
            return typeof next === 'function' ? next() : next;
        });
        return { answer, answers };
    };

    const calculateButton = () => screen.getByRole('button', { name: 'Calculate schedule' });
    const applyButton = () => screen.getByRole('button', { name: 'Apply schedule' });
    const applyAbsent = () => expect(screen.queryByRole('button', { name: 'Apply schedule' })).not.toBeInTheDocument();
    const field = () => screen.getByRole('textbox', { name: 'Rebaseline reason' });
    const region = (name: string) => screen.getByRole('region', { name });
    const noRegion = (name: string) => expect(screen.queryByRole('region', { name })).not.toBeInTheDocument();
    const previews = () => services.gantt.previewSchedule.mock.calls;
    const reads = () => services.gantt.getChart.mock.calls.length;
    const BASE_CALL = [1, [], 7];
    const reasonCall = (reason: string) => [1, [], 7, { reason, expectedPlanningRevision: 19 }];
    const on = () => {
        expect(applyButton()).toBeEnabled();
        expect(applyButton()).not.toHaveAttribute('aria-describedby');
        expect(applyButton()).not.toHaveAttribute('title');
    };
    const off = (sentence: string) => {
        expect(applyButton()).toBeDisabled();
        expect(applyButton()).toHaveAccessibleDescription(sentence);
    };
    const offWithoutSentence = () => {
        expect(applyButton()).toBeDisabled();
        expect(applyButton()).not.toHaveAttribute('aria-describedby');
    };

    /** The region under the buttons that says why Apply is off: the one status with an id, on the page with or without a sentence. */
    const sentenceRegion = () => screen.getAllByRole('status').find(node => node.id)!;

    type User = ReturnType<typeof renderPlan>['user'];
    /** Presses Calculate and waits until the calculation, both its requests and any re-read, has ended. */
    const calculate = async (user: User) => {
        const button = await screen.findByRole('button', { name: 'Calculate schedule' });
        await user.click(button);
        await waitFor(() => expect(button).toBeEnabled());
    };
    /** Calculates, writes the reason and calculates again, so the shown answer was asked with it. */
    const checkReason = async (user: User, typed = REASON) => {
        await calculate(user);
        await user.type(field(), typed);
        await calculate(user);
    };
    const changeRevision = async (queryClient: ReturnType<typeof renderPlan>['queryClient'], revision: number) => {
        services.gantt.getChart.mockResolvedValue({ iteration: { ...ITERATION, revision }, tasks: [] });
        await act(() => queryClient.invalidateQueries({ queryKey: ['gantt'] }));
    };
    const failRead = async (queryClient: ReturnType<typeof renderPlan>['queryClient']) => {
        services.gantt.getChart.mockRejectedValue(new Error('offline'));
        await act(() => queryClient.invalidateQueries({ queryKey: ['gantt'] }));
    };

    it('applies a clean calculation with the revisions it was made from', async () => {
        workspace();
        const { user } = renderPlan();
        await calculate(user);
        expect(previews()).toEqual([BASE_CALL]);
        on();
        await user.click(applyButton());
        expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19]]);
    });

    it('asks for a reason where the schedule adds to saved commitments', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await calculate(user);
        expect(previews()).toEqual([BASE_CALL]);
        off(NEEDS_REASON);
        expect(within(region(ATTENTION)).getByRole('textbox', { name: 'Rebaseline reason' })).toBeEnabled();
    });

    it('asks nothing while a reason is typed and keeps Apply off until it is checked', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await calculate(user);
        await user.type(field(), REASON);
        off(UNCHECKED);
        expect(previews()).toEqual([BASE_CALL]);
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('checks the reason with the revisions of the first answer and applies exactly that', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user);
        expect(previews()).toEqual([BASE_CALL, BASE_CALL, reasonCall(REASON)]);
        on();
        expect(screen.getByText(CHECKED)).toBeVisible();
        expect(field()).toHaveValue(REASON);
        noRegion(ATTENTION);
        await user.click(applyButton());
        expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19, REASON]]);
    });

    it.each([
        ['in projects the caller cannot open', { hidden_task_count: 1 }, '1 more in projects you cannot open'],
        ['of another iteration', { hidden_task_count: 0, tasks: [{ task_id: 31, title: 'Elsewhere', status: 'planned', effort_hours: 4, iteration_id: 2,
            iteration_name: 'Other plan', baseline_start_date: '2026-08-05', baseline_end_date: '2026-08-05' }] }, 'Elsewhere (Other plan)'],
    ])('keeps an overflow held by work %s visible and blocking after the check', async (_case, over, shown) => {
        workspace({ base: overflow(), checked: [finding(OVERFLOW, over)] });
        const { user } = renderPlan();
        await checkReason(user);
        off(STILL_BLOCKED);
        expect(region(ATTENTION)).toHaveTextContent(shown);
        expect(region(ATTENTION)).toHaveTextContent(REMEDY_WITHOUT_REASON);
        expect(region(ATTENTION)).not.toHaveTextContent(WITH_REMEDY);
        expect(region(ATTENTION)).not.toContainElement(field());
        expect(field()).toHaveValue(REASON);
        await user.click(applyButton());
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it.each(['supplier_quota_overcommitted', 'future_capacity_issue'])('keeps Apply off for %s whatever the reason does', async code => {
        const other = finding(code, { message: 'Another finding.' });
        workspace({ base: [...overflow(), other], checked: [other] });
        const { user } = renderPlan();
        await checkReason(user);
        off(BLOCKED);
        expect(region(ATTENTION)).toHaveTextContent('Another finding.');
        expect(region(ATTENTION)).not.toHaveTextContent('saved commitments exceed');
        expect(field()).toHaveValue(REASON);
    });

    it('lists advisory findings apart and applies over them', async () => {
        workspace({ base: overflow(), checked: [finding('committed_capacity_preexisting'), finding('supplier_quota_drift', { message: 'Quota drift.' })] });
        const { user } = renderPlan();
        await checkReason(user);
        on();
        expect(region(NOTES)).toHaveTextContent('Sam Rivera’s saved commitments already exceed productive capacity');
        expect(region(NOTES)).toHaveTextContent('Quota drift.');
        noRegion(ATTENTION);
    });

    it.each(['supplier_quota_overcommitted', 'future_capacity_issue'])('separates a blocking %s from an advisory finding', async code => {
        workspace({ base: [finding(code, { message: 'Blocked.' }), finding('supplier_quota_drift', { message: 'Drift.' })] });
        const { user } = renderPlan();
        await calculate(user);
        off(BLOCKED);
        expect(region(ATTENTION)).toHaveTextContent('Blocked.');
        expect(region(ATTENTION)).not.toHaveTextContent('Drift.');
        expect(region(NOTES)).toHaveTextContent('Drift.');
        expect(region(NOTES)).not.toHaveTextContent('Blocked.');
    });

    it('sends no kept reason once the plan adds to no saved commitment', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user);
        answers.base = answer();
        await calculate(user);
        expect(previews().slice(3)).toEqual([BASE_CALL]);
        expect(screen.queryByRole('textbox', { name: 'Rebaseline reason' })).not.toBeInTheDocument();
        on();
        await user.click(applyButton());
        expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19]]);
    });

    it('keeps Apply off without a sentence for a run that failed without a finding', async () => {
        const { answer, answers } = workspace();
        const base = answer();
        answers.base = { ...base, schedule_result: { ...base.schedule_result!, success: false } };
        const { user } = renderPlan();
        await calculate(user);
        offWithoutSentence();
    });

    it('checks the reason again after an apply was refused for saved commitments', async () => {
        const { answer, answers } = workspace();
        services.gantt.schedule.mockRejectedValueOnce({ response: { status: 409, data: { detail: { code: OVERFLOW, message: 'Server sentence.',
            capacity_issues: overflow() } } } });
        const { user } = renderPlan();
        await calculate(user);
        await user.click(applyButton());
        await waitFor(() => expect(field()).toBeEnabled());
        applyAbsent();
        answers.base = answer(overflow());
        await user.type(field(), REASON);
        await calculate(user);
        expect(previews().slice(1)).toEqual([BASE_CALL, reasonCall(REASON)]);
        on();
        await user.click(applyButton());
        expect(services.gantt.schedule).toHaveBeenNthCalledWith(2, 1, 7, 19, REASON);
    });

    it.each([['seven characters', '1234567'], ['four characters of eight UTF-16 units', '\u{1F600}'.repeat(4)], ['only spaces', ' '.repeat(10)]])(
        'sends no reason of %s', async (_case, typed) => {
            workspace({ base: overflow() });
            const { user } = renderPlan();
            await checkReason(user, typed);
            expect(previews()).toEqual([BASE_CALL, BASE_CALL]);
            off(NEEDS_REASON);
        });

    it.each([['eight characters', '12345678'], ['eight characters of sixteen UTF-16 units', '\u{1F600}'.repeat(8)]])(
        'sends a reason of %s', async (_case, typed) => {
            workspace({ base: overflow() });
            const { user } = renderPlan();
            await checkReason(user, typed);
            expect(previews()).toEqual([BASE_CALL, BASE_CALL, reasonCall(typed)]);
            on();
            await user.click(applyButton());
            expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19, typed]]);
        });

    it('keeps the checked answer while only outer spaces change', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user);
        await user.type(field(), ' ');
        expect(field()).toHaveValue(`${REASON} `);
        on();
        expect(previews()).toHaveLength(3);
        await user.click(applyButton());
        expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19, REASON]]);
    });

    it('turns Apply off for an edited reason and on again for the checked one', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user);
        await user.type(field(), '!');
        off(UNCHECKED);
        expect(screen.queryByText(CHECKED)).not.toBeInTheDocument();
        await user.click(applyButton());
        expect(services.gantt.schedule).not.toHaveBeenCalled();
        await user.type(field(), '{Backspace}');
        on();
        expect(previews()).toHaveLength(3);
    });

    it('turns Apply off for a cleared or shortened reason', async () => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user);
        await user.clear(field());
        off(REMOVED);
        await user.type(field(), 'short');
        off(REMOVED);
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('turns Apply off when the revision moves, and calculates from the new one', async () => {
        const { answer, answers } = workspace();
        const { user, queryClient } = renderPlan();
        await calculate(user);
        await changeRevision(queryClient, 8);
        await waitFor(() => off(PLAN_CHANGED));
        answers.base = answer([], { input_revision: 8 });
        await calculate(user);
        expect(previews().slice(1)).toEqual([[1, [], 8]]);
        on();
    });

    it('does not offer an answer that arrives after the revision moved', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        const checked = held(answer());
        answers.checked = checked.promise;
        const { user, queryClient } = renderPlan();
        await calculate(user);
        await user.type(field(), REASON);
        await user.click(calculateButton());
        await waitFor(() => expect(previews()).toHaveLength(3));
        await changeRevision(queryClient, 8);
        await checked.release();
        await waitFor(() => expect(calculateButton()).toBeEnabled());
        await waitFor(() => off(PLAN_CHANGED));
    });

    it('does not show an answer that arrives for another iteration', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 7 }, { ...ITERATION, id: 2, revision: 7, name: 'Next plan' }]);
        const Navigation = () => {
            const navigate = useNavigate();
            return <>{[1, 2].map(id => <button key={id} type="button" onClick={() => navigate(`/plan?step=schedule&project=1&iteration=${id}`)}>Scope {id}</button>)}</>;
        };
        const { user } = renderWithProviders(<><PlanPage /><Navigation /><LocationProbe /></>, { initialEntries: [PLAN_ENTRY] });
        const open = async (id: number) => {
            await user.click(screen.getByRole('button', { name: `Scope ${id}` }));
            await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent(`iteration=${id}`));
            await waitFor(() => expect(calculateButton()).toBeEnabled());
        };
        await screen.findByRole('button', { name: 'Calculate schedule' });
        // Both iterations have been read, so the change of scope brings no loading state that would draw the section anew.
        await open(2);
        await open(1);
        const checked = held(answer());
        answers.checked = checked.promise;
        await calculate(user);
        await user.type(field(), REASON);
        await user.click(calculateButton());
        await waitFor(() => expect(previews()).toHaveLength(3));
        await open(2);
        await checked.release();
        expect(calculateButton()).toBeEnabled();
        applyAbsent();
        noRegion(ATTENTION);
        expect(screen.queryByRole('textbox', { name: 'Rebaseline reason' })).not.toBeInTheDocument();
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('offers no Apply while the check is unanswered and says that it is calculating', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        const checked = held(answer());
        answers.checked = checked.promise;
        const { user } = renderPlan();
        await calculate(user);
        await user.type(field(), REASON);
        await user.click(calculateButton());
        await waitFor(() => expect(previews()).toHaveLength(3));
        applyAbsent();
        expect(calculateButton()).toBeDisabled();
        expect(calculateButton()).toHaveAttribute('aria-busy', 'true');
        expect(screen.getByText(CALCULATING).closest('[role="status"]')).not.toBeNull();
        await checked.release();
        await waitFor(() => on());
        expect(screen.queryByText(CALCULATING)).not.toBeInTheDocument();
    });

    it('says that the commitments are not the caller’s to save, whatever the field then holds', async () => {
        const { answers } = workspace({ base: overflow() });
        answers.checked = refusal(403, 'permission_denied');
        const { user } = renderPlan();
        await checkReason(user);
        expect(screen.getByRole('alert')).toHaveTextContent(FORBIDDEN);
        expect(field()).toBeEnabled();
        expect(field()).toHaveValue(REASON);
        expect(region(ATTENTION)).not.toContainElement(field());
        expect(region(ATTENTION)).toHaveTextContent(REMEDY_WITHOUT_REASON);
        expect(region(ATTENTION)).not.toHaveTextContent(WITH_REMEDY);
        off(FORBIDDEN);
        await user.clear(field());
        off(FORBIDDEN);
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('words a refusal of a read-only credential as the rest of the app does', async () => {
        const { answers } = workspace({ base: overflow() });
        answers.checked = refusal(403, 'read_only_credential');
        const { user } = renderPlan();
        await checkReason(user);
        expect(screen.getByRole('alert')).toHaveTextContent('This session can only read. Changes are not allowed.');
        off(UNCHECKED);
        expect(screen.queryByText(FORBIDDEN)).not.toBeInTheDocument();
        expect(within(region(ATTENTION)).getByRole('textbox', { name: 'Rebaseline reason' })).toHaveValue(REASON);
    });

    it('keeps the first answer when the check fails and applies once a retry succeeds', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        let checks = 0;
        answers.checked = () => checks++ ? Promise.resolve(answer()) : failure(500)();
        const { user } = renderPlan();
        await checkReason(user);
        expect(screen.getByRole('alert')).toHaveTextContent(CHECK_FAILED);
        off(UNCHECKED);
        expect(field()).toHaveValue(REASON);
        await calculate(user);
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        on();
    });

    it('reads the plan again when the check meets a conflict', async () => {
        const { answers } = workspace({ base: overflow() });
        answers.checked = refusal(409, 'iteration_version_conflict', 'The iteration changed.');
        const { user } = renderPlan();
        await calculate(user);
        await user.type(field(), REASON);
        const before = reads();
        await calculate(user);
        expect(screen.getByRole('alert')).toHaveTextContent(CHECK_FAILED);
        expect(reads()).toBe(before + 1);
        off(UNCHECKED);
    });

    it('asks for a reason again when it is cleared after a failed check', async () => {
        const { answers } = workspace({ base: overflow() });
        answers.checked = failure(500);
        const { user } = renderPlan();
        await checkReason(user);
        await user.clear(field());
        off(NEEDS_REASON);
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('drops the earlier answer when a calculation fails', async () => {
        const { answers } = workspace();
        const { user } = renderPlan();
        await calculate(user);
        on();
        answers.base = failure(500);
        await calculate(user);
        expect(screen.getByRole('alert')).toHaveTextContent('The schedule could not be calculated. Try calculating again.');
        applyAbsent();
    });

    it('keeps Apply off while the plan cannot be read, and reads it with the next calculation', async () => {
        const { answer, answers } = workspace();
        const { user, queryClient } = renderPlan();
        await calculate(user);
        await failRead(queryClient);
        off(PLAN_UNREAD);
        let before = reads();
        await calculate(user);
        expect(reads()).toBe(before + 1);
        expect(previews().slice(1)).toEqual([BASE_CALL]);
        off(PLAN_UNREAD);
        services.gantt.getChart.mockResolvedValue({ iteration: { ...ITERATION, revision: 8 }, tasks: [] });
        answers.base = answer([], { input_revision: 8 });
        before = reads();
        await calculate(user);
        expect(reads()).toBe(before + 1);
        expect(previews().slice(2)).toEqual([[1, [], 8]]);
        on();
    });

    it('keeps Apply off without a sentence while the plan is being read', async () => {
        workspace();
        const { user, queryClient } = renderPlan();
        await calculate(user);
        const read = held({ iteration: { ...ITERATION, revision: 7 }, tasks: [] });
        services.gantt.getChart.mockImplementationOnce(() => read.promise);
        act(() => { void queryClient.invalidateQueries({ queryKey: ['gantt'] }); });
        await waitFor(() => offWithoutSentence());
        expect(sentenceRegion()).toBeEmptyDOMElement();
        await read.release();
        await waitFor(() => on());
    });

    it('turns Apply off when the session becomes read-only', async () => {
        workspace();
        let identity = memberIdentity({ access: 'full' });
        const view = renderWithProviders(<><PlanPage /><LocationProbe /></>, { initialEntries: [PLAN_ENTRY], identity: () => identity });
        await calculate(view.user);
        on();
        identity = memberIdentity({ access: 'observe' });
        view.rerender(<><PlanPage /><LocationProbe /></>);
        off('This session is read-only.');
        await view.user.click(applyButton());
        expect(services.gantt.schedule).not.toHaveBeenCalled();
    });

    it('words a plan that moved under an apply, and applies the next calculation', async () => {
        const { answer, answers } = workspace();
        services.gantt.schedule.mockRejectedValueOnce({ response: { status: 409, data: { detail: { code: 'planning_version_conflict', message: 'Shared availability changed.' } } } });
        await changeAppLanguage('ru');
        try {
            const { user } = renderPlan();
            const press = async () => {
                const button = await screen.findByRole('button', { name: 'Рассчитать расписание' });
                await waitFor(() => expect(button).toBeEnabled());
                await user.click(button);
                await waitFor(() => expect(button).toBeEnabled());
            };
            await press();
            await user.click(screen.getByRole('button', { name: 'Применить расписание' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('Изменилось то, от чего зависит это расписание. Рассчитайте расписание заново.');
            expect(document.body).not.toHaveTextContent('Shared availability changed.');
            expect(screen.queryByRole('button', { name: 'Применить расписание' })).not.toBeInTheDocument();
            answers.base = answer([], { input_planning_revision: 20 });
            await press();
            const apply = screen.getByRole('button', { name: 'Применить расписание' });
            expect(apply).toBeEnabled();
            await user.click(apply);
            expect(services.gantt.schedule).toHaveBeenNthCalledWith(2, 1, 7, 20);
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('words a plan that moved under a calculation and reads it again', async () => {
        const { answers } = workspace();
        answers.base = refusal(409, 'iteration_version_conflict', 'The iteration changed.');
        const { user } = renderPlan();
        await screen.findByRole('button', { name: 'Calculate schedule' });
        const before = reads();
        await calculate(user);
        expect(screen.getByRole('alert')).toHaveTextContent(MOVED);
        expect(reads()).toBe(before + 1);
        applyAbsent();
    });

    it.each([
        ['with spaces around it and inside', '  Customer  moved{Enter}the launch  ', '  Customer  moved\nthe launch  ', 'Customer  moved\nthe launch'],
    ])('checks and applies a reason %s without changing the field', async (_case, keys, kept, sent) => {
        workspace({ base: overflow() });
        const { user } = renderPlan();
        await checkReason(user, keys);
        expect(field()).toHaveValue(kept);
        expect(previews().slice(2)).toEqual([reasonCall(sent)]);
        await user.click(applyButton());
        expect(services.gantt.schedule.mock.calls).toEqual([[1, 7, 19, sent]]);
    });

    it('says why Apply is off in a region that stays on the page', async () => {
        const { answer, answers } = workspace({ base: overflow() });
        const checked = held(answer());
        answers.checked = checked.promise;
        const { user } = renderPlan();
        await screen.findByRole('button', { name: 'Calculate schedule' });
        const regions = screen.getAllByRole('status');
        await calculate(user);
        const container = document.getElementById(applyButton().getAttribute('aria-describedby')!)!;
        expect(regions).toContain(container);
        expect(container).toHaveAttribute('role', 'status');
        const says = (sentence: string) => {
            off(sentence);
            expect(within(container).getByText(sentence)).toBeVisible();
            expect(applyButton()).toHaveAttribute('aria-describedby', container.id);
            expect(document.getElementById(container.id)).toBe(container);
        };
        says(NEEDS_REASON);
        await user.type(field(), REASON);
        says(UNCHECKED);
        await user.click(calculateButton());
        await waitFor(() => expect(previews()).toHaveLength(3));
        expect(container).toBeInTheDocument();
        expect(container).toBeEmptyDOMElement();
        expect(screen.getByText(CALCULATING).closest('[role="status"]')).not.toBeNull();
        await checked.release();
        await waitFor(() => on());
        expect(container).toBeEmptyDOMElement();
        expect(screen.getByText(CHECKED).closest('[role="status"]')).not.toBeNull();
        await user.type(field(), '!');
        says(UNCHECKED);
    });

    it('announces a refused check', async () => {
        const { answers } = workspace({ base: overflow() });
        answers.checked = refusal(403, 'permission_denied');
        const { user } = renderPlan();
        await checkReason(user);
        expect(screen.getByRole('alert')).toHaveTextContent(FORBIDDEN);
        const container = document.getElementById(applyButton().getAttribute('aria-describedby')!)!;
        expect(container).toHaveAttribute('role', 'status');
        expect(within(container).getByText(FORBIDDEN)).toBeVisible();
    });

    describe('in Russian', () => {
        const RU = 'Заказчик перенёс запуск';
        const NAMES = { calculate: 'Рассчитать расписание', apply: 'Применить расписание', reason: 'Причина пересмотра базового плана' };
        beforeEach(async () => { await changeAppLanguage('ru'); });
        afterEach(async () => { await changeAppLanguage('en'); });

        const russianApply = () => screen.getByRole('button', { name: NAMES.apply });
        const russianField = () => screen.getByRole('textbox', { name: NAMES.reason });
        const press = async (user: User) => {
            const button = await screen.findByRole('button', { name: NAMES.calculate });
            await user.click(button);
            await waitFor(() => expect(button).toBeEnabled());
        };
        const check = async (user: User) => {
            await press(user);
            await user.type(russianField(), RU);
            await press(user);
        };
        const offInRussian = (sentence: string) => {
            expect(russianApply()).toBeDisabled();
            expect(russianApply()).toHaveAccessibleDescription(sentence);
        };

        it('says before the check that the reason is unchecked and after it what still blocks', async () => {
            workspace({ base: overflow(), checked: [finding(OVERFLOW, { hidden_task_count: 1 })] });
            const { user } = renderPlan();
            await press(user);
            await user.type(russianField(), RU);
            offInRussian('Эта причина ещё не проверена. Рассчитайте расписание, чтобы проверить её перед применением.');
            await press(user);
            offInRussian('Даже с этой причиной расписание увеличивает сохранённые обязательства в дни, указанные ниже. Перенесите работу на другие дни или увеличьте доступность, затем рассчитайте расписание заново.');
            expect(screen.getByText('Рассчитано с этой причиной.').closest('[role="status"]')).not.toBeNull();
        });

        it('words a refused check', async () => {
            const forbidden = 'Вы не можете сохранять новые обязательства для части этих задач. Попросите того, кто может редактировать их проект, применить расписание.';
            const { answers } = workspace({ base: overflow() });
            answers.checked = refusal(403, 'permission_denied');
            const { user } = renderPlan();
            await check(user);
            expect(screen.getByRole('alert')).toHaveTextContent(forbidden);
            offInRussian(forbidden);
        });

        it('words a failed check', async () => {
            const { answers } = workspace({ base: overflow() });
            answers.checked = failure(500);
            const { user } = renderPlan();
            await check(user);
            expect(screen.getByRole('alert')).toHaveTextContent('Не удалось проверить причину. Рассчитайте расписание заново.');
        });

        it('words a removed reason', async () => {
            workspace({ base: overflow() });
            const { user } = renderPlan();
            await check(user);
            await user.clear(russianField());
            offInRussian('Причину удалили, или она стала слишком короткой. Рассчитайте расписание заново.');
        });

        it('words a plan that changed after the calculation', async () => {
            workspace();
            const { user, queryClient } = renderPlan();
            await press(user);
            await changeRevision(queryClient, 8);
            await waitFor(() => offInRussian('Применить нельзя: план изменился после этого расчёта. Рассчитайте расписание заново.'));
        });

        it('words a plan that cannot be read', async () => {
            workspace();
            const { user, queryClient } = renderPlan();
            await press(user);
            await failRead(queryClient);
            offInRussian('Не удалось убедиться, что план не изменился. Рассчитайте расписание заново, чтобы прочитать его.');
        });

        it('heads the advisory findings', async () => {
            workspace({ base: overflow(), checked: [finding('supplier_quota_drift', { message: 'Quota drift.' })] });
            const { user } = renderPlan();
            await check(user);
            expect(region('Замечания, которые не мешают применению')).toHaveTextContent('Quota drift.');
        });

        it('says that it is calculating', async () => {
            const { answer, answers } = workspace();
            const first = held(answer());
            answers.base = first.promise;
            const { user } = renderPlan();
            await user.click(await screen.findByRole('button', { name: NAMES.calculate }));
            expect(screen.getByText('Расчёт расписания…').closest('[role="status"]')).not.toBeNull();
            await first.release();
            await waitFor(() => expect(russianApply()).toBeEnabled());
        });
    });
});

describe('refresh inside Plan', () => {
    it('preserves refreshed current workload when an accepted older dry run arrives', async () => {
        const assigned = plannedTask(2, { assignee: capacityRow(1, 'human'), effort_hours: 40, effort_days: 5 });
        const tasks = workWorkspace([plannedTask(1), assigned]);
        let revision = 7;
        let load = 40;
        services.iterations.getAll.mockImplementation(async () => [{ ...ITERATION, revision }]);
        services.iterations.getById.mockImplementation(async () => ({ ...ITERATION, revision }));
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? load : 0, capacity_hours: 32 }));
        let finish!: () => void;
        services.tasks.runBulkOperation.mockImplementation(async (request: TaskBulkOperationRequest) => {
            const captured = revision;
            const response = { requested_count: 1, succeeded_count: 1, failed_count: 0, dry_run: request.dry_run,
                task_versions: request.expected_versions, input_revisions: { 1: captured },
                results: [{ task_id: 1, outcome: request.dry_run ? 'would_update' : 'updated', warnings: [], changes: {}, task: { ...tasks[0], iteration_revision: captured + 1 } }] };
            if (request.dry_run && captured === 7) return new Promise(resolve => { finish = () => resolve(response); });
            return response;
        });
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 40 h of 32 h')).toBeVisible();
        tasks[1] = { ...assigned, status: 'closed' }; load = 0;
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        await waitFor(() => expect(finish).toBeDefined());
        expect(services.tasks.runBulkOperation).toHaveBeenCalledWith(expect.objectContaining({ dry_run: true, expected_revisions: { 1: 7 }, expected_versions: { 1: 1 } }));
        tasks[1] = { ...assigned, status: 'planned', version: 2 }; load = 40; revision = 8;
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(queryClient.getQueryData<{ id: number; revision: number }[]>(['iterations'])?.find(item => item.id === 1)?.revision).toBe(8);
        expect(screen.getByText('Current load: 40 h of 32 h')).toBeVisible();
        await act(async () => { finish(); });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Preview assignments' })).toBeEnabled());
        expect(screen.getByText('Current load: 40 h of 32 h')).toBeVisible();
        const cached = queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey);
        expect(cached?.workloads.find(row => row.team_member_id === 1)?.allocated_hours).toBe(40);
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        expect(await screen.findByText('Exceeds capacity')).toBeVisible();
        await user.click(await screen.findByRole('button', { name: 'Assign 1 task' }));
        expect(services.tasks.runBulkOperation).toHaveBeenLastCalledWith(expect.objectContaining({ dry_run: false, expected_revisions: { 1: 8 } }));
    });

    it.each(['task version', 'unmount'])('discards pending preview publications after %s changes', async (change) => {
        const tasks = workWorkspace([plannedTask(1)]);
        services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 7 }]);
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, allocated_hours: 40, capacity_hours: 32 });
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 40 h of 32 h')).toBeVisible();
        let finish!: () => void;
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, allocated_hours: 0, capacity_hours: 32 });
        services.tasks.runBulkOperation.mockImplementationOnce((...args) => new Promise(resolve => {
            void Promise.resolve(original(...args)).then(value => { finish = () => resolve(value); });
        }));
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        await waitFor(() => expect(finish).toBeDefined());
        if (change === 'task version') {
            tasks[0] = { ...tasks[0], version: 2 };
            services.team.getWorkload.mockResolvedValue({ team_member_id: 1, allocated_hours: 40, capacity_hours: 32 });
            await user.click(screen.getByRole('button', { name: 'Refresh' }));
            expect(await screen.findByText('Planning data updated.')).toBeVisible();
        } else {
            await user.click(toggle('Blockers'));
        }
        await act(async () => { finish(); });
        const cached = queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey);
        expect(cached?.workloads[0].allocated_hours).toBe(40);
        if (change === 'task version') {
            expect(screen.getByText('Current load: 40 h of 32 h')).toBeVisible();
            expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
            await waitFor(() => expect(screen.getByRole('button', { name: 'Preview assignments' })).toBeEnabled());
            await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
            expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        }
    });

    it.each(['equal selected read', 'cache catches up'])('keeps a matching pending preview when %s and an unselected row refresh', async (scenario) => {
        workWorkspace([plannedTask(1)]);
        services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 7 }]);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 40 : 0, capacity_hours: 60 }));
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 40 h of 60 h')).toBeVisible();
        const selected = scenario === 'equal selected read' ? 40 : 0;
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? selected : 40, capacity_hours: 60 }));
        let finish!: () => void;
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        services.tasks.runBulkOperation.mockImplementationOnce((...args) => new Promise(resolve => {
            void Promise.resolve(original(...args)).then(value => { finish = () => resolve(value); });
        }));
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        await waitFor(() => expect(finish).toBeDefined());
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(await screen.findByText(`Current load: ${selected} h of 60 h`)).toBeVisible();
        await act(async () => { finish(); });
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        const cached = queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey);
        expect(cached?.workloads.find(row => row.team_member_id === 2)?.allocated_hours).toBe(40);
        await user.click(screen.getByRole('button', { name: 'Assign 1 task' }));
        expect(services.tasks.runBulkOperation).toHaveBeenLastCalledWith(expect.objectContaining({ dry_run: false, expected_versions: { 1: 1 }, expected_revisions: { 1: 7 } }));
    });

    it.each(['selected read', 'dry run', 'selected conflict'])('reconciles an overlapping options read during %s', async (stage) => {
        workWorkspace([plannedTask(1)]);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 40 : 0, capacity_hours: 60 }));
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 40 h of 60 h')).toBeVisible();
        let finishWorkload!: (value: { team_member_id: number; allocated_hours: number; capacity_hours: number }) => void;
        let finishDryRun!: (value: Awaited<ReturnType<typeof services.tasks.runBulkOperation>>) => void;
        const originalBulk = services.tasks.runBulkOperation.getMockImplementation()!;
        if (stage === 'dry run') {
            services.tasks.runBulkOperation.mockImplementationOnce((...args) => new Promise(resolve => {
                void Promise.resolve(originalBulk(...args)).then(value => { finishDryRun = () => resolve(value); });
            }));
            services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 40, capacity_hours: 60 }));
        } else {
            services.team.getWorkload.mockImplementationOnce(() => new Promise(resolve => { finishWorkload = resolve; }));
        }
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        if (stage === 'dry run') await waitFor(() => expect(finishDryRun).toBeDefined());
        else await waitFor(() => expect(finishWorkload).toBeDefined());
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? (stage === 'selected conflict' ? 30 : 40) : 40, capacity_hours: 60 }));
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        if (stage === 'dry run') await act(async () => { finishDryRun(undefined as never); });
        else await act(async () => { finishWorkload({ team_member_id: 1, allocated_hours: 0, capacity_hours: 60 }); });
        if (stage === 'selected conflict') {
            expect(await screen.findByText('Current load: 30 h of 60 h')).toBeVisible();
            await waitFor(() => expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument());
        } else {
            expect(await screen.findByText('Current load: 0 h of 60 h')).toBeVisible();
            expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
            const cached = queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey);
            expect(cached?.workloads.find(row => row.team_member_id === 2)?.allocated_hours).toBe(40);
        }
    });

    it('does not publish an old selected row when recommendations change during preview', async () => {
        workWorkspace([plannedTask(1)]);
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        let finish!: (value: { team_member_id: number; allocated_hours: number; capacity_hours: number }) => void;
        services.team.getWorkload.mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        await waitFor(() => expect(finish).toBeDefined());
        services.tasks.getAssigneeRecommendations.mockResolvedValue([{ team_member_id: 2, score: 90 }]);
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(await screen.findByText('Recommended: Agent 2')).toBeVisible();
        await act(async () => { finish({ team_member_id: 1, allocated_hours: 0, capacity_hours: 60 }); });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Preview assignments' })).toBeEnabled());
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        const cached = queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey);
        expect(cached?.workloads.find(row => row.team_member_id === 1)?.allocated_hours).toBe(20);
        services.tasks.getAssigneeRecommendations.mockResolvedValue([{ team_member_id: 1, score: 90 }]);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 20, capacity_hours: 60 }));
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
    });

    it('rejects a preview read older than the iteration revision already observed by Plan', async () => {
        workWorkspace([plannedTask(1)]);
        services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 8 }]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        expect(await screen.findByRole('alert')).toBeVisible();
        expect(services.tasks.runBulkOperation).not.toHaveBeenCalled();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
    });

    it('rejects a dry run with a changed iteration fence', async () => {
        workWorkspace([plannedTask(1)]);
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        services.tasks.runBulkOperation.mockImplementationOnce(async (...args) => ({ ...await original(...args), input_revisions: { 1: 8 } }));
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        expect(await screen.findByRole('alert')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
    });

    it.each(['missing iteration revision', 'missing input revisions', 'missing task versions', 'changed task version', 'rejected dry run'])('rejects %s during preview', async (failure) => {
        workWorkspace([plannedTask(1)]);
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        if (failure === 'missing iteration revision') services.iterations.getById.mockResolvedValueOnce(ITERATION);
        else if (failure === 'rejected dry run') services.tasks.runBulkOperation.mockRejectedValueOnce(new Error('Revision conflict'));
        else services.tasks.runBulkOperation.mockImplementationOnce(async (...args) => {
            const response = await original(...args);
            if (failure === 'missing input revisions') return { ...response, input_revisions: undefined };
            if (failure === 'missing task versions') return { ...response, task_versions: undefined };
            return { ...response, task_versions: { 1: 2 } };
        });
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        expect(await screen.findByRole('alert')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        if (failure === 'missing iteration revision') expect(services.tasks.runBulkOperation).not.toHaveBeenCalled();
    });

    it.each(['iteration', 'task'])('withdraws a preview when an updated %s revision reaches Plan', async (kind) => {
        const tasks = workWorkspace([plannedTask(1)]);
        services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 7 }]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        if (kind === 'iteration') services.iterations.getAll.mockResolvedValue([{ ...ITERATION, revision: 8 }]);
        else tasks[0] = { ...tasks[0], version: 2 };
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        if (kind === 'iteration') {
            const previous = await services.tasks.runBulkOperation.mock.results[0].value;
            services.iterations.getById.mockResolvedValue({ ...ITERATION, revision: 8 });
            services.tasks.runBulkOperation.mockResolvedValueOnce({ ...previous, input_revisions: { 1: 8 } });
        }
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        expect(services.tasks.runBulkOperation).toHaveBeenLastCalledWith(expect.objectContaining({
            dry_run: true, expected_versions: { 1: kind === 'task' ? 2 : 1 }, expected_revisions: { 1: kind === 'iteration' ? 8 : 7 },
        }));
    });

    it('lets the server reject an unobserved revision change on Apply', async () => {
        workWorkspace([plannedTask(1)]);
        const original = services.tasks.runBulkOperation.getMockImplementation()!;
        services.tasks.runBulkOperation.mockImplementation(async request => {
            if (!request.dry_run) throw { response: { status: 409, data: { detail: 'Iteration changed' } } };
            return original(request);
        });
        const { user } = renderPlan(BLOCKERS_ENTRY);
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        await user.click(button);
        await user.click(await screen.findByRole('button', { name: 'Assign 1 task' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Iteration changed');
        expect(services.tasks.runBulkOperation).toHaveBeenLastCalledWith(expect.objectContaining({ dry_run: false, expected_revisions: { 1: 7 }, expected_versions: { 1: 1 } }));
        await waitFor(() => expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument());
    });

    it.each(['checkpoint', 'iteration', 'project iteration'])('confines a pending preview across %s navigation', async (destination) => {
        workWorkspace([plannedTask(1)]);
        const next = { ...ITERATION, id: 2, project_id: destination === 'project iteration' ? 2 : 1, name: 'Next plan' };
        services.iterations.getAll.mockResolvedValue([ITERATION, next]);
        services.tasks.getByIteration.mockImplementation(async (id: number) => [plannedTask(id, { iteration_id: id, project_id: id === 2 ? next.project_id : 1 })]);
        let finish!: (value: { team_member_id: number; allocated_hours: number; capacity_hours: number }) => void;
        const Navigation = () => {
            const navigate = useNavigate();
            return <button type="button" onClick={() => navigate(`/plan?step=blockers&project=${next.project_id}&iteration=2`)}>Next scope</button>;
        };
        const { user } = renderWithProviders(<><PlanPage /><Navigation /><LocationProbe /></>, { initialEntries: [BLOCKERS_ENTRY] });
        const button = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(button).toBeEnabled());
        services.team.getWorkload.mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
        await user.click(button);
        await waitFor(() => expect(finish).toBeDefined());
        if (destination === 'checkpoint') await user.click(toggle('Review'));
        else await user.click(screen.getByRole('button', { name: 'Next scope' }));
        if (destination === 'checkpoint') await user.click(toggle('Blockers'));
        else await waitFor(() => expect(screen.getByTestId('location')).toHaveTextContent(`project=${next.project_id}&iteration=2`));
        expect(await screen.findByRole('button', { name: 'Preview assignments' })).toBeEnabled();
        await act(async () => { finish({ team_member_id: 1, allocated_hours: 0, capacity_hours: 60 }); });
        await waitFor(() => expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument());
        const scopedBlockers = within(section('blockers'));
        expect(scopedBlockers.getByText('Current load: 20 h of 60 h')).toBeVisible();
        expect(scopedBlockers.getByText(`Work item ${destination === 'checkpoint' ? 1 : 2}`)).toBeInTheDocument();
        const link = scopedBlockers.getAllByRole('link', { name: 'Open in Tasks selection mode' })[0];
        expect(link).toHaveAttribute('href', expect.stringContaining(`iteration=${destination === 'checkpoint' ? 1 : 2}`));
        expect(link).toHaveAttribute('href', expect.stringContaining(`project=${destination === 'checkpoint' ? 1 : next.project_id}`));
    });

    it('keeps a preview when the cache catches up to its fresh workload', async () => {
        workWorkspace([plannedTask(1)]);
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 20 h of 60 h')).toBeVisible();
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 8, capacity_hours: 60 }));
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(screen.getByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
    });

    it('keeps Apply when polling catches up on the selected row and changes an unselected row', async () => {
        workWorkspace([plannedTask(1)]);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 40 : 0, capacity_hours: 60 }));
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 40 h of 60 h')).toBeVisible();
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 40, capacity_hours: 60 }));
        await user.click(screen.getByRole('button', { name: 'Preview assignments' }));
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        await waitFor(() => expect(queryClient.getQueryData<{ workloads: { team_member_id: number; allocated_hours: number }[] }>(
            queryClient.getQueryCache().find({ queryKey: ['plan-assignment', 1], exact: false })!.queryKey,
        )?.workloads.find(row => row.team_member_id === 2)?.allocated_hours).toBe(40));
        expect(await screen.findByText('Current load: 0 h of 60 h')).toBeVisible();
        expect(screen.getByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        await user.click(screen.getByRole('button', { name: 'Assign 1 task' }));
        await waitFor(() => expect(services.tasks.runBulkOperation).toHaveBeenCalledWith(expect.objectContaining({
            dry_run: false, task_ids: [1], expected_versions: { 1: 1 }, expected_revisions: { 1: 7 },
        })));
    });

    it('refreshes the checkpoint open after base reads settle', async () => {
        workWorkspace([plannedTask(1)]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        let finishTasks!: (tasks: Task[]) => void;
        services.tasks.getByIteration.mockImplementationOnce(() => new Promise(resolve => { finishTasks = resolve; }));
        services.tasks.getAssigneeRecommendations.mockRejectedValue(new Error('Obsolete recommendation'));
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        await user.click(toggle('Review'));
        finishTasks([plannedTask(1)]);
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(screen.queryByText('Some planning data could not be refreshed. Try again.')).not.toBeInTheDocument();
        expect(services.tasks.getAssigneeRecommendations).toHaveBeenCalledTimes(1);
    });

    it('ignores a checkpoint read failure after leaving that checkpoint', async () => {
        workWorkspace([plannedTask(1)]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        let failRecommendation!: (error: Error) => void;
        services.tasks.getAssigneeRecommendations.mockImplementationOnce(() => new Promise((_resolve, reject) => { failRecommendation = reject; }));
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        await waitFor(() => expect(failRecommendation).toBeDefined());
        await user.click(toggle('Review'));
        failRecommendation(new Error('Obsolete recommendation'));
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(screen.queryByText('Some planning data could not be refreshed. Try again.')).not.toBeInTheDocument();
    });

    it('refreshes after an unassigned task and a team row are removed', async () => {
        const tasks = workWorkspace([plannedTask(1), plannedTask(2)]);
        const rows = [capacityRow(1, 'human'), capacityRow(2, 'agent')];
        services.team.getByIteration.mockImplementation(async () => [...rows]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Recommended: Person 1')).toBeVisible();
        tasks.splice(1, 1);
        rows.splice(1, 1);
        services.tasks.getAssigneeRecommendations.mockImplementation(async (id: number) => {
            if (id === 2) throw new Error('Deleted task');
            return [{ team_member_id: 1, score: 90 }];
        });
        services.team.getWorkload.mockImplementation(async (id: number) => {
            if (id === 2) throw new Error('Deleted member');
            return { team_member_id: id, allocated_hours: 20, capacity_hours: 60 };
        });
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(screen.queryByText('Some planning data could not be refreshed. Try again.')).not.toBeInTheDocument();
        expect(screen.getByText('Code · 1 task')).toBeVisible();
    });

    it('keeps an assignment preview across an unchanged background read and discards it when workload changes', async () => {
        workWorkspace([plannedTask(1)]);
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        await user.click(preview);
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeVisible();
        await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' });
        expect(screen.getByRole('button', { name: 'Assign 1 task' })).toBeVisible();
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: 30, capacity_hours: 60 }));
        await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' });
        await waitFor(() => expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument());
    });

    it('requires a new preview after selected workload changes and reverts', async () => {
        workWorkspace([plannedTask(1)]);
        const { user, queryClient } = renderPlan(BLOCKERS_ENTRY);
        const preview = await screen.findByRole('button', { name: 'Preview assignments' });
        await waitFor(() => expect(preview).toBeEnabled());
        await user.click(preview);
        expect(await screen.findByRole('button', { name: 'Assign 1 task' })).toBeEnabled();
        expect(services.tasks.runBulkOperation).toHaveBeenCalledTimes(1);
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: 30, capacity_hours: 60 }));
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(await screen.findByText('Current load: 30 h of 60 h')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: 20, capacity_hours: 60 }));
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['plan-assignment', 1], type: 'active' }); });
        expect(await screen.findByText('Current load: 20 h of 60 h')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Assign 1 task' })).not.toBeInTheDocument();
        expect(services.tasks.runBulkOperation).toHaveBeenCalledTimes(1);
        await user.click(preview);
        const apply = await screen.findByRole('button', { name: 'Assign 1 task' });
        expect(apply).toBeEnabled();
        expect(services.tasks.runBulkOperation).toHaveBeenCalledTimes(2);
        await user.click(apply);
        await waitFor(() => expect(services.tasks.runBulkOperation).toHaveBeenCalledWith(expect.objectContaining({ dry_run: false })));
    });

    it('refreshes visible team workload without refetching obsolete assignment queries', async () => {
        capacityWorkspace([capacityRow(1, 'human')]);
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, allocated_hours: 40, capacity_hours: 64 });
        const { user, queryClient } = renderPlan('/plan?step=team&project=1&iteration=1');
        const table = await screen.findByRole('table');
        expect(await within(table).findByText('40 h of 64 h')).toBeVisible();
        const obsolete = vi.fn().mockRejectedValue(new Error('Deleted task'));
        await queryClient.fetchQuery({ queryKey: ['plan-assignment', 2, [99]], queryFn: obsolete }).catch(() => {});
        obsolete.mockClear();
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, allocated_hours: 0, capacity_hours: 64 });
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(await within(table).findByText('0 h of 64 h')).toBeVisible();
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
        expect(obsolete).not.toHaveBeenCalled();
    });

    it('refreshes assignment loads and recommendations when assigned work changes', async () => {
        workWorkspace([plannedTask(1)]);
        const { user } = renderPlan(BLOCKERS_ENTRY);
        expect(await screen.findByText('Current load: 20 h of 60 h')).toBeVisible();
        expect(screen.getByText('Recommended: Person 1')).toBeVisible();
        services.team.getWorkload.mockImplementation(async (id: number) => ({ team_member_id: id, allocated_hours: id === 1 ? 0 : 8, capacity_hours: 60 }));
        let finishRead!: (value: { team_member_id: number; score: number }[]) => void;
        services.tasks.getAssigneeRecommendations.mockImplementation(() => new Promise(resolve => { finishRead = resolve; }));
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        expect(screen.getByRole('button', { name: 'Refreshing…' })).toBeDisabled();
        finishRead([{ team_member_id: 2, score: 90 }]);
        expect(await screen.findByText('Current load: 8 h of 60 h')).toBeVisible();
        expect(screen.getByText('Recommended: Agent 2')).toBeVisible();
        services.tasks.getAssigneeRecommendations.mockRejectedValue(new Error('Unavailable'));
        await user.click(await screen.findByRole('button', { name: 'Refresh' }));
        expect(await screen.findByText('Some planning data could not be refreshed. Try again.')).toBeVisible();
    });
    it('re-reads the Schedule hours per assignee on Refresh, so work added elsewhere shows without a reload', async () => {
        scheduleWorkspace();
        const { user } = renderPlan();
        await user.click(await screen.findByRole('button', { name: 'Calculate schedule' }));
        const hoursTable = () => screen.getByRole('table', { name: 'Hours against capacity per assignee' });
        expect(await screen.findByRole('table', { name: 'Hours against capacity per assignee' })).toBeVisible();
        expect(within(hoursTable()).getByText('40 h')).toBeVisible();
        services.team.getWorkload.mockResolvedValue({ team_member_id: 1, name: 'Person 1', allocated_hours: 52, capacity_hours: 64 });
        await user.click(screen.getByRole('button', { name: 'Refresh' }));
        await waitFor(() => expect(within(hoursTable()).getByText('52 h')).toBeVisible());
        expect(within(hoursTable()).queryByText('40 h')).not.toBeInTheDocument();
        expect(await screen.findByText('Planning data updated.')).toBeVisible();
    });
});

describe('Plan in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const observer = memberIdentity({ access: 'observe' });
    const editor = memberIdentity({ access: 'full' });
    const openClosure = { can_manage: true, revision: 4, closed_on: null, released_hours: null, blocking_tasks: {} };
    type Area = {
        area: string; entry: string; setup: () => void;
        buttons: string[]; fields?: RegExp[];
        menus?: { trigger: string; items: string[] }[];
    };
    const AREAS: Area[] = [
        { area: 'iteration', entry: '/plan?step=iteration&project=1&iteration=1',
            setup: () => services.iterations.getPlanningReadiness.mockResolvedValue({ ...FIXTURES.empty, closure: openClosure }),
            buttons: ['Close iteration', 'Edit iteration', 'New iteration'] },
        { area: 'capacity', entry: '/plan?step=team&project=1&iteration=1', setup: () => { capacityWorkspace([capacityRow(1, 'human')]); },
            buttons: ['Add capacity', 'Connect an agent'],
            menus: [{ trigger: 'Capacity actions', items: ['Import capacity', 'Import CSV'] },
                { trigger: 'Actions for Person 1', items: ['Edit', 'Time off', 'Remove'] }] },
        { area: 'work', entry: '/plan?step=work&project=1&iteration=1', setup: () => { workWorkspace([]); },
            buttons: ['New task', 'Add from backlog', 'Import tasks'] },
        { area: 'blockers', entry: BLOCKERS_ENTRY,
            setup: () => { workWorkspace([plannedTask(1), plannedTask(2, { effort_days: null, effort_hours: null })]); },
            buttons: ['Preview assignments'], fields: [/Assignee for Code/, /Work item 2.*Effort \(hours\)/] },
        { area: 'schedule', entry: PLAN_ENTRY, setup: () => { scheduleWorkspace(); }, buttons: ['Calculate schedule'] },
        { area: 'review', entry: '/plan?step=review&project=1&iteration=1',
            setup: () => services.iterations.getPlanningReadiness.mockResolvedValue(FIXTURES.sixOfSix), buttons: ['Create share link'] },
    ];
    const renderAs = (entry: string, identity: ReturnType<typeof memberIdentity>) =>
        renderWithProviders(<><PlanPage /><LocationProbe /></>, { initialEntries: [entry], identity });

    it.each(AREAS)('disables the $area controls and says why', async ({ entry, setup, buttons, fields = [], menus = [] }) => {
        setup();
        const { user } = renderAs(entry, observer);
        for (const name of buttons) {
            const button = await screen.findByRole('button', { name });
            expect(button, name).toBeDisabled();
            expect(button, name).toHaveAccessibleDescription(READ_ONLY);
        }
        for (const name of fields) {
            const field = await screen.findByLabelText(name);
            expect(field, String(name)).toBeDisabled();
            expect(field, String(name)).toHaveAccessibleDescription(expect.stringContaining(READ_ONLY));
        }
        for (const menu of menus) {
            await user.click(screen.getByRole('button', { name: menu.trigger }));
            for (const name of menu.items) {
                const item = screen.getByRole('menuitem', { name });
                expect(item, name).toHaveAttribute('aria-disabled', 'true');
                expect(item, name).toHaveAccessibleDescription(READ_ONLY);
            }
            await user.keyboard('{Escape}');
        }
        // Said once on the page as well as on each control.
        expect(screen.getAllByText(READ_ONLY).some(element => element.tagName === 'P')).toBe(true);
        expect(services.team.create).not.toHaveBeenCalled();
        expect(services.gantt.previewSchedule).not.toHaveBeenCalled();
        expect(services.tasks.runBulkOperation).not.toHaveBeenCalled();
        expect(services.share.create).not.toHaveBeenCalled();
    });

    it.each(AREAS)('leaves the $area controls working in an editable session', async ({ entry, setup, buttons, fields = [], menus = [] }) => {
        setup();
        const { user } = renderAs(entry, editor);
        for (const name of buttons) {
            const button = await screen.findByRole('button', { name });
            await waitFor(() => expect(button, name).toBeEnabled());
            expect(button, name).not.toHaveAccessibleDescription(READ_ONLY);
        }
        for (const name of fields) expect(await screen.findByLabelText(name), String(name)).toBeEnabled();
        for (const menu of menus) {
            await user.click(screen.getByRole('button', { name: menu.trigger }));
            for (const name of menu.items) expect(screen.getByRole('menuitem', { name }), name).not.toHaveAttribute('aria-disabled');
            await user.keyboard('{Escape}');
        }
        expect(screen.queryByText(READ_ONLY)).not.toBeInTheDocument();
    });

    it.each([[observer, false], [editor, true]] as const)('opens the Connect an agent drawer from a link only in an editable session (%#)', async (identity, opens) => {
        capacityWorkspace([capacityRow(1, 'human')]);
        renderAs('/plan?step=team&project=1&iteration=1&connect=1', identity);
        await screen.findByRole('button', { name: 'Add capacity' });
        if (opens) expect(await screen.findByRole('dialog', { name: 'Connect an agent' })).toBeInTheDocument();
        else expect(screen.queryByRole('dialog', { name: 'Connect an agent' })).not.toBeInTheDocument();
    });

    it('gives the reason in Russian', async () => {
        await changeAppLanguage('ru');
        try {
            workWorkspace([]);
            renderAs('/plan?step=work&project=1&iteration=1', observer);
            const newTask = await screen.findByRole('button', { name: 'Новая задача' });
            expect(newTask).toBeDisabled();
            expect(newTask).toHaveAccessibleDescription('Этот сеанс только для чтения.');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('keeps an existing share link readable but its refresh and revoke off', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValue(FIXTURES.sixOfSix);
        services.share.getCurrent.mockResolvedValue({ id: 3, iteration_id: 1, public_id: 'abc', created_at: '2026-08-01T10:00:00Z' });
        renderAs('/plan?step=review&project=1&iteration=1', observer);
        expect(await screen.findByRole('button', { name: 'Copy link' })).toBeEnabled();
        for (const name of ['Refresh snapshot', 'Revoke link']) {
            const button = screen.getByRole('button', { name });
            expect(button, name).toBeDisabled();
            expect(button, name).toHaveAccessibleDescription(READ_ONLY);
        }
    });

    it('lists every iteration but keeps Import, Edit and Delete off', async () => {
        renderAs('/plan?project=1&iteration=1&panel=iterations', observer);
        const drawer = await screen.findByRole('dialog', { name: /Iterations of|All iterations/ });
        expect(await within(drawer).findByRole('button', { name: 'Open August plan' })).toBeEnabled();
        expect(within(drawer).getByRole('button', { name: 'Export August plan' })).toBeEnabled();
        for (const name of ['Import', 'Edit August plan', 'Delete August plan']) {
            const button = within(drawer).getByRole('button', { name });
            expect(button, name).toBeDisabled();
            expect(button, name).toHaveAccessibleDescription(READ_ONLY);
        }
    });
});

describe('tasks that wait for an owner\'s approval', () => {
    const withBlockers = (item: PlanCheckpoint) => summary(FIXTURES.sixOfSix.checkpoints!.map(one => (one.id === 'blockers' ? item : one)),
        { team_member_count: 2, team_capacity_hours: 128, task_count: 4, has_schedule: true });
    const result = () => section('blockers').querySelector('.plan-section-result')!.textContent;
    afterEach(async () => { await changeAppLanguage('en'); });

    it.each(['en', 'ru'])('counts them where the checkpoint would say there are no blockers, in %s', async language => {
        await changeAppLanguage(language);
        services.iterations.getPlanningReadiness.mockResolvedValue(withBlockers(
            checkpoint('blockers', 'done', ['owner_approval_required'], { owner_approval_required: 2 })));
        const waiting = renderPlan();
        await screen.findByTestId('plan-section-blockers');
        expect(result()).toBe(i18n.t('ownerApproval.planCount', { count: 2 }));
        expect(section('blockers').querySelector('.pill')!.textContent).toBe(i18n.t('plan.page.state.done'));
        waiting.unmount();
        services.iterations.getPlanningReadiness.mockResolvedValue(withBlockers(checkpoint('blockers', 'done')));
        renderPlan();
        await screen.findByTestId('plan-section-blockers');
        expect(result()).toBe(i18n.t('plan.status.noBlockers'));
    });

    it('counts them beside the other blockers', async () => {
        services.iterations.getPlanningReadiness.mockResolvedValue(withBlockers(checkpoint('blockers', 'warn',
            ['unassigned_tasks', 'owner_approval_required'], { unassigned_tasks: 1, owner_approval_required: 2 })));
        renderPlan();
        await screen.findByTestId('plan-section-blockers');
        expect(result()).toBe(`${i18n.t('plan.status.unassignedTasks', { count: 1 })} · ${i18n.t('ownerApproval.planCount', { count: 2 })}`);
    });
});
