import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { StrictMode, useLayoutEffect } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { Link, Route, Routes, useLocation } from 'react-router-dom';
import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import api, { setSessionIntegrity } from '../../services/api';
import { renderWithDataRouter, renderWithProviders } from '../../test/renderWithProviders';
import { clearAgentApiKey, hasAgentApiKey, setAgentApiKey } from '../../utils/agentAccess';
import TeamPage from '../../pages/TeamPage';
import { FirstRunLanding } from '../firstRun/FirstRunLanding';
import { GetStartedPanel } from '../firstRun/GetStartedPanel';
import { useGetStarted } from '../firstRun/useGetStarted';
import { useScopeStore } from '../scope/scopeStore';
import { useWorkScope } from '../scope/useWorkScope';
import { useIdentity } from './identityContext';
import { IdentityProvider } from './IdentityProvider';

const local = { mode: 'trusted_local', authenticated: false, configured: true, principal: null,
    profile: null, workspace_role: null, projects: {}, csrf_token: null };
let confirmed = false;
const originalAdapter = api.defaults.adapter;
const respond = (config: InternalAxiosRequestConfig, status = 200, data: unknown = {}) => {
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    if (status >= 400) throw new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
    return response;
};

const Where = () => {
    const location = useLocation();
    return <><p data-testid="where">{location.pathname + location.search}</p><Link to="/team?tab=connect">Open Connect</Link></>;
};

const OverviewSetup = () => {
    const { visible, progress } = useGetStarted();
    if (!progress.known) return null;
    return visible ? <GetStartedPanel progress={progress} /> : <p>Overview</p>;
};

const page = (items: { id: number }[]) => ({ items, has_more: false, next_after_id: null, upper_id: items.at(-1)?.id ?? 0 });
const rememberedDraft = 'workchord-draft:27:private';
const deferred = <T,>() => {
    let resolve!: (value: T) => void;
    const promise = new Promise<T>(done => { resolve = done; });
    return { promise, resolve };
};

describe('first-use navigation during identity restoration', () => {
    beforeEach(() => {
        sessionStorage.clear();
        useScopeStore.getState().remember({ project: null, iteration: null });
        setSessionIntegrity(null, false);
    });
    afterEach(() => { api.defaults.adapter = originalAdapter; setSessionIntegrity(null, false); });

    const open = (entry: string) => {
        const identity = deferred<unknown>();
        const projects = deferred<{ id: number }[]>();
        const iterations = deferred<{ id: number }[]>();
        const reads = vi.fn();
        api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
            reads(config.url);
            if (config.url === '/auth/me') return respond(config, 200, await identity.promise);
            if (config.url === '/projects/page') return respond(config, 200, page(await projects.promise));
            if (config.url === '/iterations/page') return respond(config, 200, page(await iterations.promise));
            if (config.url === '/iterations/34/planning-readiness') {
                return respond(config, 200, { team_member_count: 1, task_count: 1, checkpoints: [{ id: 'schedule', state: 'done' }] });
            }
            return respond(config, 500);
        };
        const mounted = vi.fn();
        let projectState: (() => string | undefined) | undefined;
        const Shell = () => {
            const current = useIdentity()?.identity;
            const client = useQueryClient();
            useWorkScope();
            useLayoutEffect(() => {
                projectState = () => client.getQueryState(['projects'])?.status;
                mounted(current?.principal?.id, hasAgentApiKey(), sessionStorage.getItem(rememberedDraft), useScopeStore.getState().project);
            }, [client, current]);
            return <>
                <FirstRunLanding />
                <Where />
                <Link to="/tasks">Open Tasks</Link>
                <Routes><Route path="/" element={<OverviewSetup />} /><Route path="*" element={null} /></Routes>
            </>;
        };
        const view = renderWithDataRouter([{ path: '*', element: <StrictMode><IdentityProvider><Shell /></IdentityProvider></StrictMode> }],
            { initialEntries: [entry] });
        const landings = vi.fn();
        let pathname = view.router.state.location.pathname;
        view.router.subscribe(({ location }) => {
            if (pathname !== location.pathname && location.pathname === '/') landings();
            pathname = location.pathname;
        });
        return { ...view, identity, projects, iterations, reads, mounted, landings, projectState: () => projectState?.() };
    };

    const restoreRememberedAccess = () => {
        sessionStorage.setItem('workchord-principal-scope', '27');
        sessionStorage.setItem(rememberedDraft, 'Previous private input');
        setAgentApiKey('test-stale-key');
        useScopeStore.getState().remember({ project: 99, iteration: 98 });
    };

    it('opens setup once for an empty workspace after clearing stale access and a vanished scope', async () => {
        restoreRememberedAccess();
        const app = open('/tasks');

        await waitFor(() => expect(app.reads).toHaveBeenCalledWith('/auth/me'));
        expect(app.mounted).not.toHaveBeenCalled();
        expect(app.reads).not.toHaveBeenCalledWith('/projects/page');
        await act(async () => { app.identity.resolve({ ...local, profile: { id: 8, display_name: 'Current profile' } }); });
        await waitFor(() => expect(app.reads).toHaveBeenCalledWith('/projects/page'));
        expect(app.router.state.location.pathname).toBe('/tasks');

        await act(async () => { app.projects.resolve([]); });
        await waitFor(() => expect(app.router.state.location.pathname).toBe('/'));
        expect(screen.queryByTestId('get-started-panel')).not.toBeInTheDocument();
        await act(async () => { app.iterations.resolve([]); });
        expect(await screen.findByTestId('get-started-panel')).toBeVisible();
        expect(app.landings).toHaveBeenCalledOnce();
        expect(app.mounted).toHaveBeenCalled();
        for (const mount of app.mounted.mock.calls) expect(mount).toEqual([undefined, false, null, null]);
        expect(useScopeStore.getState()).toMatchObject({ project: 'all', iteration: 'backlog' });

        await app.user.click(screen.getByRole('link', { name: 'Open Tasks' }));
        expect(app.router.state.location.pathname).toBe('/tasks');
        expect(app.landings).toHaveBeenCalledOnce();
    });

    it.each([
        ['save', () => setAgentApiKey('test-new-key')],
        ['clear', () => clearAgentApiKey()],
    ] as const)('keeps the active route when the user chooses to %s a key before projects resolve', async (action, changeKey) => {
        if (action === 'clear') setAgentApiKey('test-active-key');
        const app = open('/tasks?selected=42');
        await act(async () => { app.identity.resolve(local); });
        await waitFor(() => expect(app.reads).toHaveBeenCalledWith('/projects/page'));
        await act(async () => { changeKey(); });
        await act(async () => { app.projects.resolve([]); app.iterations.resolve([]); });

        await waitFor(() => expect(app.projectState()).toBe('success'));
        await waitFor(() => expect(useScopeStore.getState()).toMatchObject({ project: 'all', iteration: 'backlog' }));
        expect(hasAgentApiKey()).toBe(action === 'save');
        expect(app.router.state.location).toMatchObject({ pathname: '/tasks', search: expect.stringContaining('selected=42') });
        expect(app.landings).not.toHaveBeenCalled();
    });

    it.each([
        ['/tasks?project=12&iteration=34&selected=42', false],
        ['/', true],
    ] as const)('keeps %s in a populated workspace after cleanup', async (entry, completed) => {
        restoreRememberedAccess();
        const app = open(entry);
        await act(async () => { app.identity.resolve({ ...local, profile: { id: 8, display_name: 'Current profile' } }); });
        await waitFor(() => expect(app.reads).toHaveBeenCalledWith('/projects/page'));
        const project = { id: 12, name: 'Launch', sort_order: 1 };
        const iteration = { id: 34, project_id: 12, start_date: '2026-01-01', end_date: '2026-01-14' };
        await act(async () => { app.projects.resolve([project]); app.iterations.resolve([iteration]); });

        await waitFor(() => expect(app.projectState()).toBe('success'));
        if (completed) {
            expect(await screen.findByText('Overview')).toBeVisible();
            expect(screen.queryByTestId('get-started-panel')).not.toBeInTheDocument();
        } else {
            expect(screen.getByTestId('where').textContent).toBe(entry);
        }
        expect(app.landings).not.toHaveBeenCalled();
    });
});

// A workspace with no project: the first-run guard would send a fresh visit to Overview.
describe('confirming a trusted-local browser in a workspace with no project', () => {
    beforeEach(() => {
        sessionStorage.clear();
        confirmed = false;
        setSessionIntegrity(null, false);
        api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
            if (config.url === '/auth/me') return respond(config, 200, confirmed ? { ...local, admin: true, local_admin_confirmed: true, csrf_token: 'fresh' } : local);
            if (config.url === '/auth/local-admin/confirm') { confirmed = true; return respond(config, 200, { local_admin_confirmed: true, elevated_until: null, csrf_token: 'fresh' }); }
            if (config.url === '/projects/page') return respond(config, 200, { items: [], has_more: false, next_after_id: null, upper_id: 0 });
            if (config.url === '/scheduling-rules') return respond(config, 200, {});
            return respond(config, 500);
        };
    });
    afterEach(() => { api.defaults.adapter = originalAdapter; setSessionIntegrity(null, false); });

    it('stays on Team Connect, query string included, after the server confirms the code', async () => {
        const { user } = renderWithProviders(<IdentityProvider>
            <FirstRunLanding />
            <Where />
            <Routes><Route path="/team" element={<TeamPage />} /><Route path="/" element={<p>Overview</p>} /></Routes>
        </IdentityProvider>, { initialEntries: ['/'] });
        // Reached from inside the app, as the operator does; a first visit would be sent to Overview.
        await user.click(await screen.findByRole('link', { name: 'Open Connect' }));
        expect(screen.getByTestId('where')).toHaveTextContent('/team?tab=connect');
        await user.click(await screen.findByRole('button', { name: 'Unlock admin view' }));
        await user.type(await screen.findByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        await screen.findByText('Admin view is on.');
        await act(async () => { await new Promise(resolve => setTimeout(resolve, 150)); });
        expect(screen.getByTestId('where')).toHaveTextContent('/team?tab=connect');
        expect(screen.queryByText('Overview')).not.toBeInTheDocument();
    });
});
