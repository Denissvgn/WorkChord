import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { stubNarrowScreen } from '../../test/narrowScreen';
import { TaskRow } from './TaskRow';

import { Button } from '../../components/common/Button';
describe('TaskRow', () => {
    it('shows the agent status on a line under the assignee name and the Reviewer beside it', () => {
        renderWithProviders(
            <TaskRow id={1} title="Task 1" status="resolved" assignee={{ id: 6, name: 'Build agent' }}
                assigneeOptions={[{ id: 6, name: 'Build agent', kind: 'agent' }]} onAssign={vi.fn()} onOpen={vi.fn()} menuItems={[]}
                dispatch="waitingForReview" reviewer={{ name: 'Review bot' }} />,
        );
        const row = screen.getByRole('button', { name: 'Task 1' }).closest<HTMLElement>('[data-task-row]')!;
        const picker = screen.getByRole('combobox', { name: 'Assignee: Task 1' });
        const line = row.querySelector<HTMLElement>('[data-agent-dispatch]')!;
        expect(line).toHaveTextContent('Agent status: Awaiting review');
        // The cell stacks two lines: the name line with the picker, then the status line under it.
        const cell = row.querySelector<HTMLElement>('[data-assignee-cell]')!;
        expect(cell).toHaveClass('flex-col');
        expect(Array.from(cell.children)).toEqual([picker.parentElement, line]);
        // Full text stays in the tooltips; the visible text truncates.
        expect(line).toHaveClass('truncate');
        expect(line).toHaveAttribute('title', 'Awaiting review');
        expect(picker).toHaveAttribute('title', 'Build agent');
        expect(row.textContent!.indexOf('Awaiting review')).toBeLessThan(row.textContent!.indexOf('Reviewer: Review bot'));
        // The status adds nothing to reach by keyboard.
        expect(row.querySelectorAll('button, select, input')).toHaveLength(2);
    });

    it('keeps every row at 44 px, with the two-line assignee cell of an agent or the one line of a person', () => {
        const { rerender } = renderWithProviders(
            <TaskRow id={1} title="Task 1" status="planned" assignee={{ id: 6, name: 'Build agent' }}
                assigneeOptions={[{ id: 6, name: 'Build agent', kind: 'agent' }]} onAssign={vi.fn()} onOpen={vi.fn()} menuItems={[]}
                dispatch="noAgentConnected" reviewer={null} />,
        );
        const rowOf = () => screen.getByRole('button', { name: 'Task 1' }).closest<HTMLElement>('[data-task-row]')!;
        // A fixed height, not a minimum, so nothing in the row can grow it past what the virtualized list measures.
        expect(rowOf()).toHaveClass('h-11');
        expect(rowOf().className).not.toMatch(/\bmin-h-/);
        const cell = rowOf().querySelector<HTMLElement>('[data-assignee-cell]')!;
        const [nameLine, statusLine] = Array.from(cell.children) as HTMLElement[];
        // 16 px for the name and 14 px for the status in the small text token: 30 px inside the 44 px row.
        expect(nameLine).toHaveClass('h-4');
        expect(screen.getByRole('combobox', { name: 'Assignee: Task 1' })).toHaveClass('h-4', 'leading-4', 'py-0');
        expect(statusLine).toHaveClass('h-3.5', 'text-wc-micro');
        // No vertical padding or margin adds to the two lines.
        for (const element of [cell, nameLine, statusLine]) expect(element.className).not.toMatch(/\b(?:p[ytb]|m[ytb])-(?!0\b)/);

        rerender(<TaskRow id={1} title="Task 1" status="planned" assignee={{ id: 5, name: 'Ada' }} onOpen={vi.fn()} menuItems={[]} />);
        expect(rowOf()).toHaveClass('h-11');
        expect(rowOf().querySelector('[data-agent-dispatch]')).toBeNull();
    });

    it('names anyone as Reviewer when no reviewer agent holds the review, and keeps the cell empty before submission', () => {
        const { rerender } = renderWithProviders(
            <TaskRow id={1} title="Task 1" status="resolved" assignee={{ id: 5, name: 'Ada' }} onOpen={vi.fn()} menuItems={[]} reviewer={{ name: null }} />,
        );
        expect(screen.getByText('Reviewer: anyone')).toHaveAttribute('title', 'Any authorized person reviews; no reviewer agent is assigned');
        rerender(<TaskRow id={1} title="Task 1" status="planned" assignee={{ id: 5, name: 'Ada' }} onOpen={vi.fn()} menuItems={[]} reviewer={null} />);
        expect(screen.queryByText(/Reviewer/)).toBeNull();
        // A person has no status line.
        expect(document.querySelector('[data-agent-dispatch]')).toBeNull();
    });

    it('shows a checkbox that cannot be ticked, with the reason, when the row cannot join the selection', () => {
        renderWithProviders(
            <TaskRow id={1} title="Task 1" status="planned" onOpen={vi.fn()} menuItems={[]}
                onToggleSelect={vi.fn()} selectDisabledReason="Another iteration" />,
        );
        const box = screen.getByRole('checkbox', { name: 'Select: Task 1' });
        expect(box).toBeDisabled();
        expect(box).toHaveAttribute('title', 'Another iteration');
    });

    it('shows a checkbox that is off, with the reason as its description, on a row that cannot be selected at all', () => {
        renderWithProviders(
            <TaskRow id={1} title="Task 1" status="planned" onOpen={vi.fn()} menuItems={[]} selectDisabledReason="Select its subtasks instead." />,
        );
        const box = screen.getByRole('checkbox', { name: 'Select: Task 1' });
        expect(box).toBeDisabled();
        expect(box).not.toBeChecked();
        expect(box).toHaveAccessibleDescription('Select its subtasks instead.');
        // The slot carries the tooltip too, because a disabled control gets no pointer events.
        expect(box.parentElement).toHaveAttribute('title', 'Select its subtasks instead.');
    });

    it('leaves the slot empty only when there is neither a toggle nor a reason', () => {
        renderWithProviders(<TaskRow id={1} title="Task 1" status="planned" onOpen={vi.fn()} menuItems={[]} />);
        expect(screen.queryByRole('checkbox')).toBeNull();
    });

    it('shows the checkbox on every row at rest, but the menu only on hover and focus', () => {
        renderWithProviders(
            <TaskRow id={1} title="Task 1" status="planned" assignee={{ id: 5, name: 'Ada' }} onAssign={vi.fn()} onStatusChange={vi.fn()}
                onOpen={vi.fn()} menuItems={[{ label: 'Details', onSelect: vi.fn() }]} onToggleSelect={vi.fn()} />,
        );
        const row = screen.getByRole('button', { name: 'Task 1' }).closest<HTMLElement>('[data-task-row]')!;
        expect(screen.getByRole('checkbox', { name: 'Select: Task 1' })).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Actions for Task 1' })).toBeNull();
        // Checkbox, status, title and assignee: four parts on an untouched row.
        expect(row.querySelectorAll('button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])')).toHaveLength(4);
        fireEvent.mouseOver(row);
        expect(screen.getByRole('button', { name: 'Actions for Task 1' })).toBeInTheDocument();
        fireEvent.mouseOut(row);
        expect(screen.queryByRole('button', { name: 'Actions for Task 1' })).toBeNull();
        expect(screen.getByRole('checkbox', { name: 'Select: Task 1' })).toBeInTheDocument();
    });

    it('shows the drag handle on hover and focus in a slot that keeps its width, and keeps it while the row is dragged', () => {
        const props = {
            id: 1, title: 'Task 1', status: 'planned' as const, assignee: { id: 5, name: 'Ada' }, onAssign: vi.fn(), onStatusChange: vi.fn(),
            onOpen: vi.fn(), menuItems: [{ label: 'Details', onSelect: vi.fn() }], onToggleSelect: vi.fn(),
            handle: <Button type="button" variant="secondary">Drag: Task 1</Button>,
        };
        const { rerender } = renderWithProviders(<TaskRow {...props} />);
        const row = screen.getByRole('button', { name: 'Task 1' }).closest<HTMLElement>('[data-task-row]')!;
        const slot = row.querySelector<HTMLElement>('[data-drag-slot]')!;
        expect(slot).toHaveClass('w-6', 'shrink-0');
        expect(screen.queryByRole('button', { name: 'Drag: Task 1' })).toBeNull();
        // Checkbox, status, title and assignee: still four parts with a handle slot and an active selection.
        expect(row.querySelectorAll('button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])')).toHaveLength(4);
        fireEvent.mouseOver(row);
        expect(screen.getByRole('button', { name: 'Drag: Task 1' })).toBeInTheDocument();
        fireEvent.mouseOut(row);
        expect(screen.queryByRole('button', { name: 'Drag: Task 1' })).toBeNull();
        fireEvent.focus(screen.getByRole('button', { name: 'Task 1' }));
        expect(screen.getByRole('button', { name: 'Drag: Task 1' })).toBeInTheDocument();
        fireEvent.blur(screen.getByRole('button', { name: 'Task 1' }));
        expect(screen.queryByRole('button', { name: 'Drag: Task 1' })).toBeNull();
        rerender(<TaskRow {...props} revealed />);
        expect(screen.getByRole('button', { name: 'Drag: Task 1' })).toBeInTheDocument();
    });
});

describe('TaskRow on a narrow screen', () => {
    afterEach(() => vi.unstubAllGlobals());

    const title = 'Collect the booking numbers from every regional office';
    const full = {
        id: 1, title, status: 'planned' as const, priority: 2, effort: 3, level: 2, assignee: { id: 5, name: 'Ada' },
        onAssign: vi.fn(), onStatusChange: vi.fn(), onOpen: vi.fn(), menuItems: [{ label: 'Details', onSelect: vi.fn() }],
        onToggleSelect: vi.fn(), chip: { kind: 'implemented' as const },
        lead: <Button type="button" variant="secondary">Expand</Button>, handle: <Button type="button" variant="secondary">Drag</Button>,
    };
    const rowOf = () => screen.getByRole('button', { name: title }).closest<HTMLElement>('[data-task-row]')!;
    /** The controls of the row in the order Tab reaches them. */
    const controls = () => Array.from(rowOf().querySelectorAll<HTMLElement>('button, input, select'))
        .filter(control => !control.closest('[data-assignee-cell]'))
        .map(control => control.getAttribute('aria-label') ?? control.textContent);
    const selectName = `Select: ${title}`;
    const statusName = `Status: Planned: ${title}`;
    const menuName = `Actions for ${title}`;

    it('puts the title on the first line, after the checkbox and the expander, and the rest under it in Tab order', () => {
        stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} revealed />);
        expect(controls()).toEqual([selectName, 'Expand', title, statusName, 'Drag', menuName]);
        const row = rowOf();
        // The first line ends after the title; the priority, state and effort follow on the next one.
        const parts = Array.from(row.children);
        const titleAt = parts.indexOf(screen.getByRole('button', { name: title }));
        expect(parts[titleAt + 1]).toHaveClass('w-full', 'h-0');
        const after = parts.slice(titleAt + 2).map(part => part.textContent).join('|');
        expect(after).toContain('P2');
        expect(after).toContain('Implemented');
        expect(after).toContain('3d');
        expect(row).toHaveClass('flex-wrap');
        expect(row).not.toHaveClass('h-11');
    });

    it('wraps the title over two lines and keeps the whole title as its name', () => {
        stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} />);
        const button = screen.getByRole('button', { name: title });
        expect(button).toHaveAttribute('title', title);
        expect(button).not.toHaveClass('truncate');
        expect(button.querySelector('[data-title-text]')).toHaveClass('line-clamp-2');
        expect(button.querySelector('[data-title-text]')).toHaveTextContent(title);
    });

    it('gives the checkbox, the status and the menu 44 px touch squares, and ticks from anywhere in the square', () => {
        stubNarrowScreen();
        const onToggleSelect = vi.fn();
        renderWithProviders(<TaskRow {...full} onToggleSelect={onToggleSelect} revealed />);
        const square = screen.getByRole('checkbox', { name: selectName }).parentElement!;
        expect(square.tagName).toBe('LABEL');
        expect(square).toHaveClass('h-[44px]', 'w-[44px]');
        fireEvent.click(square);
        expect(onToggleSelect).toHaveBeenCalledTimes(1);
        expect(screen.getByRole('button', { name: statusName })).toHaveClass('min-h-[44px]', 'min-w-[44px]');
        expect(screen.getByRole('button', { name: menuName })).toHaveClass('min-h-[44px]', 'min-w-[44px]');
    });

    it('shows the pointer around the checkbox only where a touch there ticks it', () => {
        const resize = stubNarrowScreen();
        const square = () => screen.getByRole('checkbox', { name: selectName }).parentElement!;
        const { rerender } = renderWithProviders(<TaskRow {...full} onToggleSelect={vi.fn()} />);
        expect(square()).toHaveClass('cursor-pointer');
        rerender(<TaskRow {...full} onToggleSelect={vi.fn()} selectDisabledReason="Select its subtasks instead." />);
        expect(square()).toHaveClass('cursor-auto');
        expect(square()).not.toHaveClass('cursor-pointer');
        resize(false);
        rerender(<TaskRow {...full} onToggleSelect={vi.fn()} />);
        expect(square()).toHaveClass('cursor-auto');
        expect(square()).not.toHaveClass('cursor-pointer');
    });

    it('shows the state label that a one-line row leaves to screen readers, and lets it wrap', () => {
        const resize = stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} />);
        const chip = () => rowOf().querySelector('[data-state-chip]');
        expect(chip()).not.toHaveClass('max-sm:sr-only');
        expect(chip()).not.toHaveClass('whitespace-nowrap');
        resize(false);
        expect(chip()).toHaveClass('max-sm:sr-only', 'whitespace-nowrap');
    });

    it('indents 12 px a level, up to six levels', () => {
        stubNarrowScreen();
        const { rerender } = renderWithProviders(<TaskRow {...full} level={0} />);
        for (const [level, indent] of [[0, '0px'], [1, '12px'], [6, '72px'], [9, '72px']] as const) {
            rerender(<TaskRow {...full} level={level} />);
            expect(rowOf().style.paddingLeft).toBe(indent);
        }
    });

    it('keeps the one-line order, height and indent on a wide screen', () => {
        const resize = stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} revealed />);
        resize(false);
        expect(controls()).toEqual([selectName, 'Drag', 'Expand', statusName, title, menuName]);
        expect(rowOf()).toHaveClass('h-11', 'gap-2');
        expect(rowOf()).not.toHaveClass('flex-wrap');
        expect(rowOf().style.paddingLeft).toBe('56px');
        expect(screen.getByRole('button', { name: title })).toHaveClass('truncate', 'flex-1');
        expect(rowOf().querySelector('[data-title-text]')).toBeNull();
        expect(screen.getByRole('checkbox', { name: selectName }).parentElement).toHaveClass('h-5', 'w-5');
    });

    it('moves a control, and does not make a new one, when the width crosses the breakpoint, so it keeps the focus', () => {
        const resize = stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} revealed />);
        const controlsToKeep = [
            () => screen.getByRole('button', { name: title }),
            () => screen.getByRole('button', { name: statusName }),
            () => screen.getByRole('checkbox', { name: selectName }),
        ];
        for (const control of controlsToKeep) {
            for (const narrow of [false, true]) {
                act(() => control().focus());
                resize(narrow);
                expect(document.activeElement).toBe(control());
            }
        }
    });
});

describe('the delivery line of a row', () => {
    const delivery = <span data-delivery-line="notMerged">Not merged</span>;
    const full = { id: 1, title: 'Task 1', status: 'resolved' as const, chip: { kind: 'inReview' as const }, delivery, onOpen: vi.fn(), menuItems: [] };
    afterEach(() => { vi.unstubAllGlobals(); });

    it('stands under the title on a one-line row, outside the title button', () => {
        renderWithProviders(<TaskRow {...full} />);
        const title = screen.getByRole('button', { name: 'Task 1' });
        const line = document.querySelector('[data-delivery-line]')!;
        expect(title.nextElementSibling).toBe(line);
        expect(title).not.toContainElement(line as HTMLElement);
    });

    it('is the last line of a narrow row, across it, after the menu', () => {
        stubNarrowScreen();
        renderWithProviders(<TaskRow {...full} />);
        const row = document.querySelector('[data-task-row]')!;
        const line = document.querySelector('[data-delivery-line]')!;
        expect(row.lastElementChild).toContainElement(line as HTMLElement);
        expect(row.lastElementChild).toHaveClass('w-full');
    });

    it('leaves a row without one as it was', () => {
        renderWithProviders(<TaskRow {...full} delivery={undefined} />);
        expect(screen.getByRole('button', { name: 'Task 1' })).toHaveClass('flex-1');
    });
});
