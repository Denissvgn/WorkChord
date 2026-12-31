import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { TaskForm } from './TaskForm';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { emptyTaskBrief } from './taskEditorContract';
import type { WorkTemplate } from '../../types/template';
import type { Task } from '../../types/task';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }));
vi.mock('../../services/api', () => ({ default: api }));
// The panels of a saved task read their own records, which the tests of the form's fields leave out.
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: () => null }));
vi.mock('./TaskApprovalsPanel', () => ({ TaskApprovalsPanel: () => null }));

describe('task template application', () => {
    beforeEach(() => {
        api.get.mockReset();
        api.post.mockReset();
        api.post.mockResolvedValue({ data: { id: 42 } });
    });

    const configure = (template: WorkTemplate) => {
        api.get.mockImplementation(async (path: string) => {
            if (path.startsWith('/templates')) return { data: [template] };
            if (path === '/projects') return { data: [{ id: 1, name: 'Project' }] };
            if (path === '/projects/page') return { data: { items: [{ id: 1, name: 'Project' }], has_more: false, upper_id: 1, next_after_id: null } };
            if (path === '/tasks/owner-options') return { data: { items: [], has_more: false } };
            if (path === '/tasks/lookup') return { data: { items: [], has_more: false } };
            return { data: [] };
        });
    };

    const template = (payload: WorkTemplate['default_payload'] = {}): WorkTemplate => ({
        id: 7, name: 'Delivery template', template_type: 'task', default_title: 'New deliverable',
        default_description: 'Legacy context', default_checklist: [], default_payload: payload,
        default_labels: [], is_active: true, sort_order: 0, created_at: '', updated_at: '',
    });

    it('saves the canonical brief instead of overwriting it with legacy defaults', async () => {
        const brief = { ...emptyTaskBrief(), goal: 'Canonical goal', context: 'Canonical context',
            scope: 'Bounded delivery', exclusions: 'Excluded work', verification: 'Inspect output', artifact_expectations: 'A report',
            acceptance_criteria: [{ id: 'template-criterion', revision: 4, text: 'Canonical result', verification: 'Independent check' }] };
        const source = template({ brief });
        configure(source);
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.click(await screen.findByRole('button', { name: 'More' }));
        await user.selectOptions(await screen.findByRole('combobox', { name: 'Template' }), '7');
        expect(screen.getByRole('textbox', { name: 'Goal' })).toHaveValue('Canonical goal');
        expect(screen.getByRole('textbox', { name: 'Criterion 1' })).toHaveValue('Canonical result');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalled());
        const [path, saved] = api.post.mock.calls[0];
        expect(path).toBe('/projects/1/backlog');
        expect(saved.brief).toEqual({ ...brief, acceptance_criteria: [
            { ...brief.acceptance_criteria[0], id: expect.any(String), revision: 1 },
        ] });
        expect(saved.brief.acceptance_criteria[0].id).not.toBe('template-criterion');
        expect(source.default_payload.brief).toEqual(brief);
    });

    it('adapts a legacy template into the same canonical save contract', async () => {
        const source = { ...template(), default_checklist: ['Legacy criterion'] };
        configure(source);
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.click(await screen.findByRole('button', { name: 'More' }));
        await user.selectOptions(await screen.findByRole('combobox', { name: 'Template' }), '7');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalled());
        expect(api.post.mock.calls[0][1].brief).toMatchObject({ goal: 'New deliverable', context: 'Legacy context',
            acceptance_criteria: [{ id: expect.any(String), revision: 1, text: 'Legacy criterion', verification: '' }] });
    });

    it('starts a new task with no priority and leaves it to the server default', async () => {
        configure(template());
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} initialTitle="Captured title" onSuccess={vi.fn()} onCancel={vi.fn()} />);
        expect(await screen.findByRole('textbox', { name: /Task title/i })).toHaveValue('Captured title');
        await user.click(screen.getByRole('button', { name: 'More' }));
        const priority = screen.getByRole('spinbutton', { name: 'Priority' });
        expect(priority).toHaveValue(null);
        expect(priority).toHaveAttribute('placeholder', 'Not set');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalled());
        expect(JSON.parse(JSON.stringify(api.post.mock.calls[0][1]))).not.toHaveProperty('priority');
    });

    it('writes the fraction of a working day with a decimal comma in Russian', async () => {
        configure(template());
        await changeAppLanguage('ru');
        try {
            const task = { id: 5, iteration_id: null, project_id: 1, title: 'Estimate check', status: 'planned', priority: 2, version: 1, effort_days: null, effort_hours: 10,
                nominal_day_hours: 7.5, dependencies: [], children: [], tags: [], external_links: [], request_count: 0, sort_order: 0,
                agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] } } as unknown as Task;
            renderWithProviders(<TaskForm initialData={task} iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
            expect(await screen.findByText('= 1,33 дн. по 7,5 ч. в день')).toBeInTheDocument();
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('edits effort in hours and saves the hours value', async () => {
        configure(template());
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        const effort = await screen.findByRole('spinbutton', { name: 'Effort (hours)' });
        expect(screen.queryByRole('spinbutton', { name: 'Effort (days)' })).not.toBeInTheDocument();
        expect(screen.getByText('= n days at 8 hours per day')).toBeInTheDocument();
        await user.clear(effort);
        await user.type(effort, '12');
        expect(screen.getByText('= 1.5 days at 8 hours per day')).toBeInTheDocument();
        await user.type(screen.getByRole('textbox', { name: 'Task title' }), 'Estimate check');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalled());
        expect(api.post.mock.calls[0][1].effort_hours).toBe(12);
    });

    it('does not blindly create again after an uncertain result without a current comparison', async () => {
        configure(template());
        api.post.mockRejectedValueOnce(new TypeError('No verified response'));
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.type(await screen.findByRole('textbox', { name: /Task title/i }), 'Possibly created work');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await screen.findByText('Failed to create task');
        expect(screen.getByRole('button', { name: 'Create task' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Reload current server work' }));
        await user.click(await screen.findByRole('button', { name: 'I compared current work; resume this draft' }));
        expect(screen.getByRole('button', { name: 'Create task' })).toBeEnabled();
        expect(api.post).toHaveBeenCalledTimes(1);
    });

    it('holds both write targets after an unknown triage outcome and compares triage before resuming', async () => {
        configure(template());
        api.post.mockRejectedValueOnce(new TypeError('No verified response'));
        const { user } = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.type(await screen.findByRole('textbox', { name: /Task title/i }), 'Uncertain intake');
        await user.click(screen.getByRole('button', { name: 'More' }));
        await user.type(screen.getByRole('spinbutton', { name: 'Priority' }), '3');
        await user.type(screen.getByRole('textbox', { name: 'Add custom label' }), 'intake{Enter}');
        await user.click(screen.getByRole('button', { name: 'Send to Triage' }));
        await screen.findByText('Failed to create triage item');
        expect(screen.getByRole('button', { name: 'Send to Triage' })).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Create task' })).toBeDisabled();
        const callsBeforeReload = api.get.mock.calls.length;
        await user.click(screen.getByRole('button', { name: 'Reload current server work' }));
        await screen.findByRole('button', { name: 'I compared current work; resume this draft' });
        const reloadCalls = api.get.mock.calls.slice(callsBeforeReload).map(([path]) => path);
        expect(reloadCalls.some(path => path.startsWith('/triage?'))).toBe(true);
        expect(reloadCalls.some(path => path === '/tasks/lookup')).toBe(false);
        expect(api.post).toHaveBeenCalledTimes(1);
    });

    it('does not notify an obsolete route when a delayed create completes after unmount', async () => {
        configure(template());
        let finish!: (value: unknown) => void;
        api.post.mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
        const completed = vi.fn();
        const view = renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={completed} onCancel={vi.fn()} />);
        await view.user.type(await screen.findByRole('textbox', { name: /Task title/i }), 'Deferred creation');
        await view.user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(finish).toBeTypeOf('function'));
        view.unmount();
        await act(async () => finish({ data: { id: 44 } }));
        expect(completed).not.toHaveBeenCalled();
    });
    it('retains the opening iteration revision when a live reference query advances', async () => {
        configure(template());
        const original = api.get.getMockImplementation()!;
        const iteration = { id: 1, name: 'Observed window', revision: 1, nominal_day_hours: 8, project_id: 1, project: { id: 1, name: 'Project' } };
        api.get.mockImplementation(async (path: string) => {
            if (path === '/iterations/1') return { data: iteration };
            if (path === '/tasks/planning-inputs/iteration/1/context') return { data: { kind: 'iteration', resource_id: 1, resource: iteration, complete: true, expected_revisions: { 1: 1 } } };
            return original(path);
        });
        const { user, queryClient } = renderWithProviders(<TaskForm iterationId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.type(await screen.findByRole('textbox', { name: /Task title/i }), 'Pinned aggregate draft');
        await act(async () => { queryClient.setQueryData(['iteration', 1], { ...iteration, revision: 9 }); });
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalled());
        expect(api.post.mock.lastCall?.[0]).toBe('/iterations/1/tasks');
        expect(api.post.mock.lastCall?.[1].expected_revision).toBe(1);
    });

});

describe('the create form', () => {
    const iteration = { id: 2, name: 'November', revision: 3, nominal_day_hours: 8, project_id: 1, project: { id: 1, name: 'Calendar' } };
    const person = { id: 7, name: 'Sam', profile_id: 8, profile: { profile_kind: 'human' } };
    const kit = { id: 7, name: 'Delivery template', template_type: 'task', default_title: 'Kit', default_description: '', default_checklist: [],
        default_payload: {}, default_labels: [], is_active: true, sort_order: 0, created_at: '', updated_at: '' };

    beforeEach(() => {
        api.get.mockReset();
        api.post.mockReset();
        api.post.mockResolvedValue({ data: { id: 42, title: 'Ship it' } });
        api.get.mockImplementation(async (path: string) => {
            if (path === '/iterations/2') return { data: iteration };
            if (path === '/projects/1') return { data: iteration.project };
            if (path === '/actor-directory') return { data: { items: [], required: false, roster_complete: true, next_offset: null } };
            if (path === '/iterations/2/team') return { data: [person] };
            if (path.startsWith('/templates')) return { data: [kit] };
            if (path.endsWith('/workload')) return { data: { workload_percent: 40 } };
            if (path === '/tasks/planning-inputs/iteration/2/context') return { data: { kind: 'iteration', resource_id: 2, resource: iteration, complete: true, expected_revisions: { 2: 3 } } };
            if (path === '/projects/page') return { data: { items: [iteration.project], has_more: false, upper_id: 1 } };
            if (path === '/tasks/owner-options' || path === '/tasks/lookup') return { data: { items: [], has_more: false } };
            return { data: [] };
        });
    });

    const fieldsShown = () => [
        ...screen.queryAllByRole('textbox'), ...screen.queryAllByRole('combobox'), ...screen.queryAllByRole('spinbutton'),
        ...screen.queryAllByRole('checkbox'),
    ];

    it('saves a new task from title, assignee and effort, with four fields and the brief before More is opened', async () => {
        const onSuccess = vi.fn();
        const { user } = renderWithProviders(<TaskForm iterationId={2} onSuccess={onSuccess} onCancel={vi.fn()} />);
        const title = await screen.findByRole('textbox', { name: 'Task title' });
        const assignee = await screen.findByRole('combobox', { name: 'Assignee' });
        await screen.findByRole('option', { name: /Sam/ });
        const effort = screen.getByRole('spinbutton', { name: 'Effort (hours)' });
        const goal = screen.getByRole('textbox', { name: 'Goal' });

        // The title, the assignee, the effort and the brief's goal are the whole form until More is opened.
        expect(fieldsShown()).toHaveLength(4);
        expect(fieldsShown()).toEqual(expect.arrayContaining([title, goal, assignee, effort]));
        expect(screen.getByRole('button', { name: 'Add criterion' })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Optional AI assistance' })).toBeInTheDocument();
        for (const name of ['Project', 'Milestone', 'Earliest start', 'Due by', 'Labels', 'Template', 'Owner']) {
            expect(screen.queryByLabelText(name)).not.toBeInTheDocument();
        }
        expect(screen.getByRole('button', { name: 'More' })).toHaveAttribute('aria-expanded', 'false');

        await user.type(title, 'Ship it');
        await user.selectOptions(assignee, '7');
        await user.type(effort, '6');
        await user.click(screen.getByRole('button', { name: 'Create task' }));
        await waitFor(() => expect(api.post).toHaveBeenCalledWith('/iterations/2/tasks', expect.objectContaining({
            title: 'Ship it', assignee_id: 7, effort_hours: 6, expected_revision: 3,
        })));
        await waitFor(() => expect(onSuccess).toHaveBeenCalled());
    });

    it('keeps every other field of a new task under More', async () => {
        const { user } = renderWithProviders(<TaskForm iterationId={2} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.click(await screen.findByRole('button', { name: 'More' }));
        expect(screen.getByRole('button', { name: 'More' })).toHaveAttribute('aria-expanded', 'true');
        await screen.findByRole('combobox', { name: 'Template' });
        for (const name of ['Project', 'Milestone', 'Earliest start', 'Due by', 'Owner', 'Priority', 'Optional task', 'Deferred', 'Context', 'Scope', 'Out of scope', 'Verification approach', 'Expected artifacts']) {
            expect(screen.getByLabelText(name)).toBeInTheDocument();
        }
        expect(screen.getByText('Waits for')).toBeInTheDocument();
        expect(screen.getByText('Labels')).toBeInTheDocument();
    });
});

describe('the readiness badge of the edit form', () => {
    it('repeats no acceptance for work whose pass no longer counts', async () => {
        api.get.mockReset();
        api.get.mockImplementation(async () => ({ data: [] }));
        const current = { id: 42, title: 'Held work', version: 3, status: 'resolved', iteration_id: null, project_id: 1, parent_id: null, priority: 3,
            effort_days: 2, effort_hours: 16, tags: ['agent'], dependencies: [], children: [], external_links: [], brief: null, is_composite: false,
            accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('unassigned'),
            agent_readiness: { stage: 'waiting_on_merge', stage_reason: 'Work is accepted and waits only for its delivery merge.', is_ready: false, blockers: [], warnings: [], criteria: [] },
        } as unknown as Task;
        renderWithProviders(<TaskForm iterationId={null} initialData={current} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        expect((await screen.findAllByText('Awaiting review')).length).toBeGreaterThan(0);
        expect(screen.queryByText(/Work is accepted/)).not.toBeInTheDocument();
    });
});

describe('accepted work in the full editor', () => {
    const WAITS = 'Work is accepted and waits only for its delivery merge';
    beforeEach(() => { api.get.mockReset(); api.get.mockResolvedValue({ data: [] }); });

    it.each([['open', 'Accepted, awaiting merge', true], ['merged', 'Accepted, awaiting closure', false]] as const)(
        'reads with the merge %s as %s, in its status line and readiness badge', async (merge, words, saysItWaitsForMerge) => {
            const task = { id: 5, iteration_id: null, project_id: 1, title: 'Import holidays', status: 'resolved', priority: 2, version: 1,
                effort_days: 1, effort_hours: 8, dependencies: [], children: [], tags: ['agent'], external_links: [], request_count: 0, sort_order: 0,
                accepted_awaiting_merge: true, delivery_evidence: deliveryEvidence('approved', { merge: { state: merge } }),
                agent_readiness: { is_ready: false, stage: 'waiting_on_merge', stage_reason: WAITS, blockers: [], warnings: [], criteria: [] },
            } as unknown as Task;
            renderWithProviders(<TaskForm initialData={task} iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />);
            // The badge of the editor is an open panel; the status line repeats the state.
            const panel = (await screen.findByText(i18n.t('surfaces.taskReadiness.explanation'))).closest('section')!;
            expect(panel).toHaveTextContent(words);
            expect(screen.getAllByRole('status').some(status => status.textContent === words)).toBe(true);
            expect(screen.queryByText(WAITS) !== null).toBe(saysItWaitsForMerge);
        });
});
