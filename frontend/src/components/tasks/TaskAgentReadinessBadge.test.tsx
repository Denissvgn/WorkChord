import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import type { TaskAgentReadiness } from '../../types/task';
import { TaskAgentReadinessBadge } from './TaskAgentReadinessBadge';

const readiness: TaskAgentReadiness = {
    is_ready: false,
    blockers: ['Add acceptance criteria'],
    warnings: [],
    criteria: [{
        key: 'acceptance-criteria',
        label: 'Acceptance criteria',
        passed: false,
        reason: 'No acceptance criteria are defined.',
    }],
};

describe('TaskAgentReadinessBadge', () => {
    it('associates the compact trigger with its announced details region', async () => {
        const user = userEvent.setup();
        render(
            <MemoryRouter>
                <TaskAgentReadinessBadge readiness={readiness} />
            </MemoryRouter>,
        );

        const trigger = screen.getByRole('button', { name: 'Not agent-ready' });
        expect(trigger).toHaveAttribute('aria-expanded', 'false');

        await user.click(trigger);

        const details = screen.getByRole('region', { name: 'Not agent-ready details' });
        expect(trigger).toHaveAttribute('aria-expanded', 'true');
        expect(trigger).toHaveAttribute('aria-controls', details.id);
        expect(details).toHaveAttribute('aria-live', 'polite');
        expect(screen.getByText(/can be claimed safely now/i)).toBeVisible();
        expect(screen.getByText('Add acceptance criteria')).toBeVisible();
    });

    it.each([
        ['active', 'In progress'],
        ['in_review', 'Implemented'],
        ['waiting_on_merge', 'Waiting on merge'],
        ['done', 'Done'],
        ['canceled', 'Canceled'],
    ] as const)('names the %s stage without a start blocker', async (stage, label) => {
        const user = userEvent.setup();
        render(
            <MemoryRouter>
                <TaskAgentReadinessBadge readiness={{
                    is_ready: false,
                    start_ready: false,
                    stage,
                    stage_reason: `Stage reason for ${stage}.`,
                    blockers: [],
                    warnings: [],
                    criteria: [{ key: 'status', label: 'Planned and available', passed: false, reason: `Stage reason for ${stage}.` }],
                }} />
            </MemoryRouter>,
        );

        expect(screen.queryByRole('button', { name: 'Not agent-ready' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: label }));
        // The server's sentence for submitted work claims a review that only an assignment proves.
        if (stage === 'in_review') expect(screen.queryByText(`Stage reason for ${stage}.`)).not.toBeInTheDocument();
        else expect(screen.getByText(`Stage reason for ${stage}.`)).toBeVisible();
        expect(screen.queryByText('Blockers')).not.toBeInTheDocument();
        expect(screen.queryByText('Planned and available')).not.toBeInTheDocument();
    });

    it.each([
        ['in_review', 'awaitingReview', 'Awaiting review'],
        ['in_review', 'inReview', 'In review'],
        ['waiting_on_merge', 'acceptedAwaitingMerge', 'Accepted, awaiting merge'],
        ['active', 'savedPendingDelivery', 'Saved pending delivery'],
        ['done', 'accepted', 'Accepted'],
    ] as const)('names a %s stage by the delivery state %s', (stage, delivery, label) => {
        render(
            <MemoryRouter>
                <TaskAgentReadinessBadge delivery={delivery} readiness={{ ...readiness, stage, blockers: [] }} />
            </MemoryRouter>,
        );
        expect(screen.getByRole('button', { name: label })).toBeInTheDocument();
    });

    it('keeps the verdict chip for planned work', () => {
        render(
            <MemoryRouter>
                <TaskAgentReadinessBadge readiness={{ ...readiness, stage: 'planned' }} />
            </MemoryRouter>,
        );
        expect(screen.getByRole('button', { name: 'Not agent-ready' })).toBeInTheDocument();
    });
});

describe('readiness details of held work', () => {
    const REASON = 'Work is accepted and waits only for its delivery merge; start rules apply only to planned tasks.';
    const waiting: TaskAgentReadiness = { stage: 'waiting_on_merge', stage_reason: REASON, is_ready: false, blockers: [], warnings: [], criteria: [] };

    it.each(['compact', 'panel'] as const)('repeat no acceptance that the label does not name, in the %s badge', async mode => {
        const user = userEvent.setup();
        const view = (delivery: 'awaitingReview' | 'implemented' | 'acceptedAwaitingMerge') => (
            <MemoryRouter><TaskAgentReadinessBadge readiness={waiting} mode={mode} delivery={delivery} /></MemoryRouter>);
        const { rerender } = render(view('awaitingReview'));
        if (mode === 'compact') await user.click(screen.getByRole('button', { name: 'Awaiting review' }));
        expect(screen.queryByText(REASON)).not.toBeInTheDocument();
        rerender(view('implemented'));
        expect(screen.queryByText(REASON)).not.toBeInTheDocument();
        rerender(view('acceptedAwaitingMerge'));
        expect(screen.getByText(REASON)).toBeInTheDocument();
    });
});
