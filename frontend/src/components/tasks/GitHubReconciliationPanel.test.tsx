import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityContext } from '../../features/identity/identityContext';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import type { GitHubPullReconciliation, GitHubReconciliation } from '../../types/github';
import type { Task } from '../../types/task';
import { GitHubReconciliationPanel } from './GitHubReconciliationPanel';
import { useTaskViewSession } from './taskViewSession';
import { githubReadsRefusal } from '../../test/githubReadsRefusal';
import i18n, { changeAppLanguage } from '../../i18n/i18n';

const service = vi.hoisted(() => ({ getReconciliation: vi.fn(), catchUp: vi.fn() }));
const tasks = vi.hoisted(() => ({ getById: vi.fn() }));
vi.mock('../../services/githubService', () => ({ githubService: service }));
vi.mock('../../services/taskService', () => ({ taskService: tasks }));

const task = { id: 41, version: 3, project_id: 5, title: 'Add export' } as unknown as Task;

const pull = (overrides: Partial<GitHubPullReconciliation> = {}): GitHubPullReconciliation => ({
    link_id: 1, url: 'https://github.com/acme/app/pull/9', title: 'Add export', state: 'open',
    submitted_sha: 'aaaaaaa1111111', submissions: [], observed_head_sha: 'aaaaaaa1111111', target_branch: 'main',
    checks: { state: 'success', total: 4, sha: 'aaaaaaa1111111' }, merged: false, merge_commit_sha: null, merged_at: null, closed_at: null,
    observed_at: '2026-11-25T10:00:00Z', observation_source: 'catch_up', observation_error: null,
    review: { accepted: false, state: 'not_requested' }, differences: [], next_owner: 'reviewer', next_action: 'Review the submitted commit; the head matches it.',
    ...overrides,
});
const view = (...pulls: GitHubPullReconciliation[]): GitHubReconciliation => ({ task_id: 41, task_status: 'active', accepted: false, pull_requests: pulls });

const identity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => ({
    mode: 'managed', authenticated: true, configured: true, principal: { id: 1, kind: 'human', display_name: 'Pat' }, profile: null,
    workspace_role: 'member', projects: { '5': 'editor' }, csrf_token: null, ...overrides,
});
const onTaskUpdated = vi.fn();
const Harness = ({ value }: { value: WorkspaceIdentity }) => {
    const [session, onSession] = useTaskViewSession('draft');
    return <IdentityContext.Provider value={{ identity: value, refresh: vi.fn(), signOut: vi.fn() }}>
        <GitHubReconciliationPanel task={task} session={session} onSession={onSession} onTaskUpdated={onTaskUpdated} /></IdentityContext.Provider>;
};
const renderPanel = (value: WorkspaceIdentity = identity()) => renderWithProviders(<Harness value={value} />);

beforeEach(() => { vi.clearAllMocks(); tasks.getById.mockResolvedValue({ ...task, version: 4 }); });

describe('GitHub reconciliation panel', () => {
    it('says a pull request is unobserved and what to do next', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            state: 'unobserved', observed_head_sha: null, target_branch: null, checks: { state: null }, observed_at: null, observation_source: null,
            submitted_sha: null, differences: ['never_observed'], next_owner: 'pm', next_action: 'Run catch-up to read the pull request from GitHub.',
        })));
        renderPanel();
        expect(await screen.findByText('This pull request has not been read from GitHub yet.')).toBeInTheDocument();
        expect(screen.getByText('Never observed')).toBeInTheDocument();
        expect(screen.getByText('Unknown until GitHub is read')).toBeInTheDocument();
        expect(screen.getByText('Next: project manager.')).toBeInTheDocument();
        expect(screen.getByText('Run catch-up to read the pull request from GitHub.')).toBeInTheDocument();
    });

    it('flags a head that differs from the submitted commit', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            observed_head_sha: 'bbbbbbb2222222', differences: ['head_differs_from_submission', 'checks_not_observed_for_head'], checks: { state: 'not_observed' },
            next_owner: 'pm', next_action: 'The head differs from the submitted commit; have the worker submit the current head, then request review.',
        })));
        renderPanel();
        expect(await screen.findByText('Differs from the submitted commit')).toBeInTheDocument();
        expect(screen.getByText('aaaaaaa')).toBeInTheDocument();
        expect(screen.getByText('bbbbbbb')).toBeInTheDocument();
        expect(screen.getByText('The pull request head is not the submitted commit.')).toBeInTheDocument();
    });

    it('tells the checks as what the last read saw once a later read has failed', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            observation_error: 'GitHub returned 500', observation_error_code: 'server_error', differences: ['observation_failed'],
        })));
        renderPanel();
        expect(await screen.findByText(/^Last read .+: Passing/)).toBeInTheDocument();
    });

    it('gives the checks no time where the last observation read none', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            observation_source: 'webhook', observation_error: 'GitHub returned 500', observation_error_code: 'server_error',
            differences: ['observation_failed'],
        })));
        renderPanel();
        expect(await screen.findByText(/^From an earlier read: Passing/)).toBeInTheDocument();
        expect(screen.queryByText(/^Last read /)).toBeNull();
    });

    it('shows a merge with its branch and commit', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            state: 'merged', merged: true, merge_commit_sha: 'ccccccc3333333', merged_at: '2026-11-25T11:00:00Z', target_branch: 'release/1.9',
            next_owner: 'reviewer', next_action: 'Merged outside WorkChord; the independent verdict on the submitted commit is still required.',
        })));
        renderPanel();
        expect(await screen.findByText('release/1.9')).toBeInTheDocument();
        expect(screen.getByText(/^Merged Nov/)).toBeInTheDocument();
        expect(screen.getByText('ccccccc')).toBeInTheDocument();
    });

    it('says a merged pull request has no recorded base branch', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({ state: 'merged', merged: true, merged_at: null, target_branch: null, merge_commit_sha: null })));
        renderPanel();
        expect(await screen.findByText('Not recorded')).toBeInTheDocument();
        expect(screen.getByText(/at an unrecorded time/)).toBeInTheDocument();
    });

    it('shows a pull request closed without merging', async () => {
        service.getReconciliation.mockResolvedValue(view(pull({
            state: 'closed_unmerged', closed_at: '2026-11-25T12:00:00Z', differences: ['closed_without_merge'],
            next_owner: 'pm', next_action: 'Closed without merging; reopen the pull request or replace the task.',
        })));
        renderPanel();
        expect(await screen.findByText(/^Closed without merging /)).toBeInTheDocument();
        expect(screen.getByText('Closed, not merged')).toBeInTheDocument();
        expect(screen.getByText('Closed without merging; reopen the pull request or replace the task.')).toBeInTheDocument();
    });

    it('names review states and observation sources, and falls back to an unknown code', async () => {
        service.getReconciliation.mockResolvedValue(view(
            pull({ link_id: 1, review: { accepted: false, state: 'queued' }, observation_source: 'refresh' }),
            pull({ link_id: 2, review: { accepted: false, state: 'new_state' }, observation_source: 'other_source' })));
        renderPanel();
        expect(await screen.findByText('Review queued')).toBeInTheDocument();
        expect(screen.getByText(/Read from GitHub/)).toBeInTheDocument();
        expect(screen.getByText('new_state')).toBeInTheDocument();
        expect(screen.getByText(/other_source/)).toBeInTheDocument();
    });

    it('says when no pull request is linked', async () => {
        service.getReconciliation.mockResolvedValue(view());
        renderPanel();
        expect(await screen.findByText('No pull request is linked to this task.')).toBeInTheDocument();
    });

    it('offers a retry when the view cannot be loaded', async () => {
        service.getReconciliation.mockRejectedValueOnce(new Error('offline')).mockResolvedValue(view(pull()));
        const { user } = renderPanel();
        await user.click(await screen.findByRole('button', { name: /retry/i }));
        expect(await screen.findByText('Add export')).toBeInTheDocument();
    });

    describe('catch-up', () => {
        it('runs for people who can edit and shows the refreshed view', async () => {
            service.getReconciliation.mockResolvedValue(view(pull({ state: 'unobserved', differences: ['never_observed'], observed_at: null })));
            service.catchUp.mockResolvedValue(view(pull({ state: 'merged', merged: true, merged_at: '2026-11-25T11:00:00Z' })));
            const { user } = renderPanel();
            await user.click(await screen.findByRole('button', { name: 'Run catch-up' }));
            expect(service.catchUp).toHaveBeenCalledWith(41);
            expect(await screen.findByText('Catch-up finished. The view shows what GitHub reports now.')).toBeInTheDocument();
            expect(screen.queryByText('This pull request has not been read from GitHub yet.')).not.toBeInTheDocument();
        });

        it.each([
            ['en', 'Run catch-up', 'not_configured', 'This server is not configured to read GitHub, so GitHub was not contacted.', /saves a GitHub token in Settings.*If you are neither, ask one of them\./],
            ['en', 'Run catch-up', 'demo', 'This is a demo workspace, so GitHub was not contacted.', /never reads GitHub, and no setting changes that/],
            ['ru', 'Запустить догоняющее чтение', 'not_configured', 'Этот сервер не настроен на чтение GitHub, поэтому запрос к GitHub не отправлялся.', /сохраняет токен GitHub в разделе «Настройки → GitHub».*попросите владельца или оператора/],
            ['ru', 'Запустить догоняющее чтение', 'demo', 'Это демонстрационное рабочее пространство, поэтому запрос к GitHub не отправлялся.', /никогда не читает GitHub/],
        ] as const)('says in %s that GitHub was not contacted and keeps the saved status (%s, %s)', async (language, button, cause, headline, step) => {
            await changeAppLanguage(language);
            try {
                service.getReconciliation.mockResolvedValue(view(pull()));
                service.catchUp.mockRejectedValue(githubReadsRefusal(cause));
                const { user } = renderPanel();
                await user.click(await screen.findByRole('button', { name: button }));
                expect(await screen.findByText(headline)).toBeInTheDocument();
                expect(screen.getByTestId('refusal-next-step')).toHaveTextContent(step);
                // Neither an outage nor a failed check: no alert, and the last observation stays.
                expect(screen.queryByRole('alert')).toBeNull();
                expect(screen.getByRole('link', { name: 'Add export' })).toBeInTheDocument();
                expect(onTaskUpdated).not.toHaveBeenCalled();
            } finally { await changeAppLanguage('en'); }
        });

        it('hands the refreshed task to the page so its next versioned action is not stale', async () => {
            service.getReconciliation.mockResolvedValue(view(pull()));
            service.catchUp.mockResolvedValue(view(pull()));
            const { user } = renderPanel();
            await user.click(await screen.findByRole('button', { name: 'Run catch-up' }));
            await waitFor(() => expect(onTaskUpdated).toHaveBeenCalledWith({ ...task, version: 4 }));
            expect(tasks.getById).toHaveBeenCalledWith(41);
        });

        it('still finishes when the task refresh fails', async () => {
            service.getReconciliation.mockResolvedValue(view(pull()));
            service.catchUp.mockResolvedValue(view(pull()));
            tasks.getById.mockRejectedValue(new Error('offline'));
            const { user } = renderPanel();
            await user.click(await screen.findByRole('button', { name: 'Run catch-up' }));
            expect(await screen.findByText('Catch-up finished. The view shows what GitHub reports now.')).toBeInTheDocument();
            expect(onTaskUpdated).not.toHaveBeenCalled();
        });

        it('is disabled and busy while it runs', async () => {
            service.getReconciliation.mockResolvedValue(view(pull()));
            let finish: (value: GitHubReconciliation) => void = () => undefined;
            service.catchUp.mockReturnValue(new Promise<GitHubReconciliation>(resolve => { finish = resolve; }));
            const { user } = renderPanel();
            await user.click(await screen.findByRole('button', { name: 'Run catch-up' }));
            await waitFor(() => expect(screen.getByRole('button', { name: 'Run catch-up' })).toBeDisabled());
            finish(view(pull()));
            await waitFor(() => expect(screen.getByRole('button', { name: 'Run catch-up' })).toBeEnabled());
        });

        it('names a failure beside the action', async () => {
            service.getReconciliation.mockResolvedValue(view(pull()));
            service.catchUp.mockRejectedValue({ response: { status: 502, data: { detail: 'GitHub token missing' } } });
            const { user } = renderPanel();
            await user.click(await screen.findByRole('button', { name: 'Run catch-up' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('GitHub token missing');
        });

        it.each([
            ['a viewer', identity({ projects: { '5': 'viewer' }, workspace_role: null })],
            ['a paired reader', identity({ access: 'observe', workspace_role: 'owner' })],
        ])('is hidden for %s, who still sees the panel', async (_name, value) => {
            service.getReconciliation.mockResolvedValue(view(pull()));
            renderPanel(value);
            expect(await screen.findByText('Add export')).toBeInTheDocument();
            expect(screen.queryByRole('button', { name: 'Run catch-up' })).not.toBeInTheDocument();
        });
    });
});

const russian = async () => { await changeAppLanguage('ru'); };
const CODES = ['timeout', 'unreachable', 'rate_limited', 'unauthorized', 'forbidden', 'not_found', 'server_error', 'moved', 'rejected',
    'invalid_answer', 'failed'];
const NEXT_CODES = ['replaced', 'accepted', 'unobserved', 'read_failed', 'closed_unmerged', 'head_differs', 'draft', 'checks_unobserved',
    'checks_failing', 'merged', 'review_pending', 'assign_reviewer'];
const whatOf = (code: string) => i18n.t(`deliveryRefusals.githubError.${code}`);
const adviceOf = (code: string) => i18n.t(`deliveryRefusals.githubAdvice.${code}`);
const nextLine = () => screen.getByText(/^Дальше:|^Next:/).parentElement?.textContent ?? '';
const outsideDetails = () => {
    const copy = document.body.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(node => node.remove());
    return copy.textContent ?? '';
};
const detailsText = () => [...document.querySelectorAll('details')].map(node => node.textContent ?? '').join(' ');

describe('a read of GitHub that failed, and what to do about it', () => {
    beforeEach(async () => { vi.clearAllMocks(); tasks.getById.mockResolvedValue({ ...task, version: 4 }); await russian(); });
    afterEach(async () => { await changeAppLanguage('en'); });

    const showing = async (overrides: Partial<GitHubPullReconciliation>, extra: Partial<GitHubReconciliation> = {}) => {
        service.getReconciliation.mockResolvedValue({ ...view(pull(overrides)), ...extra });
        renderPanel();
        await screen.findByText('Add export');
    };
    const failed = (code: string | null, overrides: Partial<GitHubPullReconciliation> = {}) => ({ observation_error: 'raw-string',
        observation_error_code: code, next_action_code: 'read_failed', next_action: 'Server sentence.', ...overrides });

    it.each(CODES)('says what %s was, and what it needs under Next', async code => {
        await showing(failed(code));
        expect(screen.getByRole('status')).toHaveTextContent(whatOf(code));
        expect(screen.getByRole('status').textContent).toBe(whatOf(code));
        expect(nextLine()).toContain(adviceOf(code));
        expect(outsideDetails()).not.toContain('raw-string');
        expect(detailsText()).toContain(`${code}raw-string`);
    });

    it('reads the failures a person can act on apart from one another', () => {
        const said = ['unauthorized', 'not_found', 'timeout', 'server_error'].map(code => `${whatOf(code)} ${adviceOf(code)}`);
        expect(new Set(said).size).toBe(4);
        expect(whatOf('timeout')).toBe('GitHub не ответил вовремя.');
        expect(whatOf('unauthorized')).toBe('GitHub не принял токен сервера.');
    });

    it('reads an error stored before codes as a failed read', async () => {
        await showing(failed(null, { observation_error: 'GitHub returned 500' }));
        expect(screen.getByRole('status').textContent).toBe('Не удалось прочитать GitHub.');
        expect(nextLine()).toContain(adviceOf('failed'));
        expect(outsideDetails()).not.toContain('GitHub returned 500');
        expect(detailsText()).toContain('GitHub returned 500');
    });

    it('shows a pull request that was never read as never observed, and what the failed read needs', async () => {
        await showing(failed('unauthorized', { state: 'unobserved', observed_at: '2026-11-25T10:00:00Z', observation_source: null, next_action_code: 'unobserved' }));
        // The state badge says the same word, so the row is read by its label.
        expect(screen.getByText(i18n.t('teamwork.ghObserved')).nextElementSibling?.textContent).toBe(i18n.t('teamwork.ghNeverObserved'));
        expect(nextLine()).toContain(adviceOf('unauthorized'));
        expect(nextLine()).not.toContain(i18n.t('deliveryRefusals.nextActions.unobserved'));
    });

    it.each(['unobserved', 'read_failed'])('gives no advice to read where the server reads nothing: %s', async next => {
        await showing(failed('timeout', { state: next === 'unobserved' ? 'unobserved' : 'open', next_action_code: next, next_action_reads: 'off' }));
        expect(screen.getByRole('status').textContent).toBe(whatOf('timeout'));
        expect(nextLine()).toContain(i18n.t('deliveryRefusals.reads.off'));
        expect(outsideDetails()).not.toContain(adviceOf('timeout'));
    });

    it.each(NEXT_CODES)('says the next action %s in Russian', async code => {
        await showing({ next_action_code: code, next_action: 'Server sentence.' },
            { replacement: { role: 'original', original_task_id: 41, replacement_task_id: 77 } });
        const sentence = i18n.t(`deliveryRefusals.nextActions.${code}`, { id: 77 });
        expect(sentence).not.toContain('{{');
        expect(nextLine()).toContain(sentence);
        expect(outsideDetails()).not.toContain('Server sentence.');
    });

    it('names the reason instead of a read where the server reads nothing', async () => {
        await showing({ state: 'unobserved', next_action_code: 'unobserved', next_action: 'Server sentence.', next_action_reads: 'off' });
        expect(nextLine()).toContain('Этот сервер не читает GitHub.');
    });

    it.each(['ru', 'en'] as const)('has a safe sentence for a next action it does not know, in %s', async language => {
        await changeAppLanguage(language);
        await showing({ next_action_code: 'something_new', next_action: 'Server sentence.' });
        expect(nextLine()).toContain(language === 'ru' ? 'Для следующего шага на этой странице нет текста.' : 'Server sentence.');
        expect(outsideDetails().includes('Server sentence.')).toBe(language === 'en');
        expect(detailsText().includes('something_newServer sentence.')).toBe(language === 'ru');
    });

    const checksError = { state: 'unknown', total: null, sha: 'aaaaaaa1111111', error: 'raw-checks', error_code: 'forbidden' };

    it('says why the checks could not be read, and what to do', async () => {
        await showing({ checks: checksError });
        expect(screen.getByText(`${whatOf('forbidden')} ${adviceOf('forbidden')}`)).toBeInTheDocument();
        expect(outsideDetails()).not.toContain('raw-checks');
        expect(detailsText()).toContain('forbiddenraw-checks');
    });

    it.each([
        ['under a failed read', { next_action_code: 'read_failed', next_action_reads: 'off', observation_error: 'raw', observation_error_code: 'timeout' }],
        ['beside another next action', { next_action_code: 'assign_reviewer' }],
    ])('advises nothing about the checks where the server reads nothing, %s', async (_case, overrides) => {
        await showing({ ...overrides, checks: { ...checksError, error_reads: 'off' } });
        expect(screen.getByText(whatOf('forbidden'))).toBeInTheDocument();
        expect(outsideDetails()).not.toContain(adviceOf('forbidden'));
    });

    it.each([
        ['none', { state: 'none', total: 0 }, 'Проверок нет'],
        ['unknown', { state: 'unknown', total: null, error: 'raw', error_code: 'forbidden' }, 'Неизвестно'],
        ['something_new', { state: 'something_new', total: null }, 'Неизвестно'],
    ])('reads the checks state %s in Russian', async (state, checks, shown) => {
        await showing({ checks });
        const row = screen.getByText(i18n.t('teamwork.ghChecks')).nextElementSibling;
        expect(row?.textContent?.startsWith(shown)).toBe(true);
        expect(row?.textContent).not.toContain(i18n.t('teamwork.ghChecksTotal', { count: 0 }));
        expect(outsideDetails()).not.toContain(state);
    });

    const catchUp = async (answer: GitHubReconciliation) => {
        service.getReconciliation.mockResolvedValue(view(pull()));
        service.catchUp.mockResolvedValue(answer);
        const { user } = renderPanel();
        await user.click(await screen.findByRole('button', { name: i18n.t('teamwork.ghRunCatchUp') }));
    };

    it.each([
        ['the pull request', { observation_error: 'raw', observation_error_code: 'timeout' }],
        ['its checks', { checks: { state: 'unknown', error: 'raw', error_code: 'forbidden' } }],
    ])('does not say that the view is current after a read of %s failed', async (_case, overrides) => {
        await catchUp(view(pull(overrides)));
        expect(await screen.findByText('Догоняющее чтение завершено, но не всё удалось прочитать. Ниже указано, что не прочитано.')).toBeInTheDocument();
        expect(screen.queryByText(i18n.t('teamwork.ghCatchUpDone'))).not.toBeInTheDocument();
    });

    it('says that catch-up finished when every read succeeded', async () => {
        await catchUp(view(pull()));
        expect(await screen.findByText(i18n.t('teamwork.ghCatchUpDone'))).toBeInTheDocument();
        expect(screen.queryByText(i18n.t('deliveryRefusals.partial'))).not.toBeInTheDocument();
    });

    it.each(['ru', 'en'] as const)('says in %s that a refused catch-up failed, with the server\'s words kept', async language => {
        await changeAppLanguage(language);
        for (const [status, detail, said] of [
            [403, { code: 'permission_denied', message: 'Server sentence.' }, 'Server sentence.'],
            [422, [{ type: 'value_error', loc: ['body'], msg: 'Server sentence.' }], 'Server sentence.'],
        ] as const) {
            service.getReconciliation.mockResolvedValue(view(pull()));
            service.catchUp.mockRejectedValue({ response: { status, data: { detail } } });
            const { user, unmount } = renderPanel();
            await user.click(await screen.findByRole('button', { name: i18n.t('teamwork.ghRunCatchUp') }));
            expect(await screen.findByRole('alert')).toHaveTextContent(language === 'ru' ? i18n.t('teamwork.ghCatchUpFailed') : said);
            expect(outsideDetails().includes(said)).toBe(language === 'en');
            expect(detailsText().includes(said)).toBe(language === 'ru');
            unmount();
        }
    });
});
