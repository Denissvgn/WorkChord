import { useEffect, useState } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskReadView } from './TaskReadView';

const service = vi.hoisted(() => ({ actions: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: service }));
vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('./GitHubReconciliationPanel', () => ({ GitHubReconciliationPanel: () => null }));
vi.mock('./TaskTimelinePanel', () => ({ TaskTimelinePanel: () => null }));
// Each stand-in holds an unsaved draft like its real section and reports it through onDirty in the same way.
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: ({ onDirty }: { onDirty: (dirty: boolean) => void }) => <FakeDraft label="Progress note" onDirty={onDirty} /> }));
vi.mock('./DeliveryDependencies', () => ({ DeliveryDependencies: ({ onDirty }: { onDirty: (dirty: boolean) => void }) => <FakeDraft label="Prerequisite branch" onDirty={onDirty} /> }));
vi.mock('./TimeEntriesPanel', () => ({ TimeEntriesPanel: ({ onDirty }: { onDirty: (dirty: boolean) => void }) => <FakeDraft label="Time entry" onDirty={onDirty} /> }));
vi.mock('./TaskDiscussion', () => ({ TaskDiscussion: ({ onDirty }: { onDirty: (dirty: boolean) => void }) => <FakeDraft label="Comment" onDirty={onDirty} /> }));

const FakeDraft = ({ label, onDirty }: { label: string; onDirty: (dirty: boolean) => void }) => {
    const [value, setValue] = useState('');
    useEffect(() => { onDirty(value.length > 0); }, [value, onDirty]);
    useEffect(() => () => onDirty(false), [onDirty]);
    return (
        <div>
            <label>{label}<input value={value} onChange={event => setValue(event.target.value)} /></label>
            <button type="button" onClick={() => setValue('')}>{`Clear ${label}`}</button>
        </div>
    );
};

const fixture = (id: number, title: string) => ({
    id, title, status: 'active', version: 4, priority: 2, effort_days: 3,
    assignee: { id: 7, name: 'Sam Ortiz' }, owner: null, end_date: '2026-11-21', start_date: '2026-11-17',
    project_id: 1, iteration_id: 2, dependencies: [], children: [], tags: [], is_overdue: false, is_delayed: false,
    is_composite: false, is_optional: false, is_deferred: false, sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, effort_hours: null,
    brief: { ...emptyTaskBrief(), goal: `Goal of ${title}`, acceptance_criteria: [] },
    progress: { criteria: [], artifacts: [], brief_revision: 1, artifact_revision: 0 },
}) as unknown as Task;

const task = fixture(312, 'Import holidays');
const other = fixture(313, 'Export holidays');

const view = (current: Task, onDirty: (dirty: boolean) => void) => (
    <TaskReadView task={current} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={onDirty} onPending={vi.fn()} onReload={vi.fn()} />
);
const renderAt = (current: Task, onDirty = vi.fn()) => renderWithProviders(view(current, onDirty), {
    initialEntries: [`/tasks?task=${current.id}&part=work`],
});
// The drawer's close guard warns when the last value the view reported is true.
const drawerDirty = (onDirty: ReturnType<typeof vi.fn>) => onDirty.mock.lastCall?.[0];

beforeEach(() => {
    vi.clearAllMocks();
    service.actions.mockResolvedValue({ task_id: 312, version: 4, claim_generation: 0, running_run_ids: [], live_assignment_ids: [], actions: [] });
});

describe('task read view drafts across sections', () => {
    it('warns for an unsaved prerequisite branch when a later section is clean', async () => {
        const onDirty = vi.fn();
        const { user } = renderAt(task, onDirty);
        await user.type(screen.getByLabelText('Prerequisite branch'), 'feature/holidays');
        expect(screen.getByLabelText('Time entry')).toHaveValue('');
        expect(drawerDirty(onDirty)).toBe(true);
    });

    it('warns for an unsaved progress note when later sections are clean', async () => {
        const onDirty = vi.fn();
        const { user } = renderAt(task, onDirty);
        await user.type(screen.getByLabelText('Progress note'), 'Halfway through the import');
        expect(screen.getByLabelText('Time entry')).toHaveValue('');
        expect(drawerDirty(onDirty)).toBe(true);
    });

    it('keeps the warning while another draft remains and clears it with the last one', async () => {
        const onDirty = vi.fn();
        const { user } = renderAt(task, onDirty);
        await user.type(screen.getByLabelText('Progress note'), 'Progress');
        await user.type(screen.getByLabelText('Prerequisite branch'), 'feature/holidays');
        expect(drawerDirty(onDirty)).toBe(true);
        await user.click(screen.getByRole('button', { name: 'Clear Progress note' }));
        expect(drawerDirty(onDirty)).toBe(true);
        await user.click(screen.getByRole('button', { name: 'Clear Prerequisite branch' }));
        expect(drawerDirty(onDirty)).toBe(false);
    });

    it('does not leak a draft from one task into the other task record', async () => {
        const onDirty = vi.fn();
        const { user, rerender } = renderAt(task, onDirty);
        await user.type(screen.getByLabelText('Prerequisite branch'), 'feature/holidays');
        expect(drawerDirty(onDirty)).toBe(true);
        rerender(view(other, onDirty));
        expect(drawerDirty(onDirty)).toBe(false);
        await user.type(screen.getByLabelText('Time entry'), 'Only on the second task');
        expect(drawerDirty(onDirty)).toBe(true);
        rerender(view(task, onDirty));
        expect(drawerDirty(onDirty)).toBe(false);
    });
});
