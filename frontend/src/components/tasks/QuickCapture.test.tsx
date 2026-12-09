import { beforeEach, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { QuickCapture } from './QuickCapture';

const services = vi.hoisted(() => ({
    task: { create: vi.fn(), delete: vi.fn() },
    triage: { create: vi.fn() },
    iteration: { getById: vi.fn() },
}));
vi.mock('../../services/taskService', () => ({ taskService: services.task }));
vi.mock('../../services/triageService', () => ({ triageService: services.triage }));
vi.mock('../../services/iterationService', () => ({ iterationService: services.iteration }));

beforeEach(() => {
    vi.clearAllMocks();
    services.iteration.getById.mockResolvedValue({ id: 3, revision: 7 });
    services.task.create.mockResolvedValue({ id: 11, title: 'Fix login', version: 1 });
    services.triage.create.mockResolvedValue({ id: 5, title: 'Customer email' });
});

it('captures a task from a title and Enter, against the current plan revision and without a priority', async () => {
    const { user } = renderWithProviders(<QuickCapture target={{ kind: 'task', iterationId: 3 }} onExpand={vi.fn()} />);
    const input = screen.getByRole('textbox', { name: 'Quick add a task' });
    await user.type(input, 'Fix login{Enter}');
    await waitFor(() => expect(services.task.create).toHaveBeenCalledWith(3, { title: 'Fix login', effort_days: null, depends_on: [], expected_revision: 7 }));
    await waitFor(() => expect(input).toHaveValue(''));
    expect(input).toHaveFocus();
});

it('keeps the title and says so when the capture fails', async () => {
    services.task.create.mockRejectedValueOnce({ response: { status: 500, data: {} } });
    const { user } = renderWithProviders(<QuickCapture target={{ kind: 'task', iterationId: 3 }} onExpand={vi.fn()} />);
    const input = screen.getByRole('textbox', { name: 'Quick add a task' });
    await user.type(input, 'Fix login{Enter}');
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(input).toHaveValue('Fix login');
});

it('ignores an empty title and hands the typed title to the full form', async () => {
    const onExpand = vi.fn();
    const { user } = renderWithProviders(<QuickCapture target={{ kind: 'triage' }} onExpand={onExpand} />);
    const input = screen.getByRole('textbox', { name: 'Quick add a request' });
    await user.type(input, '   {Enter}');
    expect(services.triage.create).not.toHaveBeenCalled();
    await user.clear(input);
    await user.type(input, 'Customer email');
    await user.click(screen.getByRole('button', { name: 'More fields' }));
    expect(onExpand).toHaveBeenCalledWith('Customer email');
    expect(input).toHaveValue('');
});

it('hands a request title to the full form on Enter, since a request needs its project, labels and priority', async () => {
    const onExpand = vi.fn();
    const { user } = renderWithProviders(<QuickCapture target={{ kind: 'triage' }} onExpand={onExpand} />);
    const input = screen.getByRole('textbox', { name: 'Quick add a request' });
    await user.type(input, 'Customer email{Enter}');
    expect(onExpand).toHaveBeenCalledWith('Customer email');
    expect(input).toHaveValue('');
    expect(services.triage.create).not.toHaveBeenCalled();
    expect(services.task.create).not.toHaveBeenCalled();
});

it('turns off and says why when a reason is given, such as a read-only session', async () => {
    const onExpand = vi.fn();
    renderWithProviders(<QuickCapture target={{ kind: 'task', iterationId: 3 }} onExpand={onExpand} disabledReason="This session is read-only." />);
    const input = screen.getByRole('textbox', { name: 'Quick add a task' });
    expect(input).toBeDisabled();
    expect(input).toHaveAccessibleDescription('This session is read-only.');
    const more = screen.getByRole('button', { name: 'More fields' });
    expect(more).toBeDisabled();
    expect(more).toHaveAccessibleDescription('This session is read-only.');
    expect(screen.getByText('This session is read-only.')).toBeVisible();
    expect(services.task.create).not.toHaveBeenCalled();
});

it('wraps a narrow read-only row so the field keeps a readable width, and stays on one line from the small breakpoint', () => {
    renderWithProviders(<QuickCapture target={{ kind: 'task', iterationId: 3 }} onExpand={vi.fn()} disabledReason="This session is read-only." listRow />);
    const input = screen.getByRole('textbox', { name: 'Quick add a task' });
    const row = input.parentElement!;
    const reason = screen.getByText('This session is read-only.');

    expect(row).toHaveClass('flex-wrap', 'sm:flex-nowrap');
    // Below the small breakpoint the field takes the line beside the icon and never narrows past 8rem.
    expect(input).toHaveClass('min-w-32', 'basis-[calc(100%-1.5rem)]', 'sm:basis-0');
    // The reason wraps below the field; only from the small breakpoint does it keep its one-line width.
    expect(reason).not.toHaveClass('shrink-0');
    expect(reason).toHaveClass('min-w-0', 'sm:flex-none');
});

it('keeps the editable row on one line with the field taking the free width', () => {
    renderWithProviders(<QuickCapture target={{ kind: 'task', iterationId: 3 }} onExpand={vi.fn()} listRow />);
    const input = screen.getByRole('textbox', { name: 'Quick add a task' });
    const row = input.parentElement!;

    expect(row).not.toHaveClass('flex-wrap');
    expect(input).toHaveClass('min-w-0', 'flex-1');
    expect(input).not.toHaveClass('min-w-32');
});
