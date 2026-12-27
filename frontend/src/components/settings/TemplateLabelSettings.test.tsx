import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Label, LabelGroup } from '../../types/label';
import { renderWithProviders } from '../../test/renderWithProviders';
import { TemplateLabelSettings } from './TemplateLabelSettings';
import { MutationSuccessFeedback } from '../../features/MutationSuccessFeedback';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { EffortValue } from '../tasks/taskRowParts';

const labelServiceMock = vi.hoisted(() => ({
    getGroups: vi.fn(),
    getLabels: vi.fn(),
    createGroup: vi.fn(),
    updateGroup: vi.fn(),
    createLabel: vi.fn(),
    updateLabel: vi.fn(),
}));

const templateServiceMock = vi.hoisted(() => ({
    getAll: vi.fn(),
    getById: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
}));

const toastMock = vi.hoisted(() => ({
    success: vi.fn(),
    error: vi.fn(),
}));

vi.mock('../../services/labelService', () => ({
    labelService: labelServiceMock,
}));

vi.mock('../../services/templateService', () => ({
    templateService: templateServiceMock,
}));

vi.mock('../feedback/toast', async (importOriginal) => {
    const actual = await importOriginal<typeof import('../feedback/toast')>();
    return {
        ...actual,
        useToast: () => toastMock,
    };
});

const labelFixture = (overrides: Partial<Label> = {}): Label => ({
    id: 101,
    slug: 'planning',
    name: 'Planning',
    group_id: 1,
    description: null,
    color: '#2563eb',
    is_active: true,
    sort_order: 10,
    seed_key: null,
    created_at: '2026-07-01T10:00:00Z',
    updated_at: '2026-07-01T10:00:00Z',
    ...overrides,
});

const groupFixture = (overrides: Partial<LabelGroup> = {}): LabelGroup => ({
    id: 1,
    key: 'workflow',
    name: 'Workflow',
    description: null,
    color: '#2563eb',
    is_active: true,
    sort_order: 10,
    seed_key: null,
    labels: [
        labelFixture(),
        labelFixture({
            id: 102,
            slug: 'delivery',
            name: 'Delivery',
            sort_order: 20,
        }),
    ],
    created_at: '2026-07-01T10:00:00Z',
    updated_at: '2026-07-01T10:00:00Z',
    ...overrides,
});

const groupsFixture = () => [
    groupFixture(),
    groupFixture({
        id: 2,
        key: 'governance',
        name: 'Governance',
        color: '#7c3aed',
        sort_order: 20,
        labels: [],
    }),
];

const openLabels = async () => {
    const labelsTab = await screen.findByRole('tab', { name: 'Labels' });
    await act(async () => {
        labelsTab.click();
    });
    expect(await screen.findByRole('tabpanel', { name: 'Labels' })).toBeInTheDocument();
    expect(await screen.findByRole('heading', { name: 'Workflow' })).toBeInTheDocument();
};

/** Rows keep their actions in one menu: open it, then choose the action. */
const rowAction = async (user: ReturnType<typeof renderWithProviders>['user'], row: string, action: string) => {
    await user.click(screen.getByRole('button', { name: `Actions for ${row}` }));
    await user.click(screen.getByRole('menuitem', { name: action }));
};

describe('TemplateLabelSettings hardening', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        templateServiceMock.getAll.mockResolvedValue([]);
        labelServiceMock.getGroups.mockResolvedValue(groupsFixture());
        labelServiceMock.updateGroup.mockImplementation(async (id: number, data: Partial<LabelGroup>) => ({
            ...groupsFixture().find(group => group.id === id)!,
            ...data,
        }));
        labelServiceMock.updateLabel.mockImplementation(async (id: number, data: Partial<Label>) => ({
            ...groupFixture().labels.find(label => label.id === id)!,
            ...data,
        }));
    });

    it('keeps an unrelated group draft and locks the label workspace while archiving', async () => {
        let resolveArchive: ((group: LabelGroup) => void) | undefined;
        labelServiceMock.updateGroup.mockImplementationOnce(() => (
            new Promise<LabelGroup>(resolve => {
                resolveArchive = resolve;
            })
        ));

        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await openLabels();

        await rowAction(user, 'Workflow', 'Edit group');
        const nameField = screen.getByRole('textbox', { name: 'Name' });
        await user.clear(nameField);
        await user.type(nameField, 'Workflow draft');

        await rowAction(user, 'Governance', 'Archive group');

        expect(nameField).toBeDisabled();
        expect(screen.getByRole('tab', { name: 'Templates' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Actions for Workflow' }));
        expect(screen.getByRole('menuitem', { name: 'Archive group' })).toHaveAttribute('aria-disabled', 'true');
        await user.keyboard('{Escape}');

        await act(async () => {
            resolveArchive?.({
                ...groupsFixture()[1],
                is_active: false,
            });
        });

        await waitFor(() => expect(nameField).toBeEnabled());
        expect(nameField).toHaveValue('Workflow draft');
    });

    const seededDescription = 'Readiness category only; exact routing requires one or more explicit profile skills: backend-go, backend-python, backend-rust, frontend-react, mcp-agent-api.';
    const shownInRussian = 'Только категория готовности: для точной маршрутизации у профиля нужно явно указать хотя бы один из навыков: backend-go, backend-python, backend-rust, frontend-react, mcp-agent-api.';

    it.each([
        ['as it was shown', (value: string) => value, seededDescription],
        ['with one character changed', (value: string) => value.slice(0, -1), shownInRussian.slice(0, -1)],
    ])('reads an untouched capability description in Russian, and saves it %s', async (_name, change, stored) => {
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            const capability = labelFixture({ id: 103, slug: 'cap:code', name: 'Code', seed_key: 'label_cap_code', description: seededDescription });
            labelServiceMock.getGroups.mockResolvedValue([groupFixture({ labels: [capability] })]);
            labelServiceMock.updateLabel.mockResolvedValue(capability);
            const { user } = renderWithProviders(<TemplateLabelSettings />);
            await user.click(await screen.findByRole('tab', { name: i18n.t('surfaces.templateLabels.labels') }));
            await user.click(await screen.findByRole('button', { name: i18n.t('surfaces.templateLabels.rowActions', { name: 'Код' }) }));
            await user.click(screen.getByRole('menuitem', { name: i18n.t('surfaces.templateLabels.editLabel') }));

            const description = screen.getByRole('textbox', { name: i18n.t('surfaces.templateLabels.description') });
            expect(description).toHaveValue(shownInRussian);
            fireEvent.change(description, { target: { value: change(shownInRussian) } });
            await user.click(screen.getByRole('button', { name: i18n.t('surfaces.templateLabels.saveLabel') }));

            await waitFor(() => expect(labelServiceMock.updateLabel).toHaveBeenCalledWith(103, expect.objectContaining({ description: stored, name: 'Code' })));
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('keeps an edited capability description word for word in the dialog', async () => {
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            const edited = seededDescription.slice(0, -1);
            const capability = labelFixture({ id: 103, slug: 'cap:code', name: 'Code', seed_key: 'label_cap_code', description: edited });
            labelServiceMock.getGroups.mockResolvedValue([groupFixture({ labels: [capability] })]);
            const { user } = renderWithProviders(<TemplateLabelSettings />);
            await user.click(await screen.findByRole('tab', { name: i18n.t('surfaces.templateLabels.labels') }));
            await user.click(await screen.findByRole('button', { name: i18n.t('surfaces.templateLabels.rowActions', { name: 'Код' }) }));
            await user.click(screen.getByRole('menuitem', { name: i18n.t('surfaces.templateLabels.editLabel') }));

            expect(screen.getByRole('textbox', { name: i18n.t('surfaces.templateLabels.description') })).toHaveValue(edited);
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('keeps an unrelated label draft when another label is archived', async () => {
        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await openLabels();

        await rowAction(user, 'Planning', 'Edit label');
        const nameField = screen.getByRole('textbox', { name: 'Name' });
        await user.clear(nameField);
        await user.type(nameField, 'Planning draft');

        await rowAction(user, 'Delivery', 'Archive label');

        await waitFor(() => {
            expect(labelServiceMock.updateLabel).toHaveBeenCalledWith(102, {
                is_active: false,
            });
        });
        expect(nameField).toHaveValue('Planning draft');
    });

    it('associates every manual editor label with its control', async () => {
        const { user } = renderWithProviders(<TemplateLabelSettings />);

        await user.click(await screen.findByRole('button', { name: 'New template' }));
        expect(screen.getByLabelText('Type')).toBeInTheDocument();
        expect(screen.getByLabelText('Description')).toBeInTheDocument();
        expect(screen.getByLabelText('Default description')).toBeInTheDocument();
        expect(screen.getByLabelText('Checklist')).toBeInTheDocument();
        expect(screen.getByLabelText('Default payload JSON')).toBeInTheDocument();

        await openLabels();
        await rowAction(user, 'Workflow', 'Edit group');
        const groupEditor = screen.getByRole('dialog', { name: 'Edit group' });
        expect(within(groupEditor).getByLabelText('Description')).toBeInTheDocument();
        await user.click(within(groupEditor).getByRole('button', { name: 'Close group form' }));

        await rowAction(user, 'Planning', 'Edit label');
        const labelEditor = screen.getByRole('dialog', { name: 'Edit label' });
        expect(within(labelEditor).getByLabelText('Group')).toBeInTheDocument();
        expect(within(labelEditor).getByLabelText('Description')).toBeInTheDocument();
    });

    it('waits for every reorder request before reporting failure and refetching', async () => {
        let resolveFirstUpdate: ((group: LabelGroup) => void) | undefined;
        let rejectSecondUpdate: ((reason: Error) => void) | undefined;
        labelServiceMock.updateGroup
            .mockImplementationOnce(() => new Promise<LabelGroup>(resolve => {
                resolveFirstUpdate = resolve;
            }))
            .mockImplementationOnce(() => new Promise<LabelGroup>((_resolve, reject) => {
                rejectSecondUpdate = reject;
            }));

        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await openLabels();
        expect(labelServiceMock.getGroups).toHaveBeenCalledTimes(1);

        await rowAction(user, 'Workflow', 'Move down');

        await act(async () => {
            rejectSecondUpdate?.(new Error('ordering conflict'));
            await Promise.resolve();
        });
        expect(toastMock.error).not.toHaveBeenCalled();
        expect(labelServiceMock.getGroups).toHaveBeenCalledTimes(1);

        await act(async () => {
            resolveFirstUpdate?.(groupsFixture()[1]);
        });

        await waitFor(() => {
            expect(toastMock.error).toHaveBeenCalledWith(expect.stringMatching(
                /groupOrderSaveFailed|group order/i,
            ));
            expect(labelServiceMock.getGroups.mock.calls.length).toBeGreaterThan(1);
        });
    });

    it('keeps 23 labels under 40 buttons and lets an archive be undone', async () => {
        const labels = Array.from({ length: 23 }, (_, index) => labelFixture({ id: 200 + index, slug: `label-${index}`, name: `Label ${index}`, sort_order: index }));
        labelServiceMock.getGroups.mockResolvedValue([groupFixture({ labels })]);
        // The archive toast and its Undo come from the shared mutation feedback, mounted as in the app.
        const { user } = renderWithProviders(<><MutationSuccessFeedback /><TemplateLabelSettings /></>);
        await openLabels();
        const panel = screen.getByRole('tabpanel', { name: 'Labels' });
        expect(within(panel).getAllByRole('button').length).toBeLessThan(40);

        await rowAction(user, 'Label 3', 'Archive label');
        await waitFor(() => expect(toastMock.success).toHaveBeenCalledWith('Archived label “Label 3”.', expect.objectContaining({ actionLabel: 'Undo' })));
        const [, options] = toastMock.success.mock.calls.find(([message]) => message === 'Archived label “Label 3”.')!;
        await act(async () => { await options.onAction(); });
        expect(labelServiceMock.updateLabel).toHaveBeenLastCalledWith(203, { is_active: true });
    });

    it('switches a template off with a labelled Active switch and edits it in the drawer', async () => {
        templateServiceMock.getAll.mockResolvedValue([{ id: 9, name: 'Bug report', description: null, template_type: 'task', is_active: true, sort_order: 10,
            seed_key: null, default_priority: null, default_effort_days: null, default_labels: [], default_description: null, default_checklist: [], default_payload: {},
            created_at: '2026-07-01T10:00:00Z', updated_at: '2026-07-01T10:00:00Z' }]);
        templateServiceMock.update.mockResolvedValue({});
        const { user } = renderWithProviders(<TemplateLabelSettings />);
        const active = await screen.findByRole('switch', { name: 'Active' });
        expect(active).toBeChecked();
        await user.click(active);
        await waitFor(() => expect(templateServiceMock.update).toHaveBeenCalledWith(9, { is_active: false }));
        await user.click(screen.getByRole('button', { name: 'Edit template: Bug report' }));
        expect(await screen.findByRole('dialog', { name: 'Edit template' })).toBeInTheDocument();
    });

    describe.each([['en', '2d', '0.5d'], ['ru', '2 д.', '0,5 д.']])('template card effort in %s', (language, whole, fraction) => {
        const withEffort = (id: number, name: string, days: number) => ({ id, name, description: null, template_type: 'task', is_active: true, sort_order: id,
            seed_key: null, default_priority: null, default_effort_days: days, default_labels: [], default_description: null, default_checklist: [], default_payload: {},
            created_at: '2026-07-01T10:00:00Z', updated_at: '2026-07-01T10:00:00Z' });

        afterEach(async () => {
            await i18n.changeLanguage('en');
        });

        it('shows the unit of the interface language, the same text as the task list', async () => {
            await ensureLanguageResources('ru');
            await i18n.changeLanguage(language);
            templateServiceMock.getAll.mockResolvedValue([withEffort(9, 'Whole days', 2), withEffort(10, 'Half a day', 0.5)]);
            renderWithProviders(<TemplateLabelSettings />);
            expect(await screen.findByText(whole)).toBeInTheDocument();
            expect(screen.getByText(fraction)).toBeInTheDocument();
            expect(screen.queryByText(language === 'ru' ? /^\d+([.,]\d+)?d$/ : /^\d+([.,]\d+)? ?д\.?$/)).not.toBeInTheDocument();
            const { container } = renderWithProviders(<><EffortValue effort={2} /><EffortValue effort={0.5} /></>);
            expect(container.textContent).toBe(whole + fraction);
        });
    });

    it('enters the template default effort in hours and saves the same days value', async () => {
        templateServiceMock.getAll.mockResolvedValue([{ id: 9, name: 'Bug report', description: null, template_type: 'task', is_active: true, sort_order: 10,
            seed_key: null, default_priority: null, default_effort_days: 2.5, default_labels: [], default_description: null, default_checklist: [], default_payload: {},
            created_at: '2026-07-01T10:00:00Z', updated_at: '2026-07-01T10:00:00Z' }]);
        templateServiceMock.update.mockResolvedValue({});
        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await user.click(await screen.findByRole('button', { name: 'Edit template: Bug report' }));
        const dialog = await screen.findByRole('dialog', { name: 'Edit template' });
        const hours = within(dialog).getByRole('spinbutton', { name: 'Effort (hours)' });
        expect(hours).toHaveValue(20);
        expect(within(dialog).getByText('= 2.5 days at 8 hours per day')).toBeInTheDocument();
        await user.click(within(dialog).getByRole('button', { name: 'Save template' }));
        await waitFor(() => expect(templateServiceMock.update).toHaveBeenCalledWith(9, expect.objectContaining({ default_effort_days: 2.5 })));
    });

    it('converts typed hours to days using the 8-hour working day', async () => {
        templateServiceMock.getAll.mockResolvedValue([{ id: 9, name: 'Bug report', description: null, template_type: 'task', is_active: true, sort_order: 10,
            seed_key: null, default_priority: null, default_effort_days: 2.5, default_labels: [], default_description: null, default_checklist: [], default_payload: {},
            created_at: '2026-07-01T10:00:00Z', updated_at: '2026-07-01T10:00:00Z' }]);
        templateServiceMock.update.mockResolvedValue({});
        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await user.click(await screen.findByRole('button', { name: 'Edit template: Bug report' }));
        const dialog = await screen.findByRole('dialog', { name: 'Edit template' });
        const hours = within(dialog).getByRole('spinbutton', { name: 'Effort (hours)' });
        await user.clear(hours);
        await user.type(hours, '12');
        expect(within(dialog).getByText('= 1.5 days at 8 hours per day')).toBeInTheDocument();
        await user.click(within(dialog).getByRole('button', { name: 'Save template' }));
        await waitFor(() => expect(templateServiceMock.update).toHaveBeenCalledWith(9, expect.objectContaining({ default_effort_days: 1.5 })));
    });

    it('keeps the quarter day of two typed hours in the hint', async () => {
        templateServiceMock.getAll.mockResolvedValue([{ id: 9, name: 'Bug report', description: null, template_type: 'task', is_active: true, sort_order: 10,
            seed_key: null, default_priority: null, default_effort_days: 2.5, default_labels: [], default_description: null, default_checklist: [], default_payload: {},
            created_at: '2026-07-01T10:00:00Z', updated_at: '2026-07-01T10:00:00Z' }]);
        const { user } = renderWithProviders(<TemplateLabelSettings />);
        await user.click(await screen.findByRole('button', { name: 'Edit template: Bug report' }));
        const hours = within(await screen.findByRole('dialog', { name: 'Edit template' })).getByRole('spinbutton', { name: 'Effort (hours)' });
        await user.clear(hours);
        await user.type(hours, '2');
        expect(screen.getByText('= 0.25 days at 8 hours per day')).toBeInTheDocument();
    });
});
