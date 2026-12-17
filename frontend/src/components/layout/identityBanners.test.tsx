/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { ReactNode } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen } from '@testing-library/react';
import { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { revokeTestAdmin } from '../../test/adminSession';
import { IdentityProvider } from '../../features/identity/IdentityProvider';
import { IDENTITY_EXPIRED_EVENT } from '../../services/api';
import { AppShell } from './AppShell';

const service = vi.hoisted(() => ({ get: vi.fn(), logout: vi.fn() }));
vi.mock('../../features/identity/identityService', () => ({ identityService: service }));
vi.mock('./AppTopNav', () => ({ AppTopNav: () => <header>Top navigation</header> }));
vi.mock('./AppSidebar', () => ({ AppSidebar: () => <aside>Context navigation</aside> }));
vi.mock('./DocumentMetadata', () => ({ DocumentMetadata: () => null }));
vi.mock('./CommandMenu', () => ({ CommandMenu: () => null }));
vi.mock('../../features/firstRun/FirstRunLanding', () => ({ FirstRunLanding: () => null }));
vi.mock('./RouteErrorBoundary', () => ({
    RouteErrorBoundary: ({ children }: { children: ReactNode }) => <>{children}</>,
}));

const css = readFileSync(resolve(process.cwd(), 'src/styles/planning-masters.css'), 'utf8');

const person = { mode: 'managed', authenticated: true, configured: true,
    principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
    workspace_role: null, projects: {}, csrf_token: 'csrf' };
const expiredSession = { ...person, authenticated: false, principal: null, csrf_token: null,
    authentication_error: 'session_expired' };

const setViewport = (width: number) => {
    vi.stubGlobal('innerWidth', width);
    const style = document.createElement('style');
    style.dataset.viewport = String(width);
    style.textContent = css;
    document.head.appendChild(style);
};

const insideShell = (banner: HTMLElement) => {
    const main = document.getElementById('workspace-main')!;
    expect(main).toContainElement(banner);
    // The banner is not a sibling above the full-height shell, which would push the page past the window.
    const shell = document.querySelector('.wc.app')!;
    expect(shell).toContainElement(banner);
    expect(shell.previousElementSibling).toBeNull();
    const style = window.getComputedStyle(shell);
    expect(style.overflow).toBe('hidden');
    expect(css).toMatch(/\.wc\.app\s*\{[^}]*height:\s*100dvh;/);
    expect(style.height).toBe(`${window.innerHeight}px`);
};

describe('identity banners and the app shell', () => {
    beforeEach(() => {
        sessionStorage.clear();
        service.get.mockReset();
        service.get.mockResolvedValue(person);
    });

    afterEach(async () => {
        document.querySelectorAll('style[data-viewport]').forEach(node => node.remove());
        vi.unstubAllGlobals();
        revokeTestAdmin();
        await changeAppLanguage('en');
    });

    const renderShell = (path = '/overview') => renderWithProviders(
        <IdentityProvider><AppShell><p>Workspace content</p></AppShell></IdentityProvider>,
        { initialEntries: [path] },
    );

    it.each([
        ['en', 320, 'You are signed in, but have no workspace or project membership yet. Ask an operator for access.'],
        ['en', 1280, 'You are signed in, but have no workspace or project membership yet. Ask an operator for access.'],
        ['ru', 320, 'Вход выполнен, но доступ к пространству или проектам ещё не назначен. Обратитесь к оператору.'],
        ['ru', 1280, 'Вход выполнен, но доступ к пространству или проектам ещё не назначен. Обратитесь к оператору.'],
    ])('shows the missing-membership notice inside the main area (%s, %i px)', async (language, width, text) => {
        await changeAppLanguage(language);
        setViewport(width);
        renderShell();

        const banner = await screen.findByText(text);
        insideShell(banner);
        expect(screen.getAllByText(text)).toHaveLength(1);
        // It comes first in the main area, ahead of the page.
        expect(document.getElementById('workspace-main')!.firstElementChild).toBe(banner);
    });

    it.each([
        ['en', 320, 'Your session expired. Sign in again to continue.'],
        ['ru', 1280, null],
    ] as const)('shows the expired-session notice with its sign-in link inside the main area (%s, %i px)', async (language, width, text) => {
        await changeAppLanguage(language);
        setViewport(width);
        renderShell('/overview?tab=a');
        await screen.findByText('Workspace content');
        service.get.mockResolvedValue(expiredSession);
        await act(async () => { window.dispatchEvent(new Event(IDENTITY_EXPIRED_EVENT)); });

        const alert = await screen.findByRole('alert');
        insideShell(alert);
        expect(screen.getAllByRole('alert')).toHaveLength(1);
        if (text) expect(alert).toHaveTextContent(text);
        const link = alert.querySelector('a')!;
        expect(link).toHaveAttribute('href', `/api/auth/login?return_to=${encodeURIComponent('/overview?tab=a')}`);
        if (language === 'en') expect(link).toHaveTextContent('Sign in');
    });

    it('still shows the notices on a route outside the shell', async () => {
        renderWithProviders(
            <IdentityProvider><p>Standalone page</p></IdentityProvider>,
            { initialEntries: ['/mobile/connect'] },
        );

        const banner = await screen.findByText(/no workspace or project membership/);
        expect(document.getElementById('workspace-main')).toBeNull();
        expect(screen.getByText('Standalone page').parentElement?.contains(banner)).toBe(false);
        expect(screen.getAllByText(/no workspace or project membership/)).toHaveLength(1);
    });

    it('moves the notice back outside when the shell goes away', async () => {
        const { rerender } = renderShell();
        const text = /no workspace or project membership/;
        await screen.findByText(text);
        expect(document.getElementById('workspace-main')).toContainElement(screen.getByText(text));

        rerender(<IdentityProvider><p>Standalone page</p></IdentityProvider>);
        await screen.findByText('Standalone page');
        expect(document.getElementById('workspace-main')).toBeNull();
        expect(screen.getAllByText(text)).toHaveLength(1);
    });
});
