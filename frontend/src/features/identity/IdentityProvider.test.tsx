import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityProvider } from './IdentityProvider';
import { IdentityBadge } from './AccountMenu';
import { useQueryClient } from '@tanstack/react-query';
import type { QueryClient } from '@tanstack/react-query';
import { act } from '@testing-library/react';
import { planningNavigationSummaryKey } from '../planningMasters/usePlanningNavigationSummary';
import { useEffect } from 'react';
import { useScopeStore } from '../scope/scopeStore';
import i18n, { changeAppLanguage, ensureLanguageResources } from '../../i18n/i18n';
import { IDENTITY_EXPIRED_EVENT } from '../../services/api';

const service = vi.hoisted(() => ({ get: vi.fn(), logout: vi.fn() }));
vi.mock('./identityService', () => ({ identityService: service }));

describe('signed-out navigation', () => {
    beforeEach(() => {
        vi.resetAllMocks();
        sessionStorage.clear();
        service.get.mockResolvedValue({ mode: 'managed', authenticated: true, configured: true,
            principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
            workspace_role: null, projects: { 1: 'manager' }, csrf_token: 'csrf' });
        service.logout.mockResolvedValue({});
    });

    it('invalidates planning navigation on the identity-scoped workspace client', async () => {
        let workspaceClient: QueryClient | undefined;
        const CaptureClient = () => {
            const client = useQueryClient();
            useEffect(() => { workspaceClient = client; }, [client]);
            return <IdentityBadge />;
        };
        const { queryClient: outerClient } = renderWithProviders(<IdentityProvider>
            <CaptureClient />
        </IdentityProvider>);
        await screen.findByText('Ada');
        expect(workspaceClient).toBeDefined();
        expect(workspaceClient).not.toBe(outerClient);
        const client = workspaceClient!;
        client.setQueryData(planningNavigationSummaryKey(7), { task_count: 3 });
        client.setQueryData(['tasks', 7], []);
        await act(async () => { await client.invalidateQueries({ queryKey: ['tasks', 7] }); });
        expect(client.getQueryState(planningNavigationSummaryKey(7))?.isInvalidated).toBe(true);
    });

    it('coalesces expired-session responses into one identity refresh', async () => {
        renderWithProviders(<IdentityProvider><IdentityBadge /></IdentityProvider>);
        await screen.findByText('Ada');
        let finish!: (value: unknown) => void;
        service.get.mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
        await act(async () => {
            for (let i = 0; i < 6; i++) window.dispatchEvent(new Event(IDENTITY_EXPIRED_EVENT));
        });
        expect(service.get).toHaveBeenCalledTimes(2);
        await act(async () => { finish({
            mode: 'managed', authenticated: false, configured: true, authentication_error: 'session_expired',
        }); });
        expect(service.get).toHaveBeenCalledTimes(2);
    });

    it('offers a fresh sign-in at the retry route', async () => {
        renderWithProviders(<IdentityProvider><IdentityBadge /></IdentityProvider>, {
            initialEntries: ['/sign-in/retry'],
        });
        expect(await screen.findByText(i18n.t('identity.signInExpired'))).toBeVisible();
        expect(screen.getByRole('link', { name: i18n.t('identity.signIn') })).toHaveAttribute('href', '/api/auth/login?return_to=%2F');
    });

    it('replaces the access cache and cancels an old private request on account change', async () => {
        let workspaceClient: QueryClient | undefined;
        const CaptureClient = () => {
            const client = useQueryClient();
            useEffect(() => { workspaceClient = client; }, [client]);
            return <IdentityBadge />;
        };
        const { queryClient: outer } = renderWithProviders(<IdentityProvider><CaptureClient /></IdentityProvider>);
        await screen.findByText('Ada');
        const previous = workspaceClient!;
        let finish!: (value: string) => void;
        let aborted = false;
        const pending = previous.fetchQuery({ queryKey: ['tasks', 'private'], queryFn: ({ signal }) => {
            signal.addEventListener('abort', () => { aborted = true; });
            return new Promise<string>(resolve => { finish = resolve; });
        } }).catch(() => undefined);
        service.get.mockResolvedValue({ mode: 'managed', authenticated: true, configured: true,
            principal: { id: 8, kind: 'human', display_name: 'Grace' }, profile: null,
            workspace_role: null, projects: { 2: 'viewer' }, csrf_token: 'next-csrf' });
        await act(async () => { await outer.invalidateQueries({ queryKey: ['workspaceIdentity'] }); });
        await screen.findByText('Grace');
        await waitFor(() => expect(workspaceClient).not.toBe(previous));
        await act(async () => { finish('Old private data'); await pending; });
        expect(aborted).toBe(true);
        expect(previous.getQueryData(['tasks', 'private'])).toBeUndefined();
        expect(workspaceClient!.getQueryData(['tasks', 'private'])).toBeUndefined();
    });

    it.each([
        ['/mobile/connect?request=' + 'r'.repeat(43), '/mobile/connect?request=' + 'r'.repeat(43)],
        ['/tasks?project_id=1', '/'],
        ['/mobile/connect?request=invalid', '/'],
    ])('clears private drafts before leaving %s', async (route, destination) => {
        sessionStorage.setItem('workchord-draft:7:private', 'private input');
        const navigate = vi.fn(() => expect(sessionStorage.getItem('workchord-draft:7:private')).toBeNull());
        const { user } = renderWithProviders(<IdentityProvider navigateAfterSignOut={navigate}>
            <IdentityBadge />
        </IdentityProvider>, { initialEntries: [route] });
        await screen.findByText('Ada');
        await user.click(screen.getByLabelText('Account and access'));
        await user.click(screen.getByRole('button', { name: 'Sign out' }));
        await waitFor(() => expect(navigate).toHaveBeenCalledWith(destination));
        expect(service.logout).toHaveBeenCalledOnce();
    });

    it('forgets the remembered project and iteration on sign out', async () => {
        const navigate = vi.fn();
        const { user } = renderWithProviders(<IdentityProvider navigateAfterSignOut={navigate}>
            <IdentityBadge />
        </IdentityProvider>);
        await screen.findByText('Ada');
        act(() => { useScopeStore.getState().remember({ project: 1, iteration: 'backlog' }); });
        await user.click(screen.getByLabelText('Account and access'));
        await user.click(screen.getByRole('button', { name: 'Sign out' }));
        await waitFor(() => expect(navigate).toHaveBeenCalled());
        expect(useScopeStore.getState()).toMatchObject({ project: null, iteration: null });
    });

    it('forgets the remembered project and iteration when another account signs in', async () => {
        const { queryClient: outer } = renderWithProviders(<IdentityProvider><IdentityBadge /></IdentityProvider>);
        await screen.findByText('Ada');
        act(() => { useScopeStore.getState().remember({ project: 1, iteration: 4 }); });
        service.get.mockResolvedValue({ mode: 'managed', authenticated: true, configured: true,
            principal: { id: 8, kind: 'human', display_name: 'Grace' }, profile: null,
            workspace_role: null, projects: { 2: 'viewer' }, csrf_token: 'next-csrf' });
        await act(async () => { await outer.invalidateQueries({ queryKey: ['workspaceIdentity'] }); });
        await screen.findByText('Grace');
        await waitFor(() => expect(useScopeStore.getState()).toMatchObject({ project: null, iteration: null }));
    });
});

describe('workspace language', () => {
    beforeEach(async () => {
        vi.resetAllMocks();
        sessionStorage.clear();
        await changeAppLanguage('en');
    });
    afterEach(async () => { await changeAppLanguage('en'); });

    it('shows a signed-in non-admin session in the workspace language', async () => {
        service.get.mockResolvedValue({ mode: 'managed', authenticated: true, configured: true, admin: false, ui_language: 'ru',
            principal: { id: 9, kind: 'human', display_name: 'Mia' }, profile: null,
            workspace_role: 'member', projects: { 1: 'viewer' }, csrf_token: 'csrf' });
        renderWithProviders(<IdentityProvider><p>content</p></IdentityProvider>);
        await screen.findByText('content');
        await waitFor(() => expect(i18n.resolvedLanguage).toBe('ru'));
    });

    it('uses the workspace language on the locked sign-in screen', async () => {
        service.get.mockResolvedValue({ mode: 'managed', authenticated: false, configured: true, ui_language: 'ru',
            principal: null, profile: null, workspace_role: null, projects: {}, csrf_token: null });
        renderWithProviders(<IdentityProvider><p>content</p></IdentityProvider>);
        expect(await screen.findByRole('heading', { name: 'Вход в WorkChord' })).toBeInTheDocument();
    });

    it('keeps English when the workspace language is English or not reported', async () => {
        service.get.mockResolvedValue({ mode: 'managed', authenticated: false, configured: true,
            principal: null, profile: null, workspace_role: null, projects: {}, csrf_token: null });
        renderWithProviders(<IdentityProvider><p>content</p></IdentityProvider>);
        expect(await screen.findByRole('heading', { name: 'Sign in to WorkChord' })).toBeInTheDocument();
    });
});

describe('signed-out sign-in screen', () => {
    beforeEach(async () => {
        vi.resetAllMocks();
        sessionStorage.clear();
        service.get.mockResolvedValue({ mode: 'managed', authenticated: false, configured: true,
            principal: null, profile: null, workspace_role: null, projects: {}, csrf_token: null });
        await ensureLanguageResources('en');
        await i18n.changeLanguage('en');
    });

    afterEach(async () => {
        await ensureLanguageResources('en');
        await i18n.changeLanguage('en');
    });

    it.each(['en', 'ru'] as const)('lays out the sign-in and retry buttons with a gap (%s)', async (language) => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        renderWithProviders(<IdentityProvider><p>Workspace</p></IdentityProvider>);
        const signIn = await screen.findByRole('link', { name: i18n.t('identity.signIn') });
        const retry = screen.getByRole('button', { name: i18n.t('taskEditor.retry') });
        const row = signIn.parentElement!;
        expect(row).toBe(retry.parentElement);
        expect(row).toHaveClass('flex', 'flex-wrap', 'items-center', 'gap-3');
    });
});
