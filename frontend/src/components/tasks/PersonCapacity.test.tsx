import { act, fireEvent, screen, waitFor } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import { PersonCapacity } from './PersonCapacity';
import { changeAppLanguage } from '../../i18n/i18n';
import { memberIdentity } from '../../test/identityFixtures';

const api = vi.hoisted(() => ({ get: vi.fn(), put: vi.fn(), post: vi.fn() }));
vi.mock('../../services/api', () => ({ default: api }));

beforeEach(() => {
    api.get.mockReset(); api.put.mockReset(); api.post.mockReset();
    api.get.mockImplementation(async (path: string) => ({ data: path === '/calendars'
        ? [{ id: 1, name: 'Current calendar', year: 2026 }, { id: 2, name: 'Draft calendar', year: 2026 }]
        : path.endsWith('/availability') ? { version: 1, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [], absences: [] }
        : { days: [], allocations: [], timezone: 'UTC' } }));
    api.put.mockResolvedValue({ data: {} });
});

it('keeps the opening availability revision when polling advances and requires explicit comparison', async () => {
    const view = renderWithProviders(<PersonCapacity profileId={42} manage />);
    await view.user.click(screen.getByText('My availability'));
    const calendar = await screen.findByRole('combobox');
    await view.user.selectOptions(calendar, '2');
    await act(async () => view.queryClient.setQueryData(['profile-availability', 42], {
        version: 2, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [], absences: [],
    }));
    expect(calendar).toHaveValue('2');
    await waitFor(() => expect(screen.getByRole('button', { name: 'Save calendar' })).toBeDisabled());
    await view.user.click(screen.getByRole('button', { name: 'Keep draft with current version' }));
    await view.user.click(screen.getByRole('button', { name: 'Save calendar' }));
    await waitFor(() => expect(api.put).toHaveBeenCalledWith('/team-member-profiles/42/availability', {
        calendar_id: 2, expected_version: 2,
    }));
});

it('keeps the selected year on a failed save and retries with the observed profile revision', async () => {
    let saved: number[] = [];
    api.get.mockImplementation(async (path: string) => ({ data: path === '/calendars'
        ? [{ id: 1, name: 'Current year', year: 2026, timezone: 'UTC' }, { id: 3, name: 'Following year', year: 2027, timezone: 'UTC' }]
        : path.endsWith('/availability') ? {
            version: saved.length ? 2 : 1, calendar_id: 1, additional_calendar_ids: saved,
            calendar_selection_required: false, allocation_calendar_conflicts: [], absences: [],
        } : { days: [], allocations: [], timezone: 'UTC' } }));
    let refuse!: (reason: Error) => void;
    api.put.mockImplementationOnce(() => new Promise((_resolve, reject) => { refuse = reject; }))
        .mockImplementationOnce(async (_path: string, payload: { additional_calendar_ids: number[] }) => {
            saved = [...payload.additional_calendar_ids];
            return { data: {} };
        });
    const view = renderWithProviders(<PersonCapacity profileId={42} startDate="2026-12-28" endDate="2027-01-05" manage />);
    await view.user.click(screen.getByText('My availability'));
    const annual = await screen.findByRole('combobox', { name: 'Working calendar for 2027' });
    const save = screen.getByRole('button', { name: 'Save calendar' });
    expect(annual).toHaveValue('');
    expect(save).toBeDisabled();
    await view.user.selectOptions(annual, '3');
    await view.user.click(save);
    await waitFor(() => expect(save).toBeDisabled());
    expect(annual).toBeDisabled();
    await act(async () => refuse(new Error('Calendar save interrupted')));
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not save. Your draft is still here.');
    expect(annual).toHaveValue('3');
    expect(save).toBeEnabled();
    await view.user.click(save);
    await waitFor(() => expect(saved).toEqual([3]));
    expect(api.put).toHaveBeenNthCalledWith(1, '/team-member-profiles/42/availability', {
        calendar_id: 1, additional_calendar_ids: [3], expected_version: 1,
    });
    expect(api.put).toHaveBeenNthCalledWith(2, '/team-member-profiles/42/availability', {
        calendar_id: 1, additional_calendar_ids: [3], expected_version: 1,
    });
    await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
});

it('says how far the supplier reading of an agent can be trusted', async () => {
    const observation = { state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured',
        observed_at: new Date(Date.now() - 600_000).toISOString(), age_seconds: 600, expires_at: new Date(Date.now() + 3_600_000).toISOString(),
        resets_at: null, window_key: 'weekly', revision: 3, next_action: 'none' };
    api.get.mockImplementation(async () => ({ data: { days: [], allocations: [], timezone: 'UTC',
        supplier_quota: { actor_id: 12, account_id: 3, catalog_key: 'code.suite', observation } } }));
    const view = renderWithProviders(<PersonCapacity profileId={42} label="Default availability" subject="agent" />);
    await view.user.click(screen.getByText('Default availability'));
    expect((await screen.findByRole('group', { name: 'Supplier quota reading: code.suite' })).textContent).toBe('Reading current · 10 minutes ago');
});

it('uses agent calendar wording for an agent default availability and links to Plan capacity', async () => {
    const view = renderWithProviders(<PersonCapacity profileId={42} manage label="Default availability" subject="agent" />);
    await view.user.click(screen.getByText('Default availability'));
    expect(await screen.findByText('Agent calendar')).toBeVisible();
    expect(screen.queryByText('Person calendar')).not.toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Select the agent’s calendar and reconcile conflicting allocation calendars.' })).toBeInTheDocument();
    expect(screen.getByText(/Iteration hours are set separately\./)).toBeVisible();
    expect(screen.getByRole('link', { name: 'Open Plan capacity' })).toHaveAttribute('href', expect.stringContaining('/plan?step=team'));
});

it('keeps person calendar wording for a person default availability', async () => {
    const view = renderWithProviders(<PersonCapacity profileId={42} manage label="Default availability" subject="person" />);
    await view.user.click(screen.getByText('Default availability'));
    expect(await screen.findByText('Person calendar')).toBeVisible();
    expect(screen.queryByText('Agent calendar')).not.toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Select the person’s calendar and reconcile conflicting allocation calendars.' })).toBeInTheDocument();
});

it('labels capacity generically where the profile kind is not known, such as the task owner', async () => {
    renderWithProviders(<PersonCapacity profileId={42} />);
    expect(screen.getByText('Capacity')).toBeVisible();
    expect(screen.queryByText('Person capacity')).not.toBeInTheDocument();
    expect(screen.queryByRole('link', { name: 'Open Plan capacity' })).not.toBeInTheDocument();
});

it('confirms a saved absence next to the absences it changed', async () => {
    api.post.mockResolvedValue({ data: {} });
    const view = renderWithProviders(<PersonCapacity profileId={42} manage />);
    await view.user.click(screen.getByText('My availability'));
    fireEvent.change(await screen.findByLabelText('Absent from'), { target: { value: '2027-01-04' } });
    fireEvent.change(screen.getByLabelText('Absent through'), { target: { value: '2027-01-08' } });
    await view.user.click(screen.getByRole('button', { name: 'Add absence' }));

    await waitFor(() => expect(api.post).toHaveBeenCalledWith('/team-member-profiles/42/absences', { start_date: '2027-01-04', end_date: '2027-01-08' }));
    expect(await screen.findByText('Absence saved.')).toBeVisible();
});

it('drops the saved confirmation when a later removal fails', async () => {
    let absences: { id: number; version: number; start_date: string; end_date: string }[] = [];
    api.get.mockImplementation(async (path: string) => ({ data: path === '/calendars'
        ? [{ id: 1, name: 'Current calendar', year: 2026, timezone: 'UTC' }]
        : path.endsWith('/availability') ? { version: 1, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [], absences }
        : { days: [], allocations: [], timezone: 'UTC' } }));
    api.post.mockImplementation(async (_path: string, body: { start_date: string; end_date: string }) => {
        absences = [{ id: 7, version: 1, ...body }];
        return { data: {} };
    });
    api.put.mockRejectedValueOnce(new Error('Removal interrupted'));
    const view = renderWithProviders(<PersonCapacity profileId={42} manage />);
    await view.user.click(screen.getByText('My availability'));
    fireEvent.change(await screen.findByLabelText('Absent from'), { target: { value: '2027-01-04' } });
    fireEvent.change(screen.getByLabelText('Absent through'), { target: { value: '2027-01-08' } });
    await view.user.click(screen.getByRole('button', { name: 'Add absence' }));
    expect(await screen.findByText('Absence saved.')).toBeVisible();

    await view.user.click(await screen.findByRole('button', { name: 'Remove' }));

    expect(await screen.findByRole('alert')).toHaveTextContent('Could not save. Your draft is still here.');
    expect(screen.queryByText('Absence saved.')).not.toBeInTheDocument();
    expect(screen.queryByText('Absence removed.')).not.toBeInTheDocument();
});

it.each([
    ['observe', true],
    ['full', false],
] as const)('in a session with %s access, the calendar and absence controls are off with the reason: %s', async (access, off) => {
    const view = renderWithProviders(<PersonCapacity profileId={42} manage />, { identity: memberIdentity({ access }) });
    await view.user.click(screen.getByText('My availability'));
    const calendar = await screen.findByRole('combobox');
    const absenceStart = screen.getByLabelText('Absent from');
    if (off) {
        expect(calendar).toBeDisabled();
        expect(absenceStart).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Add absence' })).toBeDisabled();
        expect(calendar.closest('fieldset')).toHaveAccessibleDescription('This session is read-only.');
        expect(screen.getByText('This session is read-only.')).toBeVisible();
    } else {
        expect(calendar).toBeEnabled();
        expect(absenceStart).toBeEnabled();
        expect(screen.queryByText('This session is read-only.')).toBeNull();
    }
    // The reading part stays open either way.
    expect(screen.getByLabelText('From')).toBeEnabled();
});

it('writes hours with a decimal comma in Russian, and keeps an unknown value unknown', async () => {
    await changeAppLanguage('ru');
    try {
        api.get.mockImplementation(async (path: string) => ({ data: path === '/calendars' ? []
            : path.endsWith('/availability') ? { version: 1, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [], absences: [] }
            : { allocations: [], timezone: 'UTC', days: [{ date: '2026-12-01', available_hours: 16 / 3, allocated_hours: 6.5,
                productive_hours: null, private_busy_hours: 0, committed_effort_hours: 0, overallocated_hours: 7 / 6 }] } }));
        const view = renderWithProviders(<PersonCapacity profileId={42} />);
        await view.user.click(screen.getByRole('group').querySelector('summary')!);
        const cells = (await screen.findByRole('row', { name: /2026-12-01/ })).querySelectorAll('td');
        expect([...cells].map(cell => cell.textContent)).toEqual(['2026-12-01', '5,33', '6,5Перегрузка: 1,17 ч', '—', '0']);
    } finally {
        await changeAppLanguage('en');
    }
});
