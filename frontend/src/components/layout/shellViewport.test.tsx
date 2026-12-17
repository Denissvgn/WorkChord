/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { grantTestAdmin, revokeTestAdmin } from '../../test/adminSession';
import { AppTopNav } from './AppTopNav';
import { AppSidebar } from './AppSidebar';
import { Button } from '../common/Button';

const planningSummaryMock = vi.hoisted(() => ({ usePlanningNavigationSummary: vi.fn() }));
const scopeServiceMocks = vi.hoisted(() => ({
    iterations: { getAll: vi.fn() },
    projects: { getAll: vi.fn() },
}));

vi.mock('../../features/planningMasters/usePlanningNavigationSummary', () => planningSummaryMock);
vi.mock('../../services/iterationService', () => ({ iterationService: scopeServiceMocks.iterations }));
vi.mock('../../services/projectService', () => ({ projectService: scopeServiceMocks.projects }));
vi.mock('../../services/triageService', () => ({ triageService: { getAll: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../navigation/routeModules', async importOriginal => ({
    ...await importOriginal<typeof import('../../navigation/routeModules')>(),
    warmRouteModule: vi.fn(),
}));
vi.mock('../UserSessionBadge', () => ({
    UserSessionBadge: () => <Button type="button" variant="secondary">Account menu</Button>,
}));

const css = readFileSync(resolve(process.cwd(), 'src/styles/planning-masters.css'), 'utf8');

type Viewport = { width: number; height: number };

/** Whether a width/height media condition holds at this viewport; other media features never match. */
const matchingBlock = (condition: string, { width, height }: Viewport) => {
    const bound = (feature: string) => {
        const found = new RegExp(`${feature}:\\s*(\\d+)px`).exec(condition);
        return found ? Number(found[1]) : undefined;
    };
    const limits = [
        [bound('min-width'), width, 1], [bound('max-width'), width, -1],
        [bound('min-height'), height, 1], [bound('max-height'), height, -1],
    ] as const;
    if (limits.every(([limit]) => limit === undefined)) return false;
    return limits.every(([limit, actual, sign]) => limit === undefined || (actual - limit) * sign >= 0);
};

/** The stylesheet with every top-level size media block either unwrapped (it applies at this viewport) or dropped. */
const stylesheetAt = (viewport: Viewport) => {
    let out = '';
    let index = 0;
    while (index < css.length) {
        const at = css.indexOf('@media', index);
        if (at === -1) { out += css.slice(index); break; }
        out += css.slice(index, at);
        const open = css.indexOf('{', at);
        let depth = 1;
        let cursor = open + 1;
        while (depth > 0 && cursor < css.length) {
            if (css[cursor] === '{') depth += 1;
            if (css[cursor] === '}') depth -= 1;
            cursor += 1;
        }
        if (matchingBlock(css.slice(at + 6, open), viewport)) out += css.slice(open + 1, cursor - 1);
        index = cursor;
    }
    return out;
};

// Use a non-default root size to check that computed widths scale with the user's font.
const rootPixels = 18;
const rem = (units: number) => `${units * rootPixels}px`;

const setViewport = (width: number, height = 768) => {
    const viewport = { width, height };
    vi.stubGlobal('innerWidth', width);
    vi.stubGlobal('innerHeight', height);
    window.matchMedia = ((query: string) => ({
        matches: matchingBlock(query, viewport),
        media: query,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
        addListener: vi.fn(),
        removeListener: vi.fn(),
        onchange: null,
        dispatchEvent: vi.fn(),
    })) as typeof window.matchMedia;
    const style = document.createElement('style');
    style.dataset.viewport = String(width);
    style.textContent = `:root { font-size: ${rootPixels}px; }\n${stylesheetAt(viewport)}`;
    document.head.appendChild(style);
};

const display = (element: Element) => window.getComputedStyle(element).display;

/** No element from this one up to the document is display: none or visibility: hidden. */
const isRendered = (element: Element | null) => {
    for (let node = element; node; node = node.parentElement) {
        const style = window.getComputedStyle(node);
        if (style.display === 'none' || style.visibility === 'hidden') return false;
    }
    return true;
};

describe('shell at fixed viewport widths', () => {
    const originalMatchMedia = window.matchMedia;

    beforeEach(() => {
        planningSummaryMock.usePlanningNavigationSummary.mockReturnValue({
            iterations: [{ id: 1 }],
            ready: { done: 2, total: 6, pct: 33 },
            isPlanProgressKnown: true,
        });
        scopeServiceMocks.projects.getAll.mockResolvedValue([]);
        scopeServiceMocks.iterations.getAll.mockResolvedValue([]);
    });

    afterEach(() => {
        window.matchMedia = originalMatchMedia;
        document.querySelectorAll('style[data-viewport]').forEach(node => node.remove());
        revokeTestAdmin();
    });

    const renderShell = (path = '/plan') => renderWithProviders(
        <div className="wc">
            <AppTopNav />
            <div className="workspace"><AppSidebar /></div>
        </div>,
        { initialEntries: [path] },
    );

    it('shows the sidebar with the Plan counter and no menu button at 1024 x 768', () => {
        setViewport(1024);
        renderShell();

        const sidebar = document.querySelector('.sidebar')!;
        expect(display(sidebar)).not.toBe('none');
        expect(within(sidebar as HTMLElement).getByRole('link', { name: 'Plan' })).toHaveTextContent('2/6');
        expect(display(document.querySelector('.mobile-nav-trigger')!)).toBe('none');
    });

    it('hides the sidebar and offers the menu button at 1023 px', () => {
        setViewport(1023);
        renderShell();

        expect(display(document.querySelector('.sidebar')!)).toBe('none');
        expect(display(screen.getByRole('button', { name: 'Open navigation menu' }))).not.toBe('none');
    });

    it('changes Project and Iteration from the navigation drawer at 375 x 812', async () => {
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
        setViewport(375, 812);
        expect([window.innerWidth, window.innerHeight]).toEqual([375, 812]);
        const { user } = renderShell('/plan?project=all&iteration=backlog');

        // The bar holds neither the scope nor the page name, and the sidebar is folded away.
        expect(display(screen.getByTestId('topnav-scope-slot'))).toBe('none');
        expect(screen.queryByTestId('topnav-location')).not.toBeInTheDocument();
        expect(within(screen.getByTestId('app-navbar')).queryByText('Plan', { selector: 'p, span, strong' })).toBeNull();
        expect(display(document.querySelector('.sidebar')!)).toBe('none');

        const menu = screen.getByRole('button', { name: 'Open navigation menu' });
        // An inline-flex item in the navigation flex container computes to flex.
        expect(display(menu)).toBe('flex');
        await user.click(menu);

        const drawer = screen.getByRole('dialog', { name: 'Primary navigation' });
        // The drawer header names the page instead, where it has the whole width.
        const location = within(drawer).getByTestId('mobile-nav-location');
        expect(location).toHaveTextContent('Current page: Plan');
        expect(isRendered(location)).toBe(true);
        expect(window.getComputedStyle(location).whiteSpace).not.toBe('nowrap');
        const scope = within(drawer).getByTestId('mobile-nav-scope');
        const projectPicker = () => within(scope).getByRole('combobox', { name: 'Project' });
        const iterationPicker = () => within(scope).getByRole('combobox', { name: 'Iteration' });
        await waitFor(() => expect(projectPicker()).toHaveValue('All projects'));

        // The drawer's pickers are the only ones a phone user can reach, and their labels show.
        expect(screen.getAllByRole('combobox', { name: 'Project' })).toEqual([projectPicker()]);
        expect(screen.getAllByRole('combobox', { name: 'Iteration' })).toEqual([iterationPicker()]);
        for (const [picker, name] of [[projectPicker(), 'Project'], [iterationPicker(), 'Iteration']] as const) {
            expect(isRendered(picker)).toBe(true);
            const label = picker.closest('.scope-picker')!.querySelector('.scope-picker-label')!;
            expect(label).toHaveTextContent(name);
            expect(window.getComputedStyle(label).position).toBe('static');
            expect(isRendered(label)).toBe(true);
        }

        await user.click(projectPicker());
        await user.click(await within(scope).findByRole('option', { name: /Beacon/ }));
        await waitFor(() => expect(projectPicker()).toHaveValue('Beacon'));
        // Choosing a project moves Iteration to that project's current iteration; change it from there.
        await waitFor(() => expect(iterationPicker()).toHaveValue('Launch'));

        await user.click(iterationPicker());
        await user.click(await within(scope).findByRole('option', { name: /Backlog/ }));
        await waitFor(() => expect(iterationPicker()).toHaveValue('Backlog'));
        expect(isRendered(drawer)).toBe(true);
    });

    const russianScope = () => {
        const project = 'Внедрение системы управления проектами и итерациями';
        scopeServiceMocks.projects.getAll.mockResolvedValue([
            { id: 1, name: project, sort_order: 1, initiative: null },
        ]);
        scopeServiceMocks.iterations.getAll.mockResolvedValue([
            { id: 11, name: 'Итерация 20', calendar_id: 1, project_id: 1, start_date: '2026-12-01', end_date: '2026-12-31', working_days: 20, project: { id: 1, name: project, status: 'active', health: 'green' } },
        ]);
        return project;
    };

    it('keeps both pickers readable in Russian at 1280 px with admin view on', async () => {
        await changeAppLanguage('ru');
        const project = russianScope();
        grantTestAdmin();
        setViewport(1280);
        renderShell('/plan?project=1&iteration=11');

        const projectInput = await screen.findByRole('combobox', { name: 'Проект' });
        await waitFor(() => expect(projectInput).toHaveValue(project));
        expect(screen.getByRole('combobox', { name: 'Итерация' })).toHaveValue('Итерация 20');
        expect(projectInput).toHaveAttribute('title', project);
        expect(screen.getByTestId('admin-view-indicator')).toHaveAttribute('data-admin-view', 'on');

        // The fields keep a minimum width, so the label and the value both fit beside the admin indicator.
        expect(window.getComputedStyle(document.querySelector('.scope-picker-project')!).minWidth).toBe(rem(16));
        expect(window.getComputedStyle(document.querySelector('.scope-picker-iteration')!).minWidth).toBe(rem(17));
        // At this width the indicator keeps its icon; its words stay in the DOM for assistive technology.
        const indicatorText = document.querySelector('.admin-view-indicator-text')!;
        expect(window.getComputedStyle(indicatorText).position).toBe('absolute');
        expect(indicatorText).toHaveTextContent('Режим администратора включён');
    });

    it('keeps the Russian pickers and the account controls to icons at 768 px', async () => {
        await changeAppLanguage('ru');
        russianScope();
        setViewport(768);
        renderShell('/plan?project=1&iteration=11');

        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Проект' })).toHaveValue('Внедрение системы управления проектами и итерациями'));
        expect(window.getComputedStyle(document.querySelector('.scope-picker-project')!).minWidth).toBe(rem(10));
        expect(window.getComputedStyle(document.querySelector('.command-menu-trigger span')!).position).toBe('absolute');
    });

    it('keeps the right-hand controls to icons up to 1600 px, where the scope bar needs the room', async () => {
        await changeAppLanguage('ru');
        russianScope();
        grantTestAdmin();
        setViewport(1600);
        renderShell('/plan?project=1&iteration=11');

        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Проект' })).toHaveValue('Внедрение системы управления проектами и итерациями'));
        const command = screen.getByRole('button', { name: 'Открыть меню команд' });
        expect(window.getComputedStyle(command).width).toBe('44px');
        expect(command).toHaveAttribute('title', 'Открыть меню команд');
        expect(window.getComputedStyle(command.querySelector('span')!).position).toBe('absolute');
        expect(window.getComputedStyle(command.querySelector('kbd')!).position).toBe('absolute');
        expect(window.getComputedStyle(document.querySelector('.admin-view-indicator-text')!).position).toBe('absolute');
        // The Help label has room at this width and stays visible.
        expect(window.getComputedStyle(document.querySelector('.context-help-trigger-label')!).position).toBe('static');
    });

    it('shows the admin indicator words and the command menu label again above 1600 px', async () => {
        await changeAppLanguage('ru');
        russianScope();
        grantTestAdmin();
        setViewport(1601);
        renderShell('/plan?project=1&iteration=11');

        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Проект' })).toHaveValue('Внедрение системы управления проектами и итерациями'));
        expect(window.getComputedStyle(document.querySelector('.admin-view-indicator-text')!).position).toBe('static');
        expect(window.getComputedStyle(document.querySelector('.command-menu-trigger span')!).position).toBe('static');
    });

    it('keeps only the Help icon between 721 px and 1023 px, and its accessible name', async () => {
        await changeAppLanguage('ru');
        russianScope();
        setViewport(900);
        renderShell('/plan?project=1&iteration=11');

        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Проект' })).toHaveValue('Внедрение системы управления проектами и итерациями'));
        const help = screen.getByRole('button', { name: /Открыть помощь/ });
        expect(help).toHaveAttribute('title', 'Помощь');
        expect(window.getComputedStyle(help.querySelector('.context-help-trigger-label')!).position).toBe('absolute');
        expect(window.getComputedStyle(document.querySelector('.scope-picker-project')!).minWidth).toBe(rem(10));
        expect(window.getComputedStyle(document.querySelector('.scope-picker-iteration')!).minWidth).toBe(rem(11));
    });

    it('cuts a long account name with an ellipsis, so the name never pushes the bar wider', () => {
        setViewport(1280);
        const badge = document.createElement('div');
        badge.className = 'wc';
        badge.innerHTML = '<span class="session-badge"><strong>Доверенное локальное пространство для команды</strong></span>';
        document.body.appendChild(badge);
        try {
            const name = badge.querySelector('strong')!;
            const style = window.getComputedStyle(name);
            expect(style.maxWidth).toBe(rem(9));
            expect(style.overflow).toBe('hidden');
            expect(style.textOverflow).toBe('ellipsis');
            expect(style.whiteSpace).toBe('nowrap');
        } finally {
            badge.remove();
        }
    });
});

describe('navigation drawer pickers in both themes', () => {
    it('colour the drawer pickers only with tokens the stylesheet defines, so dark mode never falls back to white', () => {
        const rule = /\.wc \.mobile-nav-scope \.scope-picker-input\s*\{([^}]*)\}/.exec(css);
        expect(rule).not.toBeNull();
        const body = rule![1];
        const defined = new Set([...css.matchAll(/(--[\w-]+)\s*:/g)].map(match => match[1]));
        const used = [...body.matchAll(/var\(\s*(--[\w-]+)/g)].map(match => match[1]);

        expect(body).toMatch(/background:\s*var\(--panel\)/);
        expect(body).toMatch(/(?:^|;)\s*color:\s*var\(--ink\)/);
        expect(used.length).toBeGreaterThan(0);
        expect(used.filter(name => !defined.has(name))).toEqual([]);
        expect(body).not.toMatch(/#fff\b|#ffffff\b|\bwhite\b/i);
    });
});
