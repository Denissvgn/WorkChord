import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { AppTopNav } from './AppTopNav';
import { AppSidebar } from './AppSidebar';

import { Button } from '../../components/common/Button';
const planningSummaryMock = vi.hoisted(() => ({
    usePlanningNavigationSummary: vi.fn(),
}));

const triageServiceMock = vi.hoisted(() => ({
    getAll: vi.fn(),
}));

const scopeServiceMocks = vi.hoisted(() => ({
    iterations: { getAll: vi.fn() },
    projects: { getAll: vi.fn() },
}));

vi.mock('../../features/planningMasters/usePlanningNavigationSummary', () => planningSummaryMock);
vi.mock('../../services/iterationService', () => ({ iterationService: scopeServiceMocks.iterations }));
vi.mock('../../services/projectService', () => ({ projectService: scopeServiceMocks.projects }));
vi.mock('../../services/triageService', () => ({ triageService: triageServiceMock }));
vi.mock('../../navigation/routeModules', async importOriginal => ({
    ...await importOriginal<typeof import('../../navigation/routeModules')>(),
    warmRouteModule: vi.fn(),
}));
vi.mock('../UserSessionBadge', () => ({
    UserSessionBadge: () => <Button type="button" variant="secondary">Account menu</Button>,
}));

const DESTINATION_NAMES = [
    'Overview', 'My Work', 'Triage',
    'Projects', 'Plan', 'Gantt',
    'Tasks', 'Analytics',
    'Team', 'Settings',
];

describe('AppTopNav', () => {
    beforeEach(() => {
        planningSummaryMock.usePlanningNavigationSummary.mockReset();
        planningSummaryMock.usePlanningNavigationSummary.mockReturnValue({
            iterations: [{ id: 1 }],
            ready: { done: 6, total: 6, pct: 100 },
        });
        triageServiceMock.getAll.mockReset();
        triageServiceMock.getAll.mockResolvedValue([]);
        scopeServiceMocks.iterations.getAll.mockReset();
        scopeServiceMocks.iterations.getAll.mockResolvedValue([]);
        scopeServiceMocks.projects.getAll.mockReset();
        scopeServiceMocks.projects.getAll.mockResolvedValue([]);
    });

    it.each(['/roadmap', '/team', '/settings', '/tasks'])('shows whether the admin view is on in the bar of %s', path => {
        renderWithProviders(<AppTopNav />, { initialEntries: [path] });
        const bar = within(screen.getByTestId('app-navbar'));
        expect(bar.getByTestId('admin-view-indicator')).toHaveTextContent('Admin view off');
    });

    it('holds the brand, a scope slot, Commands, Help and the account menu, left to right, with no tabs', () => {
        renderWithProviders(<AppTopNav />, { initialEntries: ['/roadmap'] });

        const bar = screen.getByTestId('app-navbar');
        const brand = screen.getByRole('link', { name: 'Go to WorkChord overview' });
        const slot = screen.getByTestId('topnav-scope-slot');
        const commands = screen.getByRole('button', { name: 'Open command menu' });
        const help = screen.getByRole('button', { name: 'Open help for Projects' });
        const account = screen.getByRole('button', { name: 'Account menu' });

        expect(brand).toHaveAttribute('href', '/');
        expect(within(slot).getByTestId('scope-bar')).toBeInTheDocument();
        expect(slot).toHaveAttribute('data-slot', 'scope-bar');
        const inOrder = [brand, slot, commands, help, account];
        for (let index = 1; index < inOrder.length; index += 1) {
            expect(
                inOrder[index - 1]!.compareDocumentPosition(inOrder[index]!) & Node.DOCUMENT_POSITION_FOLLOWING,
                `${index}`,
            ).toBeTruthy();
        }

        expect(within(bar).queryByRole('navigation')).not.toBeInTheDocument();
        expect(screen.queryByText('Delivery Hub')).not.toBeInTheDocument();
        expect(screen.queryByText('Timeline & Planning')).not.toBeInTheDocument();
        expect(screen.queryByText('Resource & Settings')).not.toBeInTheDocument();
    });

    it.each([
        ['/tasks', 'Tasks'],
        ['/roadmap', 'Projects'],
        ['/projects/9', 'Projects'],
        ['/plan/master', 'Plan'],
        ['/calendar', 'Settings'],
    ])('names the current destination on %s in the drawer header, not in the bar', async (pathname, name) => {
        const { user } = renderWithProviders(<AppTopNav />, { initialEntries: [pathname] });

        expect(screen.queryByTestId('topnav-location')).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));
        const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
        const location = within(drawer).getByTestId('mobile-nav-location');
        expect(location).toHaveTextContent(new RegExp(`^Current page: ${name}$`));
        expect(location.closest('.mobile-nav-head')).not.toBeNull();
    });

    it('names the page for a path no destination owns', async () => {
        const { user } = renderWithProviders(<AppTopNav />, { initialEntries: ['/missing'] });

        await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));
        expect(screen.getByTestId('mobile-nav-location').querySelector('strong')!.textContent).not.toBe('');
    });

    it('opens a drawer that lists the same ten destinations in one scroll', async () => {
        const { user } = renderWithProviders(<AppTopNav />, { initialEntries: ['/tasks'] });
        await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));

        const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
        expect(within(drawer).getByRole('heading', { level: 2, name: 'Primary navigation' })).toBeVisible();
        expect(drawer.querySelectorAll('nav')).toHaveLength(1);
        expect(within(drawer).getAllByRole('link').map(link => link.textContent)).toEqual(DESTINATION_NAMES);
        expect(within(drawer).getAllByRole('group').map(group => group.getAttribute('aria-labelledby')
            && document.getElementById(group.getAttribute('aria-labelledby')!)?.textContent))
            .toEqual(['Plan', 'Deliver', 'Setup']);
        expect(within(drawer).getByRole('link', { name: 'Tasks' })).toHaveAttribute('aria-current', 'page');
        expect(within(drawer).queryByText('Work area homes')).not.toBeInTheDocument();
        expect(within(drawer).queryByText('Views')).not.toBeInTheDocument();
    });

    it('moves focus into the drawer, tabs through the destinations in order and wraps back to Close', async () => {
        const { user } = renderWithProviders(<AppTopNav />, { initialEntries: ['/tasks'] });
        await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));

        const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
        const close = within(drawer).getByRole('button', { name: 'Close' });
        expect(close).toHaveFocus();

        const visited: string[] = [];
        for (let index = 0; index < DESTINATION_NAMES.length; index += 1) {
            await user.tab();
            visited.push(document.activeElement?.textContent ?? '');
        }
        expect(visited).toEqual(DESTINATION_NAMES);

        await user.tab();
        expect(close).toHaveFocus();
        await user.tab({ shift: true });
        expect(within(drawer).getByRole('link', { name: 'Settings' })).toHaveFocus();
    });

    it('closes on Escape and returns focus to the button that opened it', async () => {
        const { user } = renderWithProviders(<AppTopNav />, { initialEntries: ['/tasks'] });
        const trigger = screen.getByRole('button', { name: 'Open navigation menu' });
        await user.click(trigger);
        expect(trigger).toHaveAttribute('aria-expanded', 'true');

        await user.keyboard('{Escape}');

        expect(screen.queryByRole('dialog', { name: 'Primary navigation' })).not.toBeInTheDocument();
        expect(trigger).toHaveAttribute('aria-expanded', 'false');
        expect(trigger).toHaveFocus();
    });

    it('closes on navigating and moves focus to the page content', async () => {
        const { user } = renderWithProviders(
            <>
                <AppTopNav />
                <main id="workspace-main" tabIndex={-1}>Workspace</main>
            </>,
            { initialEntries: ['/tasks'] },
        );
        const trigger = screen.getByRole('button', { name: 'Open navigation menu' });
        await user.click(trigger);

        await user.click(within(screen.getByRole('dialog', { name: 'Primary navigation' }))
            .getByRole('link', { name: 'Analytics' }));

        expect(screen.queryByRole('dialog', { name: 'Primary navigation' })).not.toBeInTheDocument();
        await waitFor(() => expect(screen.getByRole('main')).toHaveFocus());
        expect(trigger).not.toHaveFocus();
    });

    it('shows the plan counter on the Plan item in the drawer and nowhere else', async () => {
        planningSummaryMock.usePlanningNavigationSummary.mockReturnValue({
            iterations: [{ id: 1 }],
            ready: { done: 2, total: 6, pct: 33 },
            isPlanProgressKnown: true,
        });
        const { user } = renderWithProviders(
            <>
                <AppTopNav />
                <AppSidebar />
            </>,
            { initialEntries: ['/gantt'] },
        );
        expect(screen.getAllByText('2/6')).toHaveLength(1);
        expect(screen.getByTestId('app-navbar').textContent).not.toMatch(/\d\/6/);
        await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));

        const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
        expect(within(drawer).getByRole('link', { name: 'Plan' })).toHaveTextContent('2/6');
        expect(screen.getAllByText('2/6')).toHaveLength(2);
    });

    it('changes Project and Iteration from the drawer on a phone', async () => {
        scopeServiceMocks.projects.getAll.mockResolvedValue([
            { id: 1, name: 'Agdash', sort_order: 1, initiative: null },
            { id: 2, name: 'Beacon', sort_order: 2, initiative: null },
        ]);
        const sprint = (id: number, name: string, projectId: number, start: string, end: string) => ({
            id, name, calendar_id: 1, project_id: projectId, start_date: start, end_date: end, working_days: 10,
            project: { id: projectId, name: projectId === 1 ? 'Agdash' : 'Beacon', status: 'active', health: 'green' },
        });
        scopeServiceMocks.iterations.getAll.mockResolvedValue([
            sprint(11, 'Sprint 1', 1, '2026-10-01', '2026-10-31'),
            sprint(21, 'Launch', 2, '2026-09-01', '2026-09-30'),
        ]);
        const original = window.matchMedia;
        window.matchMedia = ((query: string) => ({
            matches: query === '(max-width: 767px)' || query === '(max-width: 1023px)',
            media: query,
            addEventListener: vi.fn(),
            removeEventListener: vi.fn(),
            addListener: vi.fn(),
            removeListener: vi.fn(),
            onchange: null,
            dispatchEvent: vi.fn(),
        })) as typeof window.matchMedia;
        try {
            const { user } = renderWithProviders(<AppTopNav />, { initialEntries: ['/plan?project=all&iteration=backlog'] });
            await user.click(screen.getByRole('button', { name: 'Open navigation menu' }));
            const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
            const scope = within(drawer).getByTestId('mobile-nav-scope');
            const projectPicker = within(scope).getByRole('combobox', { name: 'Project' });
            expect(projectPicker).toHaveValue('All projects');
            await user.click(projectPicker);
            await user.click(await screen.findByRole('option', { name: /Beacon/ }));
            await waitFor(() => expect(
                within(screen.getByTestId('mobile-nav-scope')).getByRole('combobox', { name: 'Project' }),
            ).toHaveValue('Beacon'));
            const iterationPicker = () => within(screen.getByTestId('mobile-nav-scope'))
                .getByRole('combobox', { name: 'Iteration' });
            // Choosing a project moves Iteration to that project's current iteration; change it from there.
            await waitFor(() => expect(iterationPicker()).toHaveValue('Launch'));
            await user.click(iterationPicker());
            await user.click(await screen.findByRole('option', { name: /Backlog/ }));
            await waitFor(() => expect(iterationPicker()).toHaveValue('Backlog'));
        } finally {
            window.matchMedia = original;
        }
    });

    it('folds the sidebar into the drawer only below 1024px', () => {
        const queries: string[] = [];
        const original = window.matchMedia;
        window.matchMedia = ((query: string) => {
            queries.push(query);
            return {
                matches: false, media: query, addEventListener: vi.fn(), removeEventListener: vi.fn(),
                addListener: vi.fn(), removeListener: vi.fn(), onchange: null, dispatchEvent: vi.fn(),
            };
        }) as typeof window.matchMedia;
        try {
            renderWithProviders(<AppTopNav />, { initialEntries: ['/plan'] });
            expect(queries).toContain('(max-width: 1023px)');
            expect(queries).not.toContain('(max-width: 1180px)');
        } finally {
            window.matchMedia = original;
        }
    });
});
