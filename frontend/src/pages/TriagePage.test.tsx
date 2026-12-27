import { resolve } from 'node:path';
import { readdirSync, readFileSync } from 'node:fs';
import { screen, waitFor, within } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { expectPageChrome } from '../test/pageChrome';
import { renderWithProviders } from '../test/renderWithProviders';
import { memberIdentity } from '../test/identityFixtures';
import TriagePage from './TriagePage';
import { sourceLinkHref } from '../utils/safeUrl';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import { TaskForm } from '../components/tasks/TaskForm';
import { TriageActionModal } from '../components/triage/TriageActionModal';
import { ConvertTriageDrawer } from '../components/triage/ConvertTriageDrawer';
import type { TriageItem } from '../types/triage';
import type { Iteration } from '../types/iteration';
import type { Project } from '../types/project';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }));
vi.mock('../services/api', () => ({ default: api }));
const project = { id: 1, name: 'Calendar' } as Project;
const iteration = { id: 2, name: 'November', nominal_day_hours: 8, project_id: 1, project, start_date: '2026-11-01' } as unknown as Iteration;
const item: TriageItem = {
    id: 7, title: 'Import holidays', description: 'Calendar request', source: 'email', status: 'new',
    labels: ['calendar'], metadata_json: {}, iteration_hint_id: 2, project_hint_id: 1,
    request_count: 0, created_at: '2026-11-01T10:00:00Z', updated_at: '2026-11-01T10:00:00Z',
};
const secondItem = { ...item, id: 8, title: 'Improve search', labels: ['search'], source: 'web' };
/** Fills the planning fields the drawer requires: project, one label and a priority. */
const fillPlanningFields = async (user: ReturnType<typeof renderWithProviders>['user'], drawer: HTMLElement) => {
    await user.selectOptions(within(drawer).getByRole('combobox', { name: 'Suggested project' }), '1');
    await user.type(within(drawer).getByRole('spinbutton', { name: 'Suggested priority' }), '5');
    await user.type(within(drawer).getByRole('textbox', { name: 'Add custom label' }), 'calendar{Enter}');
};
beforeEach(() => {
    api.get.mockReset(); api.post.mockReset();
    api.get.mockImplementation(async (path: string) => {
        if (path === '/iterations/page') return { data: { items: [iteration], has_more: false, upper_id: 2 } };
        if (path === '/iterations/2') return { data: iteration };
        if (path === '/projects/page') return { data: { items: [project], has_more: false, upper_id: 1 } };
        if (path === '/tasks/owner-options' || path === '/tasks/lookup') return { data: { items: [], has_more: false } };
        if (path.includes('/duplicate-suggestions')) return { data: { triage_item_id: 7, triage_items: [], tasks: [] } };
        if (path.startsWith('/triage?')) return { data: [item, secondItem] };
        return { data: [] };
    });
    api.post.mockResolvedValue({ data: item });
});

describe('Triage shared page parts', () => {
    it('passes expectPageChrome with loaded requests and keeps every part within 500 lines', async () => {
        const { container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        expectPageChrome(container);
        expect(screen.getAllByTestId('page-toolbar')).toHaveLength(1);
        expect(screen.getByRole('button', { name: 'Waiting' })).toHaveAttribute('aria-pressed', 'true');
        expect(screen.getByRole('button', { name: 'Convert' })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Accept' })).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Decline' })).not.toBeInTheDocument();
        const root = resolve(process.cwd(), 'src/components/triage');
        const files = readdirSync(root).map(name => resolve(root, name));
        files.push(resolve(process.cwd(), 'src/pages/TriagePage.tsx'));
        for (const path of files) expect(readFileSync(path, 'utf8').trimEnd().split('\n').length, path).toBeLessThanOrEqual(500);
    });
    it('shows removable status, source and label chips and preserves the list query contract', async () => {
        const base = api.get.getMockImplementation()!;
        api.get.mockImplementation(async (path: string) => {
            // The server matches the label before paging; the page shows only what it returns.
            if (path.startsWith('/triage?') && new URLSearchParams(path.slice('/triage?'.length)).getAll('label').length) return { data: [item] };
            return base(path);
        });
        const { user } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.selectOptions(screen.getByRole('combobox', { name: 'Status' }), 'accepted');
        await user.selectOptions(screen.getByRole('combobox', { name: 'Source' }), 'email');
        await user.selectOptions(screen.getByRole('combobox', { name: 'Labels' }), 'calendar');
        await waitFor(() => expect(api.get).toHaveBeenCalledWith('/triage?active=true&status=accepted&source=email&label=calendar&limit=100'));
        await waitFor(() => expect(screen.queryByRole('row', { name: /Improve search/ })).not.toBeInTheDocument());
        // The label options come from the full list, not from the filtered page.
        expect(within(screen.getByRole('combobox', { name: 'Labels' })).getByRole('option', { name: 'search' })).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Remove filter Labels: calendar' }));
        expect(await screen.findByRole('row', { name: /Improve search/ })).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'All' }));
        await waitFor(() => expect(api.get).toHaveBeenCalledWith('/triage?active=false&status=accepted&source=email&limit=100'));
        await user.click(screen.getByRole('button', { name: 'Clear' }));
        expect(screen.getByRole('button', { name: 'Waiting' })).toHaveAttribute('aria-pressed', 'true');
        expect(screen.queryByRole('list', { name: 'Active filters' })).not.toBeInTheDocument();
    });
    it('opens the same request drawer from New request and the first list row More fields', async () => {
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        const capture = container.querySelector('form')!;
        expect(capture.parentElement?.contains(screen.getByRole('table'))).toBe(true);
        await user.type(within(capture).getByRole('textbox'), 'Customer note');
        await user.click(within(capture).getByRole('button', { name: 'More fields' }));
        let drawer = screen.getByRole('dialog', { name: 'New request' });
        expect(drawer.tagName).toBe('ASIDE');
        expect(within(drawer).getByRole('textbox', { name: 'Title' })).toHaveValue('Customer note');
        await user.click(within(drawer).getByRole('button', { name: 'Cancel' }));
        await user.click(within(container).getByRole('button', { name: 'New request' }));
        drawer = screen.getByRole('dialog', { name: 'New request' });
        expect(within(drawer).getByRole('textbox', { name: 'Title' })).toHaveValue('');
        await user.type(within(drawer).getByRole('textbox', { name: 'Title' }), 'New customer request');
        await fillPlanningFields(user, drawer);
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        await waitFor(() => expect(api.post).toHaveBeenCalledWith('/triage', expect.objectContaining({
            title: 'New customer request', project_hint_id: 1, priority_hint: 5, labels: ['calendar'],
        })));
    });
    it('marks the planning fields required and refuses to file without them, naming each missing field', async () => {
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.click(within(container).getByRole('button', { name: 'New request' }));
        const drawer = screen.getByRole('dialog', { name: 'New request' });
        expect(within(drawer).getByRole('combobox', { name: /Suggested project/ })).toBeRequired();
        expect(within(drawer).getByRole('spinbutton', { name: /Suggested priority/ })).toBeRequired();
        await user.type(within(drawer).getByRole('textbox', { name: 'Title' }), 'Unfiled request');
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        expect(await within(drawer).findByText('Choose a project.')).toHaveAttribute('role', 'alert');
        expect(within(drawer).getByText('Add at least one label.')).toBeInTheDocument();
        expect(within(drawer).getByText('Enter a priority from 1 to 10.')).toBeInTheDocument();
        expect(api.post).not.toHaveBeenCalledWith('/triage', expect.anything());
        await user.type(within(drawer).getByRole('spinbutton', { name: 'Suggested priority' }), '11');
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        expect(within(drawer).getByText('Enter a priority from 1 to 10.')).toBeInTheDocument();
        expect(api.post).not.toHaveBeenCalledWith('/triage', expect.anything());
    });
    it('shows the server refusal at the top of the drawer when it names the missing fields', async () => {
        api.post.mockRejectedValueOnce({ response: { status: 400, data: { detail:
            'Triage item is missing required fields: labels (at least one). Valid projects (id: name): 1: Calendar. Existing labels: calendar.' } } });
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.click(within(container).getByRole('button', { name: 'New request' }));
        const drawer = screen.getByRole('dialog', { name: 'New request' });
        await user.type(within(drawer).getByRole('textbox', { name: 'Title' }), 'Server refused');
        await fillPlanningFields(user, drawer);
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        expect(await within(drawer).findByText(/missing required fields: labels \(at least one\)/)).toBeInTheDocument();
    });
    it('shows the named source link refusal beside the Source URL field', async () => {
        api.post.mockRejectedValueOnce({ response: { status: 400, data: { detail: {
            code: 'intake_source_link_not_allowed', field: 'source_url',
            message: 'Source link is not allowed: Private, local, or reserved IP targets are not allowed.',
            next_step: 'Use a public http(s) link, or clear the source link.',
        } } } });
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.click(within(container).getByRole('button', { name: 'New request' }));
        const drawer = screen.getByRole('dialog', { name: 'New request' });
        await user.type(within(drawer).getByRole('textbox', { name: 'Title' }), 'Board request');
        await fillPlanningFields(user, drawer);
        await user.type(within(drawer).getByLabelText('Source URL'), 'http://192.168.1.20/board/7');
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        const field = await within(drawer).findByText(/Source link is not allowed.*Use a public http\(s\) link/);
        expect(field).toHaveAttribute('role', 'alert');
        expect(within(drawer).getByLabelText('Source URL')).toHaveAttribute('aria-invalid', 'true');
        expect(within(drawer).getAllByRole('alert')).toHaveLength(1);
    });
    it('lets a relative source link be submitted and only links safe paths', async () => {
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.click(within(container).getByRole('button', { name: 'New request' }));
        const drawer = screen.getByRole('dialog', { name: 'New request' });
        await user.type(within(drawer).getByRole('textbox', { name: 'Title' }), 'Local page');
        await fillPlanningFields(user, drawer);
        await user.type(within(drawer).getByLabelText('Source URL'), '/tasks?project=6');
        await user.click(within(drawer).getByRole('button', { name: 'Create request' }));
        await waitFor(() => expect(api.post).toHaveBeenCalledWith('/triage', expect.objectContaining({ source_url: '/tasks?project=6' })));
        expect(sourceLinkHref('/tasks?project=6')).toBe('/tasks?project=6');
        for (const bad of ['/\t/evil.com', '//evil.com', '/a\\b', '/a b']) expect(sourceLinkHref(bad)).toBeUndefined();
    });
    it('says what became of the source link after a conversion', async () => {
        const note = 'The source link pointed at this instance and was carried over as the relative path /tasks?project=6.';
        api.post.mockResolvedValueOnce({ data: {
            triage_item: { ...item, status: 'converted', converted_task_id: 9 },
            task: { id: 9, title: item.title },
            source_link: { action: 'rewritten', original: 'http://127.0.0.1:8480/tasks?project=6', task_source_url: '/tasks?project=6', message: note },
        } });
        const { user } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        await user.click(screen.getByRole('button', { name: 'Convert' }));
        const drawer = await screen.findByRole('dialog');
        await user.type(within(drawer).getByLabelText('Effort (hours)'), '4');
        await user.click(within(drawer).getByRole('button', { name: 'Convert' }));
        expect(await screen.findByText(note)).toBeInTheDocument();
    });
    it.each([
        ['Accept', 'Accept request', '/accept'], ['Decline', 'Decline request', '/decline'],
        ['Snooze', 'Snooze request', '/snooze'], ['Ask for clarification', 'Ask for clarification', '/snooze'],
    ])('preserves the %s disposition request', async (action, dialogTitle, endpoint) => {
        const { user, container } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        if (action !== 'Accept') await user.click(screen.getByRole('button', { name: 'More actions' }));
        await user.click(screen.getByRole(action === 'Accept' ? 'button' : 'menuitem', { name: action }));
        const dialog = screen.getByRole('dialog', { name: dialogTitle });
        expect(dialog.tagName).not.toBe('ASIDE');
        await user.type(within(dialog).getByRole('textbox'), 'Reviewed');
        await user.click(within(dialog).getByRole('button', { name: action }));
        const payload = endpoint === '/snooze' ? { reason: 'Reviewed', snoozed_until: expect.any(String) } : { reason: 'Reviewed' };
        await waitFor(() => expect(api.post).toHaveBeenCalledWith(`/triage/7${endpoint}`, payload));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expectPageChrome(container);
    });
    it.each([
        { record: 'untouched', seed: 'triage_needs_triage', name: 'Needs triage', en: 'Needs triage', ru: 'Ждут решения' },
        { record: 'untouched', seed: 'triage_agent_discovery', name: 'Agent discoveries', en: 'Agent discoveries', ru: 'Находки агентов' },
        { record: 'renamed', seed: 'triage_needs_triage', name: 'Sort these', en: 'Sort these', ru: 'Sort these' },
    ].flatMap(view => (['en', 'ru'] as const).map(language => ({ ...view, language, shown: view[language] }))))(
        'names the $record $seed view it was opened with in $language', async ({ seed, name, language, shown }) => {
            await changeAppLanguage(language);
            const base = api.get.getMockImplementation()!;
            api.get.mockImplementation(async (path: string) => path === '/saved-views/5' ? { data: {
                id: 5, seed_key: seed, name, view_type: 'triage', scope: 'system', is_valid: true, schema_version: 2,
                filters_json: {}, sort_json: {}, columns_json: {}, created_at: '2026-11-01T10:00:00Z', updated_at: '2026-11-01T10:00:00Z',
            } } : base(path));
            renderWithProviders(<TriagePage />, { initialEntries: ['/triage?view=5'] });
            const label = language === 'ru' ? 'Сохранённое представление' : 'Saved view';
            expect(await screen.findByText(new RegExp(`^${label}: `), { selector: 'p' })).toHaveTextContent(new RegExp(`^${label}: ${shown}$`));
        });

    it('restores the labels and needs-details filters of a saved triage view and asks the server for them', async () => {
        const base = api.get.getMockImplementation()!;
        api.get.mockImplementation(async (path: string) => path === '/saved-views/5' ? { data: {
            id: 5, name: 'Calendar gaps', view_type: 'triage', scope: 'shared', is_valid: true, schema_version: 1,
            filters_json: { active: true, statuses: [], q: '', source: '', labels: ['calendar'], needs_details: true },
            sort_json: {}, columns_json: {}, created_at: '2026-11-01T10:00:00Z', updated_at: '2026-11-01T10:00:00Z',
        } } : base(path));
        renderWithProviders(<TriagePage />, { initialEntries: ['/triage?view=5'] });
        await waitFor(() => expect(api.get).toHaveBeenCalledWith('/triage?active=true&needs_details=true&label=calendar&limit=100'));
        expect(await screen.findByRole('button', { name: 'Remove filter Labels: calendar' })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Remove filter Details: Needs details' })).toBeInTheDocument();
    });

    it('asks the server for the requests needing details and marks them', async () => {
        const base = api.get.getMockImplementation()!;
        const needing = { ...item, needs_details: true };
        const closed = { ...secondItem, id: 9, title: 'Old request', status: 'converted' as const, needs_details: true };
        api.get.mockImplementation(async (path: string) => {
            if (!path.startsWith('/triage?')) return base(path);
            // The server applies the filter before paging, so the page shows only what it returns.
            if (new URLSearchParams(path.slice('/triage?'.length)).get('needs_details') === 'true') return { data: [needing] };
            return { data: [needing, { ...secondItem, needs_details: false }, closed] };
        });
        const { user } = renderWithProviders(<TriagePage />);
        await screen.findByRole('heading', { name: item.title });
        expect(within(screen.getByRole('row', { name: /Import holidays/ })).getByText('Needs details')).toBeInTheDocument();
        expect(screen.getByRole('row', { name: /Improve search/ })).toBeInTheDocument();
        expect(within(screen.getByRole('row', { name: /Old request/ })).queryByText('Needs details')).not.toBeInTheDocument();
        await user.selectOptions(screen.getByRole('combobox', { name: 'Details' }), 'needs');
        await waitFor(() => expect(api.get).toHaveBeenCalledWith('/triage?active=true&needs_details=true&limit=100'));
        await waitFor(() => expect(screen.queryByRole('row', { name: /Improve search/ })).not.toBeInTheDocument());
        expect(screen.queryByRole('row', { name: /Old request/ })).not.toBeInTheDocument();
        expect(screen.getByRole('row', { name: /Import holidays/ })).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Remove filter Details: Needs details' }));
        expect(await screen.findByRole('row', { name: /Improve search/ })).toBeInTheDocument();
    });
    it('names the missing fields when a new task is sent to triage, and sends them when present', async () => {
        const { user } = renderWithProviders(<TaskForm iterationId={null} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await screen.findByRole('textbox', { name: 'Task title' });
        await user.type(screen.getByRole('textbox', { name: 'Task title' }), 'Send me');
        await user.click(screen.getByRole('button', { name: 'Send to Triage' }));
        expect(await screen.findByText(/Choose a project\. Add at least one label\. Enter a priority from 1 to 10\./)).toBeInTheDocument();
        expect(api.post).not.toHaveBeenCalledWith('/triage', expect.anything());
        // The refusal opens the More section so the missing fields are on screen.
        expect(screen.getByRole('combobox', { name: 'Project' })).toBeVisible();
        expect(screen.getByRole('spinbutton', { name: 'Priority' })).toBeVisible();
        expect(screen.getByRole('textbox', { name: 'Add custom label' })).toBeVisible();
        await user.selectOptions(screen.getByRole('combobox', { name: 'Project' }), '1');
        await user.type(screen.getByRole('spinbutton', { name: 'Priority' }), '4');
        await user.type(screen.getByRole('textbox', { name: 'Add custom label' }), 'calendar{Enter}');
        await user.click(screen.getByRole('button', { name: 'Send to Triage' }));
        await waitFor(() => expect(api.post).toHaveBeenCalledWith('/triage', expect.objectContaining({
            title: 'Send me', project_hint_id: 1, priority_hint: 4, labels: ['calendar'],
        })));
    });
    it('keeps chrome visible when supporting data fails and offers retry', async () => {
        api.get.mockRejectedValue(new Error('offline'));
        const { container } = renderWithProviders(<TriagePage />);
        await screen.findAllByRole('alert');
        expectPageChrome(container);
        expect(screen.getAllByRole('button', { name: /Retry/ }).length).toBeGreaterThan(0);
    });
});

describe('request conversion shares task creation sections', () => {
    it('shows the same essentials, More section and task field names as task creation', async () => {
        const task = renderWithProviders(<TaskForm iterationId={2} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await screen.findByRole('textbox', { name: 'Task title' });
        const essentialNames = ['Task title', 'Assignee', 'Effort (hours)', 'Goal'];
        for (const name of essentialNames) expect(screen.getByLabelText(name)).toBeInTheDocument();
        expect(screen.getByText('Acceptance criteria', { exact: true })).toBeInTheDocument();
        await task.user.click(screen.getByRole('button', { name: 'More' }));
        const detailNames = ['Context', 'Scope', 'Out of scope', 'Verification approach', 'Expected artifacts', 'Priority'];
        for (const name of detailNames) expect(screen.getByLabelText(name)).toBeInTheDocument();
        for (const name of ['Project', 'Waits for', 'Labels']) expect(screen.getByText(name, { exact: true })).toBeInTheDocument();
        task.unmount();
        const convert = renderWithProviders(<ConvertTriageDrawer item={item} projects={[project]} iterations={[iteration]} selectedIterationId={2}
            isSubmitting={false} onSubmit={vi.fn()} onClose={vi.fn()} />);
        const drawer = screen.getByRole('dialog', { name: 'Convert to task' });
        for (const name of essentialNames) expect(within(drawer).getByLabelText(name)).toBeInTheDocument();
        expect(within(drawer).getByText('Acceptance criteria', { exact: true })).toBeInTheDocument();
        expect(within(drawer).queryByLabelText('Context')).not.toBeInTheDocument();
        await convert.user.click(within(drawer).getByRole('button', { name: 'More' }));
        for (const name of detailNames) expect(within(drawer).getByLabelText(name)).toBeInTheDocument();
        for (const name of ['Project', 'Waits for', 'Labels']) expect(within(drawer).getByText(name, { exact: true })).toBeInTheDocument();
    });
    it('explains the typed effort in the interface language, with the fraction of a working day', async () => {
        await changeAppLanguage('ru');
        try {
            const { user } = renderWithProviders(<ConvertTriageDrawer item={item} projects={[project]} iterations={[{ ...iteration, nominal_day_hours: 7.5 }]} selectedIterationId={2}
                isSubmitting={false} onSubmit={vi.fn()} onClose={vi.fn()} />);
            await user.type(screen.getByLabelText(i18n.t('surfaces.taskForm.effortHours')), '10');
            expect(screen.getByText('= 1,33 дн. по 7,5 ч. в день')).toBeInTheDocument();
        } finally {
            await changeAppLanguage('en');
        }
    });
    it('preserves conversion payloads, effort hours, structured brief and backlog destination', async () => {
        const onSubmit = vi.fn();
        const { user } = renderWithProviders(<ConvertTriageDrawer item={item} projects={[project]} iterations={[iteration]} selectedIterationId={2}
            isSubmitting={false} onSubmit={onSubmit} onClose={vi.fn()} />);
        await user.type(screen.getByLabelText('Effort (hours)'), '16');
        expect(screen.getByText(/2.*8/)).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Convert' }));
        expect(onSubmit).toHaveBeenLastCalledWith(expect.objectContaining({ destination: 'iteration', iteration_id: 2, project_id: 1, title: item.title,
            effort_days: null, effort_hours: 16, tags: item.labels, depends_on: [], brief: expect.objectContaining({ goal: item.title, context: item.description }) }));
        await user.click(screen.getByRole('button', { name: 'More' }));
        await user.selectOptions(screen.getByLabelText('Destination'), 'project_backlog');
        await user.click(screen.getByRole('button', { name: 'Convert' }));
        expect(onSubmit).toHaveBeenLastCalledWith(expect.objectContaining({ destination: 'project_backlog', iteration_id: null, project_id: 1, assignee_id: null }));
    });
});


describe('request action details', () => {
    it.each(['triage', 'task'] as const)('preserves a suggested duplicate of a %s', async targetType => {
        const onSubmit = vi.fn();
        const { user } = renderWithProviders(<TriageActionModal action="duplicate" item={item} allTriageItems={[item, secondItem]}
            iterations={[iteration]} selectedIterationId={2} defaultSnooze="2026-12-01T10:00"
            defaultDuplicate={{ targetType, targetId: targetType === 'triage' ? 8 : 99, title: 'Existing request', iterationId: 2 }}
            isSubmitting={false} onSubmit={onSubmit} onClose={vi.fn()} />);
        if (targetType === 'task') expect(screen.getByRole('checkbox', { name: 'Link this request to the duplicate task' })).toBeChecked();
        await user.type(screen.getByRole('textbox', { name: 'Reason' }), 'Same request');
        await user.click(screen.getByRole('button', { name: 'Mark duplicate' }));
        expect(onSubmit).toHaveBeenCalledWith(targetType === 'triage'
            ? { duplicate_of_id: 8, duplicate_task_id: null, reason: 'Same request' }
            : { duplicate_of_id: null, duplicate_task_id: 99, link_request_to_duplicate_task: true, reason: 'Same request' });
    });

    it('keeps draft application and individual suggestions in the conversion drawer', async () => {
        api.post.mockResolvedValue({ data: { triage_item_id: 7, suggested_title: 'Drafted task', suggested_description: 'Drafted context',
            acceptance_criteria: ['Verified result'], suggested_checklist: ['Inspect output'], risks: ['Check calendar'], is_fallback: true } });
        const onSubmit = vi.fn();
        const { user } = renderWithProviders(<ConvertTriageDrawer item={item} projects={[project]} iterations={[iteration]} selectedIterationId={2}
            isSubmitting={false} onSubmit={onSubmit} onClose={vi.fn()} />);
        await user.click(screen.getByRole('button', { name: 'Draft task details' }));
        await screen.findByText('AI draft preview');
        expect(api.post).toHaveBeenCalledWith('/triage/7/draft-task', { template_id: null, current_title: item.title, current_description: item.description });
        await user.click(screen.getByRole('button', { name: 'Apply suggested title' }));
        expect(screen.getByLabelText('Task title')).toHaveValue('Drafted task');
        await user.click(screen.getAllByRole('button', { name: 'Append to description' })[0]);
        expect(screen.getByLabelText('Criterion 1')).toHaveValue('Verified result');
        await user.click(screen.getByRole('button', { name: 'Apply suggested description' }));
        await user.click(screen.getByRole('button', { name: 'More' }));
        expect(screen.getByLabelText('Context')).toHaveValue('Drafted context');
        await user.click(screen.getByRole('button', { name: 'Apply draft' }));
        await user.click(screen.getByRole('button', { name: 'Convert' }));
        expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ title: 'Drafted task', brief: expect.objectContaining({
            goal: 'Drafted task', context: expect.stringContaining('Drafted context'), acceptance_criteria: [expect.objectContaining({ text: 'Verified result' })],
        }) }));
    });
});

describe('Triage in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const withSuggestion = () => {
        const get = api.get.getMockImplementation()!;
        api.get.mockImplementation(async (path: string) => path.includes('/duplicate-suggestions')
            ? { data: { triage_item_id: 7, triage_items: [{ ...secondItem, target_type: 'triage', target_id: 8, score: 0.9, signals: [] }], tasks: [] } }
            : get(path));
    };

    it('disables every action that changes a request and says why', async () => {
        withSuggestion();
        const { user, container } = renderWithProviders(<TriagePage />, { identity: memberIdentity({ access: 'observe' }) });
        await screen.findByRole('heading', { name: item.title });

        const newRequest = within(container).getByRole('button', { name: 'New request' });
        expect(newRequest).toBeDisabled();
        expect(newRequest).toHaveAccessibleDescription(READ_ONLY);
        const capture = container.querySelector('form')!;
        expect(within(capture).getByRole('textbox')).toBeDisabled();
        expect(within(capture).getByText(READ_ONLY)).toBeVisible();
        for (const name of ['Convert', 'Accept', 'Classify', 'Link request']) {
            const button = screen.getByRole('button', { name });
            expect(button, name).toBeDisabled();
            expect(button, name).toHaveAccessibleDescription(READ_ONLY);
        }
        const mark = await screen.findByRole('button', { name: 'Mark' });
        expect(mark).toBeDisabled();
        expect(mark).toHaveAccessibleDescription(READ_ONLY);

        await user.click(screen.getByRole('button', { name: 'More actions' }));
        for (const name of ['Snooze', 'Ask for clarification', 'Mark duplicate', 'Decline']) {
            const action = screen.getByRole('menuitem', { name });
            expect(action, name).toHaveAttribute('aria-disabled', 'true');
            expect(action, name).toHaveAccessibleDescription(READ_ONLY);
        }
        await user.click(screen.getByRole('menuitem', { name: 'Decline' }));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(api.post).not.toHaveBeenCalled();
    });

    it('leaves the same actions working in an editable session', async () => {
        withSuggestion();
        const { user, container } = renderWithProviders(<TriagePage />, { identity: memberIdentity({ access: 'full' }) });
        await screen.findByRole('heading', { name: item.title });

        expect(within(container).getByRole('button', { name: 'New request' })).toBeEnabled();
        expect(within(container.querySelector('form')!).getByRole('textbox')).toBeEnabled();
        for (const name of ['Convert', 'Accept', 'Classify', 'Link request']) {
            expect(screen.getByRole('button', { name }), name).toBeEnabled();
        }
        expect(await screen.findByRole('button', { name: 'Mark' })).toBeEnabled();
        expect(screen.queryByText(READ_ONLY)).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'More actions' }));
        await user.click(screen.getByRole('menuitem', { name: 'Decline' }));
        expect(screen.getByRole('dialog')).toBeInTheDocument();
    });
});
