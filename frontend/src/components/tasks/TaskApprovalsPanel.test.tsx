import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { formatDate } from '../../utils/formatDate';
import type { Task, TaskApprovalRecord, TaskApprovals } from '../../types/task';
import { TaskApprovalsPanel } from './TaskApprovalsPanel';

const service = vi.hoisted(() => ({ approvals: vi.fn(), recordApproval: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: service }));

const task = {
    id: 42, iteration_id: null, project_id: 2, title: 'Design the export screen', priority: 5, effort_days: null, effort_hours: null,
    status: 'resolved', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, version: 5, children: [], dependencies: [],
    brief_revision: 2, artifact_revision: 3,
} as Task;

const approval = (overrides: Partial<TaskApprovalRecord> = {}): TaskApprovalRecord => ({
    id: 7, task_id: 42, approver_name: 'Olga', approved_on: '2026-12-08', task_version: 5, brief_revision: 2, artifact_revision: 3,
    note: 'The export layout as drawn', reason: 'The owner approved it in chat', recorded_by_kind: 'pm_agent',
    recorded_by_name: 'Planning PM', created_at: '2026-12-08T10:00:00Z', current: true, ...overrides,
});

const read = (overrides: Partial<TaskApprovals> = {}): TaskApprovals => ({
    task_id: 42, approval_gate: true, approvals: [], waiting_on: [], advisory: true, ...overrides,
});

const renderPanel = (canRecord: boolean) => renderWithProviders(
    <TaskApprovalsPanel task={task} canRecord={canRecord} disabled={false} onPending={vi.fn()} />);

describe('owner approvals', () => {
    beforeEach(() => { vi.clearAllMocks(); });
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it.each(['en', 'ru'])('shows who approved, who recorded it on the owner\'s instruction and the start gate in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.approvals.mockResolvedValue(read({
            approvals: [approval(), approval({ id: 6, recorded_by_kind: 'person', recorded_by_name: 'Ivan', current: false, note: null })],
            waiting_on: [{ task_id: 9, title: 'Agree the data model' }],
        }));
        renderPanel(false);
        expect(await screen.findByText(i18n.t('domain.approvalsGate'))).toBeInTheDocument();
        const date = formatDate('2026-12-08', language);
        expect(screen.getAllByText(i18n.t('domain.approvalApprovedBy', { name: 'Olga', date }))).toHaveLength(2);
        expect(screen.getByText(i18n.t('domain.approvalRecordedBy_pm_agent', { name: 'Planning PM' }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalRecordedBy_person', { name: 'Ivan' }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalNote', { note: 'The export layout as drawn' }))).toBeInTheDocument();
        expect(screen.getAllByText(i18n.t('domain.approvalReason', { reason: 'The owner approved it in chat' }))).toHaveLength(2);
        expect(screen.getByText(i18n.t('domain.approvalEarlierRevision'))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalsWaitingOn'))).toBeInTheDocument();
        expect(screen.getByText('#9 · Agree the data model')).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.approvalsAdvisory'))).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: i18n.t('domain.approvalRecordOpen') })).not.toBeInTheDocument();
    });

    it('stays hidden with nothing to show for someone who cannot record', async () => {
        service.approvals.mockResolvedValue(read({ approval_gate: false }));
        renderPanel(false);
        await waitFor(() => expect(service.approvals).toHaveBeenCalledWith(42));
        await waitFor(() => expect(screen.queryByText(i18n.t('domain.approvalsHeading'))).not.toBeInTheDocument());
        expect(screen.queryByText(i18n.t('domain.approvalsNone'))).not.toBeInTheDocument();
    });

    it.each(['en', 'ru'])('records the owner\'s approval with the task\'s current revisions in %s', async language => {
        await ensureLanguageResources(language);
        await i18n.changeLanguage(language);
        service.approvals.mockResolvedValue(read({ approval_gate: false }));
        service.recordApproval.mockResolvedValue(approval());
        const { user } = renderPanel(true);
        expect(await screen.findByText(i18n.t('domain.approvalsNone'))).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: i18n.t('domain.approvalRecordOpen') }));
        const submit = screen.getByRole('button', { name: i18n.t('domain.approvalRecord') });
        expect(submit).toBeDisabled();
        expect(screen.getByText(`${i18n.t('domain.approvalNeedsApprover')} ${i18n.t('domain.approvalNeedsReason')}`)).toBeInTheDocument();
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalApprover') }), 'Olga');
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalNoteLabel') }), 'The export layout as drawn');
        await user.type(screen.getByRole('textbox', { name: i18n.t('domain.approvalReasonLabel') }), 'Решение владельца в чате');
        await user.click(submit);
        await waitFor(() => expect(service.recordApproval).toHaveBeenCalledWith(42, expect.objectContaining({
            approver_name: 'Olga', brief_revision: 2, artifact_revision: 3, note: 'The export layout as drawn',
            reason: 'Решение владельца в чате',
        })));
        await waitFor(() => expect(screen.getByRole('button', { name: i18n.t('domain.approvalRecordOpen') })).toBeInTheDocument());
    });
});
