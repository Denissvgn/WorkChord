import { act, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { useLocation } from 'react-router-dom';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { TaskEditorDrawer } from './TaskEditorDrawer';
import { memberIdentity } from '../../test/identityFixtures';
import type { Task, TaskDetail } from '../../types/task';
import { approvalTask, approvalWait, recordActions, waitsForGate } from '../../test/fixtures/ownerApproval';

const api = vi.hoisted(() => ({ getDetail: vi.fn(), approvals: vi.fn(), actions: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: api }));
vi.mock('./TaskContextSummary', () => ({ TaskContextSummary: () => null }));
vi.mock('./TaskReadView', async () => {
    // The stand-in keeps the approval notice, whose links the drawer has to carry out.
    const { OwnerApprovalNotice } = await import('./OwnerApprovalNotice');
    const { useOwnerApproval } = await import('./ownerApproval');
    const TaskReadView = ({ task, onOpenTask }: { task: Task; onOpenTask?: (id: number, part?: 'work') => void }) => {
        const approval = useOwnerApproval(task);
        return <>
            <div data-testid="editor-version">{task.version}</div>
            <OwnerApprovalNotice task={task} approval={approval} onRecord={() => undefined} onOpenTask={onOpenTask} />
        </>;
    };
    return { TASK_PART_PARAM: 'part', TaskReadView };
});
vi.mock('./TaskForm', () => ({ TaskForm: ({ initialData, focusField }: { initialData: { version: number }; focusField?: string }) => (
    <div data-testid="editor-version" data-focus-field={focusField ?? ''}>{initialData.version}</div>
) }));

it('waits for the current read instead of initializing a reopened editor from another opening', async () => {
    const queryClient = createTestQueryClient();
    queryClient.setQueryData(['taskEditor', 9], { id: 9, title: 'Deliverable', version: 2 });
    let complete!: (detail: TaskDetail) => void;
    api.getDetail.mockReturnValue(new Promise<TaskDetail>(resolve => { complete = resolve; }));
    renderWithProviders(<TaskEditorDrawer taskId={9} open onClose={() => undefined} />, { queryClient });
    expect(screen.queryByTestId('editor-version')).not.toBeInTheDocument();
    await act(async () => complete({ task: { id: 9, title: 'Deliverable', version: 3 },
        dependencies: { items: [] } } as unknown as TaskDetail));
    expect(await screen.findByTestId('editor-version')).toHaveTextContent('3');
});

it.each(['labels', 'brief', 'effort'])('opens the full form at the %s field a link names', async field => {
    api.getDetail.mockResolvedValue({ task: { id: 9, title: 'Deliverable', version: 3 }, dependencies: { items: [] } } as unknown as TaskDetail);
    renderWithProviders(<TaskEditorDrawer taskId={9} open onClose={() => undefined} />, { initialEntries: [`/tasks?task=9&field=${field}`] });
    expect(await screen.findByTestId('editor-version')).toHaveAttribute('data-focus-field', field);
});

it('ignores an unknown field name', async () => {
    api.getDetail.mockResolvedValue({ task: { id: 9, title: 'Deliverable', version: 3 }, dependencies: { items: [] } } as unknown as TaskDetail);
    renderWithProviders(<TaskEditorDrawer taskId={9} open onClose={() => undefined} />, { initialEntries: ['/tasks?task=9&field=nonsense'] });
    expect(await screen.findByTestId('editor-version')).not.toHaveAttribute('data-focus-field');
});

it('stays on the read view when a link names a field in a read-only session, so no writable form opens', async () => {
    api.getDetail.mockResolvedValue({ task: { id: 9, title: 'Deliverable', version: 3 }, dependencies: { items: [] } } as unknown as TaskDetail);
    renderWithProviders(<TaskEditorDrawer taskId={9} open onClose={() => undefined} />,
        { initialEntries: ['/tasks?task=9&field=brief'], identity: memberIdentity({ access: 'observe' }) });
    expect(await screen.findByTestId('editor-version')).not.toHaveAttribute('data-focus-field');
});

it('opens the full form at the named field in an editable session', async () => {
    api.getDetail.mockResolvedValue({ task: { id: 9, title: 'Deliverable', version: 3 }, dependencies: { items: [] } } as unknown as TaskDetail);
    renderWithProviders(<TaskEditorDrawer taskId={9} open onClose={() => undefined} />,
        { initialEntries: ['/tasks?task=9&field=brief'], identity: memberIdentity({ access: 'full' }) });
    expect(await screen.findByTestId('editor-version')).toHaveAttribute('data-focus-field', 'brief');
});

const Location = () => <p data-testid="location">{useLocation().search}</p>;

it('opens a prerequisite that lacks an approval at its Work & review', async () => {
    api.getDetail.mockResolvedValue({ task: approvalTask({ owner_approval_wait: approvalWait() }), dependencies: { items: [] } } as unknown as TaskDetail);
    api.approvals.mockResolvedValue(waitsForGate());
    api.actions.mockResolvedValue(recordActions(false, 12));
    const { user } = renderWithProviders(<><TaskEditorDrawer taskId={12} open onClose={() => undefined} /><Location /></>,
        { initialEntries: ['/tasks?task=12'], identity: memberIdentity() });
    await user.click(await screen.findByRole('link', { name: '#9 · Design export' }));
    const route = new URLSearchParams(screen.getByTestId('location').textContent!);
    expect([route.get('task'), route.get('part')]).toEqual(['9', 'work']);
});
