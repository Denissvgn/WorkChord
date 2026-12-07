import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, type RenderOptions } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { createMemoryRouter, MemoryRouter, RouterProvider, type RouteObject } from 'react-router-dom';
import type { ReactElement, ReactNode } from 'react';
import { ToastProvider } from '../components/feedback/ToastProvider';
import { IdentityContext } from '../features/identity/identityContext';
import type { WorkspaceIdentity } from '../features/identity/identityService';
import { testAdminIdentity } from './adminSession';
import '../i18n/i18n';

export const createTestQueryClient = () => new QueryClient({
    defaultOptions: {
        queries: {
            retry: false,
        },
        mutations: {
            retry: false,
        },
    },
});

interface RenderWithProvidersOptions extends Omit<RenderOptions, 'wrapper'> {
    initialEntries?: string[];
    queryClient?: QueryClient;
    /** Render under this identity, as the identity provider supplies it (see identityFixtures). */
    identity?: WorkspaceIdentity | (() => WorkspaceIdentity);
    refreshIdentity?: () => void;
}

export const renderWithProviders = (
    ui: ReactElement,
    {
        initialEntries = ['/'],
        queryClient = createTestQueryClient(),
        identity = testAdminIdentity() ?? undefined,
        refreshIdentity = () => undefined,
        ...renderOptions
    }: RenderWithProvidersOptions = {},
) => {
    const Wrapper = ({ children }: { children: ReactNode }) => {
        // A function is read on every render, so a test can change who the session is and re-render.
        const resolved = typeof identity === 'function' ? identity() : identity;
        return (
            <QueryClientProvider client={queryClient}>
                <MemoryRouter initialEntries={initialEntries}>
                    <ToastProvider>
                        {resolved
                            ? <IdentityContext.Provider value={{ identity: resolved, refresh: refreshIdentity, signOut: async () => undefined }}>{children}</IdentityContext.Provider>
                            : children}
                    </ToastProvider>
                </MemoryRouter>
            </QueryClientProvider>
        );
    };

    return {
        queryClient,
        user: userEvent.setup(),
        ...render(ui, { wrapper: Wrapper, ...renderOptions }),
    };
};

interface RenderWithDataRouterOptions {
    initialEntries?: string[];
    queryClient?: QueryClient;
}

/**
 * Like renderWithProviders, but inside a data router (createMemoryRouter), the way the app runs.
 * Route blockers such as useBlocker only work there, so use this for unsaved-changes guards.
 * Pass the routes instead of a single element; `router` exposes navigate() and the current state.
 */
export const renderWithDataRouter = (
    routes: RouteObject[],
    {
        initialEntries = ['/'],
        queryClient = createTestQueryClient(),
    }: RenderWithDataRouterOptions = {},
) => {
    const router = createMemoryRouter(routes, { initialEntries });
    const view = render(
        <QueryClientProvider client={queryClient}>
            <ToastProvider>
                <RouterProvider router={router} />
            </ToastProvider>
        </QueryClientProvider>,
    );

    return {
        queryClient,
        router,
        user: userEvent.setup(),
        ...view,
    };
};
