import { useEffect } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { useQuery } from '@tanstack/react-query';
import { useLocation, useNavigate } from 'react-router-dom';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { projectService } from '../../services/projectService';
import type { Project } from '../../types/project';
import { useScopeStore } from '../scope/scopeStore';
import { FirstRunLanding } from './FirstRunLanding';

const projects = vi.hoisted(() => ({ list: [] as { id: number; name: string }[] }));
vi.mock('../../services/projectService', () => ({ projectService: { getAll: vi.fn(async () => [...projects.list]) } }));

const LocationProbe = () => {
    const location = useLocation();
    return <output data-testid="location">{`${location.pathname}${location.search}`}</output>;
};

/**
 * A page that writes the remembered scope into its own address in place, from the render that
 * learned the workspace answer, so with the path it was rendered at; the scope sync and the Tasks
 * page do the same when their data arrives in the same moment as the project list.
 */
const ScopeRewrite = () => {
    const { pathname, search } = useLocation();
    const navigate = useNavigate();
    const { project, iteration } = useScopeStore();
    const answered = useQuery({ queryKey: ['projects'], queryFn: () => projectService.getAll(), staleTime: 60000 }).isSuccess;
    useEffect(() => {
        if (!answered || pathname === '/' || search.includes('project=') || project === null) return;
        navigate({ pathname, search: `?project=${project}&iteration=${iteration ?? 'backlog'}` }, { replace: true });
    }, [answered, iteration, navigate, pathname, project, search]);
    return null;
};

const openAt = (entry: string) => renderWithProviders(
    <><FirstRunLanding /><ScopeRewrite /><LocationProbe /></>,
    { initialEntries: [entry] },
);

describe('the first-run landing and a remembered scope', () => {
    beforeEach(() => {
        localStorage.clear();
        projects.list = [];
        useScopeStore.setState({ project: 12, iteration: 34 });
    });

    it.each(['/tasks', '/plan'])('still opens Overview from %s when a page rewrites its address in place right after the redirect', async (entry) => {
        openAt(entry);

        await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/'));
        // The project and iteration this browser remembered exist nowhere in an empty workspace.
        expect(useScopeStore.getState()).toMatchObject({ project: null, iteration: null });
    });

    it('keeps the page and the remembered scope when the workspace has projects', async () => {
        projects.list = [{ id: 12, name: 'Launch' }];
        openAt('/tasks');

        await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/tasks?project=12&iteration=34'));
        expect(useScopeStore.getState()).toMatchObject({ project: 12, iteration: 34 });
    });

    it('keeps the requested page while a cached empty project list is rechecked', async () => {
        const queryClient = createTestQueryClient();
        queryClient.setQueryData(['projects'], [], { updatedAt: 1 });
        let finish!: () => void;
        vi.mocked(projectService.getAll).mockImplementationOnce(async () => {
            await new Promise<void>(resolve => { finish = resolve; });
            return projects.list as Project[];
        });
        renderWithProviders(<><FirstRunLanding /><LocationProbe /></>, { initialEntries: ['/tasks'], queryClient });

        await waitFor(() => expect(finish).toBeDefined());
        expect(screen.getByTestId('location').textContent).toBe('/tasks');
        projects.list = [{ id: 12, name: 'Launch' }];
        await act(async () => { finish(); });
        await waitFor(() => expect(queryClient.getQueryState(['projects'])?.fetchStatus).toBe('idle'));
        expect(screen.getByTestId('location').textContent).toBe('/tasks');
    });

    it('leaves a later move away from Overview alone', async () => {
        const Away = () => {
            const navigate = useNavigate();
            const { pathname } = useLocation();
            useEffect(() => { if (pathname === '/') navigate('/team'); }, [navigate, pathname]);
            return null;
        };
        renderWithProviders(<><FirstRunLanding /><Away /><LocationProbe /></>, { initialEntries: ['/tasks'] });

        await waitFor(() => expect(screen.getByTestId('location').textContent).toBe('/team'));
    });
});
