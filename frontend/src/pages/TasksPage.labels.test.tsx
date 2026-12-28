/** Tasks while a label lookup is under way, failed or retried: the rows stay, and only what needs the labels waits. */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { onlineManager, QueryClient } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import TasksPage from './TasksPage';
import { renderWithProviders } from '../test/renderWithProviders';
import { memberIdentity } from '../test/identityFixtures';
import {
    activeGroups, allGroups, answering, fails, held, labelledTasks, SERVER_WORDS, type Answer,
} from '../test/labelLookupFixtures';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import { taskLabelsEnglish } from '../i18n/taskLabels.en';
import { taskLabelsRussian } from '../i18n/taskLabels.ru';
import type { LabelGroup } from '../types/label';
import type { SavedView } from '../types/savedView';
import type { Task } from '../types/task';

const workScopeMock = vi.hoisted(() => ({ iteration: 1 as number | 'backlog', setIteration: vi.fn() }));
const iterationServiceMock = vi.hoisted(() => ({ getAll: vi.fn(), getById: vi.fn() }));
const taskServiceMock = vi.hoisted(() => ({ getByIteration: vi.fn(), getById: vi.fn() }));
const savedViewServiceMock = vi.hoisted(() => ({ getAll: vi.fn(), create: vi.fn(), update: vi.fn(), delete: vi.fn(), duplicate: vi.fn() }));
const labelServiceMock = vi.hoisted(() => ({ getGroups: vi.fn() }));
const teamServiceMock = vi.hoisted(() => ({ getByIteration: vi.fn() }));
const projectServiceMock = vi.hoisted(() => ({ getAll: vi.fn(), getRoadmapMilestones: vi.fn() }));
const sessionServiceMock = vi.hoisted(() => ({ getWhoAmI: vi.fn() }));

vi.mock('../features/scope/useWorkScope', () => ({
    useWorkScope: () => workScopeMock,
    useSetWorkScope: () => ({ setProject: vi.fn(), setIteration: vi.fn(), setScope: vi.fn() }),
}));
vi.mock('../services/iterationService', () => ({ iterationService: iterationServiceMock }));
vi.mock('../services/taskService', () => ({ taskService: taskServiceMock }));
vi.mock('../services/savedViewService', () => ({ savedViewService: savedViewServiceMock }));
vi.mock('../services/sessionService', () => ({ sessionService: sessionServiceMock }));
vi.mock('../services/labelService', () => ({ labelService: labelServiceMock }));
vi.mock('../services/projectService', () => ({ projectService: projectServiceMock }));
vi.mock('../services/teamService', () => ({ teamService: teamServiceMock }));
vi.mock('../components/tasks/TaskAgentReadinessBadge', () => ({ TaskAgentReadinessBadge: () => null }));

const areaView: SavedView = {
    id: 12, name: 'Area view', description: null, seed_key: null, view_type: 'tasks', scope: 'personal',
    filters_json: { labelGroupKeys: ['area'] }, sort_json: { sortKey: 'priority' }, columns_json: {},
    created_by_session_id: 3, owner_principal_id: null, schema_version: 1, is_valid: true, invalid_reason: null,
    created_at: '2026-11-01T00:00:00Z', updated_at: '2026-11-01T00:00:00Z',
};

const en = taskLabelsEnglish;
/** What each lookup answers next; A is the active labels, B is every label. */
let answer: { a: Answer<LabelGroup[]>; b: Answer<LabelGroup[]>; t: Answer<Task[]> };

const reads = (which: 'a' | 'b') => labelServiceMock.getGroups.mock.calls
    .filter(([params]) => Boolean((params as { include_inactive?: boolean } | undefined)?.include_inactive) === (which === 'b')).length;
const taskReads = () => taskServiceMock.getByIteration.mock.calls.length;

const LocationProbe = () => <output data-testid="location-search">{useLocation().search}</output>;
const address = () => screen.getByTestId('location-search').textContent ?? '';

const open = (url = '/tasks', options: Parameters<typeof renderWithProviders>[1] = {}) =>
    renderWithProviders(<><TasksPage /><LocationProbe /></>, { initialEntries: [url], ...options });

const rowTitles = () => screen.queryAllByRole('button', { name: /^(Alpha|Beta|Gamma)$/ }).map(row => row.textContent);
const row = (title: string) => screen.getByRole('button', { name: title });
const tick = (title: string) => screen.getByRole('checkbox', { name: `Select: ${title}` });
const listAlerts = () => screen.queryAllByRole('alert').filter(alert =>
    [en.title, taskLabelsRussian.title].some(title => within(alert).queryByText(title, { selector: 'p' })));
const notice = () => {
    const alerts = listAlerts();
    expect(alerts).toHaveLength(1);
    return alerts[0];
};
const retryButton = () => within(notice()).getByRole('button', { name: en.retry });
const nothingMatches = () => screen.queryByText('Nothing matches the filters');
const listBox = () => screen.getByRole('group', { name: 'Task list' });
const expectNoServerWords = () => {
    expect(document.body.textContent).not.toContain(SERVER_WORDS);
    expect(document.body.textContent).not.toContain('status code 503');
};

/** The swatch colour of a label chip in an opened row's details, or '' for a chip without one. */
const swatch = (slug: string) => {
    const chip = screen.getByText(slug, { selector: 'span.rounded-full' });
    return chip.querySelector<HTMLElement>('[aria-hidden="true"]')?.style.backgroundColor ?? '';
};
const BACKEND = 'rgb(17, 34, 51)';
const LEGACY = 'rgb(68, 85, 102)';

const openDetails = async (user: ReturnType<typeof open>['user'], title: string) => {
    // A row draws its menu button while the pointer or the focus is on it.
    fireEvent.mouseOver(screen.getByRole('button', { name: title }).closest('[data-task-row]')!);
    await user.click(screen.getByRole('button', { name: `Actions for ${title}` }));
    await user.click(await screen.findByRole('menuitem', { name: /^Details/ }));
};

const mockPhone = () => vi.stubGlobal('matchMedia', (media: string) => ({
    media, matches: media === '(max-width: 639px)', addEventListener: () => undefined, removeEventListener: () => undefined,
}));

const shownTitles = async (titles: string[]) => waitFor(() => expect(rowTitles()).toEqual(titles));
const ALL = ['Alpha', 'Beta', 'Gamma'];

describe('Tasks and the label lookups', () => {
    beforeEach(() => {
        answer = { a: answering(activeGroups), b: answering(allGroups), t: answering(labelledTasks()) };
        workScopeMock.iteration = 1;
        iterationServiceMock.getAll.mockResolvedValue([{ id: 1, name: 'Iteration one', start_date: '2026-11-01', end_date: '2026-11-30' }]);
        labelServiceMock.getGroups.mockReset().mockImplementation((params?: { include_inactive?: boolean }) => (
            params?.include_inactive ? answer.b() : answer.a()));
        taskServiceMock.getByIteration.mockReset().mockImplementation(() => answer.t());
        savedViewServiceMock.getAll.mockResolvedValue([areaView]);
        teamServiceMock.getByIteration.mockResolvedValue([]);
        projectServiceMock.getAll.mockResolvedValue([]);
        projectServiceMock.getRoadmapMilestones.mockResolvedValue({ items: [], next_cursor: null });
        sessionServiceMock.getWhoAmI.mockResolvedValue({ id: 3, principal_id: null });
    });

    afterEach(() => {
        onlineManager.setOnline(true);
        vi.unstubAllGlobals();
    });

    it('keeps every row, quick add and one short notice when only the archived labels fail', async () => {
        answer.b = fails;
        open();
        await screen.findByText(en.colors);

        expect(rowTitles()).toEqual(ALL);
        expect(screen.getByRole('textbox', { name: /task title|add a task/i })).toBeInTheDocument();
        expect(within(notice()).getByText(en.title)).toBeInTheDocument();
        expect(retryButton()).toBeEnabled();
        expectNoServerWords();
        expect(screen.queryByText('Some filter options could not be loaded.')).not.toBeInTheDocument();
    });

    it('lets rows be selected while the archived labels are missing', async () => {
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);

        await user.click(tick('Alpha'));
        await user.click(tick('Beta'));
        expect(await screen.findByText('Selected tasks: 2')).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Select all 3 matching tasks' }));
        expect(screen.getByText('Selected tasks: 3')).toBeInTheDocument();
        expect(notice()).toHaveTextContent(en.colors);
    });

    it.each([
        ['a label', '/tasks?label=backend', ['Alpha']],
        ['an archived label', '/tasks?label=legacy', ['Alpha']],
        ['a label group', '/tasks?labelGroup=area', ['Alpha']],
        ['a saved view with a label group', '/tasks?view=12', ['Alpha']],
    ])('applies %s completely without the archived labels', async (_case, url, expected) => {
        answer.b = fails;
        open(url);
        await screen.findByText(en.colors);

        await shownTitles(expected);
        expect(screen.queryByText(en.groupFilter)).not.toBeInTheDocument();
        expect(nothingMatches()).not.toBeInTheDocument();
    });

    it('says truthfully that nothing matches a label no task has', async () => {
        answer.b = fails;
        open('/tasks?label=none');
        await screen.findByText(en.colors);

        expect(await screen.findByText('Nothing matches the filters')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Clear filters' })).toBeInTheDocument();
        expect(screen.queryByText(en.groupFilter)).not.toBeInTheDocument();
    });

    it('leaves the active-label failure to the filter bar while no group filter needs the labels', async () => {
        answer.a = fails;
        const { user } = open('/tasks?label=backend');
        await screen.findByText('Some filter options could not be loaded.');
        await shownTitles(['Alpha']);

        await openDetails(user, 'Alpha');
        await waitFor(() => expect(swatch('legacy')).toBe(LEGACY));
        expect(swatch('backend')).toBe(BACKEND);
        expect(listAlerts()).toHaveLength(0);
        expect(screen.getByText('Label: backend')).toBeInTheDocument();
    });

    it.each([
        ['the active labels', false],
        ['both lookups', true],
    ])('withholds the rows of a group filter when %s failed, and never says nothing matches', async (_case, bothFail) => {
        answer.a = fails;
        if (bothFail) answer.b = fails;
        open('/tasks?labelGroup=area');
        await screen.findByText(en.groupFilter);

        expect(rowTitles()).toEqual([]);
        expect(nothingMatches()).not.toBeInTheDocument();
        expect(screen.getByRole('textbox', { name: /task title|add a task/i })).toBeInTheDocument();
        expect(within(notice()).getByRole('button', { name: en.retry })).toBeInTheDocument();
        expect(screen.queryByText(en.colors)).not.toBeInTheDocument();
        expectNoServerWords();
        expect(screen.queryByText(/^Selected tasks/)).not.toBeInTheDocument();
    });

    it('shows loading, not an empty result, while the labels of a group filter are on the way', async () => {
        const later = held<LabelGroup[]>();
        answer.a = later.answer;
        open('/tasks?labelGroup=area');

        // The tasks are read; the list box holds no row yet.
        const box = await screen.findByRole('group', { name: 'Task list' });
        expect(within(box).getByText('Loading tasks…')).toBeInTheDocument();
        expect(rowTitles()).toEqual([]);
        expect(nothingMatches()).not.toBeInTheDocument();
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();

        await act(async () => { later.resolve(activeGroups); });
        await shownTitles(['Alpha']);
    });

    it('leaves the blocked list with Clear in the filter chips', async () => {
        answer.a = fails;
        const { user } = open('/tasks?view=12');
        await screen.findByText(en.groupFilter);
        expect(rowTitles()).toEqual([]);

        await user.click(screen.getByRole('button', { name: 'Clear' }));

        await shownTitles(ALL);
        expect(address()).not.toContain('labelGroup');
        expect(listAlerts()).toHaveLength(0);
    });

    it('leaves the blocked list with Clear filters in the notice, and keeps the focus in the list', async () => {
        answer.a = fails;
        const { user } = open('/tasks?labelGroup=area');
        await screen.findByText(en.groupFilter);

        await user.click(within(notice()).getByRole('button', { name: 'Clear filters' }));

        await shownTitles(ALL);
        expect(address()).not.toContain('labelGroup');
        expect(listBox()).toHaveFocus();
    });

    it('keeps the usual no-tasks state for an iteration without tasks', async () => {
        answer.a = fails;
        answer.t = answering([]);
        open('/tasks?labelGroup=area');

        expect(await screen.findByText('No tasks yet')).toBeInTheDocument();
        expect(screen.queryByText(en.groupFilter)).not.toBeInTheDocument();
    });

    it('keeps loaded labels in use when reading them again fails', async () => {
        const { user, queryClient } = open('/tasks?labelGroup=area');
        await shownTitles(['Alpha']);
        await user.click(tick('Alpha'));
        await openDetails(user, 'Alpha');

        answer.a = fails;
        answer.b = fails;
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['label-groups'] }); });
        await screen.findByText('Some filter options could not be refreshed. Previously loaded options are still available.');

        expect(rowTitles()).toEqual(['Alpha']);
        expect(tick('Alpha')).toBeChecked();
        expect(swatch('backend')).toBe(BACKEND);
        expect(swatch('legacy')).toBe(LEGACY);
        expect(listAlerts()).toHaveLength(0);
    });

    it('lets a read-only session read the rows and retry', async () => {
        answer.b = fails;
        const { user } = open('/tasks', { identity: memberIdentity({ access: 'observe' }) });
        await screen.findByText(en.colors);

        expect(rowTitles()).toEqual(ALL);
        for (const title of ALL) {
            expect(tick(title)).toBeDisabled();
            expect(tick(title)).toHaveAccessibleDescription(i18n.t('disabledReasons.readOnlySession'));
        }
        expect(retryButton()).toBeEnabled();

        const before = reads('b');
        answer.b = answering(allGroups);
        await user.click(retryButton());
        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(reads('b')).toBe(before + 1);
    });

    it('restores the colours on Retry and keeps the selection, filters and open details', async () => {
        answer.b = fails;
        const { user } = open('/tasks?status=planned&q=a');
        await screen.findByText(en.colors);
        await user.click(tick('Alpha'));
        await openDetails(user, 'Alpha');
        const rowElements = ALL.map(row);
        const before = { a: reads('a'), b: reads('b'), t: taskReads(), address: address() };

        answer.b = answering(allGroups);
        await user.click(retryButton());

        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(reads('b')).toBe(before.b + 1);
        expect(reads('a')).toBe(before.a);
        expect(taskReads()).toBe(before.t);
        expect(swatch('legacy')).toBe(LEGACY);
        expect(address()).toBe(before.address);
        expect(tick('Alpha')).toBeChecked();
        expect(ALL.map(row)).toEqual(rowElements);
        ALL.forEach((title, index) => expect(row(title)).toBe(rowElements[index]));
    });

    it('keeps the notice and its focused button while the retry is under way, and keeps newer choices', async () => {
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        const later = held<LabelGroup[]>();
        answer.b = later.answer;
        const before = reads('b');
        const element = notice();
        const button = retryButton();

        await user.click(button);
        await waitFor(() => expect(button).toHaveAttribute('aria-busy', 'true'));
        expect(button).toHaveAttribute('aria-disabled', 'true');
        expect(button).toHaveFocus();
        expect(notice()).toBe(element);
        expect(element).toHaveTextContent(en.colors);
        expect(rowTitles()).toEqual(ALL);
        await user.click(button);
        expect(reads('b')).toBe(before + 1);

        await user.click(tick('Beta'));
        await user.type(screen.getByRole('searchbox', { name: 'Search this list' }), 'a');
        await act(async () => { later.resolve(allGroups); });

        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(tick('Beta')).toBeChecked();
        expect(address()).toContain('q=a');
    });

    it('says once that it still fails after a failed retry, in the same alert', async () => {
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        await user.click(tick('Alpha'));
        const element = notice();
        const button = retryButton();

        const second = held<LabelGroup[]>();
        answer.b = second.answer;
        await user.click(button);
        await waitFor(() => expect(button).toHaveAttribute('aria-busy', 'true'));
        // A disabled button would drop the focus in a browser while it reads.
        expect(button).toBeEnabled();
        await act(async () => { second.reject(new Error('still unavailable')); });

        await screen.findByText(en.colorsAgain);
        expect(notice()).toBe(element);
        expect(retryButton()).toBe(button);
        expect(button).toBeEnabled();
        expect(button).not.toHaveAttribute('aria-busy');
        expect(button).toHaveFocus();
        expect(tick('Alpha')).toBeChecked();
        expect(rowTitles()).toEqual(ALL);

        answer.b = answering(allGroups);
        await user.click(button);
        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(tick('Alpha')).toBeChecked();
    });

    it('counts ended reads, not the repeated attempt of one read', async () => {
        const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1, retryDelay: 0 } } });
        answer.b = fails;
        const { user } = open('/tasks', { queryClient });

        await screen.findByText(en.colors);
        expect(reads('b')).toBe(2);
        expect(screen.queryByText(en.colorsAgain)).not.toBeInTheDocument();

        await user.click(retryButton());
        await screen.findByText(en.colorsAgain);
        expect(reads('b')).toBe(4);
    });

    it('moves the focus to the list when the focused Retry goes, without scrolling', async () => {
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        const focus = vi.spyOn(listBox(), 'focus');

        answer.b = answering(allGroups);
        await user.click(retryButton());

        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(listBox()).toHaveFocus();
        expect(focus).toHaveBeenCalledWith({ preventScroll: true });
    });

    it('leaves the focus where the person put it while the retry was under way', async () => {
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        const later = held<LabelGroup[]>();
        answer.b = later.answer;
        await user.click(retryButton());

        const search = screen.getByRole('searchbox', { name: 'Search this list' });
        await user.click(search);
        await act(async () => { later.resolve(allGroups); });

        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(search).toHaveFocus();
    });

    it('keeps a selection made before the group filter through two retries', async () => {
        answer.a = fails;
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        await user.click(tick('Alpha'));
        await user.click(tick('Beta'));

        await user.click(screen.getByRole('button', { name: 'All tasks' }));
        await user.click(await screen.findByRole('menuitemradio', { name: /Area view/ }));

        await screen.findByText(en.groupFilter);
        expect(rowTitles()).toEqual([]);
        expect(screen.queryByText(/^Selected tasks/)).not.toBeInTheDocument();
        const chosen = address();

        const button = retryButton();
        await user.click(button);
        await screen.findByText(en.groupFilterAgain);
        expect(retryButton()).toBe(button);
        expect(button).toHaveFocus();
        expect(rowTitles()).toEqual([]);

        const before = { a: reads('a'), b: reads('b') };
        answer.a = answering(activeGroups);
        answer.b = answering(allGroups);
        await user.click(button);

        await shownTitles(['Alpha']);
        await waitFor(() => expect(listAlerts()).toHaveLength(0));
        expect(reads('a')).toBe(before.a + 1);
        expect(reads('b')).toBe(before.b + 1);
        expect(tick('Alpha')).toBeChecked();
        expect(screen.getByText('Selected tasks: 1')).toBeInTheDocument();
        expect(address()).toBe(chosen);
        expect(listBox()).toHaveFocus();
    });

    it('keeps the blocked list and its notice while the retry waits for the network', async () => {
        answer.a = fails;
        answer.b = fails;
        const { user } = open('/tasks?labelGroup=area');
        await screen.findByText(en.groupFilter);
        const element = notice();

        act(() => onlineManager.setOnline(false));
        answer.a = answering(activeGroups);
        answer.b = answering(allGroups);
        const button = retryButton();
        await user.click(button);

        await waitFor(() => expect(button).toHaveAttribute('aria-busy', 'true'));
        expect(button).toHaveFocus();
        expect(notice()).toBe(element);
        expect(rowTitles()).toEqual([]);
        expect(nothingMatches()).not.toBeInTheDocument();

        await act(async () => { onlineManager.setOnline(true); });
        await shownTitles(['Alpha']);
        await waitFor(() => expect(listAlerts()).toHaveLength(0));
    });

    it('shows the rows as soon as the active labels return, in the same alert', async () => {
        answer.a = fails;
        answer.b = fails;
        const { user } = open('/tasks?labelGroup=area');
        await screen.findByText(en.groupFilter);
        const element = notice();
        const button = retryButton();
        const archived = held<LabelGroup[]>();
        answer.a = answering(activeGroups);
        answer.b = archived.answer;

        await user.click(button);

        await shownTitles(['Alpha']);
        expect(notice()).toBe(element);
        expect(element).toHaveTextContent(en.colors);
        expect(retryButton()).toBe(button);
        expect(button).toHaveAttribute('aria-busy', 'true');
        expect(button).toHaveFocus();

        await act(async () => { archived.reject(new Error('still unavailable')); });
        await screen.findByText(en.colorsAgain);
        expect(notice()).toBe(element);
        expect(button).toBeEnabled();
        expect(button).not.toHaveAttribute('aria-busy');
        expect(button).toHaveFocus();
    });

    it('shows the rows without colours when both lookups fail, and Retry labels reads both', async () => {
        answer.a = fails;
        answer.b = fails;
        const { user } = open();
        await screen.findByText(en.colors);
        await screen.findByText('Some filter options could not be loaded.');
        expect(rowTitles()).toEqual(ALL);
        await openDetails(user, 'Alpha');
        expect(swatch('backend')).toBe('');
        expect(swatch('legacy')).toBe('');
        expect(listAlerts()).toHaveLength(1);

        const before = { a: reads('a'), b: reads('b') };
        answer.a = answering(activeGroups);
        answer.b = answering(allGroups);
        await user.click(retryButton());

        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
        expect(reads('a')).toBe(before.a + 1);
        expect(reads('b')).toBe(before.b + 1);
        expect(swatch('backend')).toBe(BACKEND);
        expect(swatch('legacy')).toBe(LEGACY);
    });

    it('says it in Russian on a phone, for the colours and for the blocked list', async () => {
        const ru = taskLabelsRussian;
        expect(Object.keys(ru).sort()).toEqual(Object.keys(en).sort());
        mockPhone();
        await changeAppLanguage('ru');

        answer.b = fails;
        const colors = open();
        await screen.findByText(ru.colors);
        expect(within(notice()).getByText(ru.title)).toBeInTheDocument();
        await colors.user.click(within(notice()).getByRole('button', { name: ru.retry }));
        await screen.findByText(ru.colorsAgain);
        colors.unmount();

        answer.a = fails;
        const blocked = open('/tasks?labelGroup=area');
        await screen.findByText(ru.groupFilter);
        expect(screen.getByRole('button', { name: 'Фильтры (активных: 1)' })).toBeInTheDocument();
        await blocked.user.click(within(notice()).getByRole('button', { name: ru.retry }));
        await screen.findByText(ru.groupFilterAgain);
        expectNoServerWords();
    });
});
