import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { renderWithProviders } from '../test/renderWithProviders';
import ProjectReleaseDetailPage from './ProjectReleaseDetailPage';
import { memberIdentity } from '../test/identityFixtures';
import { changeAppLanguage } from '../i18n/i18n';

const services = vi.hoisted(() => ({ project: { getById: vi.fn(), getAll: vi.fn() }, release: { getById: vi.fn(), update: vi.fn(), checkMove: vi.fn(), move: vi.fn(), archive: vi.fn() } }));
vi.mock('../services/projectService', () => ({ projectService: services.project }));
vi.mock('../services/releaseService', () => ({ releaseService: services.release }));
vi.mock('../components/releases/ReleaseForm', () => ({ ReleaseForm: () => <p>Release editor fields</p> }));
vi.mock('../components/tasks/WorkMetricsLine', () => ({ WorkMetricsLine: () => null }));
const renderPage = (path = '/projects/1/releases/2') => renderWithProviders(<Routes><Route path="/projects/:projectId/releases/:releaseId" element={<ProjectReleaseDetailPage />} /><Route path="/projects/:projectId" element={<p>Project destination</p>} /></Routes>, { initialEntries: [path] });
beforeEach(() => {
    vi.resetAllMocks();
    services.project.getById.mockResolvedValue({ id: 1, name: 'Atlas' });
    services.release.getById.mockResolvedValue({ id: 2, project_id: 1, name: 'Launch', description: 'Release notes', status: 'planned', target_date: null, version: null, environment: null, shipped_at: null, updated_at: null, tasks: [] });
});
afterEach(async () => { await changeAppLanguage('en'); });

const task = (id: number, status: string, displayed_state?: string) => ({ id, title: `Task ${id}`, status, displayed_state });
const setTasks = (tasks: ReturnType<typeof task>[]) => {
    services.release.getById.mockResolvedValue({ id: 2, project_id: 1, name: 'Launch', status: 'planned', tasks });
};

it.each([
    ['closed', [task(1, 'closed'), task(2, 'closed')]],
    ['resolved', [task(1, 'resolved')]],
    ['canceled', [task(1, 'active', 'canceled')]],
    ['superseded', [task(1, 'planned', 'superseded')]],
    ['empty', []],
])('uses a neutral shipping confirmation for %s tasks', async (_label, tasks) => {
    setTasks(tasks);
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Mark shipped' }));
    const dialog = screen.getByRole('dialog', { name: 'Ship Launch?' });
    expect(within(dialog).getByText('Shipping records the release as shipped now and adds a release entry to each linked task’s history.')).toBeVisible();
    expect(within(dialog).queryByText(/needs? resolution/)).not.toBeInTheDocument();
    expect(within(dialog).getByRole('button', { name: 'Mark shipped' })).toHaveClass('btn-primary');
});

it('shows only unresolved tasks and can confirm shipping', async () => {
    const tasks = [task(1, 'closed', 'active'), task(2, 'postponed'), task(3, 'active', 'canceled'), task(4, 'closed')];
    setTasks(tasks);
    services.release.update.mockResolvedValue({ id: 2, project_id: 1, name: 'Launch', status: 'shipped', tasks });
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Mark shipped' }));
    const dialog = screen.getByRole('dialog', { name: 'Ship Launch?' });
    expect(within(dialog).getByText('2 linked tasks still need resolution.')).toBeVisible();
    expect(within(dialog).getByRole('button', { name: 'Mark shipped' })).toHaveClass('warning');
    await user.click(within(dialog).getByText('View unresolved tasks'));
    expect(within(dialog).getByText('Task 1 (Task #1)')).toBeVisible();
    expect(within(dialog).getByText('Task 2 (Task #2)')).toBeVisible();
    expect(within(dialog).queryByText(/Task 3/)).not.toBeInTheDocument();
    await user.click(within(dialog).getByRole('button', { name: 'Mark shipped' }));
    await waitFor(() => expect(services.release.update).toHaveBeenCalledWith(2, { status: 'shipped', shipped_at: expect.any(String) }));
});

it.each([
    ['en', 1, '1 linked task still needs resolution.'],
    ['en', 2, '2 linked tasks still need resolution.'],
    ['ru', 1, '1 связанная задача ещё требует решения.'],
    ['ru', 2, '2 связанные задачи ещё требуют решения.'],
    ['ru', 5, '5 связанных задач ещё требуют решения.'],
])('renders the %s warning for %i tasks', async (language, count, message) => {
    await changeAppLanguage(language);
    setTasks(Array.from({ length: count }, (_, index) => task(index + 1, 'active')));
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: language === 'ru' ? 'Отметить выпущенным' : 'Mark shipped' }));
    expect(within(screen.getByRole('dialog')).getByText(message)).toBeVisible();
});

it('renders the neutral confirmation in Russian', async () => {
    await changeAppLanguage('ru');
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Отметить выпущенным' }));
    expect(within(screen.getByRole('dialog')).getByText('Релиз будет отмечен выпущенным сейчас, а в историю каждой связанной задачи добавится запись о релизе.')).toBeVisible();
});
it('frames the release with a fixed purpose and description in the body', async () => {
    renderPage();
    const header = await screen.findByTestId('page-header');
    expect(within(header).getByRole('heading', { name: 'Launch' })).toBeVisible();
    expect(within(header).getByText('Review the release and its linked tasks.')).toBeVisible();
    expect(within(header).queryByText('Release notes')).not.toBeInTheDocument();
    expect(screen.getByText('Release notes')).toBeVisible();
    expect(header.querySelectorAll('.btn-primary')).toHaveLength(1);
});
it('frames a missing release with one way back', async () => {
    services.release.getById.mockResolvedValue(null);
    const { user } = renderPage();
    const header = await screen.findByTestId('page-header');
    expect(within(header).getByRole('heading', { name: 'Release not found' })).toBeVisible();
    expect(within(header).getByText('Return to find a release.')).toBeVisible();
    expect(within(header).getAllByRole('button')).toHaveLength(1);
    await user.click(within(header).getByRole('button', { name: 'Back to project' }));
    expect(screen.getByText('Project destination')).toBeVisible();
});
it('opens the release editor in a slide-over drawer from either edit action', async () => {
    const { user } = renderPage();
    const header = await screen.findByTestId('page-header');
    for (const button of [within(header).getByRole('button', { name: 'Edit' }), screen.getByRole('button', { name: 'Edit linked tasks' })]) {
        await user.click(button);
        const dialog = screen.getByRole('dialog', { name: 'Edit release' });
        expect(dialog.tagName).toBe('ASIDE');
        expect(dialog).toHaveClass('wc-slide-over');
        expect(within(dialog).getByText('Release editor fields')).toBeVisible();
        await user.click(within(dialog).getByRole('button', { name: 'Close' }));
    }
});

it('frames a release 404 returned by the API', async () => {
    services.release.getById.mockRejectedValue({ response: { status: 404, data: { code: 'not_found', message: 'Release with id 2 not found', details: [] } } });
    renderPage();
    const header = await screen.findByTestId('page-header');
    expect(within(header).getByRole('heading', { name: 'Release not found' })).toBeVisible();
    expect(within(header).getAllByRole('button')).toHaveLength(1);
    expect(within(header).getByRole('button', { name: 'Back to project' })).toBeVisible();
});

it('frames a project 404 on the release page', async () => {
    services.project.getById.mockRejectedValue({ response: { status: 404, data: { code: 'not_found', message: 'Project with id 1 not found', details: [] } } });
    renderPage();
    const header = await screen.findByTestId('page-header');
    expect(within(header).getByRole('heading', { name: 'Release not found' })).toBeVisible();
    expect(within(header).getAllByRole('button')).toHaveLength(1);
    expect(within(header).getByRole('button', { name: 'Back to Projects' })).toBeVisible();
});

it.each(['project', 'release'] as const)('offers retry for a %s load failure', async resource => {
    services[resource].getById.mockRejectedValueOnce({ response: { status: 500, data: { code: 'error', message: 'Server unavailable', details: [] } } });
    const { user } = renderPage();
    expect(await screen.findByText('Server unavailable')).toBeVisible();
    await user.click(screen.getByRole('button', { name: 'Retry' }));
    expect(await screen.findByRole('heading', { name: 'Launch' })).toBeVisible();
});

const recorded = (id: number, environment: string, deployed_at: string, extra: Record<string, unknown> = {}) => ({
    id, release_id: 2, project_id: 1, deployment_key: String(id).repeat(64), environment,
    source_revision: String(id).repeat(40), deployed_at, downtime_seconds: null, recovery_point_reference: null,
    acceptance_decision: 'accepted', receipt_digest: 'f'.repeat(64), recorded_via: 'rest', created_at: deployed_at, ...extra,
});

it('shows the deployment history grouped by environment, newest first', async () => {
    services.release.getById.mockResolvedValue({
        id: 2, project_id: 1, name: 'Launch', status: 'shipped', tasks: [],
        deployments: [
            recorded(3, 'production', '2026-11-26T09:30:00Z', { downtime_seconds: 38, recovery_point_reference: 'pitr:2026-11-26T09:00:00Z' }),
            recorded(1, 'staging', '2026-11-24T08:00:00Z'),
            recorded(2, 'staging', '2026-11-25T10:00:00Z', { acceptance_decision: 'blocked', receipt_digest: 'a'.repeat(64) }),
        ],
    });
    renderPage();
    const heading = await screen.findByRole('heading', { name: 'Deployments' });
    const card = within(heading.closest('.card') as HTMLElement);
    expect(card.getByText('3 deployments')).toBeVisible();
    const groups = card.getAllByRole('region');
    expect(groups.map(group => group.getAttribute('aria-label'))).toEqual(['production', 'staging']);
    const production = within(groups[0]);
    expect(production.getByText('Accepted')).toBeVisible();
    expect(production.getByText('38 s')).toBeVisible();
    expect(production.getByText('pitr:2026-11-26T09:00:00Z')).toBeVisible();
    expect(production.getByText('333333333333')).toHaveAttribute('title', '3'.repeat(40));
    const stagingTimes = within(groups[1]).getAllByRole('listitem').map(item => item.querySelector('time')?.getAttribute('datetime'));
    expect(stagingTimes).toEqual(['2026-11-25T10:00:00Z', '2026-11-24T08:00:00Z']);
    expect(within(groups[1]).getByText('Blocked')).toBeVisible();
    expect(within(groups[1]).getByText('aaaaaaaaaaaa')).toHaveAttribute('title', 'a'.repeat(64));
});

it('says when a release has no recorded deployments', async () => {
    renderPage();
    expect(await screen.findByText('No deployments recorded for this release.')).toBeVisible();
    expect(screen.getByText('0 deployments')).toBeVisible();
});

const launch = { id: 2, project_id: 1, name: 'Launch', status: 'building', version: '3.2.0', tasks: [task(5, 'active'), task(6, 'planned')], task_ids: [5, 6] };

it('moves the release after the person deliberately unlinks tasks from another project', async () => {
    services.release.getById.mockResolvedValue(launch);
    services.project.getAll.mockResolvedValue([{ id: 1, name: 'Atlas' }, { id: 3, name: 'Harbor' }]);
    const blocked = { release_id: 2, source_project_id: 1, target_project_id: 3, can_move: false, authorized: true,
        refusals: [{ code: 'release_move_incompatible_links', message: '1 linked task(s) belong to a project other than project 3.' }],
        incompatible_tasks: [{ id: 5, title: 'Task 5', project_id: 1 }], conflicting_release_ids: [] };
    services.release.checkMove.mockImplementation((_id: number, request: { unlink_task_ids?: number[] }) => Promise.resolve(
        request.unlink_task_ids?.includes(5) ? { ...blocked, can_move: true, refusals: [], incompatible_tasks: [] } : blocked));
    const moved = { ...launch, project_id: 3, tasks: [task(6, 'planned')], task_ids: [6],
        history: [{ id: 1, kind: 'moved', from_project_id: 1, to_project_id: 3, reason: 'Belongs with harbor', details: {}, created_at: '2026-12-02T10:00:00Z' }] };
    services.release.move.mockImplementation(async () => { services.release.getById.mockResolvedValue(moved); return moved; });
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Move to another project' }));
    const drawer = await screen.findByRole('dialog', { name: 'Move release' });
    const submit = within(drawer).getByRole('button', { name: 'Move release' });
    expect(submit).toBeDisabled();
    expect(within(drawer).getByText('Choose the destination project.')).toBeVisible();
    await user.selectOptions(await within(drawer).findByLabelText('Destination project'), '3');
    const unlink = await within(drawer).findByRole('checkbox', { name: /Task 5/ });
    expect(await within(drawer).findByText('Resolve what blocks the move first.')).toBeVisible();
    expect(submit).toBeDisabled();
    await user.click(unlink);
    expect(await within(drawer).findByText('Nothing blocks this move.')).toBeVisible();
    // The ticked task stays listed so the choice can be undone.
    await waitFor(() => expect(within(drawer).getByRole('checkbox', { name: /Task 5/ })).toBeChecked());
    await waitFor(() => expect(submit).toBeEnabled());
    await user.type(within(drawer).getByLabelText('Reason (optional)'), 'Belongs with harbor');
    await user.click(submit);
    await waitFor(() => expect(services.release.move).toHaveBeenCalledWith(2, {
        target_project_id: 3, expected_project_id: 1, unlink_task_ids: [5], reason: 'Belongs with harbor' }));
    expect(await screen.findByText('Moved from Atlas to Harbor')).toBeVisible();
    // The project of the moved release loads in an effect after the history shows.
    await waitFor(() => expect(services.project.getById).toHaveBeenCalledWith(3));
});

it('shows a version conflict as the server words it and keeps the move disabled', async () => {
    services.release.getById.mockResolvedValue(launch);
    services.project.getAll.mockResolvedValue([{ id: 1, name: 'Atlas' }, { id: 3, name: 'Harbor' }]);
    services.release.checkMove.mockResolvedValue({ release_id: 2, source_project_id: 1, target_project_id: 3, can_move: false, authorized: true,
        refusals: [{ code: 'release_version_conflict', message: 'Project 3 already has an eligible release with version 3.2.0.' }],
        incompatible_tasks: [], conflicting_release_ids: [9] });
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Move to another project' }));
    const drawer = screen.getByRole('dialog', { name: 'Move release' });
    await user.selectOptions(await within(drawer).findByLabelText('Destination project'), '3');
    expect(await within(drawer).findByText('Project 3 already has an eligible release with version 3.2.0.')).toBeVisible();
    expect(within(drawer).getByRole('button', { name: 'Move release' })).toBeDisabled();
    expect(services.release.move).not.toHaveBeenCalled();
});

it('archives a duplicate with its reason and the release that supersedes it', async () => {
    services.release.getById.mockResolvedValue(launch);
    const archived = { ...launch, archived_at: '2026-12-02T10:00:00Z',
        archive_reason: 'Recreated in the harbor project', superseded_by_release_id: 9, is_eligible: false,
        history: [{ id: 2, kind: 'archived', from_project_id: 1, to_project_id: 1, reason: 'Recreated in the harbor project',
            details: { superseded_by_release_id: 9, superseded_by_project_id: 3 }, created_at: '2026-12-02T10:00:00Z' }] };
    services.release.archive.mockImplementation(async () => { services.release.getById.mockResolvedValue(archived); return archived; });
    services.project.getAll.mockResolvedValue([{ id: 1, name: 'Atlas' }]);
    const { user } = renderPage();
    await user.click(await screen.findByRole('button', { name: 'Archive release' }));
    const drawer = screen.getByRole('dialog', { name: 'Archive release' });
    const submit = within(drawer).getByRole('button', { name: 'Archive release' });
    expect(submit).toBeDisabled();
    await user.type(within(drawer).getByLabelText('Why is it archived?'), 'Recreated in the harbor project');
    await user.type(within(drawer).getByLabelText('Superseded by release ID (optional)'), '9');
    await user.click(submit);
    await waitFor(() => expect(services.release.archive).toHaveBeenCalledWith(2, {
        reason: 'Recreated in the harbor project', superseded_by_release_id: 9 }));
    const banner = await screen.findByTestId('release-archived-banner');
    expect(within(banner).getByText(/Automation never selects this release/)).toBeVisible();
    expect(within(banner).getByRole('link', { name: 'Superseded by release #9' })).toHaveAttribute('href', '/projects/3/releases/9');
    expect(screen.getByRole('button', { name: 'Move to another project' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: 'Archive release' })).not.toBeInTheDocument();
    expect(await screen.findByText('Archived in Atlas')).toBeVisible();
});

it('opens a moved release under the project it now belongs to', async () => {
    services.release.getById.mockResolvedValue({ ...launch, project_id: 3 });
    renderPage('/projects/1/releases/2');
    await waitFor(() => expect(services.project.getById).toHaveBeenCalledWith(3));
});

it.each([['observe', true], ['full', false]] as const)('in a session with %s access, shipping, editing, moving and archiving are off with the reason: %s', async (access, off) => {
    const { user } = renderWithProviders(<Routes><Route path="/projects/:projectId/releases/:releaseId" element={<ProjectReleaseDetailPage />} /></Routes>,
        { initialEntries: ['/projects/1/releases/2'], identity: memberIdentity({ access }) });
    const ship = await screen.findByRole('button', { name: 'Mark shipped' });
    const buttons = [ship, ...['Edit', 'Edit linked tasks', 'Move to another project', 'Archive release'].map(name => screen.getByRole('button', { name }))];
    for (const button of buttons) {
        if (off) {
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription('This session is read-only.');
        } else {
            expect(button).toBeEnabled();
        }
    }
    if (off) {
        await user.click(ship);
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(screen.getByText('This session is read-only.', { selector: 'p' })).toBeVisible();
    } else {
        expect(screen.queryByText('This session is read-only.')).not.toBeInTheDocument();
    }
});
