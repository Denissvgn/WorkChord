import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { MutationSuccessFeedback } from '../../features/MutationSuccessFeedback';
import { IdentityContext } from '../../features/identity/identityContext';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import type { Task } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskWorkPanel } from './TaskWorkPanel';

const service = vi.hoisted(() => ({ actions: vi.fn(), progress: vi.fn(), command: vi.fn(), review: vi.fn(), getDetail: vi.fn(), recordAcceptance: vi.fn(), approvals: vi.fn().mockResolvedValue({ task_id: 42, approval_gate: false, approvals: [], waiting_on: [], advisory: true }), briefHistory: vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }), progressHistory: vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }), reviews: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]) } }));

const closed = {
    id: 42, iteration_id: null, project_id: 2, title: 'Closed work', priority: 5, effort_days: null, effort_hours: null,
    status: 'closed', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 7, children: [], dependencies: [],
    brief_revision: 2, artifact_revision: 1, assignee: { id: 7, name: 'Sam' }, is_accepted: false, acceptance_unknown: true,
    brief: { ...emptyTaskBrief(), acceptance_criteria: [{ id: 'criterion', revision: 1, text: 'Inspect the result', verification: '' }] },
} as Task;

const identity = (overrides: Partial<WorkspaceIdentity>): WorkspaceIdentity => ({ mode: 'managed', authenticated: true, configured: true,
    principal: { id: 9, kind: 'human', display_name: 'Olga' }, profile: null, workspace_role: 'member', projects: { 2: 'reviewer' }, csrf_token: 'x', access: 'full', ...overrides });

const renderPanel = (who: WorkspaceIdentity, task: Task = closed, onUpdated = vi.fn()) => ({ onUpdated, ...renderWithProviders(
    <IdentityContext.Provider value={{ identity: who, refresh: vi.fn(), signOut: vi.fn() }}>
        <MutationSuccessFeedback />
        <TaskWorkPanel task={task} disabled={false} draftKey={null} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={onUpdated} onReload={vi.fn()} />
    </IdentityContext.Provider>) });

describe('recording the acceptance of closed work', () => {
    beforeEach(async () => {
        vi.clearAllMocks();
        await i18n.changeLanguage('en');
        service.actions.mockResolvedValue({ task_id: 42, version: 7, claim_generation: 0, running_run_ids: [], live_assignment_ids: [], actions: [] });
        service.getDetail.mockResolvedValue({ task: closed, reviewer_name: null });
        service.reviews.mockResolvedValue([]);
        service.recordAcceptance.mockResolvedValue({ ...closed, version: 8, is_accepted: true, acceptance_unknown: false });
    });

    it('lets a project reviewer record it with a reason and evidence', async () => {
        const { user, onUpdated } = renderPanel(identity({}));
        const button = await screen.findByRole('button', { name: 'Record acceptance' });
        expect(button).toBeDisabled();
        expect(button).toHaveAccessibleDescription('Add a reason. Add the evidence of the review.');
        await user.type(screen.getByRole('textbox', { name: /Reason for recording the acceptance/ }), 'Reviewed before the close');
        await user.type(screen.getByRole('textbox', { name: /Evidence of the review/ }), 'Second reviewer checked the merged head');
        expect(button).toBeEnabled();
        await user.click(button);
        await waitFor(() => expect(service.recordAcceptance).toHaveBeenCalledWith(42, { expected_version: 7, brief_revision: 2, artifact_revision: 1,
            verdict: 'accept', reason: 'Reviewed before the close', evidence: 'Second reviewer checked the merged head' }));
        await waitFor(() => expect(onUpdated).toHaveBeenCalled());
        expect(await screen.findByText('Recorded the acceptance of “Closed work”.')).toBeInTheDocument();
    });

    it('shows a refusal from the server', async () => {
        service.recordAcceptance.mockRejectedValue({ response: { status: 403, data: { detail: { message: 'Another reviewer must record this acceptance.' } } } });
        const { user } = renderPanel(identity({}));
        await user.type(await screen.findByRole('textbox', { name: /Reason for recording the acceptance/ }), 'Because');
        await user.type(screen.getByRole('textbox', { name: /Evidence of the review/ }), 'Checked');
        await user.click(screen.getByRole('button', { name: 'Record acceptance' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Another reviewer must record this acceptance.');
    });

    it('tells a person without review permission who can record it', async () => {
        renderPanel(identity({ projects: { 2: 'editor' } }));
        expect(await screen.findByText(/Only a reviewer or manager of this project/)).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Record acceptance' })).not.toBeInTheDocument();
    });

    it('is not offered when the acceptance is known or the work is open', async () => {
        const { rerender } = renderPanel(identity({}), { ...closed, is_accepted: true, acceptance_unknown: false });
        await screen.findByText('Work and review');
        expect(screen.queryByRole('heading', { name: 'Record acceptance' })).not.toBeInTheDocument();
        rerender(<IdentityContext.Provider value={{ identity: identity({}), refresh: vi.fn(), signOut: vi.fn() }}>
            <TaskWorkPanel task={{ ...closed, status: 'resolved', acceptance_unknown: false }} disabled={false} draftKey={null} onDirty={vi.fn()} onPending={vi.fn()} onUpdated={vi.fn()} onReload={vi.fn()} />
        </IdentityContext.Provider>);
        expect(screen.queryByRole('heading', { name: 'Record acceptance' })).not.toBeInTheDocument();
    });

    it('is offered in Russian', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        renderPanel(identity({}));
        expect(await screen.findByRole('heading', { name: 'Записать приёмку' })).toBeInTheDocument();
        expect(screen.getByRole('textbox', { name: /Доказательства проверки/ })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Записать приёмку' })).toBeDisabled();
    });
});
