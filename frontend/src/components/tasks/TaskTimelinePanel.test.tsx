import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import type { FormEvent } from 'react';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { githubReadsRefusal } from '../../test/githubReadsRefusal';
import { TaskTimelinePanel } from './TaskTimelinePanel';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { memberIdentity } from '../../test/identityFixtures';

const taskServiceMock = vi.hoisted(() => ({
    getTimelinePage: vi.fn(),
    getExternalLinks: vi.fn(),
    createGitHubExternalLink: vi.fn(),
    deleteExternalLink: vi.fn(),
    refreshGitHubExternalLink: vi.fn(),
}));
const access = vi.hoisted(() => ({ canEdit: true, features: [] }));
vi.mock('../../features/identity/useProjectEditAccess', () => ({ useProjectEditAccess: () => access }));

vi.mock('../../services/taskService', () => ({
    taskService: taskServiceMock,
}));

vi.mock('../requestSources/RequestSourceLinksPanel', () => ({
    RequestSourceLinksPanel: ({ readOnlyReason }: { readOnlyReason?: string | null }) => <div data-read-only-reason={readOnlyReason ?? ''}>Request sources</div>,
}));

const task: Task = {
    id: 42,
    iteration_id: 1,
    project_id: null,
    title: 'Resolve launch blocker',
    priority: 1,
    effort_days: 2,
    effort_hours: 16,
    status: 'active',
    is_overdue: false,
    is_delayed: false,
    is_composite: false,
    is_optional: false,
    is_deferred: false,
    tags: [],
    sort_order: 0,
    version: 1,
    request_count: 0,
    external_links: [],
    agent_readiness: {
        is_ready: false,
        blockers: [],
        warnings: [],
        criteria: [],
    },
    children: [],
    dependencies: [],
};

describe('TaskTimelinePanel', () => {
    beforeEach(() => {
        access.canEdit = true;
        taskServiceMock.getTimelinePage.mockReset();
        taskServiceMock.getTimelinePage.mockResolvedValue({ task_id: 42, items: [], has_more: false, next_cursor: null });
        taskServiceMock.getExternalLinks.mockReset();
        taskServiceMock.getExternalLinks.mockResolvedValue([]);
        taskServiceMock.createGitHubExternalLink.mockReset();
        taskServiceMock.createGitHubExternalLink.mockResolvedValue({});
        taskServiceMock.deleteExternalLink.mockReset();
        taskServiceMock.refreshGitHubExternalLink.mockReset();
    });

    it('names an agdash session link and says a loopback one opens on the observing computer', async () => {
        taskServiceMock.getExternalLinks.mockResolvedValue([{ id: 2, entity_type: 'task', entity_id: 42,
            provider: 'agdash', external_key: 'session-7', url: 'http://127.0.0.1:8730/sessions/7', title: 'Claude Code session',
            metadata_json: {}, is_legacy: false }]);
        renderWithProviders(<TaskTimelinePanel task={task} />);
        const link = await screen.findByRole('link', { name: /Claude Code session/ });
        expect(link).toHaveTextContent('Observed session');
        expect(link).toHaveAttribute('href', 'http://127.0.0.1:8730/sessions/7');
        expect(link.getAttribute('title')).toContain('Opens on the computer that observed this session.');
    });

    it('describes the estimate at review time and does not render private event fields', async () => {
        taskServiceMock.getTimelinePage.mockResolvedValue({
            task_id: task.id, has_more: false, next_cursor: null,
            items: [{ title: 'agent.retained_estimate', timestamp: '2026-11-02T13:40:00Z', actor_type: 'agent', actor_name: 'Planner',
                item_type: 'event', payload: { run_id: 10, remaining_hours: 2, basis_digest: 'opaque-value' } }],
        });
        renderWithProviders(<TaskTimelinePanel task={task} />);
        expect(await screen.findByText('Run #10 had 2 h remaining at the time of review.')).toBeInTheDocument();
        expect(screen.getByText('Planner')).toBeInTheDocument();
        expect(screen.queryByText(/opaque-value/)).not.toBeInTheDocument();
    });

    it('writes the hours of a retained estimate with a decimal comma in Russian', async () => {
        await changeAppLanguage('ru');
        try {
            taskServiceMock.getTimelinePage.mockResolvedValue({
                task_id: task.id, has_more: false, next_cursor: null,
                items: [{ title: 'agent.retained_estimate', timestamp: '2026-11-02T13:40:00Z', actor_type: 'agent', actor_name: 'Planner',
                    item_type: 'event', payload: { run_id: 10, remaining_hours: 1.5 } }],
            });
            renderWithProviders(<TaskTimelinePanel task={task} />);
            expect(await screen.findByText('При проверке запуска №10 оставалось 1,5 ч работы.')).toBeInTheDocument();
        } finally {
            await changeAppLanguage('en');
        }
    });

    it.each([
        ['en', 'Delivery times updated', ['Read from GitHub: 3 new records.', 'Reported: 1 entry.', '1 reported entry no longer counts.', 'Read from GitHub: no new records.']],
        ['ru', 'Обновлено время доставки', ['Прочитано на GitHub: 3 новые записи.', 'Сообщено: 1 запись.', '1 сообщённая запись больше не учитывается.', 'Прочитано на GitHub: новых записей нет.']],
    ] as const)('says where recorded delivery times came from in %s', async (language, label, sentences) => {
        const item = (payload: object) => ({ title: 'delivery.stages_recorded', timestamp: '2026-12-01T10:00:00Z', actor_type: 'agent',
            actor_name: 'Planner', item_type: 'task_event', payload });
        taskServiceMock.getTimelinePage.mockResolvedValue({ task_id: 42, has_more: false, next_cursor: null, items: [
            item({ origin: 'github', count: 3, voided: 0 }), item({ origin: 'reported', count: 1, voided: 0 }),
            item({ origin: 'reported', count: 0, voided: 1 }), item({ origin: 'github', count: 0, voided: 0 })] });
        await act(async () => { await changeAppLanguage(language); });
        try {
            renderWithProviders(<TaskTimelinePanel task={task} />);
            for (const sentence of sentences) expect(await screen.findByText(sentence)).toBeInTheDocument();
            expect(screen.getAllByText(label)).toHaveLength(4);
            expect(document.body).not.toHaveTextContent('delivery.stages_recorded');
        } finally {
            await act(async () => { await changeAppLanguage('en'); });
        }
    });

    it('explains a refresh that GitHub reads are not configured for, without reporting a failure', async () => {
        taskServiceMock.getExternalLinks.mockResolvedValue([{ id: 3, entity_type: 'task', entity_id: 42, provider: 'github',
            url: 'https://github.com/example/project/pull/3', title: 'Pull request', status: 'open',
            metadata_json: { github_type: 'pull_request' }, is_legacy: false }]);
        taskServiceMock.refreshGitHubExternalLink.mockRejectedValueOnce(githubReadsRefusal('not_configured'))
            .mockRejectedValueOnce(new Error('offline'));
        const { user } = renderWithProviders(<TaskTimelinePanel task={task} />);
        await user.click(await screen.findByRole('button', { name: /^Refresh/ }));
        expect(await screen.findByText('This server is not configured to read GitHub, so GitHub was not contacted.')).toBeInTheDocument();
        expect(screen.getByTestId('refusal-next-step')).toHaveTextContent('saves a GitHub token in Settings');
        expect(screen.queryByRole('alert')).toBeNull();
        // A real failure still reads as one.
        await user.click(screen.getByRole('button', { name: /^Refresh/ }));
        expect(await screen.findByRole('alert')).toBeInTheDocument();
        expect(screen.queryByText('This server is not configured to read GitHub, so GitHub was not contacted.')).toBeNull();
    });

    it('hides cached private links when a later read fails', async () => {
        taskServiceMock.getExternalLinks.mockResolvedValue([{ id: 1, entity_type: 'task', entity_id: 42,
            provider: 'github', url: 'https://github.com/example/private/pull/1', title: 'Private source link',
            metadata_json: {}, is_legacy: false }]);
        const { queryClient } = renderWithProviders(<TaskTimelinePanel task={task} />);
        await screen.findByText('Private source link');
        taskServiceMock.getExternalLinks.mockRejectedValue(new Error('Permission revoked'));
        await act(async () => { await queryClient.invalidateQueries({ queryKey: ['task-external-links', 42] }); });
        await waitFor(() => expect(screen.queryByText('Private source link')).toBeNull());
        expect(screen.getByRole('alert')).toBeVisible();
        expect(screen.queryByRole('button', { name: /Delete.*Private source link/ })).toBeNull();
    });

    it('links GitHub work by keyboard without nesting or submitting the task form', async () => {
        const normalized = 'https://github.com/example/project/pull/3';
        taskServiceMock.createGitHubExternalLink.mockImplementation(async () => {
            taskServiceMock.getExternalLinks.mockResolvedValue([{ id: 2, entity_type: 'task', entity_id: task.id,
                provider: 'github', external_key: 'example/project#3', url: normalized, title: 'Pull request',
                metadata_json: { github_type: 'pull_request' }, is_legacy: false }]);
        });
        const outerSubmit = vi.fn((event: FormEvent<HTMLFormElement>) => {
            event.preventDefault();
        });
        const { user, container } = renderWithProviders(
            <form aria-label="Task editor" onSubmit={outerSubmit}>
                <TaskTimelinePanel task={task} />
            </form>,
        );

        expect(container.querySelectorAll('form')).toHaveLength(1);

        await user.type(
            screen.getByRole('textbox'),
            `${normalized}/files{Enter}`,
        );

        await waitFor(() => expect(
            taskServiceMock.createGitHubExternalLink,
        ).toHaveBeenCalledWith(
            42,
            { url: `${normalized}/files` },
        ));
        expect(await screen.findByRole('link', { name: /Pull request/ })).toHaveAttribute('href', normalized);
        expect(outerSubmit).not.toHaveBeenCalled();
    });

    it('shows the pull request to a viewer without link mutation controls', async () => {
        access.canEdit = false;
        const url = 'https://github.com/example/project/pull/3';
        taskServiceMock.getExternalLinks.mockResolvedValue([{ id: 2, entity_type: 'task', entity_id: task.id,
            provider: 'github', url, title: 'Opened pull request', metadata_json: { github_type: 'pull_request' }, is_legacy: false }]);
        renderWithProviders(<TaskTimelinePanel task={task} />);

        expect(await screen.findByRole('link', { name: /Opened pull request/ })).toHaveAttribute('href', url);
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /Refresh.*pull request/i })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /Delete.*pull request/i })).not.toBeInTheDocument();
    });
});

describe('TaskTimelinePanel request sources in a read-only session', () => {
    beforeEach(() => {
        taskServiceMock.getTimelinePage.mockResolvedValue({ task_id: 42, items: [], has_more: false, next_cursor: null });
        taskServiceMock.getExternalLinks.mockResolvedValue([]);
    });

    it.each([['observe', 'This session is read-only.'], ['full', '']] as const)('hands the %s session reason to the request links: "%s"', async (sessionAccess, reason) => {
        renderWithProviders(<TaskTimelinePanel task={task} />, { identity: memberIdentity({ access: sessionAccess }) });
        expect(await screen.findByText('Request sources')).toHaveAttribute('data-read-only-reason', reason);
    });
});

describe('a failed read of a linked pull request in the timeline', () => {
    const link = (metadata: Record<string, unknown>) => ({ id: 3, entity_type: 'task', entity_id: 42, provider: 'github',
        external_key: 'acme/app#9', url: 'https://github.com/acme/app/pull/9', title: 'Add export', status: 'open', is_legacy: false,
        metadata_json: { github_type: 'pull_request', ...metadata } });

    beforeEach(async () => {
        access.canEdit = true;
        taskServiceMock.getTimelinePage.mockResolvedValue({ task_id: 42, items: [], has_more: false, next_cursor: null });
        taskServiceMock.refreshGitHubExternalLink.mockReset();
        await changeAppLanguage('ru');
    });
    afterEach(async () => { await changeAppLanguage('en'); });

    it.each([['timeout', 'GitHub не ответил вовремя.'], [null, 'Не удалось прочитать GitHub.']])(
        'says in the link title what happened, with the code %s, and advises nothing', async (code, said) => {
            taskServiceMock.getExternalLinks.mockResolvedValue([link({ status_refresh_error: 'GitHub request timed out',
                ...(code ? { status_refresh_error_code: code } : {}) })]);
            renderWithProviders(<TaskTimelinePanel task={task} />);
            const title = (await screen.findByRole('link', { name: /Add export/ })).getAttribute('title');
            expect(title).toContain(`Ошибка обновления: ${said}`);
            expect(title).not.toContain('GitHub request timed out');
            expect(title).not.toContain('Повторите');
        });

    it.each(['ru', 'en'] as const)('says in %s that a refused refresh failed, with the server\'s words kept', async language => {
        await changeAppLanguage(language);
        const said = 'GitHub pull request link changed during refresh';
        taskServiceMock.getExternalLinks.mockResolvedValue([link({})]);
        taskServiceMock.refreshGitHubExternalLink.mockRejectedValue({ response: { status: 400, data: { detail: said } } });
        const { user } = renderWithProviders(<TaskTimelinePanel task={task} />);
        await user.click(await screen.findByRole('button', { name: i18n.t('surfaces.taskTimeline.refreshNamedLink', { label: 'Add export' }) }));
        const alert = await screen.findByRole('alert');
        const details = alert.querySelector('details');
        if (language === 'ru') {
            expect(alert.querySelector('span')?.textContent).toBe(i18n.t('surfaces.taskTimeline.failedToRefreshGitHub'));
            expect(details).toHaveTextContent(said);
            expect(details).not.toHaveAttribute('open');
        } else {
            expect(alert.querySelector('span')?.textContent).toBe(said);
            expect(details).toBeNull();
        }
    });
});
