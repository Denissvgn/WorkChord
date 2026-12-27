import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { useLocation } from 'react-router-dom';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskReadView } from './TaskReadView';
import { memberIdentity } from '../../test/identityFixtures';

const service = vi.hoisted(() => ({ writeBrief: vi.fn(), actions: vi.fn(), command: vi.fn(), briefHistory: vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }), progressHistory: vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }), reviews: vi.fn().mockResolvedValue([]) }));
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../services/projectService', () => ({ projectService: { getById: vi.fn().mockResolvedValue({ id: 1, effective_team_id: 3 }) } }));
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: {
        ...original.operatingTeamService,
        list: vi.fn().mockResolvedValue([{ id: 3, name: 'Holiday team' }]),
        roster: vi.fn().mockResolvedValue({ items: [], required: true, roster_complete: true, roster_reason: null, next_offset: null }),
    } };
});
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: () => <p>Work panel</p> }));
vi.mock('./DeliveryDependencies', () => ({ DeliveryDependencies: () => null }));
vi.mock('./GitHubReconciliationPanel', () => ({ GitHubReconciliationPanel: () => <p>Reconciliation panel</p> }));
vi.mock('./TaskDiscussion', () => ({ TaskDiscussion: () => <p>Discussion</p> }));
vi.mock('./TimeEntriesPanel', () => ({ TimeEntriesPanel: () => null }));
vi.mock('./TaskTimelinePanel', () => ({ TaskTimelinePanel: () => <p>History</p> }));

const task = {
    id: 312, title: 'Import holidays from a CSV file', status: 'active', version: 4, priority: 2, effort_days: 3,
    assignee: { id: 7, name: 'Sam Ortiz' }, owner: { id: 3, name: 'Priya Nair' }, end_date: '2026-11-21', start_date: '2026-11-17',
    project_id: 1, iteration_id: 2, dependencies: [298], children: [], tags: [], is_overdue: false, is_delayed: false,
    is_composite: false, is_optional: false, is_deferred: false, sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, effort_hours: null,
    brief: { ...emptyTaskBrief(), goal: 'Load a year of holidays from a CSV file.', scope: 'One CSV with date and name columns.',
        acceptance_criteria: [
            { id: 'preview', revision: 1, text: 'A valid file shows a preview.', verification: '' },
            { id: 'errors', revision: 1, text: 'An invalid row names its line.', verification: '' },
        ] },
    progress: { criteria: [{ criterion_id: 'preview', criterion_revision: 1, state: 'completed', evidence: 'Screenshot' }], artifacts: [], brief_revision: 1, artifact_revision: 0 },
} as unknown as Task;

const Location = () => <p data-testid="location">{useLocation().search}</p>;

const renderView = (overrides: Partial<Parameters<typeof TaskReadView>[0]> = {}) => renderWithProviders(<>
    <TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} {...overrides} />
    <Location />
</>, { initialEntries: ['/tasks?task=312'] });

const actionsAllowing = (...allowed: string[]) => ({ task_id: 312, version: 4, claim_generation: 0, running_run_ids: [], live_assignment_ids: [],
    actions: ['start_manual', 'resolve_manual', 'review'].map(action => ({ action, allowed: allowed.includes(action), blockers: [] })) });

beforeEach(() => {
    vi.clearAllMocks();
    service.actions.mockResolvedValue(actionsAllowing('resolve_manual'));
});

describe('read-first task view', () => {
    it('reads the brief without any input and links to the evidence', () => {
        renderView();
        expect(screen.getByText('Load a year of holidays from a CSV file.')).toBeInTheDocument();
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Work & review · 1 of 2 criteria' })).toBeInTheDocument();
        expect(screen.getByText('Sam Ortiz')).toBeInTheDocument();
    });

    it.each([
        { language: 'en', effort: '0.5d', hours: '2.5 h left' },
        { language: 'ru', effort: '0,5 д.', hours: 'Осталось 2,5 ч.' },
    ])('writes a half day and retained hours in $language', async ({ language, effort, hours }) => {
        await changeAppLanguage(language);
        try {
            const view = renderView({ task: { ...task, effort_days: 0.5, retained_work: { run_id: 17, kind: 'local_commit', estimate_state: 'current',
                reviewed_by: 3, reviewed_at: '2026-10-28T15:15:00Z', remaining_hours: 2.5 } } });
            expect(screen.getByText(i18n.t('taskView.effort'), { selector: 'dt' }).nextElementSibling?.textContent?.replace(/\s/g, ' ')).toBe(effort);
            expect(screen.getByText(hours, { exact: false })).toBeInTheDocument();
            view.unmount();
            renderView({ task: { ...task, effort_days: null } });
            expect(screen.getByText(i18n.t('taskView.effort'), { selector: 'dt' }).nextElementSibling).toHaveTextContent(i18n.t('domain.unknownEstimate'));
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('writes an excluded estimate with a decimal comma in Russian', async () => {
        await changeAppLanguage('ru');
        try {
            renderView({ task: { ...task, retained_work: { run_id: 17, kind: 'draft', estimate_state: 'review_required',
                review_reason: 'basis_changed', previous_hours: 4 / 3, reviewed_by: 3, reviewed_at: '2026-10-28T15:15:00Z' } } });
            expect(screen.getByText('Прежняя оценка 1,33 ч исключена из плана.')).toBeInTheDocument();
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('identifies who reviewed the remaining effort and when', () => {
        renderView({ task: { ...task, retained_work: { run_id: 17, kind: 'local_commit', estimate_state: 'current',
            reviewed_by: 3, reviewed_at: '2026-10-28T15:15:00Z', remaining_hours: 2.5 } } });
        expect(screen.getByText(/2.5 h left/)).toBeInTheDocument();
        expect(screen.getByText(/Reviewed by PM #3 on .*2026/)).toBeInTheDocument();
        expect(screen.queryByText(/Previous estimate/)).not.toBeInTheDocument();
    });

    it.each([
        ['basis_changed', 'The work or its evidence changed.'],
        ['missing_evidence', 'The earlier estimate lacks evidence.'],
    ] as const)('shows a historical estimate separately when %s', (review_reason, copy) => {
        renderView({ task: { ...task, retained_work: { run_id: 17, kind: 'draft', estimate_state: 'review_required',
            review_reason, previous_hours: 2.5, reviewed_by: 3, reviewed_at: '2026-10-28T15:15:00Z' } } });
        expect(screen.getByText('Previous estimate of 2.5 h is excluded from planning.')).toBeInTheDocument();
        expect(screen.getByText(copy, { exact: false })).toHaveTextContent('The PM needs to');
        expect(screen.queryByText(/2.5 h left/)).not.toBeInTheDocument();
    });

    it('keeps never reviewed work distinct from a stale estimate', () => {
        renderView({ task: { ...task, retained_work: { run_id: 17, kind: 'unclassified', estimate_state: 'never_reviewed' } } });
        expect(screen.getByText(/check the saved work and estimate what remains/)).toBeInTheDocument();
        expect(screen.queryByText(/Previous estimate/)).not.toBeInTheDocument();
    });

    it('keeps the part in the URL', async () => {
        const { user } = renderView();
        await user.click(screen.getByRole('button', { name: 'Work & review · 1 of 2 criteria' }));
        expect(screen.getByText('Work panel')).toBeInTheDocument();
        expect(screen.getByText('Reconciliation panel')).toBeInTheDocument();
        expect(screen.getByTestId('location')).toHaveTextContent('task=312&part=work');
        await user.click(screen.getByRole('button', { name: 'Activity' }));
        expect(screen.getByText('Discussion')).toBeInTheDocument();
    });

    it('edits only the brief, pauses the status change, and saves with the task version', async () => {
        const onTaskUpdated = vi.fn();
        service.writeBrief.mockResolvedValue({ ...task, version: 5 });
        const { user } = renderView({ onTaskUpdated });
        await user.click(screen.getByRole('button', { name: 'Edit brief' }));
        expect(screen.getByText('Save or discard your edits to change status.')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Submit for review' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Save brief' }));
        await waitFor(() => expect(service.writeBrief).toHaveBeenCalledWith(312, 4, expect.objectContaining({ goal: 'Load a year of holidays from a CSV file.' })));
        await waitFor(() => expect(onTaskUpdated).toHaveBeenCalledWith(expect.objectContaining({ version: 5 })));
    });
});

describe.each([
    { language: 'en', acceptedLabel: 'Work & review · Accepted', partialCount: 'Work & review · 1 of 2 criteria',
        emptyCount: 'Work & review · 0 of 2 criteria', met: 'Met', gap: 'Accepted without per-criterion evidence',
        implemented: 'Implemented', pending: 'Pending' },
    { language: 'ru', acceptedLabel: 'Работа и проверка · Принято', partialCount: 'Работа и проверка · 1 из 2 критериев',
        emptyCount: 'Работа и проверка · 0 из 2 критериев', met: 'Выполнен', gap: 'Принято без доказательств по критерию',
        implemented: 'Реализовано', pending: 'Не начато' },
])('work summary and criterion rows in $language', ({ language, acceptedLabel, partialCount, emptyCount, met, gap, implemented, pending }) => {
    const accepted: Task = { ...task, status: 'closed', accepted_at: '2026-11-22T10:00:00Z', is_accepted: true };
    const secondResult = { criterion_id: 'errors', criterion_revision: 1, state: 'completed', evidence: 'Test names line 4' } as const;
    const approval: NonNullable<Task['merge_approval']> = {
        id: 8, task_id: task.id, approver_kind: 'person', state: 'pending', stale_reasons: [], close_ready: false,
        reviewed_task_version: task.version, brief_revision: 1, artifact_revision: 0, hold_reason: 'open', created_at: '2026-11-22T09:00:00Z',
    };
    const awaitingMerge: Task = { ...task, status: 'resolved', accepted_at: null, is_accepted: false, accepted_awaiting_merge: true, merge_approval: approval };
    const criteriaRows = () => within(screen.getByRole('heading', { name: i18n.t('taskView.acceptanceCriteria') }).parentElement!.parentElement!)
        .queryAllByRole('listitem');

    beforeEach(() => changeAppLanguage(language));

    it('shows acceptance and the evidence gap when only one criterion has progress', () => {
        renderView({ task: accepted });
        expect(screen.getByRole('button', { name: acceptedLabel })).toBeVisible();
        expect(screen.queryByRole('button', { name: partialCount })).not.toBeInTheDocument();
        const rows = criteriaRows();
        expect(rows).toHaveLength(2);
        expect(within(rows[0]).getByText(met)).toBeVisible();
        expect(rows[0]).toHaveTextContent('Screenshot');
        expect(within(rows[1]).getByText(gap)).toBeVisible();
        expect(within(rows[1]).queryByText(met)).not.toBeInTheDocument();
    });

    it('shows acceptance and both evidence rows when fully documented', () => {
        renderView({ task: { ...accepted, progress: { ...task.progress!, criteria: [...task.progress!.criteria, secondResult] } } });
        expect(screen.getByRole('button', { name: acceptedLabel })).toBeVisible();
        const rows = criteriaRows();
        expect(rows).toHaveLength(2);
        expect(within(rows[0]).getByText(met)).toBeVisible();
        expect(rows[0]).toHaveTextContent('Screenshot');
        expect(within(rows[1]).getByText(met)).toBeVisible();
        expect(rows[1]).toHaveTextContent(secondResult.evidence);
    });

    it('shows acceptance and a gap for evidence from an older criterion revision', () => {
        const [preview, errors] = task.brief!.acceptance_criteria;
        renderView({ task: {
            ...accepted,
            brief: { ...task.brief!, acceptance_criteria: [preview, { ...errors, revision: 2 }] },
            progress: { ...task.progress!, criteria: [...task.progress!.criteria, secondResult] },
        } });
        expect(screen.getByRole('button', { name: acceptedLabel })).toBeVisible();
        const [, row] = criteriaRows();
        expect(within(row).getByText(gap)).toBeVisible();
        expect(row).not.toHaveTextContent(secondResult.evidence);
    });

    it('shows acceptance for a task with no criteria', () => {
        renderView({ task: { ...accepted, brief: { ...task.brief!, acceptance_criteria: [] }, progress: null } });
        expect(screen.getByRole('button', { name: acceptedLabel })).toBeVisible();
        expect(criteriaRows()).toHaveLength(0);
    });

    it('shows zero completed criteria for reopened work with cleared progress', () => {
        renderView({ task: { ...accepted, status: 'active', accepted_at: null, is_accepted: false, progress: null } });
        expect(screen.getByRole('button', { name: emptyCount })).toBeVisible();
        expect(screen.queryByRole('button', { name: acceptedLabel })).not.toBeInTheDocument();
        const rows = criteriaRows();
        expect(rows).toHaveLength(2);
        for (const row of rows) expect(within(row).getByText(pending)).toBeVisible();
    });

    it.each<[string, Task]>([
        ['a stale approval', { ...awaitingMerge, accepted_awaiting_merge: false,
            merge_approval: { ...approval, state: 'stale', stale_reasons: ['submission_changed'] } }],
        ['unknown acceptance', { ...task, status: 'closed', accepted_at: null, is_accepted: false, acceptance_unknown: true }],
        ['approval awaiting merge', awaitingMerge],
    ])('shows recorded progress for %s', (_state, shown) => {
        renderView({ task: shown });
        expect(screen.getByRole('button', { name: partialCount })).toBeVisible();
        expect(screen.queryByRole('button', { name: acceptedLabel })).not.toBeInTheDocument();
        const rows = criteriaRows();
        expect(rows).toHaveLength(2);
        expect(within(rows[0]).getByText(implemented)).toBeVisible();
        expect(within(rows[1]).getByText(pending)).toBeVisible();
        expect(within(rows[1]).queryByText(gap)).not.toBeInTheDocument();
    });
});

describe('header status change', () => {
    const planned = { ...task, status: 'planned' } as Task;

    it('starts a planned task in one click when no reason is required', async () => {
        const onTaskUpdated = vi.fn();
        service.actions.mockResolvedValue(actionsAllowing('start_manual'));
        service.command.mockResolvedValue({ ...planned, status: 'active', version: 5 });
        const { user } = renderView({ task: planned, onTaskUpdated });
        const start = screen.getByRole('button', { name: 'Start work' });
        await waitFor(() => expect(start).toBeEnabled());
        await user.click(start);
        await waitFor(() => expect(onTaskUpdated).toHaveBeenCalledWith(expect.objectContaining({ status: 'active', version: 5 })));
        expect(service.command).toHaveBeenCalledTimes(1);
        expect(service.command).toHaveBeenCalledWith(312, expect.objectContaining({ action: 'start_manual', expected_version: 4, reason: 'Started from the task view.' }));
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
        expect(screen.queryByText('Save or discard your edits to change status.')).not.toBeInTheDocument();
        expect(screen.getByTestId('location')).toHaveTextContent('task=312');
        expect(screen.getByTestId('location')).not.toHaveTextContent('part=work');
    });

    it('asks for one inline reason only when the server requires one', async () => {
        const onTaskUpdated = vi.fn();
        service.actions.mockResolvedValue(actionsAllowing('start_manual'));
        service.command
            .mockRejectedValueOnce({ response: { status: 422, data: { detail: [{ type: 'value_error', loc: ['body', 'reason'], msg: 'A reason is required' }] } } })
            .mockResolvedValueOnce({ ...planned, status: 'active', version: 5 });
        const { user } = renderView({ task: planned, onTaskUpdated });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Start work' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Start work' }));
        const reason = await screen.findByRole('textbox', { name: /Reason for the action or review/ });
        expect(screen.getByText('This change needs a reason. Add one, then confirm.')).toBeInTheDocument();
        expect(screen.queryByText('Save or discard your edits to change status.')).not.toBeInTheDocument();
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        await user.type(reason, 'The customer asked us to begin');
        const confirm = screen.getAllByRole('button', { name: 'Start work' }).find(button => button.getAttribute('type') === 'submit')!;
        await user.click(confirm);
        await waitFor(() => expect(onTaskUpdated).toHaveBeenCalledWith(expect.objectContaining({ status: 'active' })));
        expect(service.command).toHaveBeenCalledTimes(2);
        expect(service.command.mock.lastCall?.[1]).toEqual(expect.objectContaining({ action: 'start_manual', reason: 'The customer asked us to begin' }));
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    });

    it('shows a refusal that is not about the reason inline, without a reason field', async () => {
        service.actions.mockResolvedValue(actionsAllowing('start_manual'));
        service.command.mockRejectedValue({ response: { status: 409, data: { detail: { message: 'Another editor changed this task' } } } });
        const { user } = renderView({ task: planned });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Start work' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Start work' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Another editor changed this task');
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    });

    it('submits for review in one click when the task has criteria', async () => {
        const onTaskUpdated = vi.fn();
        service.command.mockResolvedValue({ ...task, status: 'resolved', version: 5 });
        const { user } = renderView({ onTaskUpdated });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Submit for review' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Submit for review' }));
        await waitFor(() => expect(onTaskUpdated).toHaveBeenCalledWith(expect.objectContaining({ status: 'resolved' })));
        expect(service.command).toHaveBeenCalledWith(312, expect.objectContaining({ action: 'resolve_manual', reason: 'Submitted for review from the task view.' }));
    });

    it('opens Work & review instead of submitting a task without criteria', async () => {
        const noCriteria = { ...task, brief: { ...task.brief!, acceptance_criteria: [] } } as Task;
        const { user } = renderView({ task: noCriteria });
        await waitFor(() => expect(screen.getByRole('button', { name: 'Submit for review' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Submit for review' }));
        expect(screen.getByTestId('location')).toHaveTextContent('task=312&part=work');
        expect(service.command).not.toHaveBeenCalled();
    });

    it('opens Review without claiming unsaved edits', async () => {
        const resolved = { ...task, status: 'resolved' } as Task;
        const onDirty = vi.fn();
        const { user } = renderView({ task: resolved, onDirty });
        await user.click(screen.getByRole('button', { name: 'Review' }));
        expect(screen.getByText('Work panel')).toBeInTheDocument();
        expect(screen.getByTestId('location')).toHaveTextContent('task=312&part=work');
        expect(screen.queryByText('Save or discard your edits to change status.')).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Review' })).toBeEnabled();
        expect(onDirty).not.toHaveBeenCalledWith(true);
        expect(service.command).not.toHaveBeenCalled();
    });
});

describe('task view for stopped work', () => {
    it.each([
        ['postponed', 'postponed', 'Postponed'], ['canceled', 'active', 'Canceled'], ['superseded', 'planned', 'Superseded'],
    ] as const)('shows %s as its own state and offers no work to start or submit', (state, stored, label) => {
        renderView({ task: { ...task, status: stored, displayed_state: state, successor_task_id: state === 'superseded' ? 77 : null } as Task });
        expect(screen.getByText(label, { selector: '[data-task-state]' })).toBeVisible();
        expect(screen.queryByRole('button', { name: /Start work|Submit for review|Review work/ })).not.toBeInTheDocument();
    });

    it('links a superseded task to its successor and keeps the keyboard path', async () => {
        const { user } = renderView({ task: { ...task, status: 'planned', displayed_state: 'superseded', successor_task_id: 77, successor_kind: 'supersession' } as Task });
        const link = screen.getByRole('button', { name: 'Superseded by #77' });
        link.focus();
        await user.keyboard('{Enter}');
        expect(screen.getByTestId('location')).toHaveTextContent('task=77');
    });
});

describe('read-first task view in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const renderAs = (access: 'observe' | 'full', onEditAll = vi.fn()) => renderWithProviders(
        <TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={onEditAll} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} />,
        { initialEntries: ['/tasks?task=312'], identity: memberIdentity({ access }) });

    it('reads the whole brief but turns off every action that would change the task, saying why', async () => {
        const onEditAll = vi.fn();
        const { user } = renderAs('observe', onEditAll);
        expect(screen.getByText('Load a year of holidays from a CSV file.')).toBeInTheDocument();
        for (const name of ['Submit for review', 'Edit brief', 'Edit planning', 'Edit all fields']) {
            const button = screen.getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription(READ_ONLY);
        }
        expect(screen.getByRole('combobox', { name: 'Reassign to' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Edit all fields' }));
        await user.click(screen.getByRole('button', { name: 'Edit brief' }));
        expect(onEditAll).not.toHaveBeenCalled();
        expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
        // Reading the other parts stays open.
        await user.click(screen.getByRole('button', { name: 'Work & review · 1 of 2 criteria' }));
        expect(screen.getByText('Work panel')).toBeInTheDocument();
    });

    it('leaves the same actions open in an editable session', async () => {
        renderAs('full');
        await waitFor(() => expect(screen.getByRole('button', { name: 'Submit for review' })).toBeEnabled());
        for (const name of ['Edit brief', 'Edit planning', 'Edit all fields']) {
            expect(screen.getByRole('button', { name })).toBeEnabled();
        }
        await waitFor(() => expect(screen.getByRole('combobox', { name: 'Reassign to' })).toBeEnabled());
        expect(screen.queryByRole('button', { name: 'Choose by capability' })).not.toBeInTheDocument();
        expect(screen.queryByText(READ_ONLY)).toBeNull();
    });
});
