import { describe, expect, it } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { AcceptedCriteria } from './AcceptedCriteria';
import type { BriefCriterion, Task } from '../../types/task';

const criteria: BriefCriterion[] = [
    { id: 'written', revision: 1, text: 'The step order is written down.', verification: 'Read the pull request.' },
    { id: 'read', revision: 1, text: 'Support has read the order.', verification: '' },
];
const task = { progress: { criteria: [{ criterion_id: 'written', criterion_revision: 1, state: 'completed' as const, evidence: 'In the pull request.' }] } } as Pick<Task, 'progress'>;

const rows = () => screen.getAllByRole('listitem');

describe('accepted criteria', () => {
    it('keeps each badge inside its own criterion, read before the text', () => {
        renderWithProviders(<AcceptedCriteria task={task} criteria={criteria} />);
        const [met, unmet] = rows();
        expect(met).toHaveTextContent('MetThe step order is written down.Evidence: In the pull request.');
        expect(unmet).toHaveTextContent('Accepted without per-criterion evidenceSupport has read the order.');
        expect(within(unmet).queryByText('Met')).toBeNull();
    });

    // The test environment has no layout: these classes state the intent, and the browser journey measures the result.
    it('puts the badge above the text on narrow screens and lets long words break', () => {
        renderWithProviders(<AcceptedCriteria task={task} criteria={criteria} />);
        for (const [index, row] of rows().entries()) {
            expect(row).toHaveClass('flex-col', 'items-start', 'sm:flex-row');
            const text = within(row).getByText(criteria[index].text);
            expect(text).toHaveClass('break-words');
            // Beside the badge the column has to shrink; under it, it has to take the row's width.
            expect(text.parentElement).toHaveClass('min-w-0', 'self-stretch');
        }
    });
});
