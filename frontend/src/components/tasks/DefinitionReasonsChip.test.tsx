import { describe, expect, it } from 'vitest';
import { act, fireEvent, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from '../../test/renderWithProviders';
import { PlanAgentDefinitionSection } from '../planning/PlanAgentDefinitionSection';
import { hasAgentDefinitionGap, taskMatchesPlanningIssue } from '../../features/planningMasters/planningTaskIssues';
import type { Task } from '../../types/task';
import { TaskStateChipBadge } from './taskRowParts';
import { definitionReasons, taskStateChip } from './taskStateChip';

const criterion = (key: string, label: string, passed: boolean, reason: string) => ({ key, label, passed, reason });

const task = (overrides: Partial<Task> = {}, failed: Array<[string, string]> = [['labels', 'Task needs the agent label.']]): Task => ({
    id: 11, iteration_id: 3, project_id: 1, title: 'Build the importer', priority: 5, effort_days: 1, effort_hours: 8,
    status: 'planned', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    version: 1, children: [], dependencies: [], brief_revision: 1, artifact_revision: 1,
    assignee: { id: 7, name: 'GPT', kind: 'agent' },
    agent_readiness: {
        is_ready: false, definition_ready: failed.length === 0, start_ready: false, blockers: failed.map(item => item[1]), warnings: [],
        criteria: [
            criterion('status', 'Planned and available', true, 'Task is planned and not deferred.'),
            ...failed.map(([key, reason]) => criterion(key, key, false, reason)),
            criterion('schedule', 'Scheduled', false, 'Task needs scheduled start and end dates: run the scheduler for this iteration.'),
        ],
    },
    ...overrides,
} as Task);

describe('Needs definition reasons', () => {
    it('names only the failed definition criteria with the field that fixes each', () => {
        expect(definitionReasons(task())).toEqual([
            { key: 'labels', label: 'labels', reason: 'Task needs the agent label.', field: 'labels' },
        ]);
        const chip = taskStateChip(task({}, [['description', 'Complete the structured brief: brief_scope']]));
        expect(chip).toMatchObject({ kind: 'needsDefinition', taskId: 11, reasons: [{ key: 'description', field: 'brief' }] });
    });

    it('opens the reason and a link to the editor field with the mouse and the keyboard', async () => {
        const chip = taskStateChip(task());
        if (chip?.kind !== 'needsDefinition') throw new Error('expected a definition chip');
        renderWithProviders(<TaskStateChipBadge chip={chip} />);
        const trigger = screen.getByRole('button', { name: 'Needs definition' });
        expect(screen.queryByText('Task needs the agent label.')).not.toBeInTheDocument();
        trigger.focus();
        await userEvent.keyboard('{Enter}');
        expect(screen.getByText('Task needs the agent label.')).toBeInTheDocument();
        const fix = screen.getByRole('link', { name: 'Edit labels' });
        expect(fix.getAttribute('href')).toContain('task=11');
        expect(fix.getAttribute('href')).toContain('field=labels');
        // The schedule is a later stage and is not listed here.
        expect(screen.queryByText(/run the scheduler/)).not.toBeInTheDocument();
        await userEvent.keyboard('{Escape}');
        expect(screen.queryByText('Task needs the agent label.')).not.toBeInTheDocument();
        fireEvent.click(trigger);
        expect(screen.getByRole('link', { name: 'Open task' })).toBeInTheDocument();
    });

    it('closes when a link is used and when focus leaves it', async () => {
        const chip = taskStateChip(task());
        if (chip?.kind !== 'needsDefinition') throw new Error('expected a definition chip');
        renderWithProviders(<><TaskStateChipBadge chip={chip} /><button type="button">Elsewhere</button></>);
        await userEvent.click(screen.getByRole('button', { name: 'Needs definition' }));
        await userEvent.click(screen.getByRole('link', { name: 'Edit labels' }));
        expect(screen.queryByText('Task needs the agent label.')).not.toBeInTheDocument();
        await userEvent.click(screen.getByRole('button', { name: 'Needs definition' }));
        expect(screen.getByText('Task needs the agent label.')).toBeInTheDocument();
        act(() => screen.getByRole('button', { name: 'Elsewhere' }).focus());
        expect(screen.queryByText('Task needs the agent label.')).not.toBeInTheDocument();
    });

    it('selects only agent-assigned planned tasks with a definition gap', () => {
        expect(hasAgentDefinitionGap(task())).toBe(true);
        expect(taskMatchesPlanningIssue(task(), 'agent-definition')).toBe(true);
        expect(hasAgentDefinitionGap(task({ assignee: { id: 8, name: 'Sam', kind: 'human' } }))).toBe(false);
        expect(hasAgentDefinitionGap(task({}, []))).toBe(false);
        expect(hasAgentDefinitionGap(task({ blocked_reason: 'Waiting' }))).toBe(false);
        // A complete agent task that only waits on a dependency or has no runtime is not a definition gap.
        const waiting = task({ dependencies: [5] }, []);
        expect(hasAgentDefinitionGap(waiting)).toBe(false);
    });
});

describe('Plan agent definition list', () => {
    const blockers = [{ task_id: 11, task_title: 'Build the importer', criteria: [{ key: 'labels', label: 'Agent labels', reason: 'Task needs the agent label.' }] }];

    it('lists the same task and reason with a bounded-list note', () => {
        renderWithProviders(<PlanAgentDefinitionSection iterationId={3} count={21} blockers={blockers} />);
        expect(screen.getByRole('heading', { name: /Agent tasks needing definition · 21/ })).toBeInTheDocument();
        expect(screen.getByText(/Task needs the agent label\./)).toBeInTheDocument();
        expect(screen.getByRole('link', { name: 'Build the importer' }).getAttribute('href')).toContain('task=11');
        expect(screen.getByRole('link', { name: /Edit labels/ }).getAttribute('href')).toContain('field=labels');
        expect(screen.getByRole('link', { name: 'Open 21 agent tasks needing definition' }).getAttribute('href'))
            .toContain('planningIssue=agent-definition');
        expect(screen.getByText(/20 more are not listed here/)).toBeInTheDocument();
    });

    it('renders nothing once the gaps are fixed', () => {
        renderWithProviders(<PlanAgentDefinitionSection iterationId={3} count={0} blockers={[]} />);
        expect(screen.queryByRole('heading')).not.toBeInTheDocument();
    });
});
