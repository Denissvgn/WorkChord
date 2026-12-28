import { startTransition, StrictMode, useEffect, useReducer } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createBrowserRouter, Link, Route, RouterProvider, Routes, useLocation, useNavigate, type NavigateFunction } from 'react-router-dom';
import { ToastProvider } from '../components/feedback/ToastProvider';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../features/workspaceQueryPolicy';
import type { WorkspaceIdentity } from '../features/identity/identityService';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import { IdentityContext } from '../features/identity/identityContext';
import { confirmedLocalIdentity, localIdentity, memberIdentity } from '../test/identityFixtures';
import { expectPageChrome } from '../test/pageChrome';
import { createTestQueryClient, renderWithDataRouter, renderWithProviders } from '../test/renderWithProviders';
import type { SavedView } from '../types/savedView';
import type { TriageItem } from '../types/triage';
import TriagePage from './TriagePage';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn(), put: vi.fn(), delete: vi.fn() }));
vi.mock('../services/api', () => ({ default: api }));

type Language = 'en' | 'ru';
const LANGUAGES: Language[] = ['en', 'ru'];

// The sentences this page adds, written out so that a changed word fails here.
const TEXT = {
    defaultFilters: {
        en: 'Default filters',
        ru: 'Фильтры по умолчанию',
    },
    stores: {
        en: 'The view stores the search, Show, Status, Source, Labels and Details shown now. It does not store the selected request.',
        ru: 'Представление сохраняет поиск и значения «Показать», «Статус», «Источник», «Метки» и «Детали», выбранные сейчас. Выбранный запрос не сохраняется.',
    },
    ownAccount: {
        en: 'This view is personal: other accounts cannot open it.',
        ru: 'Это личное представление: под другими учётными записями оно не открывается.',
    },
    unsavedFilters: {
        en: 'These filters are not saved. Save them as a view to keep them.',
        ru: 'Эти фильтры не сохранены. Сохраните их как представление, чтобы не потерять.',
    },
    unsavedChanges: {
        en: 'These changes are not saved. Reloading the page or opening its link shows the saved view.',
        ru: 'Эти изменения не сохранены. После перезагрузки страницы или по её ссылке откроется сохранённое представление.',
    },
    partial: {
        en: 'This view also holds conditions that this page cannot show: {{conditions}}. The list does not apply them, and saving stores only what is shown.',
        ru: 'В представлении есть условия, которые эта страница не показывает: {{conditions}}. Список их не учитывает, а при сохранении остаётся только то, что показано.',
    },
    unavailableBody: {
        en: 'It was deleted, is no longer valid, or is not a Triage view that you can open. Your filters are unchanged.',
        ru: 'Оно удалено, недействительно или не является доступным вам представлением «Триажа». Фильтры не изменены.',
    },
    loadFailedBody: {
        en: 'Your filters are unchanged.',
        ru: 'Фильтры не изменены.',
    },
    duplicateName: {
        en: 'A view named “{{name}}” already exists. Use another name.',
        ru: 'Представление «{{name}}» уже есть. Введите другое название.',
    },
    saveFailed: {
        en: 'The view was not saved. Your filters are unchanged.',
        ru: 'Представление не сохранено. Фильтры не изменены.',
    },
    saveUnknown: {
        en: 'WorkChord did not confirm the save, so the view may or may not have been saved. Check the list of saved views before you save again.',
        ru: 'WorkChord не подтвердил сохранение, поэтому представление могло сохраниться, а могло и нет. Прежде чем сохранять снова, проверьте список сохранённых представлений.',
    },
    signedOut: {
        en: 'The view was not saved because your session has ended. Sign in again, then save. The name and filters are kept in this tab.',
        ru: 'Представление не сохранено: сеанс завершился. Войдите снова и сохраните. Название и фильтры остаются в этой вкладке.',
    },
    viewGone: {
        en: 'This view no longer exists, so nothing was saved. Your filters are unchanged.',
        ru: 'Этого представления больше нет, поэтому ничего не сохранено. Фильтры не изменены.',
    },
    needsPerson: {
        en: 'Only a signed-in person can save, change or delete a personal view, and nobody is signed in to this browser. You can still filter requests and open saved views.',
        ru: 'Сохранять, изменять и удалять личные представления может только вошедший пользователь, а в этом браузере вход не выполнен. Фильтровать запросы и открывать сохранённые представления можно и без входа.',
    },
    changeUnknown: {
        en: 'WorkChord did not confirm the save. If “Modified view” is still shown, save the changes again.',
        ru: 'WorkChord не подтвердил сохранение. Если по-прежнему видна надпись «Представление изменено», сохраните изменения ещё раз.',
    },
};

const F0 = { active: true, statuses: [] as string[], q: '', source: '', labels: [] as string[], needs_details: null as boolean | null };
const stamp = '2026-11-01T10:00:00Z';
const view = (overrides: Partial<SavedView> = {}): SavedView => ({
    id: 5, name: 'Mine', description: null, seed_key: null, view_type: 'triage', scope: 'personal', filters_json: { ...F0, statuses: ['new'] },
    sort_json: {}, columns_json: {}, created_by_session_id: 3, owner_principal_id: 9, schema_version: 2, is_valid: true,
    invalid_reason: null, created_at: stamp, updated_at: stamp, ...overrides,
});
const builtIn = view({
    id: 1, name: 'Needs triage', seed_key: 'triage_needs_triage', scope: 'system', owner_principal_id: null, created_by_session_id: null,
});
const item = (overrides: Partial<TriageItem>): TriageItem => ({
    id: 7, title: 'Import holidays', description: 'Calendar request', source: 'email', status: 'new', labels: ['calendar'],
    metadata_json: {}, request_count: 0, created_at: stamp, updated_at: stamp, ...overrides,
});
const items = [
    item({}),
    item({ id: 8, title: 'Improve search', source: 'web', labels: ['search'] }),
    item({ id: 9, title: 'Odd request', source: 'x,y&z', labels: ['метка/1 100%'] }),
];

/** What the server holds and answers; a test queues an answer to replace the next read or write. */
let views: SavedView[];
let whoami: { id: number; principal_id: number | null };
let listAnswers: Array<() => Promise<unknown>>;

const deferred = <T,>() => {
    let resolve!: (value: T) => void;
    let reject!: (reason: unknown) => void;
    const promise = new Promise<T>((done, fail) => { resolve = done; reject = fail; });
    return { promise, resolve, reject };
};
const refusal = (status: number, detail?: string) => Promise.reject({ response: { status, data: detail ? { detail } : {} } });
const lostAnswer = () => Promise.reject({ request: {} });
/** The next list read waits until the test answers it. */
const holdListRead = () => {
    const held = deferred<{ data: SavedView[] }>();
    listAnswers.push(() => held.promise);
    return held;
};

const store = (body: Partial<SavedView>) => {
    const record = view({ ...body, id: 12 });
    views = [...views, record];
    return record;
};

beforeEach(() => {
    views = [];
    whoami = { id: 3, principal_id: 9 };
    listAnswers = [];
    sessionStorage.clear();
    api.get.mockReset();
    api.post.mockReset();
    api.put.mockReset();
    api.delete.mockReset();
    api.get.mockImplementation(async (path: string) => {
        if (path === '/saved-views?view_type=triage') return listAnswers.shift()?.() ?? { data: [...views] };
        if (path === '/session/whoami') return { data: whoami };
        if (path === '/iterations/page') return { data: { items: [], has_more: false, upper_id: 0 } };
        if (path === '/projects/page') return { data: { items: [], has_more: false, upper_id: 0 } };
        if (path.includes('/duplicate-suggestions')) return { data: { triage_item_id: 7, triage_items: [], tasks: [] } };
        if (path.startsWith('/triage?')) return { data: items };
        return { data: [] };
    });
    api.post.mockImplementation(async (path: string, body: Partial<SavedView>) => path === '/saved-views' ? { data: store(body) } : { data: {} });
    api.put.mockImplementation(async (path: string, body: Partial<SavedView>) => {
        const id = Number(path.split('/').pop());
        views = views.map(entry => entry.id === id ? { ...entry, ...body } : entry);
        return { data: views.find(entry => entry.id === id) };
    });
    api.delete.mockImplementation(async (path: string) => {
        views = views.filter(entry => entry.id !== Number(path.split('/').pop()));
        return { data: {} };
    });
});

const cleanups: Array<() => void> = [];
afterEach(async () => {
    cleanups.splice(0).forEach(cleanup => cleanup());
    await changeAppLanguage('en');
});

/** The page's own client: its freshness policy acts as in the app; retries are off so a failure shows at once. */
const pageClient = () => {
    const client = createWorkspaceQueryClient('test');
    cleanups.push(installWorkspaceQueryPolicy(client));
    for (const root of ['saved-views', 'triage', 'iterations', 'projects', 'session']) {
        client.setQueryDefaults([root], { ...client.getQueryDefaults([root]), retry: false });
    }
    return client;
};

let go: NavigateFunction;
let redraw: () => void;
const Probe = () => {
    const navigator = useNavigate();
    const [, draw] = useReducer((count: number) => count + 1, 0);
    useEffect(() => { go = navigator; }, [navigator]);
    useEffect(() => { redraw = draw; }, []);
    const location = useLocation();
    return <output data-testid="location">{location.pathname + location.search}</output>;
};
const navigate = (to: string) => act(async () => { await go(to); });
/**
 * Runs everything already under way, so that what is asserted afterwards is the page's last word: requests already
 * answered, the query cache's notices (sent on a timer), React's queued work and effects, and the address, which the
 * router commits in a transition. A transition asked for now commits together with every earlier one, so no machine
 * load changes the order.
 *
 * What a user's action changes in its own handler needs no waiting: user-event runs the action inside `act`, which
 * commits all of it, address and focus included, before it returns. Whatever follows an answer (a read or a save)
 * is awaited by its own condition, and every "nothing happened" is asserted after `settle` behind something that shows
 * the moment has passed.
 */
const settle = () => act(async () => {
    await new Promise(resolve => setTimeout(resolve, 0));
    await new Promise(resolve => setTimeout(resolve, 0));
    startTransition(() => redraw());
});

interface OpenOptions {
    identity?: WorkspaceIdentity;
    client?: QueryClient;
    strict?: boolean;
    routes?: boolean;
}

const open = (path = '/triage', { identity = memberIdentity({ access: 'full' }), client = createTestQueryClient(), strict = false, routes = false }: OpenOptions = {}) => {
    const page = routes
        ? <Routes><Route path="/triage" element={<TriagePage />} /><Route path="/tasks" element={<p>Other page</p>} /></Routes>
        : <TriagePage />;
    const tree = <>{page}<Probe /></>;
    return renderWithProviders(strict ? <StrictMode>{tree}</StrictMode> : tree, { identity, queryClient: client, initialEntries: [path] });
};
type User = ReturnType<typeof open>['user'];

const t = (key: string) => i18n.t(key) as string;
const words = () => ({
    pageTitle: t('surfaces.triagePage.triageIntake'),
    search: t('surfaces.triagePage.searchIntake'),
    status: t('surfaces.triagePage.status'),
    source: t('surfaces.triagePage.source'),
    labels: t('surfaces.triagePage.labels'),
    details: t('surfaces.triagePage.detailsFilterLabel'),
    all: t('surfaces.triagePage.all'),
    waiting: t('surfaces.triagePage.waiting'),
    savedViews: t('surfaces.savedViews.savedViews'),
    saveAs: t('teamwork.saveAs'),
    saveChanges: t('teamwork.saveChanges'),
    modified: t('teamwork.modifiedView'),
    reset: t('teamwork.resetView'),
    remove: t('surfaces.savedViews.delete'),
    dialog: t('surfaces.savedViews.saveCurrentView'),
    name: t('surfaces.savedViews.name'),
    description: t('surfaces.savedViews.description'),
    save: t('surfaces.savedViews.save'),
    cancel: t('surfaces.savedViews.cancel'),
    scope: t('surfaces.savedViews.scope'),
    nameRequired: t('surfaces.savedViews.nameIsRequired'),
    created: t('surfaces.savedViews.savedViewCreated'),
    updated: t('surfaces.savedViews.savedViewUpdated'),
    deleted: t('surfaces.savedViews.savedViewDeleted'),
    deleteFailed: t('surfaces.savedViews.failedToDeleteView'),
    invalid: t('surfaces.savedViews.invalid'),
    unavailable: t('tasks.savedViewUnavailable'),
    loading: t('tasks.loadingSavedView'),
    loadFailed: t('tasks.savedViewsLoadFailed'),
    readOnly: t('disabledReasons.readOnlySession'),
    retry: t('queryFeedback.retry'),
});

const title = () => screen.getByRole('heading', { level: 1 });
const trigger = () => within(title()).getByRole('button');
const titled = (name: string) => screen.findByRole('heading', { level: 1, name });
const location = () => screen.getByTestId('location').textContent ?? '';
const searchBox = () => screen.getByRole('textbox', { name: words().search });
const select = (name: string) => screen.getByRole('combobox', { name }) as HTMLSelectElement;
const chips = () => [...screen.queryAllByRole('list', { name: t('filterBar.active') })]
    .flatMap(list => within(list).queryAllByRole('listitem').map(entry => entry.textContent));
const listRequests = () => api.get.mock.calls.map(call => String(call[0])).filter(path => path.startsWith('/triage?') && path.includes('limit=100'));
const lastRequest = () => listRequests().at(-1);
const request = (...pairs: Array<[string, string]>) => `/triage?${new URLSearchParams([...pairs, ['limit', '100']])}`;
/** What the person has set, as the page shows it. */
const shown = () => ({
    search: (searchBox() as HTMLInputElement).value,
    waiting: screen.getByRole('button', { name: words().waiting }).getAttribute('aria-pressed'),
    chips: chips(),
    request: lastRequest(),
});
const ready = () => screen.findByRole('heading', { name: items[0].title });
const menu = async (user: User) => {
    await user.click(trigger());
    return screen.getByRole('menu', { name: words().savedViews });
};
const menuItem = async (user: User, name: string | RegExp) => within(await menu(user)).getByRole('menuitem', { name });
const openSaveAs = async (user: User) => {
    await user.click(await menuItem(user, words().saveAs));
    return screen.getByRole('dialog', { name: words().dialog });
};
const nameField = (dialog: HTMLElement) => within(dialog).getByRole('textbox', { name: words().name });
const saveButton = (dialog: HTMLElement) => within(dialog).getByRole('button', { name: words().save });
const saveAs = async (user: User, name = 'Mine') => {
    const dialog = await openSaveAs(user);
    await user.type(nameField(dialog), name);
    await user.click(saveButton(dialog));
    return dialog;
};
const setFilter = (user: User, name: string, value: string) => user.selectOptions(select(name), value);
const posted = () => api.post.mock.calls.filter(call => call[0] === '/saved-views');
const writes = () => [...posted(), ...api.put.mock.calls, ...api.delete.mock.calls];
const headerButton = (name: string) => screen.queryByRole('button', { name });
/** A browser takes the focus from a button that is disabled while it saves; jsdom leaves it there, so do what it would. */
const dropFocus = (button: HTMLElement) => act(() => {
    const control = button as HTMLButtonElement;
    control.disabled = false;
    control.blur();
    control.disabled = true;
});
/** Every text that appears from now on, so that a notice shown for a moment is not missed. */
const watch = () => {
    const seen: string[] = [];
    const observer = new MutationObserver(() => seen.push(document.body.textContent ?? ''));
    observer.observe(document.body, { subtree: true, childList: true, characterData: true });
    cleanups.push(() => observer.disconnect());
    return () => seen.join('\n');
};
/** Waits until view 5 of `view()` is applied. */
const applied = async () => {
    await titled('Mine');
    await waitFor(() => expect(lastRequest()).toContain('status=new'));
};

/**
 * The page under the app's kind of router, in which every navigation asked for after `hold` waits, so the address
 * keeps naming the old view until `letGo`.
 */
const openHeld = async (path: string) => {
    let gate: ReturnType<typeof deferred<void>> | null = null;
    const identity = memberIdentity({ access: 'full' });
    const { router, user } = renderWithDataRouter([{
        path: '/triage',
        element: (
            <IdentityContext.Provider value={{ identity, refresh: () => undefined, signOut: async () => undefined }}>
                <TriagePage /><Probe />
            </IdentityContext.Provider>
        ),
        loader: async () => { if (gate) await gate.promise; return null; },
        hydrateFallbackElement: <p>Loading</p>,
    }], { initialEntries: [path] });
    await ready();
    return {
        user,
        hold: () => { gate = deferred<void>(); },
        letGo: async () => {
            const held = gate!;
            gate = null;
            await act(async () => { held.resolve(); await held.promise; });
            await settle();
        },
        address: () => router.state.location.search,
    };
};
/** The page title and the page's text after every change from now on. */
const watchPage = () => {
    const seen: Array<{ title: string; text: string }> = [];
    const observer = new MutationObserver(() => seen.push({
        title: document.querySelector('h1')?.textContent ?? '', text: document.body.textContent ?? '',
    }));
    observer.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true });
    cleanups.push(() => observer.disconnect());
    return () => [...seen];
};
/** Answers a held list read and lets the page do all it does with the answer. */
const answerRead = async (read: ReturnType<typeof holdListRead>, data: SavedView[]) => {
    await act(async () => { read.resolve({ data }); await read.promise; });
    await settle();
};

describe('a supported filter over a saved view and a fresh link', () => {
    it.each([
        { filter: 'search', set: (user: User) => user.type(searchBox(), 'csv'), stored: { q: 'csv' }, query: [['active', 'true'], ['q', 'csv']], check: () => expect(searchBox()).toHaveValue('csv') },
        { filter: 'Show All', set: (user: User) => user.click(screen.getByRole('button', { name: 'All' })), stored: { active: false }, query: [['active', 'false']], check: () => expect(screen.getByRole('button', { name: 'All' })).toHaveAttribute('aria-pressed', 'true') },
        { filter: 'status', set: (user: User) => setFilter(user, 'Status', 'accepted'), stored: { statuses: ['accepted'] }, query: [['active', 'true'], ['status', 'accepted']], check: () => expect(chips()).toContain('Status: Accepted') },
        { filter: 'source', set: (user: User) => setFilter(user, 'Source', 'email'), stored: { source: 'email' }, query: [['active', 'true'], ['source', 'email']], check: () => expect(chips()).toContain('Source: email') },
        { filter: 'label', set: (user: User) => setFilter(user, 'Labels', 'calendar'), stored: { labels: ['calendar'] }, query: [['active', 'true'], ['label', 'calendar']], check: () => expect(chips()).toContain('Labels: calendar') },
        { filter: 'needs details', set: (user: User) => setFilter(user, 'Details', 'needs'), stored: { needs_details: true }, query: [['active', 'true'], ['needs_details', 'true']], check: () => expect(chips()).toContain('Details: Needs details') },
    ])('keeps $filter alone', async ({ set, stored, query, check }) => {
        const first = open();
        await ready();
        await set(first.user);
        const expected = request(...query as Array<[string, string]>);
        await waitFor(() => expect(lastRequest()).toBe(expected));

        await saveAs(first.user);
        await waitFor(() => expect(location()).toBe('/triage?view=12'));
        await settle();
        expect(posted()).toEqual([['/saved-views', {
            name: 'Mine', description: null, view_type: 'triage', scope: 'personal', filters_json: { ...F0, ...stored },
            sort_json: {}, columns_json: {}, schema_version: 2,
        }]]);
        first.unmount();
        api.get.mockClear();

        open('/triage?view=12');
        await titled('Mine');
        await waitFor(() => expect(lastRequest()).toBe(expected));
        await ready();
        check();
    });

    it('keeps every filter together, with special characters', async () => {
        const typed = '  a&b %#?=+ ё "x"  ';
        const first = open();
        await ready();
        await first.user.type(searchBox(), typed);
        await first.user.click(screen.getByRole('button', { name: 'All' }));
        await setFilter(first.user, 'Status', 'snoozed');
        await setFilter(first.user, 'Source', 'x,y&z');
        await setFilter(first.user, 'Labels', 'метка/1 100%');
        await setFilter(first.user, 'Details', 'needs');
        await saveAs(first.user);
        await waitFor(() => expect(location()).toBe('/triage?view=12'));
        expect((posted()[0][1] as SavedView).filters_json).toEqual({
            active: false, statuses: ['snoozed'], q: typed.trim(), source: 'x,y&z', labels: ['метка/1 100%'], needs_details: true,
        });
        first.unmount();
        api.get.mockClear();

        open('/triage?view=12');
        await titled('Mine');
        await waitFor(() => expect(lastRequest()).toBe(request(
            ['active', 'false'], ['status', 'snoozed'], ['q', typed.trim()], ['source', 'x,y&z'], ['needs_details', 'true'], ['label', 'метка/1 100%'],
        )));
        expect(searchBox()).toHaveValue(typed.trim());
    });

    it.each(['', '   '])('stores no condition for an empty page with the search %j and keeps the other parameters of the link', async text => {
        const first = open('/triage?project=1');
        await ready();
        if (text) await first.user.type(searchBox(), text);
        await saveAs(first.user);
        await waitFor(() => expect(location()).toBe('/triage?project=1&view=12'));
        expect((posted()[0][1] as SavedView).filters_json).toEqual(F0);
        first.unmount();
        api.get.mockClear();

        open('/triage?project=1&view=12');
        await titled('Mine');
        await waitFor(() => expect(lastRequest()).toBe(request(['active', 'true'])));
        await settle();
        expect(chips()).toEqual([]);
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
    });

    it('keeps a label and a source that no request holds', async () => {
        views = [view({ filters_json: { ...F0, labels: ['gone'], source: 'nobody' } })];
        const { user } = open('/triage?view=5');
        await titled('Mine');
        await waitFor(() => expect(lastRequest()).toBe(request(['active', 'true'], ['source', 'nobody'], ['label', 'gone'])));
        expect(chips()).toEqual(expect.arrayContaining(['Labels: gone', 'Source: nobody']));
        await setFilter(user, 'Status', 'new');
        await user.click(headerButton(words().saveChanges)!);
        await waitFor(() => expect(api.put).toHaveBeenCalledWith('/saved-views/5', expect.objectContaining({
            filters_json: { ...F0, statuses: ['new'], source: 'nobody', labels: ['gone'] },
        })));
    });

    it('applies a view of an older format without reading it as changed', async () => {
        views = [view({ schema_version: 1, filters_json: { statuses: ['new'] } })];
        open('/triage?view=5');
        await titled('Mine');
        await ready();
        await settle();
        expect(screen.getByRole('button', { name: 'Waiting' })).toHaveAttribute('aria-pressed', 'true');
        expect(select('Status')).toHaveValue('new');
        expect(searchBox()).toHaveValue('');
        expect(chips().filter(Boolean)).toEqual(['Status: New', 'Clear']);
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        expect(document.body.textContent).not.toContain('conditions that this page cannot show');
    });

    it.each(LANGUAGES)('names the conditions it cannot show before anything is saved, in %s', async language => {
        await changeAppLanguage(language);
        views = [view({ filters_json: { ...F0, labels: ['calendar', 'search'], statuses: ['new', 'accepted'], needs_details: false } })];
        const { user } = open('/triage?view=5');
        await titled('Mine');
        await ready();
        const conditions = language === 'en'
            ? 'more labels (search); more statuses (Accepted); only requests that need no details'
            : 'другие метки (search); другие статусы (Принят); только запросы, не требующие деталей';
        const sentence = TEXT.partial[language].replace('{{conditions}}', conditions);
        expect(screen.getByText(sentence)).toBeInTheDocument();
        await waitFor(() => expect(lastRequest()).toBe(request(['active', 'true'], ['status', 'new'], ['label', 'calendar'])));
        const dialog = await openSaveAs(user);
        expect(within(dialog).getByText(sentence)).toBeInTheDocument();
        await user.click(within(dialog).getByRole('button', { name: words().cancel }));
        await settle();
        expect(writes()).toEqual([]);
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        await setFilter(user, words().source, 'email');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
        await user.click(headerButton(words().saveChanges)!);
        await waitFor(() => expect(api.put).toHaveBeenCalledWith('/saved-views/5', expect.objectContaining({
            filters_json: { ...F0, labels: ['calendar'], statuses: ['new'], source: 'email' },
        })));
    });

    it.each(LANGUAGES)('says what a view stores before it is saved, in %s', async language => {
        await changeAppLanguage(language);
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const dialog = await openSaveAs(user);
        expect(within(dialog).getByText(TEXT.stores[language])).toBeInTheDocument();
        await settle();
        expect(writes()).toEqual([]);
    });

    it('applies the view again when the link names it again', async () => {
        views = [view()];
        const { user } = open('/triage?view=5');
        await applied();
        await navigate('/triage');
        await setFilter(user, 'Status', 'accepted');
        await waitFor(() => expect(lastRequest()).toContain('status=accepted'));
        await navigate('/triage?view=5');
        await titled('Mine');
        await waitFor(() => expect(select('Status')).toHaveValue('new'));
    });

    it('applies a view under StrictMode when its list is already cached', async () => {
        views = [view()];
        const client = new QueryClient({ defaultOptions: { queries: { retry: false, staleTime: 60000 } } });
        client.setQueryData(['saved-views', 'triage'], [view()]);
        open('/triage?view=5', { client, strict: true });
        await titled('Mine');
        await waitFor(() => expect(select('Status')).toHaveValue('new'));
    });
});

describe('who may save, and whose view is shown', () => {
    it.each(LANGUAGES)('saves a personal view for a signed-in person and says whose it is, in %s', async language => {
        await changeAppLanguage(language);
        const { user } = open();
        await ready();
        const dialog = await openSaveAs(user);
        expect(within(dialog).getByText(TEXT.ownAccount[language])).toBeInTheDocument();
        expect(within(dialog).queryByRole('combobox', { name: words().scope })).not.toBeInTheDocument();
        await user.type(nameField(dialog), 'Mine');
        await user.click(saveButton(dialog));
        await titled('Mine');
        expect((posted()[0][1] as SavedView).scope).toBe('personal');
    });

    it.each(LANGUAGES.flatMap(language => [
        { language, browser: 'a local browser', identity: localIdentity() },
        { language, browser: 'a confirmed local browser', identity: confirmedLocalIdentity() },
    ]))('refuses to save without a signed-in person in $browser, in $language', async ({ language, identity }) => {
        await changeAppLanguage(language);
        whoami = { id: 3, principal_id: null };
        views = [view({ id: 6, owner_principal_id: null, created_by_session_id: 3 })];
        const { user } = open('/triage', { identity });
        await ready();
        await user.type(searchBox(), 'csv');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
        expect(screen.queryByText(TEXT.unsavedFilters[language], { exact: false })).not.toBeInTheDocument();
        await menu(user);
        await user.keyboard('{Escape}');
        await navigate('/triage?view=6');
        await titled('Mine');
        await waitFor(() => expect(select(words().status)).toHaveValue('new'));
        await setFilter(user, words().source, 'email');
        const before = shown();
        const opened = await menu(user);
        for (const name of [words().saveAs, words().saveChanges, words().remove]) {
            const entry = within(opened).getByRole('menuitem', { name });
            expect(entry, name).toHaveAttribute('aria-disabled', 'true');
            expect(entry, name).toHaveAccessibleDescription(TEXT.needsPerson[language]);
            await user.click(entry);
        }
        await user.keyboard('{Escape}');
        const button = headerButton(words().saveChanges) ?? headerButton(words().saveAs);
        expect(button).toBeDisabled();
        expect(button).toHaveAccessibleDescription(TEXT.needsPerson[language]);
        await user.click(button!);
        await settle();
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(writes()).toEqual([]);
        expect(shown()).toEqual(before);
    });

    it.each([
        { session: 'a read-only session', identity: memberIdentity({ access: 'observe' }) },
        { session: "an agent's admin view", identity: memberIdentity({
            principal: { id: 4, kind: 'agent', display_name: 'Agent' }, access: 'observe',
            agent_admin_session: { actor_id: 3, expires_at: stamp, renewable: false },
        }) },
    ])('offers $session no write', async ({ identity }) => {
        views = [view()];
        const { user, unmount } = open('/triage?view=5', { identity });
        await applied();
        await setFilter(user, 'Source', 'email');
        const before = shown();
        const opened = await menu(user);
        for (const name of [words().saveAs, words().saveChanges, words().remove]) {
            const entry = within(opened).getByRole('menuitem', { name });
            expect(entry, name).toHaveAttribute('aria-disabled', 'true');
            expect(entry, name).toHaveAccessibleDescription(words().readOnly);
            await user.click(entry);
        }
        await user.keyboard('{Escape}');
        const button = headerButton(words().saveChanges) ?? headerButton(words().saveAs);
        expect(button).toBeDisabled();
        await settle();
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(writes()).toEqual([]);
        expect(shown()).toEqual(before);
        unmount();

        const again = open('/triage', { identity });
        await ready();
        await again.user.type(searchBox(), 'csv');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
        expect(screen.queryByText(TEXT.unsavedFilters.en, { exact: false })).not.toBeInTheDocument();
    });

    it.each([
        { kind: 'a built-in view', record: builtIn },
        { kind: "another person's shared view", record: view({ id: 7, name: 'Team', scope: 'shared', owner_principal_id: 8, created_by_session_id: 99 }) },
    ])('cannot overwrite or delete $kind', async ({ record }) => {
        views = [record];
        const { user } = open(`/triage?view=${record.id}`);
        await waitFor(() => expect(lastRequest()).toContain('status=new'));
        await setFilter(user, 'Source', 'email');
        // Ownership is judged against the session, so its answer must be in before "disabled" means anything.
        await settle();
        const opened = await menu(user);
        for (const name of [words().saveChanges, words().remove]) {
            expect(within(opened).getByRole('menuitem', { name }), name).toHaveAttribute('aria-disabled', 'true');
        }
        await user.keyboard('{Escape}');
        expect(headerButton(words().saveChanges)).not.toBeInTheDocument();
        expect(headerButton(words().saveAs)).toBeEnabled();
        expect(writes()).toEqual([]);
    });
});

describe('a view that cannot be applied', () => {
    it.each(LANGUAGES)('says that a view not in the list is unavailable and keeps the filters, in %s', async language => {
        await changeAppLanguage(language);
        views = [view()];
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'keep');
        await setFilter(user, words().status, 'new');
        await waitFor(() => expect(lastRequest()).toContain('q=keep'));
        const before = shown();
        await navigate('/triage?view=99');
        const notice = (await screen.findByText(words().unavailable)).closest('[role="status"]') as HTMLElement;
        await settle();
        expect(notice).toHaveTextContent(TEXT.unavailableBody[language]);
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(shown()).toEqual(before);
        expect(api.get.mock.calls.map(call => call[0])).not.toContain('/saved-views/99');
        expect(document.body.textContent).not.toContain('Mine');
    });

    it('treats a broken view as unavailable and does not read the filters as its changes', async () => {
        views = [view({ name: 'Broken', is_valid: false, filters_json: {} })];
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'keep');
        const before = shown();
        await navigate('/triage?view=5');
        expect(await screen.findByText(words().unavailable)).toBeInTheDocument();
        await settle();
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(shown()).toEqual(before);
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        const entry = within(await menu(user)).getByRole('menuitemradio', { name: /Broken/ });
        expect(entry).toHaveAttribute('aria-disabled', 'true');
        expect(entry).toHaveTextContent(words().invalid);
    });

    it.each(['abc', '0', '-1', '1.5'])('treats view=%s as unavailable and asks for no view by ID', async value => {
        open(`/triage?view=${value}`);
        expect(await screen.findByText(words().unavailable)).toBeInTheDocument();
        await ready();
        await settle();
        expect(api.get.mock.calls.map(call => String(call[0])).filter(path => path.startsWith('/saved-views/'))).toEqual([]);
    });

    it.each(LANGUAGES.flatMap(language => [
        { language, run: 'and Retry applies it', touched: false },
        { language, run: 'and Retry leaves a changed page alone', touched: true },
    ]))('says that the views could not be read $run, in $language', async ({ language, touched }) => {
        await changeAppLanguage(language);
        views = [view()];
        let failing = true;
        const read = api.get.getMockImplementation()!;
        api.get.mockImplementation(async (path: string) => path === '/saved-views?view_type=triage' && failing
            ? refusal(500, 'Bob secret view') : read(path));
        const client = pageClient();
        const { user } = open('/triage?view=5', { client });
        const notice = await screen.findByRole('alert');
        expect(within(notice).getByRole('heading', { level: 2 })).toHaveTextContent(words().loadFailed);
        expect(notice).toHaveTextContent(TEXT.loadFailedBody[language]);
        await ready();
        await settle();
        expect(document.body.textContent).not.toContain('Bob secret view');
        expect(chips()).toEqual([]);
        if (touched) await user.type(searchBox(), 'mine');
        failing = false;
        await user.click(within(screen.getByRole('alert')).getByRole('button', { name: words().retry }));
        // The notice goes when the new read starts; the query's state shows that it was answered.
        await waitFor(() => expect(client.getQueryState(['saved-views', 'triage'])?.status).toBe('success'));
        await settle();
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        if (touched) {
            expect(searchBox()).toHaveValue('mine');
            expect(select(words().status)).toHaveValue('');
            expect(location()).toBe('/triage');
        } else {
            await titled('Mine');
            await waitFor(() => expect(select(words().status)).toHaveValue('new'));
        }
    });
});

describe('a name already in use', () => {
    it.each(LANGUAGES)('is refused with the name of the view found, in %s', async language => {
        await changeAppLanguage(language);
        views = [view(), builtIn];
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const before = shown();
        const shownBuiltIn = language === 'en' ? 'Needs triage' : 'Ждут решения';
        const dialog = await openSaveAs(user);
        const attempts: Array<[string, string]> = [
            [' mine ', TEXT.duplicateName[language].replace('{{name}}', 'Mine')],
            [shownBuiltIn.toLowerCase(), TEXT.duplicateName[language].replace('{{name}}', shownBuiltIn)],
            ...(language === 'ru' ? [['needs triage', TEXT.duplicateName.ru.replace('{{name}}', shownBuiltIn)] as [string, string]] : []),
            ['   ', words().nameRequired],
        ];
        for (const [name, message] of attempts) {
            const field = nameField(dialog);
            await user.clear(field);
            await user.type(field, name);
            await user.click(saveButton(dialog));
            await waitFor(() => expect(field).toHaveAccessibleDescription(message));
            expect(field).toHaveAttribute('aria-invalid', 'true');
            // Focus moves in an effect after the message is drawn.
            await waitFor(() => expect(field).toHaveFocus());
        }
        await settle();
        expect(posted()).toEqual([]);
        expect(shown()).toEqual(before);
    });

    it.each([
        { run: 'the read made on saving holds it', failing: false },
        { run: 'the read made on saving fails', failing: true },
    ])('is checked against a fresh list when $run', async ({ failing }) => {
        views = [view()];
        const { user } = open();
        await ready();
        const dialog = await openSaveAs(user);
        views = [...views, view({ id: 20, name: 'Late' })];
        if (failing) listAnswers.push(() => refusal(500));
        await user.type(nameField(dialog), 'Late');
        await user.click(saveButton(dialog));
        expect(await within(dialog).findByRole('alert')).toHaveTextContent(failing ? TEXT.saveFailed.en : TEXT.duplicateName.en.replace('{{name}}', 'Late'));
        await settle();
        expect(posted()).toEqual([]);
    });
});

describe('a save that does not succeed', () => {
    it.each(LANGUAGES)('keeps the dialog, the name and the filters after a refusal, in %s', async language => {
        await changeAppLanguage(language);
        api.post.mockImplementation(() => refusal(400, 'statuses must contain only …'));
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const before = shown();
        const dialog = await saveAs(user);
        expect(await within(dialog).findByRole('alert')).toHaveTextContent(TEXT.saveFailed[language]);
        await waitFor(() => expect(nameField(dialog)).toHaveFocus());
        await settle();
        expect(document.body.textContent).not.toContain('statuses must contain');
        expect(nameField(dialog)).toHaveValue('Mine');
        expect(shown()).toEqual(before);
        expect(location()).toBe('/triage');
    });

    it.each([
        { run: 'no answer', fail: lostAnswer },
        { run: 'a 502', fail: () => refusal(502) },
    ])('does not make a second view after $run', async ({ fail }) => {
        api.post.mockImplementation(async (_path: string, body: Partial<SavedView>) => {
            store(body);
            return fail();
        });
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const before = shown();
        const dialog = await saveAs(user);
        expect(await within(dialog).findByRole('alert')).toHaveTextContent(TEXT.saveUnknown.en);
        await user.click(saveButton(dialog));
        await waitFor(() => expect(nameField(dialog)).toHaveAccessibleDescription(TEXT.duplicateName.en.replace('{{name}}', 'Mine')));
        await settle();
        expect(posted()).toHaveLength(1);
        expect(shown()).toEqual(before);
    });

    it('sends one view however often Save is pressed', async () => {
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const { user } = open();
        await ready();
        const dialog = await openSaveAs(user);
        await user.type(nameField(dialog), 'Mine');
        const check = holdListRead();
        const pressAgain = async () => {
            expect(saveButton(dialog)).toBeDisabled();
            await user.click(saveButton(dialog));
            await user.click(saveButton(dialog));
            await user.type(nameField(dialog), '{Enter}');
        };
        await user.click(saveButton(dialog));
        await pressAgain();
        check.resolve({ data: [] });
        await waitFor(() => expect(posted()).toHaveLength(1));
        await pressAgain();
        await settle();
        expect(posted()).toHaveLength(1);
    });

    it('says a failure on the page when the dialog was closed', async () => {
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const before = shown();
        await saveAs(user);
        await waitFor(() => expect(posted()).toHaveLength(1));
        await user.keyboard('{Escape}');
        sent.reject({ response: { status: 400, data: {} } });
        expect(await screen.findByRole('alert')).toHaveTextContent(TEXT.saveFailed.en);
        await settle();
        expect(shown()).toEqual(before);
    });

    it('keeps a filter changed after the dialog was closed when the save succeeds', async () => {
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const { user } = open();
        await ready();
        await saveAs(user);
        await waitFor(() => expect(posted()).toHaveLength(1));
        await user.keyboard('{Escape}');
        await setFilter(user, 'Source', 'email');
        sent.resolve({ data: store(posted()[0][1] as SavedView) });
        await titled('Mine');
        await settle();
        expect(select('Source')).toHaveValue('email');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
    });
});

const draftKey = 'workchord-draft:9:triage-view';

describe('a save refused for an ended session', () => {
    it.each([
        { refused: 'the name check', check: true },
        { refused: 'the save', check: false },
    ])('keeps name and filters through signing in when $refused answers 401', async ({ check }) => {
        api.post.mockImplementation(() => refusal(401));
        const first = open();
        await ready();
        await first.user.type(searchBox(), 'kept');
        await setFilter(first.user, 'Status', 'new');
        const before = shown();
        const dialog = await openSaveAs(first.user);
        await first.user.type(nameField(dialog), 'Mine');
        if (check) listAnswers.push(() => refusal(401));
        await first.user.click(saveButton(dialog));
        expect(await within(dialog).findByRole('alert')).toHaveTextContent(TEXT.signedOut.en);
        // The draft is written by an effect.
        await settle();
        expect(posted()).toHaveLength(check ? 0 : 1);
        expect(shown()).toEqual(before);
        expect(JSON.parse(sessionStorage.getItem(draftKey)!)).toEqual({
            view: null, name: 'Mine', filters: { active: true, status: 'new', q: 'kept', source: '', label: '', needsDetails: false },
        });
        first.unmount();

        const other = open('/triage', { identity: memberIdentity({ principal: { id: 8, kind: 'human', display_name: 'Other' } }) });
        await ready();
        await settle();
        expect(searchBox()).toHaveValue('');
        expect(chips()).toEqual([]);
        other.unmount();

        const again = open();
        await ready();
        expect(searchBox()).toHaveValue('kept');
        expect(select('Status')).toHaveValue('new');
        await waitFor(() => expect(sessionStorage.getItem(draftKey)).toBeNull());
        const offered = await openSaveAs(again.user);
        expect(nameField(offered)).toHaveValue('Mine');
    });

    const interrupted = async () => {
        views = [view(), view({ id: 7, name: 'Second', filters_json: { ...F0, statuses: ['accepted'] } })];
        api.put.mockImplementation(() => refusal(401));
        const first = open('/triage?view=5');
        await applied();
        await setFilter(first.user, 'Source', 'email');
        await first.user.click(headerButton(words().saveChanges)!);
        expect(await screen.findByRole('alert')).toHaveTextContent(TEXT.signedOut.en);
        await settle();
        const draft = sessionStorage.getItem(draftKey)!;
        first.unmount();
        api.get.mockClear();
        return draft;
    };

    it('shows the kept filters over the view the link names', async () => {
        await interrupted();
        const read = holdListRead();
        open('/triage?view=5');
        await ready();
        expect(select('Source')).toHaveValue('email');
        read.resolve({ data: views });
        await titled('Mine');
        await settle();
        expect(select('Source')).toHaveValue('email');
        expect(select('Status')).toHaveValue('new');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
        expect(sessionStorage.getItem(draftKey)).toBeNull();
    });

    it('drops the kept filters when the link names another view', async () => {
        await interrupted();
        open('/triage?view=7');
        await titled('Second');
        await waitFor(() => expect(select('Status')).toHaveValue('accepted'));
        await settle();
        expect(select('Source')).toHaveValue('');
        expect(sessionStorage.getItem(draftKey)).toBeNull();
    });

    it('keeps the draft while the person is not signed in again', async () => {
        await interrupted();
        const expired = open('/triage?view=5', { identity: memberIdentity({ authenticated: false, authentication_error: 'session_expired' }) });
        await ready();
        await settle();
        expect(select('Source')).toHaveValue('email');
        expect(sessionStorage.getItem(draftKey)).not.toBeNull();
        expired.unmount();

        open('/triage?view=5');
        await ready();
        expect(select('Source')).toHaveValue('email');
        await waitFor(() => expect(sessionStorage.getItem(draftKey)).toBeNull());
    });
});

describe('a save that outlives its moment', () => {
    it('sends nothing when the dialog is closed during the name check', async () => {
        const { user } = open('/triage', { routes: true });
        await ready();
        const dialog = await openSaveAs(user);
        await user.type(nameField(dialog), 'Mine');
        const check = holdListRead();
        await user.click(saveButton(dialog));
        await user.keyboard('{Escape}');
        await act(async () => { check.resolve({ data: [] }); await check.promise; });
        await settle();
        expect(posted()).toEqual([]);
    });

    const sentAndClosed = async () => {
        views = [view()];
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const rendered = open('/triage', { routes: true });
        await ready();
        await saveAs(rendered.user, 'Later');
        await waitFor(() => expect(posted()).toHaveLength(1));
        await rendered.user.keyboard('{Escape}');
        const finish = async () => {
            await act(async () => { sent.resolve({ data: store(posted()[0][1] as SavedView) }); await sent.promise; });
            // All the page does with the answer, a change of address included, has happened when this returns.
            await settle();
        };
        return { ...rendered, finish };
    };

    it('changes no address after the page was left', async () => {
        const { finish } = await sentAndClosed();
        await navigate('/tasks?q=x');
        await finish();
        expect(location()).toBe('/tasks?q=x');
    });

    it('leaves the view opened in the meantime as it is and lists the new one', async () => {
        const { user, finish } = await sentAndClosed();
        await navigate('/triage?view=5');
        await applied();
        await finish();
        expect(title()).toHaveAccessibleName('Mine');
        expect(location()).toBe('/triage?view=5');
        expect(select('Status')).toHaveValue('new');
        expect(within(await menu(user)).getByRole('menuitemradio', { name: /Later/ })).toBeInTheDocument();
    });
});

describe('answers that arrive in another order', () => {
    it('keeps the view just saved when an older read answers without it', async () => {
        views = [view()];
        const old = holdListRead();
        const { user } = open('/triage', { client: pageClient() });
        await ready();
        const seen = watch();
        await saveAs(user, 'New one');
        await titled('New one');
        await act(async () => { old.resolve({ data: [view()] }); await old.promise; });
        await settle();
        expect(title()).toHaveAccessibleName('New one');
        expect(within(await menu(user)).getByRole('menuitemradio', { name: /New one/ })).toBeInTheDocument();
        expect(seen()).not.toContain(words().unavailable);
    });

    it.each([
        { run: 'lacks the view', cached: [] as SavedView[] },
        { run: 'holds older filters for it', cached: [view({ filters_json: { ...F0, statuses: ['accepted'] } })] },
    ])('reads again when the cached list $run', async ({ cached }) => {
        views = cached;
        const client = pageClient();
        open('/triage', { client });
        await ready();
        await waitFor(() => expect(client.getQueryData(['saved-views', 'triage'])).toEqual(cached));
        views = [view()];
        const seen = watch();
        await navigate('/triage?view=5');
        await titled('Mine');
        await waitFor(() => expect(select('Status')).toHaveValue('new'));
        await settle();
        expect(seen()).not.toContain(words().unavailable);
        expect(listRequests().filter(path => path.includes('status=accepted'))).toEqual([]);
    });

    it('lets what the person types win over a slow read', async () => {
        views = [view()];
        const read = holdListRead();
        const { user } = open('/triage?view=5');
        await ready();
        expect(screen.getByText(words().loading)).toHaveAttribute('role', 'status');
        await user.type(searchBox(), 'now');
        expect(location()).toBe('/triage');
        await act(async () => { read.resolve({ data: views }); await read.promise; });
        await settle();
        expect(searchBox()).toHaveValue('now');
        expect(select('Status')).toHaveValue('');
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(screen.queryByText(words().loading)).not.toBeInTheDocument();
    });

    it('does not undo a save made during a slow read', async () => {
        const named = view({ filters_json: { ...F0, labels: ['calendar'] } });
        views = [named];
        const old = holdListRead();
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const { user } = open('/triage?view=5');
        await ready();
        await saveAs(user, 'New');
        // The name check has been answered, with view 5 in it; the save is not answered yet.
        await waitFor(() => expect(posted()).toHaveLength(1));
        await settle();
        expect(chips()).toEqual([]);
        await act(async () => { sent.resolve({ data: store(posted()[0][1] as SavedView) }); await sent.promise; });
        await titled('New');
        expect((posted()[0][1] as SavedView).filters_json).toEqual(F0);
        await act(async () => { old.resolve({ data: [named] }); await old.promise; });
        await settle();
        expect(title()).toHaveAccessibleName('New');
        expect(chips()).toEqual([]);
        expect(listRequests().filter(path => path.includes('label='))).toEqual([]);
    });

    it('keeps the changes of the person over a background refresh', async () => {
        views = [view()];
        const client = pageClient();
        const { user } = open('/triage?view=5', { client });
        await applied();
        await setFilter(user, 'Source', 'email');
        const before = shown();
        views = [view({ name: 'Renamed', filters_json: { ...F0, statuses: ['accepted'], q: 'elsewhere' } })];
        await act(async () => { await client.refetchQueries({ queryKey: ['saved-views', 'triage'] }); });
        // The new name shows that the refreshed record has arrived.
        await titled('Renamed');
        await settle();
        expect(shown()).toEqual(before);
        expect(screen.getByText(words().modified)).toBeInTheDocument();
    });

    it('takes the second of two quick links', async () => {
        const other = view({ id: 6, name: 'Second', filters_json: { ...F0, statuses: ['accepted'] } });
        views = [view(), other];
        const first = holdListRead();
        const second = holdListRead();
        const seen = watch();
        open('/triage?view=5');
        await ready();
        await navigate('/triage?view=6');
        await waitFor(() => expect(listAnswers).toEqual([]));
        await act(async () => { second.resolve({ data: views }); await second.promise; });
        await titled('Second');
        await waitFor(() => expect(select('Status')).toHaveValue('accepted'));
        const stale = [view({ filters_json: { ...F0, labels: ['search'] } }), view({ id: 6, name: 'Second', filters_json: { ...F0, labels: ['calendar'] } })];
        await act(async () => { first.resolve({ data: stale }); await first.promise; });
        await settle();
        expect(title()).toHaveAccessibleName('Second');
        expect(select('Status')).toHaveValue('accepted');
        expect(select('Labels')).toHaveValue('');
        expect(listRequests().filter(path => path.includes('status=new') || path.includes('label='))).toEqual([]);
        expect(seen()).not.toContain('Mine');
    });

    it('keeps the filters when the shown view is deleted elsewhere', async () => {
        views = [view()];
        const client = pageClient();
        const { user } = open('/triage?view=5', { client });
        await applied();
        await setFilter(user, 'Source', 'email');
        const before = shown();
        views = [];
        await act(async () => { await client.refetchQueries({ queryKey: ['saved-views', 'triage'] }); });
        expect(await screen.findByText(words().unavailable)).toBeInTheDocument();
        await settle();
        expect(document.body.textContent).toContain(TEXT.unavailableBody.en);
        expect(shown()).toEqual(before);
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(headerButton(words().saveAs)).toBeEnabled();
        expect(within(await menu(user)).getByRole('menuitem', { name: words().saveChanges })).toHaveAttribute('aria-disabled', 'true');
        expect(api.put).not.toHaveBeenCalled();
    });
});

describe('before the address has followed', () => {
    /** Every filter differs from an untouched page. */
    const named = view({ filters_json: { active: false, statuses: ['new'], q: 'from the view', source: 'email', labels: ['calendar'], needs_details: true } });
    const ofTheView = () => listRequests().filter(path => /from|status=|source=|label=|needs_details=|active=false/.test(path));
    const untouched = (search: string) => ({ search, waiting: 'true', chips: [], request: request(['active', 'true'], ...(search ? [['q', search] as [string, string]] : [])) });

    it('keeps what is typed when the read of the view in the link answers first', async () => {
        views = [named];
        const read = holdListRead();
        const { user, hold, letGo, address } = await openHeld('/triage?view=5');
        hold();
        const seen = watchPage();
        await user.type(searchBox(), 'now');
        await settle();
        expect(shown()).toEqual(untouched('now'));
        await answerRead(read, views);
        expect(address()).toBe('?view=5');
        expect(shown()).toEqual(untouched('now'));
        await letGo();
        expect(address()).toBe('');
        expect(shown()).toEqual(untouched('now'));
        expect(seen().filter(state => state.title !== words().pageTitle)).toEqual([]);
        expect(ofTheView()).toEqual([]);
    });

    it('keeps the default filters chosen while the view in the link is being read', async () => {
        views = [named];
        const { user, hold, letGo, address } = await openHeld('/triage');
        await user.type(searchBox(), 'keep');
        const read = holdListRead();
        await navigate('/triage?view=5');
        await waitFor(() => expect(listAnswers).toEqual([]));
        hold();
        await user.click(within(await menu(user)).getByRole('menuitemradio', { name: TEXT.defaultFilters.en }));
        const seen = watchPage();
        await settle();
        expect(shown()).toEqual(untouched(''));
        await answerRead(read, views);
        expect(address()).toBe('?view=5');
        expect(shown()).toEqual(untouched(''));
        await letGo();
        expect(address()).toBe('');
        expect(shown()).toEqual(untouched(''));
        expect(seen().filter(state => state.title !== words().pageTitle)).toEqual([]);
        expect(ofTheView()).toEqual([]);
    });

    it('keeps the screen of a save made while the view in the link is being read', async () => {
        views = [named];
        const sent = deferred<{ data: SavedView }>();
        api.post.mockImplementation(() => sent.promise);
        const { user, hold, letGo, address } = await openHeld('/triage');
        await user.type(searchBox(), 'keep');
        const read = holdListRead();
        await navigate('/triage?view=5');
        await waitFor(() => expect(listAnswers).toEqual([]));
        hold();
        const dialog = await openSaveAs(user);
        await user.type(nameField(dialog), 'New');
        const check = holdListRead();
        await user.click(saveButton(dialog));
        await answerRead(check, views);
        await answerRead(read, views);
        expect(shown()).toEqual(untouched('keep'));
        expect(posted()).toHaveLength(1);
        expect((posted()[0][1] as SavedView).filters_json).toEqual({ ...F0, q: 'keep' });
        await act(async () => { sent.resolve({ data: store(posted()[0][1] as SavedView) }); await sent.promise; });
        await settle();
        expect(address()).toBe('?view=5');
        expect(title()).toHaveAccessibleName('New');
        expect(shown()).toEqual(untouched('keep'));
        await letGo();
        expect(address()).toBe('?view=12');
        expect(title()).toHaveAccessibleName('New');
        expect(shown()).toEqual(untouched('keep'));
        expect(ofTheView()).toEqual([]);
    });

    /** View 5 applied, then one filter changed unless the case needs the view as it is. */
    const appliedHeld = async (change = true) => {
        views = [view()];
        const page = await openHeld('/triage?view=5');
        await applied();
        if (change) await setFilter(page.user, 'Source', 'email');
        await settle();
        return page;
    };
    /** After the action: what stands now, and on every screen that already shows it, before and after the address follows. */
    const holdsBeforeAndAfter = async (
        page: Awaited<ReturnType<typeof openHeld>>, seen: ReturnType<typeof watchPage>,
        { shows, check, address }: { shows: (text: string) => boolean; check: (state: { title: string; text: string }) => void; address: string },
    ) => {
        await settle();
        const before = shown();
        const now = () => ({ title: title().textContent ?? '', text: document.body.textContent ?? '' });
        expect(page.address()).toBe('?view=5');
        expect(shows(now().text)).toBe(true);
        check(now());
        await page.letGo();
        expect(page.address()).toBe(address);
        expect(shown()).toEqual(before);
        check(now());
        seen().filter(state => shows(state.text)).forEach(check);
        return before;
    };

    it('drops the name and the Modified notice from the first screen after Clear', async () => {
        const page = await appliedHeld();
        page.hold();
        const seen = watchPage();
        await page.user.click(screen.getByRole('button', { name: 'Clear' }));
        const after = await holdsBeforeAndAfter(page, seen, {
            shows: text => !text.includes('Source: email') && !text.includes('Status: New'),
            check: state => {
                expect(state.title).toBe(words().pageTitle);
                expect(state.text).not.toContain(words().modified);
            },
            address: '',
        });
        expect(after).toEqual(untouched(''));
    });

    it('names the new view on every screen that says it was saved', async () => {
        const page = await appliedHeld();
        const set = shown();
        page.hold();
        const seen = watchPage();
        await saveAs(page.user, 'New');
        await screen.findByText(words().created);
        const after = await holdsBeforeAndAfter(page, seen, {
            shows: text => text.includes(words().created),
            check: state => {
                expect(state.title).toBe('New');
                expect(state.text).not.toContain(words().modified);
            },
            address: '?view=12',
        });
        expect(after).toEqual(set);
    });

    it('carries no name on a screen that says the view was deleted', async () => {
        const page = await appliedHeld(false);
        const set = shown();
        await page.user.click(await menuItem(page.user, words().remove));
        page.hold();
        const seen = watchPage();
        await page.user.click(within(screen.getByRole('dialog', { name: words().remove })).getByRole('button', { name: words().remove }));
        await screen.findByText(words().deleted);
        const after = await holdsBeforeAndAfter(page, seen, {
            shows: text => text.includes(words().deleted),
            check: state => expect(state.title).toBe(words().pageTitle),
            address: '',
        });
        expect(after).toEqual(set);
    });

    it('carries no name on a screen that says the view is gone', async () => {
        const page = await appliedHeld();
        const set = shown();
        api.put.mockImplementation(() => { views = []; return refusal(404); });
        page.hold();
        const seen = watchPage();
        await page.user.click(headerButton(words().saveChanges)!);
        await screen.findByRole('alert');
        const after = await holdsBeforeAndAfter(page, seen, {
            shows: text => text.includes(TEXT.viewGone.en),
            check: state => {
                expect(state.title).toBe(words().pageTitle);
                expect(state.text).not.toContain(TEXT.unsavedChanges.en);
            },
            address: '',
        });
        expect(after).toEqual(set);
    });

    it('keeps what is typed after a view was chosen in the menu and before the address names it', async () => {
        views = [named];
        const { user, hold, letGo, address } = await openHeld('/triage');
        hold();
        await user.click(within(await menu(user)).getByRole('menuitemradio', { name: /Mine/ }));
        await user.type(searchBox(), 'now');
        const read = holdListRead();
        await letGo();
        await answerRead(read, views);
        expect(shown()).toEqual(untouched('now'));
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(address()).toBe('');
        expect(ofTheView()).toEqual([]);
    });

    it('keeps the default filters chosen right after a view was chosen', async () => {
        views = [named];
        const { user, hold, letGo, address } = await openHeld('/triage');
        hold();
        await user.click(within(await menu(user)).getByRole('menuitemradio', { name: /Mine/ }));
        await user.click(within(await menu(user)).getByRole('menuitemradio', { name: TEXT.defaultFilters.en }));
        await letGo();
        expect(address()).toBe('');
        expect(shown()).toEqual(untouched(''));
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(ofTheView()).toEqual([]);
    });

    it('keeps what is typed when another view was chosen over an applied one', async () => {
        views = [view(), view({ id: 7, name: 'Second', filters_json: { ...F0, q: 'second' } })];
        const { user, hold, letGo, address } = await openHeld('/triage?view=5');
        await applied();
        hold();
        await user.click(within(await menu(user)).getByRole('menuitemradio', { name: /Second/ }));
        await user.type(searchBox(), 'now');
        await letGo();
        expect(address()).toBe('');
        expect(searchBox()).toHaveValue('now');
        expect(title()).toHaveAccessibleName(words().pageTitle);
    });
});

describe('Back to the address of a view, before the page is drawn with another address', () => {
    /** The page under a router on the real browser history, which sends popstate, with a navigation link beside it. */
    const openBrowser = async (path: string) => {
        window.history.replaceState(null, '', path);
        const identity = memberIdentity({ access: 'full' });
        const router = createBrowserRouter([{
            path: '/triage',
            element: (
                <IdentityContext.Provider value={{ identity, refresh: () => undefined, signOut: async () => undefined }}>
                    <Link to="/triage">Triage in the navigation</Link>
                    <TriagePage /><Probe />
                </IdentityContext.Provider>
            ),
        }]);
        cleanups.push(() => {
            router.dispose();
            window.history.replaceState(null, '', '/');
        });
        render(
            <QueryClientProvider client={createTestQueryClient()}>
                <ToastProvider><RouterProvider router={router} /></ToastProvider>
            </QueryClientProvider>,
        );
        await ready();
        await settle();
        return userEvent.setup();
    };
    const tick = () => new Promise(resolve => setTimeout(resolve, 0));
    /** Leaves, types and goes Back inside one `act`, so React draws no other address until all three have happened. */
    const typeAndGoBack = (leave: () => void = () => undefined, stillDrawn: () => void = () => undefined) => act(async () => {
        leave();
        await tick();
        stillDrawn();
        fireEvent.change(searchBox(), { target: { value: 'own' } });
        await tick();
        const arrived = new Promise(resolve => window.addEventListener('popstate', resolve, { once: true }));
        window.history.back();
        await arrived;
        await tick();
    });
    const byTheLink = () => fireEvent.click(screen.getByRole('link', { name: 'Triage in the navigation' }));
    const own = () => ({ search: 'own', waiting: 'true', chips: [], request: request(['active', 'true'], ['q', 'own']) });
    const web = view({ filters_json: { ...F0, source: 'web' } });

    it('says again that the view is unavailable, and the next filter change drops it', async () => {
        const user = await openBrowser('/triage?view=99');
        await screen.findByText(words().unavailable);
        await typeAndGoBack(byTheLink, () => {
            expect(window.location.search).toBe('');
            expect(screen.getByText(words().unavailable)).toBeInTheDocument();
        });
        await settle();
        const notice = (await screen.findByText(words().unavailable)).closest('[role="status"]') as HTMLElement;
        expect(notice).toHaveTextContent(TEXT.unavailableBody.en);
        expect(shown()).toEqual(own());
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(window.location.search).toBe('?view=99');
        await user.type(searchBox(), 's');
        await settle();
        expect(window.location.search).toBe('');
        expect(screen.queryByText(words().unavailable)).not.toBeInTheDocument();
    });

    it('keeps an applied view named, with the typed search as its change', async () => {
        views = [web];
        await openBrowser('/triage?view=5');
        await titled('Mine');
        await settle();
        await typeAndGoBack(byTheLink, () => expect(window.location.search).toBe(''));
        await settle();
        expect(window.location.search).toBe('?view=5');
        expect(title()).toHaveAccessibleName('Mine');
        expect(searchBox()).toHaveValue('own');
        expect(select('Source')).toHaveValue('web');
        expect(screen.getByText(words().modified)).toBeInTheDocument();
    });

    it('says nothing after Back to an address without a view', async () => {
        await openBrowser('/triage');
        await navigate('/triage?view=99');
        await screen.findByText(words().unavailable);
        await settle();
        await typeAndGoBack();
        await settle();
        expect(window.location.search).toBe('');
        expect(screen.queryByText(words().unavailable)).not.toBeInTheDocument();
        expect(shown()).toEqual(own());
        expect(title()).toHaveAccessibleName(words().pageTitle);
    });

    it('applies a dropped view that was still being read, from the read made after Back', async () => {
        views = [web];
        const first = holdListRead();
        await openBrowser('/triage?view=5');
        const second = holdListRead();
        await typeAndGoBack(byTheLink, () => expect(window.location.search).toBe(''));
        await waitFor(() => expect(listAnswers).toEqual([]));
        await answerRead(second, views);
        await answerRead(first, [view({ filters_json: { ...F0, labels: ['calendar'] } })]);
        expect(window.location.search).toBe('?view=5');
        expect(title()).toHaveAccessibleName('Mine');
        expect(select('Source')).toHaveValue('web');
        expect(searchBox()).toHaveValue('');
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        expect(listRequests().filter(path => path.includes('label='))).toEqual([]);
    });
});

describe('changing, resetting, deleting and clearing', () => {
    const changed = async (options: OpenOptions = {}) => {
        views = [view()];
        const rendered = open('/triage?view=5', options);
        await applied();
        await setFilter(rendered.user, 'Status', 'accepted');
        await waitFor(() => expect(lastRequest()).toContain('status=accepted'));
        return rendered;
    };

    it('saves the changes of an own view', async () => {
        const { user } = await changed();
        expect(screen.getByText(words().modified).closest('[role="status"]')).toHaveTextContent(TEXT.unsavedChanges.en);
        await user.click(headerButton(words().saveChanges)!);
        expect(await screen.findByText(words().updated)).toHaveAttribute('role', 'status');
        await settle();
        expect(api.put).toHaveBeenCalledWith('/saved-views/5', { filters_json: { ...F0, statuses: ['accepted'] }, sort_json: {}, columns_json: {}, schema_version: 2 });
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        expect(title()).toHaveAccessibleName('Mine');
        await waitFor(() => expect(trigger()).toHaveFocus());
    });

    it('resets the filters to the saved view without writing', async () => {
        const { user } = await changed();
        await user.click(await menuItem(user, words().reset));
        await waitFor(() => expect(select('Status')).toHaveValue('new'));
        await settle();
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        expect(writes()).toEqual([]);
    });

    it.each([
        { status: 400, text: TEXT.saveFailed.en, stays: true },
        { status: 404, text: TEXT.viewGone.en, stays: false },
        { status: 500, text: TEXT.changeUnknown.en, stays: true },
        { status: 401, text: TEXT.signedOut.en, stays: true },
    ])('keeps the filters when saving changes answers $status', async ({ status, text, stays }) => {
        const { user } = await changed();
        const saving = deferred<never>();
        api.put.mockImplementation(() => saving.promise);
        const before = shown();
        const button = headerButton(words().saveChanges)!;
        await user.click(button);
        expect(button).toBeDisabled();
        dropFocus(button);
        expect(button).not.toHaveFocus();
        if (status === 404) views = [];
        saving.reject({ response: { status, data: {} } });
        expect(await screen.findByRole('alert')).toHaveTextContent(text);
        if (!stays) await waitFor(() => expect(location()).toBe('/triage'));
        await settle();
        expect(shown()).toEqual(before);
        expect(screen.getByText(words().modified)).toBeInTheDocument();
        if (stays) expect(location()).toBe('/triage?view=5');
        await waitFor(() => expect(button).toHaveFocus());
        expect(button).toBeEnabled();
    });

    it('reads changes stored without an answer as saved', async () => {
        const { user } = await changed();
        api.put.mockImplementation(async (_path: string, body: Partial<SavedView>) => {
            views = [view({ ...body })];
            return lostAnswer();
        });
        await user.click(headerButton(words().saveChanges)!);
        expect(await screen.findByRole('alert')).toHaveTextContent(TEXT.changeUnknown.en);
        // The notice stood there before; it goes when the list read after the lost answer arrives.
        await waitFor(() => expect(screen.queryByText(words().modified)).not.toBeInTheDocument());
        await settle();
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
    });

    const confirmDelete = async (user: User) => {
        await user.click(await menuItem(user, words().remove));
        const confirmation = screen.getByRole('dialog', { name: words().remove });
        await user.click(within(confirmation).getByRole('button', { name: words().remove }));
        return confirmation;
    };

    it.each([{ status: 200 }, { status: 404 }])('deletes after asking and keeps the filters, the server answering $status', async ({ status }) => {
        const { user } = await changed();
        if (status === 404) api.delete.mockImplementation(() => { views = []; return refusal(404); });
        const before = shown();
        await user.click(await menuItem(user, words().remove));
        await user.click(within(screen.getByRole('dialog', { name: words().remove })).getByRole('button', { name: words().cancel }));
        await settle();
        expect(api.delete).not.toHaveBeenCalled();
        await waitFor(() => expect(trigger()).toHaveFocus());

        await confirmDelete(user);
        expect(await screen.findByText(words().deleted)).toHaveAttribute('role', 'status');
        expect(api.delete).toHaveBeenCalledWith('/saved-views/5');
        // The message is drawn before the router commits the new address.
        await waitFor(() => expect(location()).toBe('/triage'));
        await settle();
        expect(shown()).toEqual(before);
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        await waitFor(() => expect(trigger()).toHaveFocus());
    });

    it('keeps a failed delete in the confirmation', async () => {
        const { user } = await changed();
        api.delete.mockImplementation(() => refusal(500));
        const before = shown();
        const confirmation = await confirmDelete(user);
        expect(await within(confirmation).findByRole('alert')).toHaveTextContent(words().deleteFailed);
        await settle();
        expect(screen.getByRole('dialog', { name: words().remove })).toBe(confirmation);
        expect(location()).toBe('/triage?view=5');
        expect(shown()).toEqual(before);
    });

    it.each([
        { way: 'Clear', act: (user: User) => user.click(screen.getByRole('button', { name: 'Clear' })) },
        { way: 'Default filters', act: async (user: User) => user.click(within(await menu(user)).getByRole('menuitemradio', { name: TEXT.defaultFilters.en })) },
    ])('leaves the view with $way', async ({ act: clear }) => {
        const { user } = await changed();
        await clear(user);
        await settle();
        expect(location()).toBe('/triage');
        expect(chips()).toEqual([]);
        expect(title()).toHaveAccessibleName(words().pageTitle);
        expect(screen.queryByText(words().modified)).not.toBeInTheDocument();
        expect(screen.queryByText(words().unavailable)).not.toBeInTheDocument();
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });
});

describe('focus and names', () => {
    it.each(LANGUAGES)('opens the save dialog from the title menu and returns there, in %s', async language => {
        await changeAppLanguage(language);
        const { user } = open();
        await ready();
        expect(trigger()).toHaveAccessibleName(words().pageTitle);
        for (const leave of ['cancel', 'escape']) {
            const dialog = await openSaveAs(user);
            expect(nameField(dialog)).toHaveFocus();
            expect(within(dialog).getByRole('textbox', { name: words().description })).toBeInTheDocument();
            expect(saveButton(dialog)).toBeInTheDocument();
            if (leave === 'cancel') await user.click(within(dialog).getByRole('button', { name: words().cancel }));
            else await user.keyboard('{Escape}');
            expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
            expect(trigger()).toHaveFocus();
        }
    });

    it.each(LANGUAGES)('moves focus to the title after saving from the header button, in %s', async language => {
        await changeAppLanguage(language);
        const { user } = open();
        await ready();
        await user.type(searchBox(), 'csv');
        const notice = screen.getByText(words().modified).closest('[role="status"]') as HTMLElement;
        expect(notice).toHaveTextContent(TEXT.unsavedFilters[language]);
        const button = headerButton(words().saveAs)!;
        await user.click(button);
        await user.click(within(screen.getByRole('dialog', { name: words().dialog })).getByRole('button', { name: words().cancel }));
        expect(button).toHaveFocus();
        await user.click(button);
        const dialog = screen.getByRole('dialog', { name: words().dialog });
        await user.type(nameField(dialog), 'Mine');
        await user.click(saveButton(dialog));
        await titled('Mine');
        await waitFor(() => expect(trigger()).toHaveFocus());
        await settle();
        expect(trigger()).toHaveAccessibleName('Mine');
        expect(screen.getByText(words().created)).toHaveAttribute('role', 'status');
    });

    it.each(LANGUAGES)('marks the chosen view in the menu and keeps focus on the title, in %s', async language => {
        await changeAppLanguage(language);
        views = [view()];
        const { user, container } = open();
        await ready();
        let opened = await menu(user);
        expect(within(opened).getByRole('menuitemradio', { name: TEXT.defaultFilters[language] })).toHaveAttribute('aria-checked', 'true');
        await user.click(within(opened).getByRole('menuitemradio', { name: /Mine/ }));
        await titled('Mine');
        expect(trigger()).toHaveFocus();
        opened = await menu(user);
        expect(within(opened).getByRole('menuitemradio', { name: /Mine/ })).toHaveAttribute('aria-checked', 'true');
        expect(within(opened).getByRole('menuitemradio', { name: TEXT.defaultFilters[language] })).toHaveAttribute('aria-checked', 'false');
        await user.keyboard('{Escape}');
        expectPageChrome(container);
    });
});
