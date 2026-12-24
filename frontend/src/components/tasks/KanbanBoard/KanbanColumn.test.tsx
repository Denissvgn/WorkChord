import { deliveryEvidence } from '../../../test/fixtures/deliveryEvidence';
import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import type { ReactNode } from 'react';
import type { Task } from '../../../types/task';
import { renderWithProviders } from '../../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../../i18n/i18n';
import { KanbanColumn } from './KanbanColumn';
import { KanbanCard } from './KanbanCard';
import { formatClaimUntil } from './claimTime';
import { memberIdentity } from '../../../test/identityFixtures';

vi.mock('@dnd-kit/core', () => ({ useDroppable: () => ({ setNodeRef: () => undefined, isOver: false }) }));
vi.mock('@dnd-kit/sortable', () => ({
    SortableContext: ({ children }: { children: ReactNode }) => <>{children}</>,
    verticalListSortingStrategy: {},
    useSortable: () => ({ attributes: {}, listeners: {}, setNodeRef: () => undefined, transform: null, transition: undefined, isDragging: false }),
}));

const task = (id: number, extra: Partial<Task> = {}) => ({
    id, iteration_id: 1, title: `Task ${id}`, priority: 5, effort_days: 1, effort_hours: 8, status: 'planned',
    tags: [], children: [], dependencies: [], version: 1, ...extra,
}) as unknown as Task;

const ready = (id: number) => task(id, { agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] } } as Partial<Task>);

describe('Board column', () => {
    it('shows twenty cards and then twenty more on request', async () => {
        const tasks = Array.from({ length: 45 }, (_, index) => task(index + 1));
        const { user } = renderWithProviders(<KanbanColumn id="active" title="Active" tasks={tasks} count={45} tone="blue" />);
        expect(screen.getAllByRole('button', { name: /^Open task/ })).toHaveLength(20);
        await user.click(screen.getByRole('button', { name: 'Show 20 more (25 left)' }));
        expect(screen.getAllByRole('button', { name: /^Open task/ })).toHaveLength(40);
        await user.click(screen.getByRole('button', { name: 'Show 5 more (5 left)' }));
        expect(screen.getAllByRole('button', { name: /^Open task/ })).toHaveLength(45);
        expect(screen.queryByRole('button', { name: /^Show/ })).not.toBeInTheDocument();
    });

    it('folds an empty column to a named drop strip', () => {
        renderWithProviders(<KanbanColumn id="closed" title="Closed" tasks={[]} count={0} tone="gray" />);
        expect(screen.getByRole('region', { name: 'Closed: no tasks. Drop a task here to move it.' })).toBeInTheDocument();
    });

    it('keeps the caption on folded columns so two with the same status stay apart', () => {
        renderWithProviders(<>
            <KanbanColumn id="planned-unassigned" title="Planned" caption="No assignee" tasks={[]} count={0} tone="gray" />
            <KanbanColumn id="planned-assigned" title="Planned" caption="Assigned" tasks={[]} count={0} tone="gray" />
        </>);
        expect(screen.getByRole('region', { name: 'Planned (No assignee): no tasks. Drop a task here to move it.' })).toHaveTextContent('Planned · No assignee');
        expect(screen.getByRole('region', { name: 'Planned (Assigned): no tasks. Drop a task here to move it.' })).toHaveTextContent('Planned · Assigned');
    });
});

describe('Board card', () => {
    it('shows the capacity assignee instead of the runtime claimant, the claim expiry, and says when effort is unknown', () => {
        renderWithProviders(<KanbanCard task={task(7, { effort_days: null, assignee: { id: 4, name: 'Builder' }, claimed_by: { display_name: 'Agent A' }, claim_expires_at: '2030-01-02T18:42:00Z' } as Partial<Task>)} />);
        expect(screen.getByText('Builder')).toBeInTheDocument();
        expect(screen.queryByText(/Claimed by Agent A/)).not.toBeInTheDocument();
        expect(screen.getByText(/^Held until /)).toBeInTheDocument();
        expect(screen.getByText('Unestimated')).toBeInTheDocument();
        expect(screen.getAllByText(/#7/)).toHaveLength(1);
    });

    it('disables the move handle with the reason in a read-only session', () => {
        const readOnlyReason = 'This session is read-only.';
        renderWithProviders(<KanbanCard task={ready(7)} context={{ taskMap: new Map(), readOnlyReason }} />,
            { identity: memberIdentity({ access: 'observe' }) });
        const handle = screen.getByRole('button', { name: 'Move task: Task 7' });
        expect(handle).toBeDisabled();
        expect(handle).toHaveAccessibleDescription(readOnlyReason);
        expect(screen.getByRole('button', { name: 'Open task: Task 7' })).toBeEnabled();
    });

    it('keeps the move handle live for an editable session', () => {
        renderWithProviders(<KanbanCard task={ready(7)} context={{ taskMap: new Map(), readOnlyReason: null }} />);
        const handle = screen.getByRole('button', { name: 'Move task: Task 7' });
        expect(handle).toBeEnabled();
        expect(handle).not.toHaveAccessibleDescription('This session is read-only.');
    });

    it('writes only the time for a claim that ends today', () => {
        const now = new Date(2030, 0, 2, 9, 0);
        expect(formatClaimUntil(new Date(2030, 0, 2, 18, 42).toISOString(), 'en-GB', now)).toMatch(/^18:42 \S+/);
        expect(formatClaimUntil(new Date(2030, 0, 3, 18, 42).toISOString(), 'en-GB', now)).toContain('2030');
        expect(formatClaimUntil('not a date', 'en-GB', now)).toBeNull();
    });
});

describe('Board card acceptance awaiting merge', () => {
    const readiness = { is_ready: false, definition_ready: true, start_ready: false, blocker_codes: [], blockers: [], warnings: [], criteria: [] };
    const accepted = task(11, { status: 'resolved', accepted_awaiting_merge: true, agent_readiness: readiness, delivery_evidence: deliveryEvidence('approved') } as Partial<Task>);
    const reviewed = task(12, { status: 'resolved', agent_readiness: readiness, delivery_evidence: deliveryEvidence('assigned') } as Partial<Task>);
    const flagged = task(13, { status: 'active', dependencies: [11], agent_readiness: readiness, prerequisite_acceptance_flags: [
        { task_id: 11, title: 'Task 11', reason: 'acceptance_superseded', approval_id: 3, current_approval_id: 4 }] } as Partial<Task>);
    const context = { taskMap: new Map([[11, accepted], [12, reviewed], [13, flagged]]) };

    it('marks a prerequisite accepted and awaiting merge, and work whose prerequisite acceptance changed', () => {
        renderWithProviders(<>
            <KanbanCard task={accepted} context={context} />
            <KanbanCard task={reviewed} context={context} />
            <KanbanCard task={flagged} context={context} />
        </>);
        expect(screen.getByText('Accepted, awaiting merge')).toBeInTheDocument();
        expect(screen.getByText('In review')).toBeInTheDocument();
        expect(screen.getByText('Prerequisite acceptance changed')).toBeInTheDocument();
    });

    it('names both states in Russian', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        try {
            renderWithProviders(<>
                <KanbanCard task={accepted} context={context} />
                <KanbanCard task={flagged} context={context} />
            </>);
            expect(screen.getByText('Принято, ждёт слияния')).toBeInTheDocument();
            expect(screen.getByText('Приёмка предпосылки изменилась')).toBeInTheDocument();
        } finally {
            await i18n.changeLanguage('en');
        }
    });
});
