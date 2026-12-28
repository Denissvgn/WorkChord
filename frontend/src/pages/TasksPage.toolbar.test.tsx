import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { compile, optimize } from '@tailwindcss/node';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { useLocation } from 'react-router-dom';
import { renderWithProviders } from '../test/renderWithProviders';
import { expectPageChrome } from '../test/pageChrome';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import type { LabelGroup } from '../types/label';
import type { SavedView } from '../types/savedView';
import type { Task } from '../types/task';
import TasksPage from './TasksPage';
import { memberIdentity } from '../test/identityFixtures';

const workScopeMock = vi.hoisted(() => ({ iteration: 1 as number | 'backlog', setIteration: vi.fn() }));
const iterationServiceMock = vi.hoisted(() => ({ getAll: vi.fn(), getById: vi.fn() }));
const taskServiceMock = vi.hoisted(() => ({ getByIteration: vi.fn(), getById: vi.fn() }));
const savedViewServiceMock = vi.hoisted(() => ({ getAll: vi.fn(), create: vi.fn(), update: vi.fn(), delete: vi.fn(), duplicate: vi.fn() }));
const labelServiceMock = vi.hoisted(() => ({
    getGroups: vi.fn<(params?: { include_inactive?: boolean }) => Promise<LabelGroup[]>>().mockResolvedValue([]),
}));

vi.mock('../features/scope/useWorkScope', () => ({
    useWorkScope: () => workScopeMock,
    useSetWorkScope: () => ({ setProject: vi.fn(), setIteration: vi.fn(), setScope: vi.fn() }),
}));
vi.mock('../services/iterationService', () => ({ iterationService: iterationServiceMock }));
vi.mock('../services/taskService', () => ({ taskService: taskServiceMock }));
vi.mock('../services/savedViewService', () => ({ savedViewService: savedViewServiceMock }));
vi.mock('../services/sessionService', () => ({ sessionService: { getWhoAmI: vi.fn().mockResolvedValue({ id: 3, principal_id: null }) } }));
vi.mock('../services/labelService', () => ({ labelService: labelServiceMock }));
vi.mock('../services/projectService', () => ({ projectService: { getAll: vi.fn().mockResolvedValue([]), getRoadmapMilestones: vi.fn().mockResolvedValue({ items: [], next_cursor: null }) } }));
vi.mock('../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([{ id: 7, name: 'Ana' }]) } }));
vi.mock('../components/tasks/TaskAgentReadinessBadge', () => ({ TaskAgentReadinessBadge: () => null }));

const css = readFileSync(resolve(__dirname, '../styles/planning-masters.css'), 'utf8');

const ana = { id: 7, name: 'Ana' } as Task['assignee'];

const task = (id: number, title: string, overrides: Partial<Task> = {}): Task => ({
    id,
    iteration_id: 1,
    project_id: null,
    milestone_id: null,
    parent_id: null,
    title,
    description: '',
    priority: id,
    effort_days: 1,
    effort_hours: 8,
    project: null,
    milestone: null,
    assignee: null,
    status: 'planned',
    start_date: null,
    end_date: null,
    actual_start_date: null,
    actual_end_date: null,
    min_start_date: null,
    max_end_date: null,
    is_overdue: false,
    is_delayed: false,
    is_composite: false,
    is_optional: false,
    is_deferred: false,
    tags: [],
    sort_order: id,
    external_links: [],
    request_count: 0,
    agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
    version: 1,
    children: [],
    dependencies: [],
    ...overrides,
});

const TASKS = [
    task(1, 'Write launch notes'),
    task(2, 'Fix login bug', { assignee: ana, status: 'active' }),
    task(3, 'Ship release build', { assignee: ana }),
];

const anaPlannedView: SavedView = {
    id: 12,
    name: 'Ana planned',
    description: null,
    seed_key: null,
    view_type: 'tasks',
    scope: 'personal',
    filters_json: { assigneeId: 7, status: 'planned' },
    sort_json: { sortKey: 'priority' },
    columns_json: {},
    created_by_session_id: 3,
    owner_principal_id: null,
    schema_version: 1,
    is_valid: true,
    invalid_reason: null,
    created_at: '2026-11-01T00:00:00Z',
    updated_at: '2026-11-01T00:00:00Z',
};

const LocationProbe = () => <output data-testid="location-search">{useLocation().search}</output>;

const taskTitles = () => screen.queryAllByRole('button', { name: /^(Write launch notes|Fix login bug|Ship release build)$/ })
    .map(button => button.textContent);

const mockViewport = (initialWidth = 390) => {
    let width = initialWidth;
    const phoneEvents = new EventTarget();
    vi.stubGlobal('matchMedia', (media: string) => {
        const isPhoneQuery = media === '(max-width: 639px)';
        const events = isPhoneQuery ? phoneEvents : new EventTarget();
        return {
            media,
            get matches() { return isPhoneQuery && width < 640; },
            addEventListener: events.addEventListener.bind(events),
            removeEventListener: events.removeEventListener.bind(events),
        };
    });
    return (nextWidth: number) => act(() => {
        const changed = (nextWidth < 640) !== (width < 640);
        width = nextWidth;
        if (changed) phoneEvents.dispatchEvent(new Event('change'));
    });
};

const unavailable = Object.assign(new Error('Service unavailable'), { response: { status: 503 } });

describe('Tasks header and toolbar', () => {
    beforeEach(() => {
        workScopeMock.iteration = 1;
        iterationServiceMock.getAll.mockResolvedValue([{ id: 1, name: 'Iteration one', start_date: '2026-11-01', end_date: '2026-11-30' }]);
        taskServiceMock.getByIteration.mockResolvedValue(TASKS);
        labelServiceMock.getGroups.mockReset().mockResolvedValue([]);
        savedViewServiceMock.getAll.mockResolvedValue([anaPlannedView]);
        savedViewServiceMock.create.mockReset();
        savedViewServiceMock.update.mockReset();
        savedViewServiceMock.delete.mockReset();
    });

    afterEach(() => vi.unstubAllGlobals());

    it('passes the page chrome check with one header, one toolbar and quick add as the first list row', async () => {
        const { container } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeInTheDocument();

        expectPageChrome(container);
        expect(screen.getByRole('heading', { level: 1, name: 'All tasks' })).toBeInTheDocument();
        expect(screen.getAllByTestId('page-toolbar')).toHaveLength(1);
        const toolbar = screen.getByTestId('page-toolbar');
        expect(within(toolbar).getByRole('searchbox', { name: 'Search this list' })).toBeInTheDocument();
        expect(within(toolbar).getByTestId('filter-bar')).toBeInTheDocument();
        expect(within(toolbar).getByRole('group', { name: 'Task layout' })).toHaveTextContent('ListBoardPipeline');
        expect(within(toolbar).getByRole('button', { name: 'View options' })).toBeInTheDocument();
        // The removed rows: cross-project search, the Backlog link, the view bar, Select and Merge.
        expect(screen.queryByRole('link', { name: 'Project backlog' })).not.toBeInTheDocument();
        expect(screen.queryByText('No active filters')).not.toBeInTheDocument();
        for (const name of ['Select', 'Merge tasks', 'Filters']) {
            expect(screen.queryByRole('button', { name })).not.toBeInTheDocument();
        }
        const quickAdd = screen.getByRole('form', { name: 'Quick add a task' });
        const firstTask = screen.getByRole('button', { name: 'Write launch notes' });
        expect(quickAdd.compareDocumentPosition(firstTask) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    it('keeps search, the five quick filters, More filters and the view controls on one row at 1024px and 1440px', async () => {
        renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeInTheDocument();

        const toolbar = screen.getByTestId('page-toolbar');
        expect(screen.getAllByTestId('page-toolbar')).toHaveLength(1);
        // The compact arrangement is the one that keeps a single row.
        expect(toolbar).toHaveClass('is-compact');
        const quickFilters = within(screen.getByTestId('filter-bar')).getAllByRole('combobox').map(control => control.getAttribute('aria-label'));
        expect(quickFilters).toEqual(['Assignee', 'Status', 'Label', 'Milestone', 'Needs attention']);
        const moreFilters = within(toolbar).getByRole('button', { name: /More filters/ });
        // View options is an icon button: it keeps its name and a tooltip, and shows no text of its own.
        const viewOptions = within(toolbar).getByRole('button', { name: 'View options' });
        expect(viewOptions).toHaveAttribute('title', 'View options');
        expect(viewOptions.textContent).toBe('');
        const layoutLabels = ['List', 'Board', 'Pipeline'];
        expect(within(toolbar).getByRole('group', { name: 'Task layout' })).toHaveTextContent(layoutLabels.join(''));

        // The layout rules that keep it on one row: filter controls do not wrap, search can shrink and grow,
        // quick filters size to their text, and the row only breaks below 900px of content.
        const rule = (selector: string) => new RegExp(`${selector.replace(/[.>]/g, '\\$&')} \\{([^}]*)\\}`).exec(css)?.[1] ?? '';
        const search = rule('.wc .wc-page-toolbar.is-compact .wc-page-toolbar-search');
        expect(search).toMatch(/flex: 1 1 (\d+)px/);
        const searchMin = Number(/min-width: (\d+)px/.exec(search)?.[1]);
        expect(searchMin).toBeLessThanOrEqual(140);
        expect(rule('.wc .wc-page-toolbar.is-compact .wc-filter-controls')).toContain('flex-wrap: nowrap');
        const select = rule('.wc .wc-page-toolbar.is-compact .wc-filter-controls > .wc-filter-select');
        expect(select).toContain('field-sizing: content');
        const breakpoint = Number(/@container \(max-width: (\d+)px\)\s*\{\s*\.wc \.wc-page-toolbar\.is-compact \.wc-page-toolbar-search/.exec(css)?.[1]);
        expect(breakpoint).toBeLessThanOrEqual(900);

        // Width budget from the real labels (about 7px a character in the interface font, close to what Chrome
        // measures) plus the padding the rules above give each control. Everything but search has to leave search
        // its minimum width inside the 992px a 1024px viewport leaves, with the icons of the view switch hidden.
        const glyph = 7;
        const text = (label: string) => label.length * glyph;
        const selectChrome = 8 + 22 + 2;
        const quick = quickFilters.reduce((sum, label) => sum + text(label ?? '') + selectChrome, 0);
        const more = text('More filters') + 10 * 2 + 2 + 4 + 16;
        const controls = quick + more + 5 * 6;
        const viewSwitch = layoutLabels.reduce((sum, label) => sum + text(label) + 8 * 2 + 2, 0) + 6;
        const end = viewSwitch + 6 + 34;
        const toolbarWidth = 1024 - 32;
        expect(moreFilters).toBeInTheDocument();
        expect(controls + end + 2 * 12 + searchMin).toBeLessThanOrEqual(toolbarWidth);
        expect(controls + end + 2 * 12 + searchMin).toBeLessThanOrEqual(1440 - 220 - 32);
    });

    it('starts with the phone toolbar collapsed and keeps search and view options reachable by keyboard', async () => {
        mockViewport();
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeVisible();
        const toolbar = within(screen.getByTestId('page-toolbar'));
        const searchToggle = toolbar.getByRole('button', { name: 'Search this list' });
        const filterToggle = toolbar.getByRole('button', { name: 'Filters' });
        expect(filterToggle).toHaveAttribute('aria-expanded', 'false');
        expect(toolbar.queryByRole('combobox')).not.toBeInTheDocument();
        expect(toolbar.queryByRole('searchbox')).not.toBeInTheDocument();

        searchToggle.focus();
        await user.keyboard('{Enter}');
        const search = toolbar.getByRole('searchbox', { name: 'Search this list' });
        expect(search).toHaveFocus();
        await user.keyboard('login{Escape}');
        expect(searchToggle).toHaveFocus();
        expect(searchToggle).toHaveAccessibleName('Search this list (active)');
        expect(searchToggle).toHaveAttribute('aria-expanded', 'false');
        expect(taskTitles()).toEqual(['Fix login bug']);

        await user.tab();
        expect(filterToggle).toHaveFocus();
        await user.tab();
        expect(toolbar.getByRole('button', { name: 'List' })).toHaveFocus();
        await user.tab();
        expect(toolbar.getByRole('button', { name: 'View options' })).toHaveFocus();
        await user.keyboard('{Enter}');
        expect(toolbar.getByRole('dialog', { name: 'View options' })).toBeVisible();
        await user.keyboard('{Escape}');

        const header = within(screen.getByTestId('page-header'));
        expect(header.getByRole('button', { name: 'New task' })).toBeEnabled();
        const moreActions = header.getByRole('button', { name: 'More actions' });
        moreActions.focus();
        await user.keyboard('{Enter}');
        expect(header.getByRole('menuitem', { name: 'Import' })).toHaveFocus();
        await user.keyboard('{Escape}');
        expect(moreActions).toHaveFocus();
    });

    it.each([
        [320, 'Clear', '', 'Filters'],
        [390, 'Clear', '', 'Filters'],
        [320, 'Remove filter Status: Planned', '7', 'Filters (1 active)'],
        [390, 'Remove filter Status: Planned', '7', 'Filters (1 active)'],
    ] as const)('restores phone focus at %ipx after activating %s', async (width, actionName, assigneeValue, toggleName) => {
        mockViewport(width);
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?assignee=7&status=planned'] });
        const toolbar = within(await screen.findByTestId('page-toolbar'));
        const toggle = toolbar.getByRole('button', { name: 'Filters (2 active)' });
        toggle.focus();
        await user.keyboard('{Enter}');

        const status = toolbar.getByRole('combobox', { name: 'Status' });
        const assignee = toolbar.getByRole('combobox', { name: 'Assignee' });
        expect(status).toHaveValue('planned');
        expect(assignee).toHaveValue('7');
        const action = toolbar.getByRole('button', { name: actionName });
        action.focus();
        await user.keyboard('{Enter}');

        expect(action).not.toBeInTheDocument();
        expect(status).toHaveValue('');
        expect(assignee).toHaveValue(assigneeValue);
        expect(toggle).toHaveAccessibleName(toggleName);
        expect(toggle).toHaveAttribute('aria-expanded', 'true');
        expect(toggle).toBeVisible();
        expect(toggle).toHaveFocus();

        await user.keyboard('{Escape}');
        expect(toggle).toHaveAttribute('aria-expanded', 'false');
        expect(toolbar.queryByRole('combobox')).not.toBeInTheDocument();
        expect(toggle).toHaveFocus();
    });

    it.each([
        [390, 'searchbox', 'Search this list'],
        [320, 'combobox', 'Status'],
    ] as const)('moves desktop focus to Filters at %ipx when the %s disappears', async (width, role, name) => {
        const resize = mockViewport(1280);
        renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        await screen.findByRole('button', { name: 'Write launch notes' });
        const toolbar = within(screen.getByTestId('page-toolbar'));
        expect(document.body).toHaveFocus();
        toolbar.getByRole(role, { name }).focus();

        resize(width);

        const filters = toolbar.getByRole('button', { name: 'Filters' });
        expect(filters).toHaveFocus();
        expect(filters).toHaveAttribute('aria-expanded', 'false');
        expect(toolbar.queryByRole(role, { name })).not.toBeInTheDocument();
    });

    it('restores desktop focus for the phone filter button and fields and resets the disclosure on return', async () => {
        const resize = mockViewport();
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        const toolbar = within(await screen.findByTestId('page-toolbar'));
        const filterToggle = () => toolbar.getByRole('button', { name: 'Filters' });

        filterToggle().focus();
        resize(1280);
        expect(toolbar.getByRole('combobox', { name: 'Assignee' })).toHaveFocus();

        resize(320);
        await user.click(filterToggle());
        toolbar.getByRole('combobox', { name: 'Status' }).focus();
        resize(1280);
        expect(toolbar.getByRole('combobox', { name: 'Status' })).toHaveFocus();

        resize(390);
        expect(filterToggle()).toHaveAttribute('aria-expanded', 'false');
        await user.click(filterToggle());
        toolbar.getByRole('combobox', { name: 'Priority' }).focus();
        resize(1280);
        expect(toolbar.getByRole('button', { name: 'More filters' })).toHaveFocus();
    });

    it.each([320, 390])('dismisses desktop More filters across a resize through %ipx', async width => {
        const resize = mockViewport(1280);
        const { user, container } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        await screen.findByRole('button', { name: 'Write launch notes' });
        await user.click(screen.getByRole('button', { name: 'More filters' }));
        const dialog = screen.getByRole('dialog', { name: 'More filters' });
        const priority = within(dialog).getByRole('combobox', { name: 'Priority' });
        await user.selectOptions(priority, '3');
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        priority.focus();

        resize(width);

        const filters = screen.getByRole('button', { name: 'Filters (1 active)' });
        expect(filters).toHaveFocus();
        expect(filters).toHaveAttribute('aria-expanded', 'false');
        expect(dialog).not.toBeInTheDocument();
        const taskButton = screen.getByRole('button', { name: 'Ship release build' });
        taskButton.focus();

        resize(1280);

        expect(taskButton).toHaveFocus();
        expect(taskTitles()).toEqual(['Ship release build']);
        expect(screen.queryByRole('dialog', { name: 'More filters' })).not.toBeInTheDocument();
        expect(container.querySelector('.wc-filter-more-backdrop')).toBeNull();
        const moreFilters = screen.getByRole('button', { name: 'More filters' });
        expect(moreFilters).toHaveAttribute('aria-expanded', 'false');
        await user.click(moreFilters);
        expect(within(screen.getByRole('dialog', { name: 'More filters' })).getByRole('combobox', { name: 'Priority' })).toHaveValue('3');
    });

    it('keeps focus on surviving toolbar controls when the viewport changes', async () => {
        const resize = mockViewport();
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        const toolbar = within(await screen.findByTestId('page-toolbar'));
        const layout = toolbar.getByRole('button', { name: 'List' });
        const searchToggle = () => toolbar.getByRole('button', { name: 'Search this list' });

        searchToggle().focus();
        resize(1280);
        expect(toolbar.getByRole('searchbox', { name: 'Search this list' })).toHaveFocus();
        resize(390);

        await user.click(searchToggle());
        const search = toolbar.getByRole('searchbox', { name: 'Search this list' });
        expect(search).toHaveFocus();
        resize(1280);
        expect(search).toHaveFocus();

        layout.focus();
        resize(320);
        expect(layout).toHaveFocus();
        expect(searchToggle()).toHaveAttribute('aria-expanded', 'false');
        resize(1280);
        expect(layout).toHaveFocus();
    });

    it('announces a filter option failure and offers a keyboard retry with Filters closed', async () => {
        mockViewport(320);
        labelServiceMock.getGroups.mockImplementation(async params => {
            if (params?.include_inactive) return [];
            throw unavailable;
        });
        taskServiceMock.getByIteration.mockResolvedValue([TASKS[0], task(3, 'Ship release build', { tags: ['backend'] })]);
        const { user, queryClient } = renderWithProviders(<TasksPage />, {
            initialEntries: ['/tasks?status=planned&label=backend'],
        });
        const filters = await screen.findByRole('button', { name: 'Filters (2 active)' });
        const retry = await screen.findByRole('button', { name: 'Retry filter options' });
        expect(retry.closest('[role="alert"]')).toHaveTextContent('Some filter options could not be loaded.');
        expect(retry).toBeVisible();
        expect(filters).toHaveAttribute('aria-expanded', 'false');
        const primaryLabelRequests = () => labelServiceMock.getGroups.mock.calls.filter(([params]) => params === undefined);
        expect(primaryLabelRequests()).toHaveLength(1);

        filters.focus();
        await user.tab();
        expect(screen.getByRole('button', { name: 'List' })).toHaveFocus();
        await user.tab();
        expect(screen.getByRole('button', { name: 'View options' })).toHaveFocus();
        await user.tab();
        expect(retry).toHaveFocus();
        labelServiceMock.getGroups.mockResolvedValue([]);
        await user.keyboard('{Enter}');

        expect(await screen.findByRole('button', { name: 'Ship release build' })).toBeVisible();
        expect(taskTitles()).toEqual(['Ship release build']);
        expect(primaryLabelRequests()).toHaveLength(2);
        expect(screen.queryByRole('button', { name: 'Retry filter options' })).not.toBeInTheDocument();
        expect(filters).toHaveAccessibleName('Filters (2 active)');
        expect(filters).toHaveAttribute('aria-expanded', 'false');

        taskServiceMock.getByIteration.mockRejectedValueOnce(unavailable);
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['tasks', 1], exact: true }); });
        const stale = await screen.findByText('Refresh failed. Showing the last loaded data.');
        expect(stale.closest('[role="status"]')).toContainElement(screen.getByRole('button', { name: 'Refresh' }));
        expect(taskTitles()).toEqual(['Ship release build']);
    });

    it('announces a filter option refresh failure in Russian and keeps the loaded options', async () => {
        mockViewport();
        await changeAppLanguage('ru');
        const timestamps = { created_at: '2026-01-01', updated_at: '2026-01-01' };
        labelServiceMock.getGroups.mockResolvedValue([{
            id: 1, key: 'work-area', name: 'Area', color: '#000000', is_active: true, sort_order: 0, ...timestamps,
            labels: [{ id: 1, group_id: 1, slug: 'backend', name: 'Backend', color: '#000000', is_active: true, sort_order: 0, ...timestamps }],
        }]);
        const { user, queryClient } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?status=planned'] });
        await screen.findByRole('button', { name: 'Write launch notes' });
        const filters = screen.getByRole('button', { name: 'Фильтры (активных: 1)' });

        labelServiceMock.getGroups.mockRejectedValueOnce(unavailable);
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['label-groups'], exact: true }); });

        const retry = await screen.findByRole('button', { name: 'Повторить загрузку параметров фильтров' });
        expect(retry.closest('[role="alert"]')).toHaveTextContent('Не удалось обновить некоторые параметры фильтров. Ранее загруженные параметры по-прежнему доступны.');
        expect(filters).toHaveAttribute('aria-expanded', 'false');
        await user.click(filters);
        expect(within(screen.getByRole('combobox', { name: 'Метка' })).getByRole('option', { name: 'Backend · Area' })).toBeInTheDocument();
        expect(screen.getAllByRole('button', { name: 'Повторить загрузку параметров фильтров' })).toHaveLength(1);
        expect(filters).toHaveAccessibleName('Фильтры (активных: 1)');
    });

    it('opens the phone filters command, restores focus on Escape and keeps the filters across layout and reload', async () => {
        mockViewport();
        const first = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12&panel=filters'] });
        const toolbar = within(await screen.findByTestId('page-toolbar'));
        const assignee = await toolbar.findByRole('combobox', { name: 'Assignee' });
        await waitFor(() => expect(assignee).toHaveFocus());
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        const filterToggle = toolbar.getByRole('button', { name: 'Filters (2 active)' });
        expect(filterToggle).toHaveAttribute('aria-expanded', 'true');
        expect(toolbar.getByRole('combobox', { name: 'Status' })).toHaveDisplayValue('Planned');
        expect(toolbar.queryByRole('button', { name: /More filters/ })).not.toBeInTheDocument();
        // The router commits the replacement URL after the panel receives focus.
        await waitFor(() => expect(screen.getByTestId('location-search')).not.toHaveTextContent('panel=filters'));
        expect(assignee).toHaveFocus();

        await first.user.keyboard('{Escape}');
        expect(filterToggle).toHaveFocus();
        expect(filterToggle).toHaveAttribute('aria-expanded', 'false');
        expect(toolbar.queryByRole('combobox')).not.toBeInTheDocument();
        expect(taskTitles()).toEqual(['Ship release build']);

        await first.user.tab();
        expect(toolbar.getByRole('button', { name: 'List' })).toHaveFocus();
        await first.user.keyboard('{ArrowRight}');
        expect(toolbar.getByRole('button', { name: 'Board' })).toHaveAttribute('aria-pressed', 'true');
        expect(filterToggle).toHaveAccessibleName('Filters (2 active)');
        await first.user.keyboard('{ArrowLeft}');
        expect(toolbar.getByRole('button', { name: 'List' })).toHaveAttribute('aria-pressed', 'true');
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));

        const link = `/tasks${screen.getByTestId('location-search').textContent}`;
        first.unmount();
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: [link] });
        expect(await screen.findByRole('heading', { name: 'Ana planned' })).toBeVisible();
        const reloadedToggle = screen.getByRole('button', { name: 'Filters (2 active)' });
        expect(reloadedToggle).toHaveAttribute('aria-expanded', 'false');
        await user.click(reloadedToggle);
        const reopenedToolbar = within(screen.getByTestId('page-toolbar'));
        expect(reopenedToolbar.getByRole('combobox', { name: 'Assignee' })).toHaveValue('7');
        const status = reopenedToolbar.getByRole('combobox', { name: 'Status' });
        expect(status).toHaveDisplayValue('Planned');
        status.focus();
        await user.selectOptions(status, '');
        expect(status).toHaveFocus();
        expect(reloadedToggle).toHaveAccessibleName('Filters (1 active)');
        await waitFor(() => expect(taskTitles()).toEqual(['Fix login bug', 'Ship release build']));
        await user.click(reloadedToggle);
        expect(reloadedToggle).toHaveFocus();
        expect(reopenedToolbar.queryByRole('combobox')).not.toBeInTheDocument();
    });

    it('keeps the Russian phone controls usable in dark theme with read-only access', async () => {
        mockViewport();
        await changeAppLanguage('ru');
        const { user } = renderWithProviders(<div className="wc" data-theme="dark"><TasksPage /></div>, {
            initialEntries: ['/tasks'],
            identity: memberIdentity({ access: 'observe' }),
        });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Новая задача' })).toBeDisabled();
        const filters = screen.getByRole('button', { name: 'Фильтры' });
        filters.focus();
        await user.keyboard('{Enter}');
        await user.tab();
        expect(within(screen.getByTestId('page-toolbar')).getByRole('combobox', { name: 'Исполнитель' })).toHaveFocus();
        await user.keyboard('{Escape}');
        expect(filters).toHaveFocus();
        await user.click(screen.getByRole('button', { name: 'Все задачи' }));
        await user.click(await screen.findByRole('menuitemradio', { name: /Ana planned/ }));
        expect(screen.getByRole('button', { name: 'Фильтры (активных: 2)' })).toHaveAttribute('aria-expanded', 'false');
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
    });

    it('shows a saved view as chips; removing one marks the view as changed and offers Save changes', async () => {
        savedViewServiceMock.update.mockResolvedValue({ ...anaPlannedView, filters_json: { assigneeId: 7 } });
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12'] });

        expect(await screen.findByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
        const chips = await screen.findByRole('list', { name: 'Active filters' });
        await waitFor(() => expect(within(chips).getByText('Assignee: Ana')).toBeInTheDocument());
        expect(within(chips).getByText('Status: Planned')).toBeInTheDocument();
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
        expect(screen.queryByText('Modified view')).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Save changes' })).not.toBeInTheDocument();

        await user.click(within(chips).getByRole('button', { name: 'Remove filter Status: Planned' }));

        expect(await screen.findByText('Modified view')).toBeInTheDocument();
        expect(taskTitles()).toEqual(['Fix login bug', 'Ship release build']);
        expect(screen.getByTestId('location-search')).toHaveTextContent('view=12');
        expect(screen.getByTestId('location-search')).not.toHaveTextContent('status=');
        const saveChanges = screen.getByRole('button', { name: 'Save changes' });

        await user.click(screen.getByRole('button', { name: 'Ana planned' }));
        expect(screen.getByRole('menuitem', { name: 'Save changes' })).not.toHaveAttribute('aria-disabled');
        await user.keyboard('{Escape}');

        await user.click(saveChanges);
        expect(savedViewServiceMock.update).toHaveBeenCalledWith(12, expect.objectContaining({
            filters_json: expect.objectContaining({ assigneeId: 7, status: null }),
        }));
    });

    it.each([
        { width: 320, view: 'All tasks', action: 'Save as…', path: '/tasks?status=planned' },
        { width: 390, view: 'Ana planned', action: 'Save changes', path: '/tasks?view=12' },
    ])('moves focus from $action to the saved-view picker at $width px', async ({ width, view, action, path }) => {
        const resize = mockViewport(1280);
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: [path] });
        if (action === 'Save changes') {
            await user.click(await screen.findByRole('button', { name: 'Remove filter Status: Planned' }));
        }
        const save = await screen.findByRole('button', { name: action });
        const picker = screen.getByRole('button', { name: view });
        save.focus();
        expect(save).toHaveFocus();

        resize(width);

        expect(save).not.toBeInTheDocument();
        expect(picker).toHaveFocus();
        await user.tab();
        const newTask = screen.getByRole('button', { name: 'New task' });
        expect(newTask).toHaveFocus();

        resize(1280);
        expect(screen.getByRole('button', { name: action })).toBeVisible();
        resize(width);
        expect(newTask).toHaveFocus();

        picker.focus();
        await user.keyboard('{Enter}');
        const menu = screen.getByRole('menu', { name: 'Saved views' });
        expect(within(menu).getByRole('menuitem', { name: action })).not.toHaveAttribute('aria-disabled');
    });

    it('keeps a saved view emptied of every condition after a reload and in a shared link', async () => {
        const first = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12'] });
        const chips = await screen.findByRole('list', { name: 'Active filters' });
        await waitFor(() => expect(within(chips).getByText('Status: Planned')).toBeInTheDocument());

        await first.user.click(within(chips).getByRole('button', { name: 'Remove filter Status: Planned' }));
        await first.user.click(within(screen.getByRole('list', { name: 'Active filters' })).getByRole('button', { name: 'Remove filter Assignee: Ana' }));

        expect(await screen.findByText('Modified view')).toBeInTheDocument();
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
        expect(screen.getByTestId('location-search')).toHaveTextContent(/^\?view=12&filters=none$/);
        const emptiedLink = `/tasks${screen.getByTestId('location-search').textContent}`;
        first.unmount();

        // A reload, or the same link opened by someone else, shows the emptied view, not the saved conditions.
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: [emptiedLink] });
        expect(await screen.findByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
        await waitFor(() => expect(taskTitles()).toHaveLength(TASKS.length));
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
        expect(screen.getByText('Modified view')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Save changes' })).toBeInTheDocument();
        expect(screen.getByTestId('location-search')).toHaveTextContent(/^\?view=12&filters=none$/);

        // Adding a condition again drops the mark; the URL names the condition instead.
        await user.selectOptions(screen.getByRole('combobox', { name: 'Status' }), 'Active');
        await waitFor(() => expect(screen.getByTestId('location-search')).toHaveTextContent('status=active'));
        expect(screen.getByTestId('location-search')).not.toHaveTextContent('filters=none');
    });

    it('reopens both saved quick filters from the saved view response', async () => {
        const view = {
            ...anaPlannedView,
            filters_json: { assigneeId: 7, status: 'planned', milestoneId: 5, needsAttention: true },
        };
        savedViewServiceMock.getAll.mockResolvedValue([view]);

        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks'] });
        await user.click(await screen.findByRole('button', { name: 'All tasks' }));
        await user.click(await screen.findByRole('menuitemradio', { name: /Ana planned/ }));

        const chips = await screen.findByRole('list', { name: 'Active filters' });
        expect(await within(chips).findByText('Milestone: #5')).toBeInTheDocument();
        expect(within(chips).getByText('Needs attention: Yes')).toBeInTheDocument();
        expect(screen.queryByText('Modified view')).not.toBeInTheDocument();
    });

    it('shows a failed Save changes next to the Modified view notice', async () => {
        savedViewServiceMock.update.mockRejectedValue({ response: { status: 409, data: { detail: 'The view changed elsewhere' } } });
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?view=12'] });
        const chips = await screen.findByRole('list', { name: 'Active filters' });
        await waitFor(() => expect(within(chips).getByText('Status: Planned')).toBeInTheDocument());
        await user.click(within(chips).getByRole('button', { name: 'Remove filter Status: Planned' }));

        await user.click(await screen.findByRole('button', { name: 'Save changes' }));

        // The failed save leaves the view modified; both the notice and the failure are shown.
        expect(await screen.findByRole('alert')).toHaveTextContent('The view changed elsewhere');
        expect(screen.getByText('Modified view')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Save changes' })).toBeEnabled();

        savedViewServiceMock.update.mockResolvedValue({ ...anaPlannedView, filters_json: { assigneeId: 7 } });
        await user.click(screen.getByRole('button', { name: 'Save changes' }));
        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
    });

    it('keeps a failed delete inside the open confirmation, also while the view is modified', async () => {
        savedViewServiceMock.delete.mockRejectedValue({ response: { status: 409, data: { detail: 'The view is in use' } } });
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12'] });
        const chips = await screen.findByRole('list', { name: 'Active filters' });
        await waitFor(() => expect(within(chips).getByText('Status: Planned')).toBeInTheDocument());
        await user.click(within(chips).getByRole('button', { name: 'Remove filter Status: Planned' }));
        expect(await screen.findByText('Modified view')).toBeInTheDocument();

        await user.click(screen.getByRole('button', { name: 'Ana planned' }));
        await user.click(await screen.findByRole('menuitem', { name: 'Delete' }));
        const dialog = await screen.findByRole('dialog', { name: 'Delete' });
        await user.click(within(dialog).getByRole('button', { name: 'Delete' }));

        expect(await within(dialog).findByRole('alert')).toHaveTextContent('The view is in use');
        expect(savedViewServiceMock.delete.mock.calls[0]?.[0]).toBe(12);
        expect(screen.getByTestId('location-search')).toHaveTextContent('view=12');

        await user.click(within(dialog).getByRole('button', { name: 'Cancel' }));
        await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Delete' })).not.toBeInTheDocument());
        expect(screen.getByText('Modified view')).toBeInTheDocument();
    });

    it('drops a deleted view from the link and resets the filters it had set', async () => {
        savedViewServiceMock.delete.mockResolvedValue(undefined);
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12'] });
        const chips = await screen.findByRole('list', { name: 'Active filters' });
        await waitFor(() => expect(within(chips).getByText('Status: Planned')).toBeInTheDocument());

        await user.click(screen.getByRole('button', { name: 'Ana planned' }));
        await user.click(await screen.findByRole('menuitem', { name: 'Delete' }));
        savedViewServiceMock.getAll.mockResolvedValue([]);
        const dialog = await screen.findByRole('dialog', { name: 'Delete' });
        await user.click(within(dialog).getByRole('button', { name: 'Delete' }));

        await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Delete' })).not.toBeInTheDocument());
        expect(savedViewServiceMock.delete.mock.calls[0]?.[0]).toBe(12);
        // The address is committed after the save's answer; the title, list and filters follow it.
        await waitFor(() => expect(screen.getByTestId('location-search')).toHaveTextContent(/^$/));
        expect(await screen.findByRole('heading', { level: 1, name: 'All tasks' })).toBeInTheDocument();
        await waitFor(() => expect(taskTitles()).toHaveLength(TASKS.length));
        expect(await screen.findByText('Saved view deleted')).toHaveAttribute('role', 'status');
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
        expect(screen.queryByText('Modified view')).not.toBeInTheDocument();
    });

    it('clears the search as well as the filters when the empty list offers Clear filters', async () => {
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?view=12&q=login'] });
        expect(await screen.findByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
        expect(await screen.findByRole('heading', { level: 2, name: 'Nothing matches the filters' })).toBeInTheDocument();
        expect(taskTitles()).toEqual([]);

        await user.click(screen.getByRole('button', { name: 'Clear filters' }));

        await waitFor(() => expect(taskTitles()).toHaveLength(TASKS.length));
        expect(screen.getByRole('heading', { level: 1, name: 'All tasks' })).toBeInTheDocument();
        expect(screen.getByRole('searchbox', { name: 'Search this list' })).toHaveValue('');
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
        expect(screen.getByTestId('location-search')).toHaveTextContent(/^$/);
    });

    it('clears an unmatched search alone from the empty list', async () => {
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks?q=nothing-matches'] });
        await user.click(await screen.findByRole('button', { name: 'Clear filters' }));

        await waitFor(() => expect(taskTitles()).toHaveLength(TASKS.length));
        expect(screen.getByRole('searchbox', { name: 'Search this list' })).toHaveValue('');
        expect(screen.getByTestId('location-search')).not.toHaveTextContent('q=');
    });

    it('lists the saved views in the title menu with Save as, Save changes, Duplicate and Delete', async () => {
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks'] });
        await user.click(await screen.findByRole('button', { name: 'All tasks' }));

        const menu = screen.getByRole('menu', { name: 'Saved views' });
        expect(within(menu).getByRole('menuitemradio', { name: 'All tasks' })).toHaveAttribute('aria-checked', 'true');
        await waitFor(() => expect(within(menu).getByRole('menuitemradio', { name: /Ana planned/ })).toBeInTheDocument());
        for (const name of ['Save as…', 'Save changes', 'Duplicate', 'Delete']) {
            expect(within(menu).getByRole('menuitem', { name })).toBeInTheDocument();
        }

        await user.click(within(menu).getByRole('menuitemradio', { name: /Ana planned/ }));
        expect(await screen.findByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
        expect(screen.getByTestId('location-search')).toHaveTextContent('?assignee=7&status=planned&view=12');
        await waitFor(() => expect(taskTitles()).toEqual(['Ship release build']));
    });

    const OLD_OVERFLOW = 'Work forecast beyond its iteration boundary; this retains the legacy view predicate.';
    const NEW_OVERFLOW = 'Tasks forecast to finish after the iteration ends.';
    const RUSSIAN_OVERFLOW = 'Прогноз завершения после окончания итерации.';
    it.each([
        { record: 'an untouched earlier', seed: 'tasks_overdue', name: 'Iteration overflow', stored: OLD_OVERFLOW,
            en: ['Iteration overflow', NEW_OVERFLOW], ru: ['Выход за итерацию', RUSSIAN_OVERFLOW] },
        { record: 'an upgraded', seed: 'tasks_overdue', name: 'Iteration overflow', stored: NEW_OVERFLOW,
            en: ['Iteration overflow', NEW_OVERFLOW], ru: ['Выход за итерацию', RUSSIAN_OVERFLOW] },
        { record: 'a renamed and edited', seed: 'tasks_overdue', name: 'Slipping', stored: `${OLD_OVERFLOW} Ask Ana.`,
            en: ['Slipping', `${OLD_OVERFLOW} Ask Ana.`], ru: ['Slipping', `${OLD_OVERFLOW} Ask Ana.`] },
        { record: 'a renamed, otherwise untouched', seed: 'tasks_overdue', name: 'Slipping', stored: OLD_OVERFLOW,
            en: ['Slipping', NEW_OVERFLOW], ru: ['Slipping', RUSSIAN_OVERFLOW] },
        { record: "a person's own", seed: null, name: 'Iteration overflow', stored: OLD_OVERFLOW,
            en: ['Iteration overflow', OLD_OVERFLOW], ru: ['Iteration overflow', OLD_OVERFLOW] },
    ].flatMap(record => (['en', 'ru'] as const).map(language => ({ ...record, language, shown: record[language] }))))(
        'names $record view and offers its description to a copy in $language', async ({ seed, name, stored, language, shown: [title, description] }) => {
            await changeAppLanguage(language);
            const view: SavedView = { ...anaPlannedView, seed_key: seed, name, description: stored, scope: seed ? 'system' : 'personal' };
            savedViewServiceMock.getAll.mockResolvedValue([view]);
            savedViewServiceMock.duplicate.mockReset().mockResolvedValue({ ...view, id: 14, seed_key: null, scope: 'personal' });
            const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?assignee=7&status=planned&view=12'] });

            await user.click(await screen.findByRole('button', { name: title }));
            const menu = screen.getByRole('menu', { name: i18n.t('surfaces.savedViews.savedViews') });
            expect(within(menu).getByRole('menuitemradio', { name: new RegExp(`^${title}`) })).toHaveAttribute('aria-checked', 'true');
            await user.click(within(menu).getByRole('menuitem', { name: i18n.t('surfaces.savedViews.duplicate') }));

            const dialog = screen.getByRole('dialog');
            expect(within(dialog).getByRole('textbox', { name: i18n.t('surfaces.savedViews.description') })).toHaveValue(description);
            await user.click(within(dialog).getByRole('button', { name: i18n.t('surfaces.savedViews.duplicate') }));
            await waitFor(() => expect(savedViewServiceMock.duplicate).toHaveBeenCalledWith(12, expect.objectContaining({ description })));
        });

    it('saves Milestone and Needs attention with changes to a view', async () => {
        const updated = { ...anaPlannedView, filters_json: { assigneeId: 7, status: 'active', milestoneId: 5, needsAttention: true } };
        savedViewServiceMock.update.mockImplementation(async () => {
            savedViewServiceMock.getAll.mockResolvedValue([updated]);
            return updated;
        });
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, {
            initialEntries: ['/tasks?assignee=7&status=active&milestone=5&attention=yes&view=12'],
        });

        expect(await screen.findByText('Modified view')).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Save changes' }));

        await waitFor(() => expect(savedViewServiceMock.update).toHaveBeenCalled());
        const [id, payload] = savedViewServiceMock.update.mock.calls[0];
        expect(id).toBe(12);
        expect(payload.filters_json).toMatchObject({ assigneeId: 7, status: 'active', milestoneId: 5, needsAttention: true });
        expect(await screen.findByText('Saved view updated')).toBeInTheDocument();
    });

    it('marks a view modified when Milestone or Needs attention differ from it', async () => {
        renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?assignee=7&status=planned&milestone=5&attention=yes&view=12'] });

        expect(await screen.findByRole('heading', { level: 1, name: 'Ana planned' })).toBeInTheDocument();
        expect(await screen.findByText('Modified view')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Save changes' })).toBeInTheDocument();
    });

    it('saves Needs attention with a new saved view', async () => {
        const created = { ...anaPlannedView, id: 13, name: 'Needs a look', filters_json: { status: 'active', needsAttention: true } };
        savedViewServiceMock.create.mockImplementation(async () => {
            savedViewServiceMock.getAll.mockResolvedValue([anaPlannedView, created]);
            return created;
        });
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?status=active&attention=yes'] });

        await user.click(await screen.findByRole('button', { name: 'Save as…' }));
        const dialog = screen.getByRole('dialog');
        expect(within(dialog).queryByRole('note')).not.toBeInTheDocument();
        await user.type(within(dialog).getByRole('textbox', { name: 'Name' }), 'Needs a look');
        await user.click(within(dialog).getByRole('button', { name: 'Save' }));

        await waitFor(() => expect(savedViewServiceMock.create).toHaveBeenCalled());
        const payload = savedViewServiceMock.create.mock.calls[0][0];
        expect(payload.filters_json).toMatchObject({ status: 'active', needsAttention: true });
        expect(await screen.findByText('Saved view created')).toBeInTheDocument();
    });

    it('keeps saving, copying and deleting views off in a read-only session, while choosing a view stays open', async () => {
        const READ_ONLY = 'This session is read-only.';
        const { user } = renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?status=active&attention=yes'], identity: memberIdentity({ access: 'observe' }) });

        const saveAs = await screen.findByRole('button', { name: 'Save as…' });
        expect(saveAs).toBeDisabled();
        expect(saveAs).toHaveAccessibleDescription(READ_ONLY);
        await user.click(screen.getByRole('button', { name: 'All tasks' }));
        const menu = screen.getByRole('menu', { name: 'Saved views' });
        await waitFor(() => expect(within(menu).getByRole('menuitemradio', { name: /Ana planned/ })).not.toHaveAttribute('aria-disabled'));
        for (const name of ['Save as…', 'Save changes', 'Duplicate', 'Delete']) {
            const item = within(menu).getByRole('menuitem', { name });
            expect(item).toHaveAttribute('aria-disabled', 'true');
            expect(item).toHaveAccessibleDescription(READ_ONLY);
        }
        await user.click(within(menu).getByRole('menuitem', { name: 'Save as…' }));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(savedViewServiceMock.create).not.toHaveBeenCalled();
    });

    it('narrows the visible list while typing in search and restores it when search is cleared', async () => {
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks'] });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeInTheDocument();
        expect(taskTitles()).toHaveLength(3);

        const search = screen.getByRole('searchbox', { name: 'Search this list' });
        await user.type(search, 'login');
        expect(taskTitles()).toEqual(['Fix login bug']);
        expect(screen.getByTestId('location-search')).toHaveTextContent('q=login');

        await user.clear(search);
        expect(taskTitles()).toHaveLength(3);
        expect(screen.getByTestId('location-search')).not.toHaveTextContent('q=');
    });

    it('shows a hand-over from Plan as a chip without the modified-view warning', async () => {
        renderWithProviders(<TasksPage />, { initialEntries: ['/tasks?planningIssue=unassigned&iterationId=1&fromPlanStep=schedule'] });

        const chips = await screen.findByRole('list', { name: 'Active filters' });
        expect(within(chips).getByText('Planning readiness: Unassigned')).toBeInTheDocument();
        await waitFor(() => expect(taskTitles()).toEqual(['Write launch notes']));
        expect(screen.queryByText('Modified view')).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Save as…' })).not.toBeInTheDocument();
        expect(screen.getByRole('link', { name: 'Return to plan' })).toBeInTheDocument();
    });

    it('keeps the layout, grouping and order in the URL', async () => {
        const { user } = renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: ['/tasks'] });
        expect(await screen.findByRole('button', { name: 'Write launch notes' })).toBeInTheDocument();

        await user.click(screen.getByRole('button', { name: 'View options' }));
        const options = screen.getByRole('dialog', { name: 'View options' });
        await user.selectOptions(within(options).getByRole('combobox', { name: 'Group by' }), 'none');
        await user.selectOptions(within(options).getByRole('combobox', { name: 'Sort by' }), 'title');
        expect(screen.getByTestId('location-search')).toHaveTextContent('?group=none&sort=title');
        expect(screen.queryByRole('heading', { level: 2, name: /Planned/ })).not.toBeInTheDocument();
        expect(taskTitles()).toEqual(['Fix login bug', 'Ship release build', 'Write launch notes']);
        await user.keyboard('{Escape}');

        await user.click(screen.getByRole('button', { name: 'Pipeline' }));
        expect(screen.getByTestId('location-search')).toHaveTextContent('layout=pipeline');
        expect(screen.getByRole('heading', { name: 'Hidden: The agent pipeline' })).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'View options' })).not.toBeInTheDocument();
    });
});

// jsdom has no layout engine, but it does apply stylesheets to getComputedStyle. These tests load the app's own
// rules (the Tailwind utilities the page uses, then planning-masters.css) and check what decides where rows sit:
// selecting may not change the layout styles of any box on the page, and whatever selecting adds must overlay the
// page in a positioned box that holds no task rows. A browser confirms the same with real coordinates:
// scripts/check-task-selection-layout.mjs.
const LAYOUT_PROPERTIES = [
    'display', 'position', 'float', 'top', 'bottom', 'transform', 'translate', 'scale', 'rotate', 'box-sizing',
    'width', 'min-width', 'max-width', 'height', 'min-height', 'max-height',
    'margin-top', 'margin-right', 'margin-bottom', 'margin-left',
    'padding-top', 'padding-right', 'padding-bottom', 'padding-left',
    'border-top-width', 'border-right-width', 'border-bottom-width', 'border-left-width',
    'font-size', 'line-height', 'white-space',
    'flex-direction', 'flex-wrap', 'flex-grow', 'flex-shrink', 'flex-basis', 'gap', 'row-gap', 'column-gap', 'grid-template-rows',
];
// jsdom caches computed styles, and a cached copy can lose a longhand set after a shorthand (the preflight's
// `padding: 0`, then `pr-2` or an inline padding). Adding a node clears that cache, so each element's style is read
// fresh once per pass and kept until `startStylePass` begins the next one.
let passStyles = new Map<Element, CSSStyleDeclaration>();
const startStylePass = () => { passStyles = new Map(); };
const freshStyle = (element: Element) => {
    let style = passStyles.get(element);
    if (!style) {
        const marker = document.createComment('');
        document.body.append(marker);
        marker.remove();
        style = getComputedStyle(element);
        passStyles.set(element, style);
    }
    return style;
};
// jsdom writes a zero length as "0" or "0px" depending on how the rule was read; both mean the same box.
const layoutOf = (element: Element) => {
    const style = freshStyle(element);
    return LAYOUT_PROPERTIES.map(property => `${property}:${style.getPropertyValue(property).replace(/(^|\s)0(px|rem|em)\b/g, '$10')}`);
};
const describeElement = (element: Element) => `<${element.tagName.toLowerCase()} class="${element.getAttribute('class') ?? ''}">`;

/** True when the element takes no space among the rows: hidden, or inside a positioned overlay that holds no task row. */
const overlaysPage = (element: Element, root: Element) => {
    const rows = [...root.querySelectorAll('[data-task-row]')];
    for (let node: Element | null = element; node && node !== root; node = node.parentElement) {
        const { position, display } = freshStyle(node);
        if (display === 'none') return true;
        if ((position === 'absolute' || position === 'fixed') && !rows.some(row => node.contains(row) || row.contains(node))) return true;
    }
    return false;
};

// jsdom ignores logical properties, and Tailwind writes px-*, my-*, inset-x-* and border-x with them, so the test
// stylesheet spells them out as the physical sides they mean in a left-to-right page.
const SIDES = { inline: ['left', 'right'], block: ['top', 'bottom'] } as const;
const physicalProperties = (stylesheet: string) => stylesheet.replace(
    /(^|[;{\s])(padding|margin|inset|scroll-padding|scroll-margin|border)-(inline|block)(-start|-end)?(-width|-style|-color)?\s*:\s*([^;}]+)/g,
    (_match, before: string, property: string, axis: 'inline' | 'block', edge: string | undefined, part: string | undefined, value: string) => {
        const sides = edge ? [SIDES[axis][edge === '-start' ? 0 : 1]] : SIDES[axis];
        const name = (side: string) => property === 'inset' ? side : `${property}-${side}${part ?? ''}`;
        return before + sides.map(side => `${name(side)}: ${value.trim()}`).join('; ');
    },
);

// Builds globals.css the way the Vite plugin does, for exactly the classes in `html`, with nesting flattened for jsdom.
const appStylesFor = async (html: string) => {
    const stylesDir = resolve(__dirname, '../styles');
    const compiler = await compile(readFileSync(resolve(stylesDir, 'globals.css'), 'utf8'), { base: stylesDir, onDependency: () => undefined });
    const parsed = new DOMParser().parseFromString(html, 'text/html');
    const candidates = new Set([...parsed.querySelectorAll('[class]')].flatMap(element => [...element.classList]));
    return `${physicalProperties(optimize(compiler.build([...candidates])).code)}\n${css}`;
};

/** Opens the page, ticks two tasks and opens Assign; `onRest` sees the page root before the first tick. */
const selectTwoAndAssign = async (fullScreen: boolean, onRest: (root: Element) => void = () => undefined) => {
    const { container } = renderWithProviders(<div className="wc"><TasksPage /></div>, { initialEntries: [fullScreen ? '/tasks?fullscreen=1' : '/tasks'] });
    await waitFor(() => expect(taskTitles()).toHaveLength(TASKS.length));
    const root = fullScreen ? container.querySelector('[data-fullscreen-workspace]') : container.firstElementChild;
    if (!root) throw new Error('The page did not render');
    onRest(root);
    // Plain clicks, so no hover or focus state changes the rows on its own.
    fireEvent.click(screen.getByRole('checkbox', { name: 'Select: Write launch notes' }));
    fireEvent.click(screen.getByRole('checkbox', { name: 'Select: Ship release build' }));
    const bar = await screen.findByTestId('task-bulk-operations');
    expect(bar).toHaveTextContent('Selected tasks: 2');
    fireEvent.click(within(bar).getByRole('button', { name: 'Assign' }));
    expect(await within(bar).findByRole('combobox', { name: 'Choose assignee' })).toBeInTheDocument();
    return { root, bar };
};

describe('Selecting tasks keeps the list still', () => {
    beforeEach(() => {
        workScopeMock.iteration = 1;
        iterationServiceMock.getAll.mockResolvedValue([{ id: 1, name: 'Iteration one', start_date: '2026-11-01', end_date: '2026-11-30' }]);
        iterationServiceMock.getById.mockResolvedValue({ id: 1, name: 'Iteration one', project_id: null });
        taskServiceMock.getByIteration.mockResolvedValue(TASKS);
        savedViewServiceMock.getAll.mockResolvedValue([]);
    });

    it.each([
        ['on the page, where the bar takes the toolbar\'s place', false],
        ['in full screen, where the bar covers the title', true],
    ])('changes no box that places the rows, and shows the selection bar over the page %s', async (_where, fullScreen) => {
        // A first pass collects the classes the page uses at rest and while selecting, for the stylesheet.
        let restHtml = '';
        const firstPass = await selectTwoAndAssign(fullScreen, root => { restHtml = root.outerHTML; });
        const stylesheet = await appStylesFor(`${restHtml}\n${firstPass.root.outerHTML}`);
        cleanup();

        const style = document.createElement('style');
        style.textContent = stylesheet;
        document.head.appendChild(style);
        try {
            const before = new Map<Element, { layout: string[]; overlay: boolean }>();
            const { root, bar } = await selectTwoAndAssign(fullScreen, rest => {
                startStylePass();
                for (const element of rest.querySelectorAll('*')) before.set(element, { layout: layoutOf(element), overlay: overlaysPage(element, rest) });
            });
            expect(root.querySelectorAll('[data-task-row]')).toHaveLength(TASKS.length);
            startStylePass();

            // The bar, its Assign editor and everything else selecting adds overlay the page.
            expect(overlaysPage(bar, root)).toBe(true);
            const added = [...root.querySelectorAll('*')].filter(element => !before.has(element));
            expect(added.length).toBeGreaterThan(0);
            expect(added.filter(element => !overlaysPage(element, root)).map(describeElement)).toEqual([]);
            // Nothing that took space is taken away.
            const removed = [...before].filter(([element, { overlay }]) => !root.contains(element) && !overlay);
            expect(removed.map(([element]) => describeElement(element))).toEqual([]);
            // No box that takes space changes its size, spacing or position rules.
            const changed = [...before].flatMap(([element, { layout, overlay }]) => {
                if (!root.contains(element) || (overlay && overlaysPage(element, root))) return [];
                const now = layoutOf(element);
                const changes = layout.map((entry, index) => entry === now[index] ? '' : `${entry} -> ${now[index]}`).filter(Boolean);
                return changes.length ? [{ element: describeElement(element), changes }] : [];
            });
            expect(changed).toEqual([]);
            // The toolbar the bar replaces keeps its place: hidden, not removed.
            if (!fullScreen) {
                const toolbar = screen.getByTestId('page-toolbar').closest('.wc-page-toolbar-frame');
                if (!toolbar) throw new Error('The toolbar frame is missing');
                expect(freshStyle(toolbar).visibility).toBe('hidden');
                expect(freshStyle(toolbar).display).not.toBe('none');
            }
        } finally {
            style.remove();
        }
    }, 30000);
});

describe('Tasks on a narrow screen', () => {
    /** The body of the first @media block with this condition that holds the selector, or ''. */
    const narrowBlock = (condition: string, selector: string) => {
        let from = 0;
        for (;;) {
            const at = css.indexOf(`@media (${condition})`, from);
            if (at === -1) return '';
            const open = css.indexOf('{', at);
            let depth = 1;
            let cursor = open + 1;
            while (depth > 0 && cursor < css.length) {
                if (css[cursor] === '{') depth += 1;
                if (css[cursor] === '}') depth -= 1;
                cursor += 1;
            }
            const body = css.slice(open + 1, cursor - 1);
            if (body.includes(selector)) return body;
            from = cursor;
        }
    };
    const ruleIn = (text: string, selector: string) => new RegExp(`${selector.replace(/[.>()*:]/g, '\\$&')} \\{([^}]*)\\}`).exec(text)?.[1] ?? '';

    it('lets the header and toolbar scroll away below 640px, so the list region keeps the page height', () => {
        const block = narrowBlock('max-width: 639px', '.tasks-workbench-shell');
        expect(block).not.toBe('');
        expect(ruleIn(block, '.wc .tasks-workbench-shell')).toContain('overflow-y: auto');
        const content = ruleIn(block, '.wc .tasks-workbench-shell > .tasks-workbench-content');
        expect(content).toContain('flex: 0 0 100%');
        expect(Number(/min-height: (\d+)px/.exec(content)?.[1])).toBeGreaterThanOrEqual(240);
        // The bulk bar stays in reach at the top while the toolbar has scrolled away.
        expect(ruleIn(block, '.wc .tasks-toolbar-wrap:has(.tasks-selection-slot > *)')).toMatch(/position: sticky; top: 0/);
    });

    it('keeps the wide layout: outside the narrow block the shell does not scroll and the list takes the free height', () => {
        const block = narrowBlock('max-width: 639px', '.tasks-workbench-shell');
        const wide = css.replace(block, '');
        expect(ruleIn(wide, '.wc .tasks-workbench-shell')).not.toContain('overflow');
        expect(wide).not.toContain('.tasks-workbench-shell > .tasks-workbench-content');
        expect(ruleIn(wide, '.wc .tasks-selection-slot')).toContain('position: absolute');
    });
});
