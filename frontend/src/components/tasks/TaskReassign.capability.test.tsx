import { beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess } from '../../test/adminAccessMock';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import type { AgentActorRosterItem, AgentModelBinding, ModelCard } from '../../types/agent';
import type { Task } from '../../types/task';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskReassign } from './TaskReassign';

const tasks = vi.hoisted(() => ({ routingCheck: vi.fn(), update: vi.fn(), writeBrief: vi.fn() }));
const scope = vi.hoisted(() => ({ project: vi.fn(), roster: vi.fn(), list: vi.fn() }));
vi.mock('../../services/projectService', () => ({ projectService: { getById: scope.project } }));
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: { ...original.operatingTeamService, roster: scope.roster, list: scope.list } };
});
const agents = vi.hoisted(() => ({ getModelCards: vi.fn(), getModelBindings: vi.fn(), getActorRoster: vi.fn() }));
vi.mock('../../services/taskService', () => ({ taskService: tasks }));
vi.mock('../../services/agentService', () => ({ agentService: agents }));
vi.mock('../../hooks/useAgentAccess', () => ({ useAgentAccess: () => ({ hasAgentKey: true }) }));
vi.mock('../../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess({ hasAdminAccess: false }) }));
vi.mock('../../hooks/useAdminView', () => ({ useAgentAdminSession: () => null }));
vi.mock('../../services/teamService', () => ({
    teamService: { getByIteration: vi.fn().mockResolvedValue([
        { id: 7, name: 'Sam Ortiz', iteration_id: 2, profile_id: 70, profile: { id: 70, profile_kind: 'human' } },
        { id: 9, name: 'Vendor Agent', iteration_id: 2, profile_id: 20, profile: { id: 20, profile_kind: 'agent' } },
    ]) },
}));

const routing = { schema_version: 1 as const, first_rung: { catalog_key: 'old.model', effort: 'high' }, escalation: [], escalate_after_failed_runs: 2 };
const task = {
    id: 312, title: 'Import holidays', status: 'planned', version: 4, priority: 2, effort_days: 3,
    assignee: { id: 7, name: 'Sam Ortiz' }, project_id: 1, iteration_id: 2, dependencies: [], children: [], tags: ['cap:code'],
    brief: { ...emptyTaskBrief(), goal: 'Load holidays.', routing },
} as unknown as Task;

const card = (key: string, name: string, overrides: Partial<ModelCard> = {}) => ({
    id: 1, key, name, provider: 'Alpha', tier_label: null, weights: 'closed', pricing: null, context_window: null, max_output_tokens: null,
    modalities: [], speed: null, benchmarks: [], domain_strengths: [{ domain: 'coding', role: 'default' }], highlights: [], verdict: null,
    verified_on: null, catalog_keys: [`${key}.high`], state: 'active', revision: 1, ...overrides,
}) as ModelCard;
const binding = (id: number, actor_id: number, key: string) => ({
    id, actor_id, model_catalog_id: id, enabled: true, selectable: true, model_catalog_key: key,
    model_catalog: { id, key, effort: 'high', configured_model_alias: key },
    capacity: { status: 'available', reason: null, available_hours: '8' },
}) as unknown as AgentModelBinding;

beforeEach(async () => {
    vi.clearAllMocks();
    await changeAppLanguage('en');
    scope.project.mockResolvedValue({ id: 1, effective_team_id: null });
    scope.roster.mockResolvedValue({ items: [], required: false, roster_complete: true });
    agents.getModelCards.mockResolvedValue([
        card('alpha-large', 'Alpha Large'),
        card('beta-review', 'Beta Review', { domain_strengths: [{ domain: 'review', role: 'default' }] }),
        card('alpha-retired', 'Alpha Retired', { state: 'retired' }),
    ]);
    agents.getActorRoster.mockResolvedValue([
        { id: 1, name: 'vendor', display_name: 'Vendor Agent', enabled: true, profile_id: 20 },
        { id: 2, name: 'outsider', display_name: 'Outsider Agent', enabled: true, profile_id: 99 },
    ] as unknown as AgentActorRosterItem[]);
    agents.getModelBindings.mockResolvedValue([binding(1, 1, 'alpha-large.high'), binding(2, 2, 'alpha-large.high'), binding(3, 1, 'alpha-retired.high')]);
    tasks.routingCheck.mockResolvedValue({ task_id: 312, assignee_id: 9, assignee_publishers: [], assignee_catalog_keys: [], different_publisher_required: false, conflict_mode: 'refuse', structured: true, text_routing: false, consistent: true, issues: [], applied: false });
    // The brief route checks routing against the current assignee, so a new model with a new agent is refused there.
    tasks.writeBrief.mockRejectedValue(Object.assign(new Error('first_rung_not_assignee_model'), { response: { status: 409, data: { detail: { code: 'routing_inconsistent' } } } }));
    // The task update applies the brief, sets the assignee, then checks the routing once.
    tasks.update.mockImplementation(async (_id: number, data: { assignee_id?: number; brief?: Task['brief'] }) => ({ ...task, version: 5, brief: data.brief ?? task.brief, assignee: { id: data.assignee_id ?? 7, name: 'Vendor Agent' } }));
});

const open = async () => {
    const view = renderWithProviders(<TaskReassign task={task} onTaskUpdated={vi.fn()} onPending={vi.fn()} />);
    const picker = await screen.findByRole('button', { name: 'Choose by capability' });
    await waitFor(() => expect(picker).toBeEnabled());
    await view.user.click(picker);
    return view;
};

describe('choosing a model and agent by capability from the routing section', () => {
    it('opens on the task domain and lists agents with their capacity', async () => {
        await open();
        const dialog = await screen.findByRole('dialog');
        expect(await within(dialog).findByRole('listitem', { name: 'Alpha Large' })).toBeVisible();
        expect(within(dialog).getByLabelText('Domain')).toHaveValue('coding');
        expect(within(dialog).queryByRole('listitem', { name: 'Beta Review' })).not.toBeInTheDocument();
        expect(within(dialog).getAllByText('8 h available').length).toBeGreaterThan(0);
    });

    it('fills the assignee and first rung without saving anything until the task is saved', async () => {
        const { user } = await open();
        await user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(await screen.findByText('Alpha Large as first rung, with Vendor Agent as assignee.')).toBeVisible();
        expect(screen.getByRole('combobox', { name: 'Reassign to' })).toHaveValue('9');
        expect(tasks.writeBrief).not.toHaveBeenCalled();
        expect(tasks.update).not.toHaveBeenCalled();

        await user.click(await screen.findByRole('button', { name: 'Save first rung and assignee' }));
        await waitFor(() => expect(tasks.update).toHaveBeenCalledTimes(1));
        expect(tasks.writeBrief).not.toHaveBeenCalled();
        const [id, data] = tasks.update.mock.calls[0];
        expect(id).toBe(312);
        expect(data).toMatchObject({ assignee_id: 9, expected_version: 4 });
        expect(data.brief.routing.first_rung).toMatchObject({ catalog_key: 'alpha-large.high', effort: 'high', harness: 'Vendor Agent' });
    });

    it('keeps the previous harness only when the chosen agent is the current assignee', async () => {
        const same = { ...task, assignee: { id: 9, name: 'Vendor Agent' }, brief: { ...task.brief, routing: { ...routing, first_rung: { catalog_key: 'old.model', harness: 'Claude Code' } } } } as unknown as Task;
        const view = renderWithProviders(<TaskReassign task={same} onTaskUpdated={vi.fn()} onPending={vi.fn()} />);
        const picker = await screen.findByRole('button', { name: 'Choose by capability' });
    await waitFor(() => expect(picker).toBeEnabled());
    await view.user.click(picker);
        await view.user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        await view.user.click(await screen.findByRole('button', { name: 'Save first rung and assignee' }));
        await waitFor(() => expect(tasks.update).toHaveBeenCalledTimes(1));
        expect(tasks.update.mock.calls[0][1].brief.routing.first_rung.harness).toBe('Claude Code');
    });

    it('previews the staged first rung and the chosen assignee together, and saves nothing', async () => {
        const { user } = await open();
        await user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        expect(await screen.findByRole('button', { name: 'Save first rung and assignee' })).toBeEnabled();
        expect(tasks.routingCheck).toHaveBeenCalledTimes(1);
        const [id, assigneeId, proposed] = tasks.routingCheck.mock.calls[0];
        expect([id, assigneeId]).toEqual([312, 9]);
        expect(proposed.first_rung).toMatchObject({ catalog_key: 'alpha-large.high', effort: 'high', harness: 'Vendor Agent' });
        expect(tasks.update).not.toHaveBeenCalled();
    });

    it('shows the server conflict of the staged pair and offers the suggestion before saving', async () => {
        tasks.routingCheck.mockResolvedValue({
            task_id: 312, assignee_id: 9, assignee_publishers: ['alpha'], assignee_catalog_keys: ['alpha-large.high'], different_publisher_required: true,
            conflict_mode: 'refuse', structured: true, text_routing: false, consistent: false, applied: false,
            issues: [{ code: 'reviewer_shares_assignee_publisher', severity: 'conflict', field: 'reviewer', message: 'The reviewer shares the publisher of the new assignee.', catalog_key: 'alpha-review.high' }],
            suggestion: { ...routing, reviewer: { catalog_key: 'beta-review.high' } }, suggested_reviewer: { catalog_key: 'beta-review.high' },
        });
        const { user } = await open();
        await user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        expect(await screen.findByRole('group', { name: 'Routing check' })).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Save first rung and assignee' })).not.toBeInTheDocument();
        expect(await screen.findByRole('button', { name: 'Reassign and use the suggested routing' })).toBeEnabled();
        expect(tasks.update).not.toHaveBeenCalled();
    });

    it('shows no staged first rung for a task without a brief', async () => {
        const view = renderWithProviders(<TaskReassign task={{ ...task, brief: null } as unknown as Task} onTaskUpdated={vi.fn()} onPending={vi.fn()} />);
        const picker = await screen.findByRole('button', { name: 'Choose by capability' });
    await waitFor(() => expect(picker).toBeEnabled());
    await view.user.click(picker);
        await view.user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        expect(screen.queryByText(/as first rung/)).not.toBeInTheDocument();
        expect(screen.getByRole('combobox', { name: 'Reassign to' })).toHaveValue('9');
    });

    it('drops the staged choice when the change is cancelled, saving nothing', async () => {
        const { user } = await open();
        await user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Vendor Agent' }));
        await user.click(await screen.findByRole('button', { name: 'Cancel' }));
        expect(screen.queryByText(/as first rung/)).not.toBeInTheDocument();
        expect(tasks.writeBrief).not.toHaveBeenCalled();
        expect(tasks.update).not.toHaveBeenCalled();
    });

    it('refuses an agent that is not on the iteration team and stages nothing', async () => {
        const { user } = await open();
        await user.click(await screen.findByRole('button', { name: 'Choose Alpha Large with Outsider Agent' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Outsider Agent is not on this iteration');
        expect(screen.queryByText(/as first rung/)).not.toBeInTheDocument();
        expect(screen.getByRole('combobox', { name: 'Reassign to' })).toHaveValue('7');
    });

    it('cannot choose a retired model', async () => {
        await open();
        expect(await screen.findByRole('button', { name: 'Choose Alpha Retired with Vendor Agent' })).toBeDisabled();
    });
});
