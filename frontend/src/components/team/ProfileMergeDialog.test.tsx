import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { TeamMemberProfile, TeamMemberProfileMergePreview } from '../../types/team';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { ProfileMergeDialog } from './ProfileMergeDialog';

const teamServiceMock = vi.hoisted(() => ({
    getProfiles: vi.fn(),
    getProfileMergePreview: vi.fn(),
    mergeProfile: vi.fn(),
}));
vi.mock('../../services/teamService', () => ({ teamService: teamServiceMock }));

const profile = (id: number, name: string): TeamMemberProfile => ({
    id, display_name: name, automation_enabled: true, profile_kind: 'agent', assignment_modes: ['execution'], skills: [],
    created_at: '2026-12-01T10:00:00Z', updated_at: '2026-12-01T10:00:00Z',
});

const previewFixture = (overrides: Partial<TeamMemberProfileMergePreview> = {}): TeamMemberProfileMergePreview => ({
    survivor_profile_id: 1, survivor_name: 'Coding agent (Opus)', source_profile_id: 2, source_name: 'Coding agent (Sonnet)',
    can_apply: true, conflicts: [],
    rows: [{ id: 31, iteration_id: 7, iteration_name: 'January delivery', name: 'Coding agent (Sonnet)', availability_percent: 50, vacations: 1, adjustments: 0 }],
    actors: [{ id: 9, name: 'coding-sonnet', display_name: 'Coding Sonnet', role: 'worker', enabled: true, models: ['sonnet-model'], supplier_account_id: null, live_assignments: 2 }],
    tasks: [{ id: 501, title: 'Owned by the duplicate', status: 'planned', iteration_id: null, references: ['owner'] }],
    tasks_total: 1, tasks_truncated: false, owned_project_ids: [], owned_initiative_ids: [], absences: 0,
    skills_added: ['python'], skills_kept_on_merged_profile: [], assignment_modes_added: [], models_after: ['opus-model', 'sonnet-model'],
    models_added: ['sonnet-model'], seed_key_moves: null, merged_profiles_repointed: [], expected_revisions: { 7: 4 },
    preview_digest: 'a'.repeat(64),
    ...overrides,
});

const renderDialog = (onMerged = vi.fn(), onClose = vi.fn()) => {
    renderWithProviders(<ProfileMergeDialog open survivor={{ id: 1, name: 'Coding agent (Opus)' }} onClose={onClose} onMerged={onMerged} />);
    return { onMerged, onClose };
};

const chooseDuplicate = async (user: ReturnType<typeof userEvent.setup>) => {
    const select = await screen.findByLabelText('Duplicate profile');
    await user.selectOptions(select, '2');
};

describe('profile merge dialog', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        teamServiceMock.getProfiles.mockResolvedValue([
            profile(1, 'Coding agent (Opus)'), profile(2, 'Coding agent (Sonnet)'),
            { ...profile(3, 'Old duplicate'), merged_into_profile_id: 1 },
        ]);
    });
    afterEach(async () => { await i18n.changeLanguage('en'); });

    it('offers only other live profiles and previews what moves before anything changes', async () => {
        const user = userEvent.setup();
        teamServiceMock.getProfileMergePreview.mockResolvedValue(previewFixture());
        renderDialog();
        const select = await screen.findByLabelText('Duplicate profile');
        const options = within(select).getAllByRole('option').map(option => option.textContent);
        expect(options).toEqual(['Choose a profile', 'Coding agent (Sonnet) (Agent, #2)']);
        await chooseDuplicate(user);
        const preview = await screen.findByRole('region', { name: 'Merge preview' });
        expect(teamServiceMock.getProfileMergePreview).toHaveBeenCalledWith(1, 2);
        expect(within(preview).getByRole('list', { name: 'Capacity rows (1)' })).toHaveTextContent('January delivery: 50% availability, 1 vacations, 0 dated adjustments');
        expect(within(preview).getByRole('list', { name: 'Agents (1)' })).toHaveTextContent('Coding Sonnet: models sonnet-model; 2 live assignments');
        expect(within(preview).getByRole('list', { name: 'Tasks (1)' })).toHaveTextContent('#501 Owned by the duplicate (owner)');
        expect(preview).toHaveTextContent('Models this profile gains: sonnet-model.');
        expect(preview).toHaveTextContent('Coding agent (Sonnet) is not deleted: it stays as a merged profile that points to Coding agent (Opus)');
        expect(screen.getByRole('button', { name: 'Merge profiles' })).toBeDisabled();
        expect(teamServiceMock.mergeProfile).not.toHaveBeenCalled();
    });

    it('lists every conflict and keeps the merge closed while one blocks it', async () => {
        const user = userEvent.setup();
        teamServiceMock.getProfileMergePreview.mockResolvedValue(previewFixture({
            can_apply: false,
            conflicts: [
                { code: 'rows_share_iteration', blocking: true, message: 'server text', iteration_id: 7, iteration_name: 'January delivery', row_ids: [30, 31], details: {} },
                { code: 'quota_accounts_differ', blocking: false, message: 'server text', row_ids: [], details: { account_ids: [1, 2] } },
                { code: 'new_kind_of_finding', blocking: true, message: 'A finding this page does not know yet.', row_ids: [], details: {} },
            ],
        }));
        renderDialog();
        await chooseDuplicate(user);
        const blocking = await screen.findByRole('alert');
        expect(blocking).toHaveTextContent('Resolve these before merging (2):');
        expect(blocking).toHaveTextContent('Both profiles have a capacity row in January delivery (rows 30, 31).');
        expect(blocking).toHaveTextContent('A finding this page does not know yet.');
        expect(screen.getByText(/The agents draw on different supplier accounts/)).toBeInTheDocument();
        expect(screen.getByLabelText(/Reason/)).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Merge profiles' })).toBeDisabled();
    });

    it('merges with the reason at the previewed revisions', async () => {
        const user = userEvent.setup();
        const observed = previewFixture();
        teamServiceMock.getProfileMergePreview.mockResolvedValue(observed);
        teamServiceMock.mergeProfile.mockResolvedValue({ survivor: profile(1, 'Coding agent (Opus)'), merged_profile_id: 2, audit_id: 77, preview: observed });
        const { onMerged } = renderDialog();
        await chooseDuplicate(user);
        await screen.findByRole('region', { name: 'Merge preview' });
        await user.type(screen.getByLabelText(/Reason/), 'One profile per agent');
        await user.click(screen.getByRole('button', { name: 'Merge profiles' }));
        await waitFor(() => expect(onMerged).toHaveBeenCalledWith(expect.objectContaining({ merged_profile_id: 2 })));
        expect(teamServiceMock.mergeProfile).toHaveBeenCalledWith(1, observed, 'One profile per agent');
    });

    it('says when the preview is out of date and previews again on request', async () => {
        const user = userEvent.setup();
        teamServiceMock.getProfileMergePreview.mockResolvedValue(previewFixture());
        teamServiceMock.mergeProfile.mockRejectedValue({
            isAxiosError: true,
            response: { status: 409, data: { detail: { code: 'profile_merge_preview_stale', message: 'The profiles changed since the preview. Preview the merge again and review what moves.' } } },
        });
        const { onMerged } = renderDialog();
        await chooseDuplicate(user);
        await screen.findByRole('region', { name: 'Merge preview' });
        await user.type(screen.getByLabelText(/Reason/), 'Consolidate');
        await user.click(screen.getByRole('button', { name: 'Merge profiles' }));
        const failure = await screen.findByRole('alert');
        expect(failure).toHaveTextContent('The profiles changed since the preview.');
        expect(onMerged).not.toHaveBeenCalled();
        await user.click(within(failure).getByRole('button', { name: 'Preview again' }));
        await waitFor(() => expect(teamServiceMock.getProfileMergePreview).toHaveBeenCalledTimes(2));
        await waitFor(() => expect(screen.queryByText('The profiles changed since the preview.', { exact: false })).not.toBeInTheDocument());
    });

    it('is worded in Russian', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        const user = userEvent.setup();
        teamServiceMock.getProfileMergePreview.mockResolvedValue(previewFixture());
        renderDialog();
        await user.selectOptions(await screen.findByLabelText('Профиль-дубликат'), '2');
        const preview = await screen.findByRole('region', { name: 'Предпросмотр объединения' });
        expect(within(preview).getByRole('list', { name: 'Строки мощности (1)' })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Объединить профили' })).toBeDisabled();
    });
});
