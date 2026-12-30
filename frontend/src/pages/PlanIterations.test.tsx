import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import { Route, Routes, useLocation } from 'react-router-dom';
import { renderWithProviders } from '../test/renderWithProviders';
import { useScopeStore } from '../features/scope/scopeStore';
import { ScopeBar } from '../components/layout/ScopeBar';
import { LegacyRedirect } from '../navigation/LegacyRedirect';
import type { IterationPlanningReadinessSummary, PlanCheckpoint } from '../types/iteration';
import api from '../services/api';
import PlanPage from './PlanPage';
import i18n, { ensureLanguageResources } from '../i18n/i18n';
import { memberIdentity } from '../test/identityFixtures';

const services = vi.hoisted(() => ({
    iterations: { getAll: vi.fn(), getPlanningReadiness: vi.fn(), create: vi.fn(), update: vi.fn(), delete: vi.fn() },
    projects: { getAll: vi.fn() },
    calendars: { getAll: vi.fn() },
    team: { getByIteration: vi.fn(), getProfiles: vi.fn() },
    tasks: { getByIteration: vi.fn() },
    gantt: { getChart: vi.fn() },
    triage: { getAll: vi.fn() },
    share: { getCurrent: vi.fn() },
    planning: { readInitial: vi.fn() },
}));

vi.mock(import('../services/iterationService'), async importOriginal => ({
    iterationService: { ...(await importOriginal()).iterationService, ...services.iterations },
}));
vi.mock('../services/projectService', () => ({ projectService: services.projects }));
vi.mock('../services/calendarService', () => ({ calendarService: services.calendars }));
vi.mock('../services/teamService', () => ({ teamService: services.team }));
vi.mock('../services/taskService', () => ({ taskService: services.tasks }));
vi.mock('../services/ganttService', () => ({ ganttService: services.gantt }));
vi.mock('../services/triageService', () => ({ triageService: services.triage }));
vi.mock('../services/planShareService', () => ({ planShareService: services.share }));
vi.mock(import('../services/planningInputService'), async importOriginal => ({
    ...(await importOriginal()), planningInputService: services.planning,
}));

const iteration = (id: number, name: string, project_id: number) => ({
    id, name, calendar_id: 1, project_id, start_date: '2026-11-01', end_date: '2026-11-30', working_days: 10,
    project: { id: project_id, name: project_id === 1 ? 'Agdash' : 'Beacon', status: 'active', health: 'green' },
});

const ITERATIONS = [iteration(12, 'Sprint 2', 1), iteration(21, 'Launch', 2)];
const PROJECTS = [
    { id: 1, name: 'Agdash', sort_order: 1, initiative: null },
    { id: 2, name: 'Beacon', sort_order: 2, initiative: null },
    { id: 3, name: 'Cobalt', sort_order: 3, initiative: null },
];

const checkpoint = (id: PlanCheckpoint['id'], state: PlanCheckpoint['state'], reason_codes: string[] = []): PlanCheckpoint => (
    { id, state, reason_codes, counts: {} }
);
const summary = (iterationId: number): IterationPlanningReadinessSummary => {
    const checkpoints = [
        checkpoint('iteration', 'done'), checkpoint('team', 'todo', ['no_people']), checkpoint('work', 'todo', ['no_tasks']),
        checkpoint('blockers', 'blocked', ['add_work_first']), checkpoint('schedule', 'blocked', ['complete_earlier_checkpoints']),
        checkpoint('review', 'blocked', ['build_schedule_first']),
    ];
    return {
        iteration_id: iterationId, team_member_count: 0, team_capacity_hours: 0, planned_hours: 0, assigned_hours: 0,
        team_members_no_capacity: 0, task_count: 0, tasks_without_assignee: 0, tasks_without_effort: 0,
        has_schedule: false, risk_count: 0, checkpoints, checkpoints_done: 1, checkpoints_total: 6,
    };
};

const LocationProbe = () => {
    const location = useLocation();
    return <output data-testid="location">{`${location.pathname}${location.search}`}</output>;
};

const settle = () => act(() => new Promise(resolve => setTimeout(resolve, 30)));
const locationText = () => screen.getByTestId('location').textContent;
const formDialog = (name = 'Create new iteration') => screen.queryByRole('dialog', { name });
const listDialog = () => screen.queryByRole('dialog', { name: 'All iterations' });

describe('Plan manages iterations', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        services.iterations.getAll.mockResolvedValue(ITERATIONS);
        services.iterations.getPlanningReadiness.mockImplementation(async (id: number) => summary(id));
        services.projects.getAll.mockResolvedValue(PROJECTS);
        services.calendars.getAll.mockResolvedValue([{ id: 1, name: 'Company calendar', year: 2026, holidays: [], weekend_days: [5, 6], short_days: [] }]);
        services.team.getByIteration.mockResolvedValue([]);
        services.team.getProfiles.mockResolvedValue([]);
        services.tasks.getByIteration.mockResolvedValue([]);
        services.gantt.getChart.mockResolvedValue({ tasks: [], holidays: [], weekends: [] });
        services.triage.getAll.mockResolvedValue([]);
        services.share.getCurrent.mockResolvedValue(null);
        services.planning.readInitial.mockImplementation(async (_kind: string, id: number) => ({
            resource: ITERATIONS.find(item => item.id === id), resource_id: id, expected_revisions: { [id]: 1 }, complete: true,
        }));
        useScopeStore.setState({ project: null, iteration: null });
    });

    afterEach(() => {
        vi.restoreAllMocks();
        useScopeStore.setState({ project: null, iteration: null });
    });

    const renderPlan = async (entry: string) => {
        const view = renderWithProviders(
            <><ScopeBar /><PlanPage /><LocationProbe /></>,
            { initialEntries: [entry] },
        );
        await waitFor(() => expect(screen.getByTestId('scope-bar')).not.toHaveTextContent('Loading'));
        await settle();
        return view;
    };

    const chooseAction = async (user: ReturnType<typeof renderWithProviders>['user'], name: string) => {
        await user.click(screen.getByRole('combobox', { name: 'Iteration' }));
        await user.click(await screen.findByRole('option', { name }));
        await settle();
    };

    describe('checkpoint 1', () => {
        it('closes a terminal iteration with the observed revision and shows the hours released', async () => {
            const closure = { can_manage: true, revision: 4, closed_on: null, released_hours: null, blocking_tasks: {} };
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure });
            const post = vi.spyOn(api, 'post').mockImplementationOnce(async () => {
                const closed = { ...closure, revision: 5, closed_on: '2026-11-20', released_hours: 12.5, released_hours_by_row: [
                    { team_member_id: 3, row_name: 'Ada', hours: 8.25 }, { team_member_id: 4, row_name: 'Builder agent', hours: 4.25 },
                    { team_member_id: 5, row_name: 'Grace', hours: 0 }] };
                services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: closed });
                return { data: closed };
            });
            const { user } = await renderPlan('/plan?project=2&iteration=21&step=iteration');
            await user.click(await screen.findByRole('button', { name: 'Close iteration' }));
            expect(post).toHaveBeenCalledExactlyOnceWith('/iterations/21/close', null,
                { headers: { 'X-Expected-Revisions': '{"21":4}' } });
            expect(await screen.findByText(/Released 12.5 allocated hours/)).toBeVisible();
            const rows = screen.getByRole('list', { name: 'Released hours by capacity row' });
            expect(within(rows).getAllByRole('listitem').map(item => item.textContent)).toEqual([
                'Ada: 8.25 h', 'Builder agent: 4.25 h', 'Grace: 0 h']);
            expect(screen.queryByText(/Capacity rows changed after the close/)).toBeNull();
            expect(screen.queryByRole('button', { name: 'Close iteration' })).toBeNull();
        });

        it.each([
            [12, 'Итерация закрыта 20 нояб. 2026 г.; с этой даты освобождено часов: 12.'],
            [null, 'Итерация закрыта 20 нояб. 2026 г.; с этой даты ресурсы освобождены. Количество часов неизвестно из-за неполного календаря.'],
        ])('writes one stop after the closing date in Russian, released hours %s', async (released_hours, sentence) => {
            await ensureLanguageResources('ru');
            await i18n.changeLanguage('ru');
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: {
                can_manage: true, revision: 5, closed_on: '2026-11-20', released_hours, blocking_tasks: {},
            } });
            await renderPlan('/plan?project=2&iteration=21&step=iteration');
            expect(await screen.findByText(sentence)).toBeVisible();
            await i18n.changeLanguage('en');
        });

        it('says when the per-row breakdown no longer adds up to the recorded release', async () => {
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: {
                can_manage: true, revision: 5, closed_on: '2026-11-20', released_hours: 12, blocking_tasks: {},
                released_hours_by_row: [{ team_member_id: 3, row_name: 'Ada', hours: 16 }, { team_member_id: 4, row_name: 'Grace', hours: null }],
            } });
            await renderPlan('/plan?project=2&iteration=21&step=iteration');
            const rows = await screen.findByRole('list', { name: 'Released hours by capacity row' });
            expect(within(rows).getAllByRole('listitem').map(item => item.textContent)).toEqual([
                'Ada: 16 h', 'Grace: unknown, calendar coverage is incomplete']);
            expect(screen.getByText(/Capacity rows changed after the close/)).toBeVisible();
        });

        it('shows the confirmed release while the readiness refresh is pending', async () => {
            const closure = { can_manage: true, revision: 4, closed_on: null, released_hours: null, blocking_tasks: {} };
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure });
            let finishRefresh!: (value: IterationPlanningReadinessSummary) => void;
            const refresh = new Promise<IterationPlanningReadinessSummary>(resolve => { finishRefresh = resolve; });
            const closed = { ...closure, revision: 5, closed_on: '2026-11-20', released_hours: 0 };
            vi.spyOn(api, 'post').mockImplementationOnce(async () => {
                services.iterations.getPlanningReadiness.mockReturnValue(refresh);
                return { data: closed };
            });
            const { user } = await renderPlan('/plan?project=2&iteration=21&step=iteration');
            await user.click(await screen.findByRole('button', { name: 'Close iteration' }));
            expect(await screen.findByText(/Released 0 allocated hours/)).toBeVisible();
            expect(screen.queryByRole('button', { name: 'Close iteration' })).toBeNull();
            await act(async () => finishRefresh({ ...summary(21), closure: closed }));
        });

        it('shows a rejected close and refreshes the blocking work', async () => {
            const closure = { can_manage: true, revision: 4, closed_on: null, released_hours: null, blocking_tasks: {} };
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure });
            vi.spyOn(api, 'post').mockImplementationOnce(async () => {
                services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: {
                    ...closure, revision: 5, blocking_tasks: { resolved: 1 },
                } });
                throw { response: { status: 409, data: { detail: { message: 'Reload the current iteration.' } } } };
            });
            const { user } = await renderPlan('/plan?project=2&iteration=21&step=iteration');
            await user.click(await screen.findByRole('button', { name: 'Close iteration' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('Reload the current iteration.');
            expect(await screen.findByText(/remaining work.*1 awaiting review/)).toBeVisible();
            expect(screen.getByRole('button', { name: 'Close iteration' })).toBeDisabled();
        });

        it.each([['planned', 'Planned'], ['active', 'Active'], ['postponed', 'Postponed'], ['resolved', 'awaiting review']])(
            'shows why %s work prevents closing', async (state, label) => {
                services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: {
                    can_manage: true, revision: 4, closed_on: null, released_hours: null, blocking_tasks: { [state]: 1 },
                } });
                await renderPlan('/plan?project=2&iteration=21&step=iteration');
                expect(await screen.findByRole('button', { name: 'Close iteration' })).toBeDisabled();
                expect(screen.getByText(new RegExp(`remaining work.*1 ${label}`))).toBeVisible();
            });

        it('shows closure controls only to managers', async () => {
            services.iterations.getPlanningReadiness.mockResolvedValue({ ...summary(21), closure: {
                can_manage: false, revision: 4, closed_on: null, released_hours: null, blocking_tasks: {},
            } });
            await renderPlan('/plan?project=2&iteration=21&step=iteration');
            expect(await screen.findByRole('button', { name: 'Edit iteration' })).toBeVisible();
            expect(screen.queryByRole('button', { name: 'Close iteration' })).toBeNull();
        });

        it('shows the iteration in scope with its dates, working days, calendar and project, and Edit', async () => {
            const { user } = await renderPlan('/plan?project=2&iteration=21');
            const section = await screen.findByTestId('plan-section-iteration');
            await user.click(within(section).getByRole('button', { name: /Iteration$/ }));
            expect(within(section).getByText('Launch')).toBeVisible();
            expect(within(section).getByText('Dates').nextElementSibling).toHaveTextContent(/Nov 1, 2026.*Nov 30, 2026/);
            expect(within(section).getByText('10 days')).toBeVisible();
            expect(within(section).getByText('Company calendar')).toBeVisible();
            expect(within(section).getByRole('link', { name: 'Beacon' })).toHaveAttribute('href', '/projects/2');

            await user.click(within(section).getByRole('button', { name: 'Edit iteration' }));
            const drawer = await screen.findByRole('dialog', { name: 'Edit iteration' });
            await waitFor(() => expect(within(drawer).getByLabelText('Iteration name')).toHaveValue('Launch'));
            expect(locationText()).toContain('edit=21');
            await user.click(within(drawer).getByRole('button', { name: 'Cancel' }));
            await waitFor(() => expect(formDialog('Edit iteration')).not.toBeInTheDocument());
            expect(locationText()).toBe('/plan?project=2&iteration=21&step=iteration');
        });

        it('offers New iteration when the project has none, and saving it sets the scope and marks the checkpoint done', async () => {
            services.iterations.getAll.mockResolvedValue([]);
            const created = { ...iteration(31, 'Kickoff', 3), start_date: '2026-12-01', end_date: '2026-12-14', working_days: 10 };
            services.iterations.create.mockImplementation(async () => {
                services.iterations.getAll.mockResolvedValue([created]);
                return created;
            });
            const { user } = await renderPlan('/plan?project=3&iteration=backlog');

            const section = await screen.findByTestId('plan-section-iteration');
            // Without an iteration the server has nothing to report, so the step carries no state.
            expect(section).not.toHaveAttribute('data-state');
            expect(section).toHaveTextContent('There is no iteration in scope.');
            await user.click(within(section).getByRole('button', { name: 'New iteration' }));

            const drawer = await screen.findByRole('dialog', { name: 'Create new iteration' });
            // The new iteration starts on the project in scope.
            await waitFor(() => expect(within(drawer).getByRole('combobox', { name: 'Project scope' })).toHaveDisplayValue('Cobalt'));
            await user.type(within(drawer).getByLabelText('Iteration name'), 'Kickoff');
            await user.type(within(drawer).getByLabelText('Start date'), '2026-12-01');
            await user.type(within(drawer).getByLabelText('End date'), '2026-12-14');
            await user.click(within(drawer).getByRole('button', { name: 'Save iteration' }));

            await waitFor(() => expect(services.iterations.create).toHaveBeenCalled());
            expect(services.iterations.create.mock.calls[0][0]).toMatchObject(
                { name: 'Kickoff', project_id: 3, start_date: '2026-12-01', end_date: '2026-12-14' },
            );
            await waitFor(() => expect(formDialog()).not.toBeInTheDocument(),);
            // The scope follows the new iteration, in the link and in the scope bar.
            await waitFor(() => expect(locationText()).toBe('/plan?project=3&iteration=31'));
            expect(useScopeStore.getState()).toMatchObject({ project: 3, iteration: 31 });
            await waitFor(() => expect(screen.getByRole('combobox', { name: 'Iteration' })).toHaveValue('Kickoff'));
            // The checkpoint's state is the server's answer for the new iteration.
            await waitFor(() => expect(services.iterations.getPlanningReadiness).toHaveBeenCalledWith(31));
            await waitFor(() => expect(screen.getByTestId('plan-section-iteration')).toHaveAttribute('data-state', 'done'));
            expect(screen.getByText('1 of 6')).toBeVisible();
        });
    });

    describe('iteration forms in a read-only session', () => {
        const READ_ONLY = 'This session is read-only.';
        const renderAs = async (entry: string, access: 'observe' | 'full') => {
            const view = renderWithProviders(<><ScopeBar /><PlanPage /><LocationProbe /></>,
                { initialEntries: [entry], identity: memberIdentity({ access, workspace_role: 'operator' }) });
            await waitFor(() => expect(screen.getByTestId('scope-bar')).not.toHaveTextContent('Loading'));
            await settle();
            return view;
        };

        it.each(['create=1', 'edit=21'])('opens no iteration form from a link with %s; the page says why', async param => {
            await renderAs(`/plan?project=2&iteration=21&${param}`, 'observe');
            expect(screen.getAllByText(READ_ONLY).some(element => element.tagName === 'P')).toBe(true);
            expect(formDialog()).not.toBeInTheDocument();
            expect(formDialog('Edit iteration')).not.toBeInTheDocument();
        });

        it('lists New iteration in the scope bar as off with the reason, and choosing it opens nothing', async () => {
            const { user } = await renderAs('/plan?project=2&iteration=21', 'observe');
            await user.click(screen.getByRole('combobox', { name: 'Iteration' }));
            const option = await screen.findByRole('option', { name: /New iteration/ });
            expect(option).toHaveAttribute('aria-disabled', 'true');
            expect(option).toHaveTextContent(READ_ONLY);
            await user.click(option);
            await settle();
            expect(locationText()).not.toContain('create=1');
            expect(formDialog()).not.toBeInTheDocument();
        });

        it('opens the form from the same link in an editable session', async () => {
            await renderAs('/plan?project=2&iteration=21&create=1', 'full');
            expect(await screen.findByRole('dialog', { name: 'Create new iteration' })).toBeInTheDocument();
        });
    });

    describe('New iteration and Manage iterations in the scope bar', () => {
        it('opens the form for New iteration and the list for Manage iterations', async () => {
            const { user } = await renderPlan('/plan?project=2&iteration=21');
            expect(formDialog()).not.toBeInTheDocument();
            expect(listDialog()).not.toBeInTheDocument();

            await chooseAction(user, 'New iteration');
            expect(locationText()).toContain('create=1');
            expect(formDialog()).toBeInTheDocument();
            expect(listDialog()).not.toBeInTheDocument();

            await chooseAction(user, 'Manage iterations');
            expect(locationText()).toContain('panel=iterations');
            expect(locationText()).not.toContain('create=1');
            expect(formDialog()).not.toBeInTheDocument();
            expect(listDialog()).toBeInTheDocument();
        });

        it('shows the new iteration form in the drawer with four fields first and the rest under More', async () => {
            const { user } = await renderPlan('/plan?project=2&iteration=21&create=1');
            const drawer = await screen.findByRole('dialog', { name: 'Create new iteration' });
            expect(drawer).toHaveAttribute('aria-modal', 'true');
            expect(within(drawer).getByLabelText('Iteration name')).toBeVisible();
            expect(within(drawer).getByRole('combobox', { name: 'Project scope' })).toBeVisible();
            expect(within(drawer).getByLabelText('Start date')).toBeVisible();
            expect(within(drawer).getByLabelText('End date')).toBeVisible();
            expect(within(drawer).getByRole('button', { name: 'More' })).toHaveAttribute('aria-expanded', 'false');
            expect(within(drawer).queryByRole('button', { name: 'Repeating series' })).not.toBeInTheDocument();
            expect(within(drawer).queryByLabelText('Calendar')).not.toBeInTheDocument();
            expect(within(drawer).queryByLabelText('Manager email (for notifications)')).not.toBeInTheDocument();
            await user.click(within(drawer).getByRole('button', { name: 'More' }));
            expect(within(drawer).getByRole('button', { name: 'Repeating series' })).toBeVisible();
            expect(await within(drawer).findByRole('option', { name: 'Company calendar' })).toBeInTheDocument();
            expect(within(drawer).getByLabelText('Manager email (for notifications)')).toBeVisible();
        });

        it('removes create=1 and keeps the scope when the form is closed, and asks before dropping changes', async () => {
            const { user } = await renderPlan('/plan?project=2&iteration=21&create=1');
            const drawer = await screen.findByRole('dialog', { name: 'Create new iteration' });
            await user.type(within(drawer).getByLabelText('Iteration name'), 'Draft');
            await user.click(within(drawer).getByRole('button', { name: 'Close' }));
            await user.click(await screen.findByRole('button', { name: 'Keep editing' }));
            expect(formDialog()).toBeInTheDocument();
            await user.click(within(formDialog()!).getByRole('button', { name: 'Close' }));
            await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
            await settle();
            expect(formDialog()).not.toBeInTheDocument();
            expect(locationText()).toBe('/plan?project=2&iteration=21');
        });
    });

    describe('All iterations drawer', () => {
        it('lists only the iterations of the project in scope, and all of them for All projects', async () => {
            const { user } = await renderPlan('/plan?panel=iterations&project=2&iteration=21');
            let drawer = await screen.findByRole('dialog', { name: 'All iterations' });
            expect(await within(drawer).findByRole('heading', { name: 'Launch' })).toBeVisible();
            expect(within(drawer).queryByRole('heading', { name: 'Sprint 2' })).not.toBeInTheDocument();
            await user.click(within(drawer).getByRole('button', { name: 'Close' }));

            await user.click(screen.getByRole('combobox', { name: 'Project' }));
            await user.click(await screen.findByRole('option', { name: /^All projects/ }));
            await settle();
            await user.click(screen.getByRole('combobox', { name: 'Iteration' }));
            await user.click(await screen.findByRole('option', { name: 'Manage iterations' }));
            await settle();
            drawer = await screen.findByRole('dialog', { name: 'All iterations' });
            expect(within(drawer).getByRole('heading', { name: 'Sprint 2' })).toBeVisible();
            expect(within(drawer).getByRole('heading', { name: 'Launch' })).toBeVisible();
        });

        it('opens an iteration: it becomes the scope with its project, and the drawer closes', async () => {
            const { user } = await renderPlan('/plan?panel=iterations&project=2&iteration=21');
            await user.click(await screen.findByRole('button', { name: 'Open Launch' }));
            await settle();
            expect(locationText()).toBe('/plan?project=2&iteration=21');
            expect(listDialog()).not.toBeInTheDocument();

            // The same list opens again from the first checkpoint.
            await user.click(within(screen.getByTestId('plan-section-iteration')).getByRole('button', { name: /Iteration$/ }));
            await user.click(screen.getByRole('button', { name: 'All iterations' }));
            expect(await screen.findByRole('dialog', { name: 'All iterations' })).toBeInTheDocument();
            expect(locationText()).toContain('panel=iterations');
        });

        it('keeps All projects when an iteration is opened under it', async () => {
            const { user } = await renderPlan('/plan?panel=iterations&project=all&iteration=12');
            const drawer = await screen.findByRole('dialog', { name: 'All iterations' });
            await user.click(await within(drawer).findByRole('button', { name: 'Open Launch' }));
            await settle();
            expect(locationText()).toBe('/plan?project=all&iteration=21');
            expect(useScopeStore.getState()).toMatchObject({ project: 'all', iteration: 21 });
        });

        it('edits an iteration from a row and returns to the list', async () => {
            const { user } = await renderPlan('/plan?panel=iterations&project=2&iteration=21');
            await user.click(await screen.findByRole('button', { name: 'Edit Launch' }));
            const drawer = await screen.findByRole('dialog', { name: 'Edit iteration' });
            expect(listDialog()).not.toBeInTheDocument();
            await waitFor(() => expect(within(drawer).getByLabelText('Iteration name')).toHaveValue('Launch'));
            await user.click(within(drawer).getByRole('button', { name: 'Cancel' }));
            await waitFor(() => expect(formDialog('Edit iteration')).not.toBeInTheDocument());
            expect(listDialog()).toBeInTheDocument();
            expect(locationText()).toBe('/plan?panel=iterations&project=2&iteration=21');
        });
    });

    describe('the old iterations path', () => {
        it('opens Plan with the All iterations drawer open', async () => {
            useScopeStore.setState({ project: 2, iteration: 21 });
            renderWithProviders(
                <>
                    <Routes>
                        <Route path="/plan" element={<PlanPage />} />
                        <Route path="/iterations" element={<LegacyRedirect><PlanPage /></LegacyRedirect>} />
                    </Routes>
                    <LocationProbe />
                </>,
                { initialEntries: ['/iterations?project=2&iteration=21'] },
            );
            const drawer = await screen.findByRole('dialog', { name: 'All iterations' });
            expect(locationText()).toBe('/plan?project=2&iteration=21&panel=iterations');
            expect(await within(drawer).findByRole('heading', { name: 'Launch' })).toBeVisible();
        });
    });
});
