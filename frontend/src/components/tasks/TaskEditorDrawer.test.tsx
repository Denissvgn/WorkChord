import { act, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { TaskEditorDrawer } from './TaskEditorDrawer';
import { memberIdentity } from '../../test/identityFixtures';
import type { TaskDetail } from '../../types/task';

const api = vi.hoisted(() => ({ getDetail: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: api }));
vi.mock('./TaskContextSummary', () => ({ TaskContextSummary: () => null }));
vi.mock('./TaskReadView', () => ({ TaskReadView: ({ task }: { task: { version: number } }) => (
    <div data-testid="editor-version">{task.version}</div>
) }));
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
