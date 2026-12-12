import { screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { ModelTask, TaskModelOption } from '../../types/task';
import { grantTestAdmin, revokeTestAdmin } from '../../test/adminSession';
import { renderWithProviders } from '../../test/renderWithProviders';
import { TaskModelPicker } from './TaskModelPicker';

const tasks = vi.hoisted(() => ({
    tasksNeedingModel: vi.fn(), taskModelOptions: vi.fn(), getDetail: vi.fn(), routingCheck: vi.fn(), saveTaskModel: vi.fn(),
}));
const agent = vi.hoisted(() => ({ getModelCards: vi.fn(), getModelBindings: vi.fn(), getActorRoster: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: tasks }));
vi.mock('../../services/agentService', () => ({ agentService: agent }));

const task: ModelTask = { task_id: 17, title: 'Build compiler', project_id: 5, iteration_id: 3, version: 8, assignee_id: null, reason: null };
const option: TaskModelOption = {
    actor_id: 12, actor_name: 'Builder', binding_id: 37, binding_revision: 2, catalog_key: 'code.suite', model: 'Code Suite',
    assignee_id: 7, effort: 'high', quota_mode: 'api', available_hours: 6, reason: null, revision: 'a'.repeat(64),
};
const other = { ...option, actor_id: 13, actor_name: 'Second Builder', binding_id: 48, quota_mode: 'free_local', revision: 'b'.repeat(64) };

const ready = {
    structured: true, consistent: true, conflict_mode: 'warn', issues: [{
        field: 'reviewer', severity: 'warning', code: 'reviewer_approval', message: 'Project reviewer approval is needed.',
    }],
};

beforeEach(() => {
    vi.resetAllMocks();
    tasks.tasksNeedingModel.mockResolvedValue({ items: [task], next_after_id: null });
    tasks.taskModelOptions.mockResolvedValue({ ...task, options: [option, other] });
    tasks.getDetail.mockResolvedValue({ task: { version: task.version, tags: ['cap:code'], brief: {} } });
    tasks.routingCheck.mockResolvedValue(ready);
    tasks.saveTaskModel.mockResolvedValue({ task_id: task.task_id, version: task.version + 1 });
});

describe('the task model picker', () => {
    it('matches bundled engineering cards and saves only the chosen exact binding after review', async () => {
        grantTestAdmin();
        try {
            agent.getModelCards.mockResolvedValue([
                { key: 'engineering', name: 'Engineering Card', provider: 'Test', state: 'active', catalog_keys: ['code.suite'],
                    domain_strengths: [{ domain: 'software engineering', role: 'default' }], pricing: null, modalities: [], benchmarks: [], context_window: null },
                { key: 'science', name: 'Science Card', provider: 'Test', state: 'active', catalog_keys: [],
                    domain_strengths: [{ domain: 'science and math', role: 'default' }], pricing: null, modalities: [], benchmarks: [], context_window: null },
            ]);
            const { user } = renderWithProviders(<TaskModelPicker taskId={17} projectId={5} onSelect={vi.fn()} />);
            await user.click(await screen.findByRole('button', { name: 'Compare model cards' }));
            expect(await screen.findByRole('listitem', { name: 'Engineering Card' })).toBeVisible();
            expect(screen.queryByRole('listitem', { name: 'Science Card' })).not.toBeInTheDocument();
            screen.getByRole('button', { name: /Choose Code Suite .*Second Builder .*48/ }).focus();
            await user.keyboard('{Enter}');
            expect(await screen.findByText('Project reviewer approval is needed.')).toBeVisible();
            expect(screen.getByLabelText('Agent and model binding')).toHaveFocus();
            expect(screen.getByText('Quota source · Tracked free local')).toBeVisible();
            expect(tasks.saveTaskModel).not.toHaveBeenCalled();
            await user.click(screen.getByRole('button', { name: 'Save planned model' }));
            expect(tasks.saveTaskModel).toHaveBeenCalledWith(17, {
                expected_version: 8, actor_id: 13, binding_id: 48, assignee_id: 7, revision: other.revision,
            });
            expect(await screen.findByRole('link', { name: 'Return to saved task' }))
                .toHaveAttribute('href', '/tasks?task=17&project=5&iteration=3');
        } finally {
            revokeTestAdmin();
        }
    });

    it.each([
        ['iteration_required', /Move the task into an iteration/],
        ['brief_required', /Add a structured task brief/],
        ['agent_capacity_required', /existing human assignee is kept/],
        ['human_assignee', /Their assignment is kept/],
        ['model_already_planned', /already has a planned model/],
    ])('explains %s without offering save', async (reason, expectation) => {
        tasks.taskModelOptions.mockResolvedValue({ ...task, reason, options: [] });
        renderWithProviders(<TaskModelPicker taskId={17} onSelect={vi.fn()} />);
        expect(await screen.findByText(expectation)).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Save planned model' })).not.toBeInTheDocument();
        expect(tasks.getDetail).not.toHaveBeenCalled();
        expect(tasks.saveTaskModel).not.toHaveBeenCalled();
    });

    it('reloads a stale choice and requires an explicit new selection', async () => {
        tasks.taskModelOptions.mockResolvedValueOnce({ ...task, options: [option] }).mockResolvedValue({
            ...task, version: 9, options: [{ ...option, revision: 'd'.repeat(64) }],
        });
        tasks.saveTaskModel.mockRejectedValueOnce({ response: { status: 409, data: { detail: 'The task changed.' } } });
        const { user } = renderWithProviders(<TaskModelPicker taskId={17} onSelect={vi.fn()} />);
        const choices = await screen.findByLabelText('Agent and model binding');
        await user.selectOptions(choices, '12:37');
        expect(await screen.findByText('Project reviewer approval is needed.')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Save planned model' }));
        expect(await screen.findByText('The task changed.')).toBeVisible();
        expect(choices).toHaveValue('');
        expect(tasks.taskModelOptions).toHaveBeenCalledTimes(2);
        expect(tasks.saveTaskModel).toHaveBeenCalledTimes(1);
    });

    it('loads the next binding page without dropping the first page and shows the effective team', async () => {
        const view = { ...task, team_id: 18, team_source: 'initiative' };
        tasks.taskModelOptions.mockResolvedValueOnce({ ...view, options: [option], next_after_binding_id: 37 })
            .mockResolvedValueOnce({ ...view, options: [other], next_after_binding_id: null });
        const { user } = renderWithProviders(<TaskModelPicker taskId={17} projectId={5} onSelect={vi.fn()} />);
        await user.click(await screen.findByRole('button', { name: 'Load more bindings' }));
        expect(await screen.findByRole('option', { name: /Second Builder/ })).toBeVisible();
        expect(screen.getByRole('option', { name: /Binding #37/ })).toBeVisible();
        expect(screen.getByText('Project #5 · Initiative team #18')).toBeVisible();
        expect(tasks.taskModelOptions).toHaveBeenLastCalledWith(17, 37, expect.any(AbortSignal));
    });
});
