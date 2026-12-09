import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityProvider } from './IdentityProvider';
import { IdentityBadge } from './AccountMenu';
import { AppTopNav } from '../../components/layout/AppTopNav';
import { changeAppLanguage } from '../../i18n/i18n';

const service = vi.hoisted(() => ({ get: vi.fn(), logout: vi.fn(), transferGuest: vi.fn(), chooseLocalProfile: vi.fn(), confirmLocalAdmin: vi.fn() }));
vi.mock('./identityService', () => ({ identityService: service }));

const team = vi.hoisted(() => ({ getProfiles: vi.fn() }));
vi.mock('../../services/teamService', () => ({ teamService: team }));

// The top bar that holds the menu renders its scope and navigation summary; these keep it offline in the layout test.
const topBarMocks = vi.hoisted(() => ({
    summary: vi.fn(),
    iterations: vi.fn(),
    projects: vi.fn(),
    triage: vi.fn(),
}));
vi.mock('../planningMasters/usePlanningNavigationSummary', () => ({
    usePlanningNavigationSummary: topBarMocks.summary,
}));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: topBarMocks.iterations } }));
vi.mock('../../services/projectService', () => ({ projectService: { getAll: topBarMocks.projects } }));
vi.mock('../../services/triageService', () => ({ triageService: { getAll: topBarMocks.triage } }));
vi.mock('../../navigation/routeModules', async importOriginal => ({
    ...await importOriginal<typeof import('../../navigation/routeModules')>(),
    warmRouteModule: vi.fn(),
}));

const localWorkspace = {
    mode: 'trusted_local',
    authenticated: false,
    configured: true,
    principal: null,
    profile: { id: 3, display_name: 'Ada' },
    workspace_role: null,
    projects: {},
    csrf_token: null,
};

const renderLocalMenu = () => renderWithProviders(<IdentityProvider>
    <IdentityBadge />
</IdentityProvider>);

const openMenu = async (user: ReturnType<typeof renderLocalMenu>['user']) => {
    await user.click(await screen.findByRole('button', { name: 'Account and access' }));
    return screen.getByRole('dialog', { name: 'Account and access' });
};

describe('account menu', () => {
    beforeEach(() => {
        vi.resetAllMocks();
        sessionStorage.clear();
        service.get.mockResolvedValue(localWorkspace);
        team.getProfiles.mockResolvedValue([
            { id: 3, display_name: 'Ada', profile_kind: 'human' },
            { id: 4, display_name: 'Grace', profile_kind: 'human' },
        ]);
    });

    afterEach(() => {
        vi.restoreAllMocks();
    });

    it('gives the account control its full name as a title, so a name cut by the bar can be read on hover', async () => {
        renderLocalMenu();

        expect(await screen.findByRole('button', { name: 'Account and access' })).toHaveAttribute('title', expect.stringContaining('Ada'));
    });

    it('shows the working profile, the sign-in state and the editing state from one menu', async () => {
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        expect(within(menu).getByText('Working as: Ada')).toBeInTheDocument();
        expect(within(menu).getByRole('button', { name: 'Work as this person' })).toBeInTheDocument();
        expect(within(menu).getByRole('button', { name: 'Add me' })).toBeInTheDocument();
        expect(within(menu).getByText('Local workspace, not a verified sign-in')).toBeInTheDocument();
        expect(within(menu).getByText('Editing: locked')).toBeInTheDocument();
        expect(within(menu).getByRole('button', { name: 'Unlock' })).toBeInTheDocument();
        expect(within(menu).getByRole('link', { name: 'My preferences' })).toHaveAttribute('href', '/settings?tab=theme');
        expect(within(menu).getByRole('link', { name: 'Access' })).toHaveAttribute('href', '/settings?tab=access');
        expect(within(menu).queryByRole('button', { name: 'Sign out' })).not.toBeInTheDocument();
    });

    it('names the admin view state in words when it is off', async () => {
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);
        expect(within(menu).getByTestId('account-admin-view-state')).toHaveTextContent(/^Admin view off$/);
    });

    it('names the admin view state in Russian when an owner has it on', async () => {
        service.get.mockResolvedValue({
            mode: 'managed', authenticated: true, configured: true,
            principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
            workspace_role: 'owner', projects: {}, csrf_token: 'csrf',
        });
        await changeAppLanguage('ru');
        try {
            const { user } = renderLocalMenu();
            await user.click(await screen.findByRole('button', { name: 'Учётная запись и доступ' }));
            const menu = screen.getByRole('dialog', { name: 'Учётная запись и доступ' });
            await waitFor(() => expect(within(menu).getByTestId('account-admin-view-state')).toHaveTextContent(/^Режим администратора включён$/));
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('changes the working profile from the menu', async () => {
        service.chooseLocalProfile.mockResolvedValue({ profile: { id: 4, display_name: 'Grace' } });
        service.get.mockResolvedValueOnce(localWorkspace).mockResolvedValue({ ...localWorkspace, profile: { id: 4, display_name: 'Grace' } });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        await user.selectOptions(within(menu).getByLabelText('Person profile'), '4');
        await user.click(within(menu).getByRole('button', { name: 'Work as this person' }));

        expect(service.chooseLocalProfile).toHaveBeenCalledWith(4);
        // A profile change remounts the app under IdentityProvider, so the menu opens again to show the new profile.
        await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument());
        const reopened = await openMenu(user);
        expect(within(reopened).getByText('Working as: Grace')).toBeInTheDocument();
    });

    it('asks for a one-time code from the menu, keeps the menu free of any key field, and shows the unlocked state once the server confirms', async () => {
        const confirmed = { ...localWorkspace, admin: true, local_admin_confirmed: true, csrf_token: 'fresh' };
        service.confirmLocalAdmin
            .mockRejectedValueOnce({ response: { status: 403, data: { detail: { code: 'local_admin_code_invalid', message: 'wrong' } } } })
            .mockImplementationOnce(async () => {
                service.get.mockResolvedValue(confirmed);
                return { local_admin_confirmed: true, elevated_until: null, csrf_token: 'fresh' };
            });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);
        expect(within(menu).queryByLabelText('Admin key')).not.toBeInTheDocument();

        await user.click(within(menu).getByRole('button', { name: 'Unlock' }));
        const prompt = await screen.findByRole('dialog', { name: 'Confirm this change' });
        expect(within(prompt).queryByLabelText('Admin key')).not.toBeInTheDocument();
        await user.type(within(prompt).getByLabelText('Admin code'), 'WRONG123');
        await user.click(within(prompt).getByRole('button', { name: 'Confirm' }));
        // The refusal shows in place and nothing changes.
        expect(await within(prompt).findByRole('alert')).toHaveTextContent('The code was not accepted');
        expect(screen.queryByText('Your session expired. Sign in again to continue.')).not.toBeInTheDocument();

        await user.clear(within(prompt).getByLabelText('Admin code'));
        await user.type(within(prompt).getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(within(prompt).getByRole('button', { name: 'Confirm' }));
        await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Confirm this change' })).not.toBeInTheDocument());
        expect(service.confirmLocalAdmin).toHaveBeenLastCalledWith('GOODCODE1');
        // The person the browser works as is kept; the admin view does not replace them.
        expect(await screen.findByRole('button', { name: 'Account and access' })).toHaveTextContent('Working as: Ada');
        const reopened = await openMenu(user);
        expect(within(reopened).getByText('Editing: unlocked')).toBeInTheDocument();
        expect(within(reopened).getByText('Your workspace role lets you edit.')).toBeInTheDocument();
        expect(within(reopened).queryByRole('button', { name: 'Unlock' })).not.toBeInTheDocument();
        expect(within(reopened).getByLabelText('Person profile')).toBeInTheDocument();
    });

    it('offers nothing to press for a signed-in member who cannot be an admin', async () => {
        service.get.mockResolvedValue({
            mode: 'managed', authenticated: true, configured: true, admin: false,
            principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
            workspace_role: 'member', projects: {}, csrf_token: 'csrf',
        });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);
        expect(within(menu).getByText('Editing: locked')).toBeInTheDocument();
        expect(within(menu).queryByRole('button', { name: 'Unlock' })).not.toBeInTheDocument();
    });

    it('leaves editing to the workspace role for a signed-in person, with nothing to unlock', async () => {
        service.get.mockResolvedValue({
            mode: 'managed', authenticated: true, configured: true,
            principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
            workspace_role: null, projects: { 1: 'viewer' }, csrf_token: 'csrf',
        });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        expect(within(menu).getByText('Sign-in')).toBeInTheDocument();
        expect(within(menu).getByText('Signed in with your team account.')).toBeInTheDocument();
        expect(within(menu).getByText('Editing: locked')).toBeInTheDocument();
        expect(within(menu).getByText('Editing follows the workspace role of this account.')).toBeInTheDocument();
        expect(within(menu).getByRole('link', { name: 'Manage roles in Team' })).toHaveAttribute('href', '/team');
        expect(within(menu).queryByRole('button', { name: 'Unlock' })).not.toBeInTheDocument();
        expect(within(menu).getByRole('button', { name: 'Sign out' })).toBeInTheDocument();
    });

    it('shows editing as unlocked by an owner role, with no Lock that could not end it', async () => {
        service.get.mockResolvedValue({
            mode: 'managed', authenticated: true, configured: true,
            principal: { id: 7, kind: 'human', display_name: 'Ada' }, profile: null,
            workspace_role: 'owner', projects: {}, csrf_token: 'csrf',
        });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        expect(within(menu).getByText('Editing: unlocked')).toBeInTheDocument();
        expect(within(menu).getByText('Your workspace role lets you edit.')).toBeInTheDocument();
        expect(within(menu).queryByRole('button', { name: 'Lock' })).not.toBeInTheDocument();
    });

    it('closes on Escape and on an outside click, and returns focus to its button', async () => {
        const { user } = renderLocalMenu();
        const trigger = await screen.findByRole('button', { name: 'Account and access' });

        await user.click(trigger);
        expect(screen.getByRole('dialog', { name: 'Account and access' })).toBeInTheDocument();
        await user.keyboard('{Escape}');
        expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument();
        expect(trigger).toHaveFocus();

        await user.click(trigger);
        await user.click(document.body);
        expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument();

        await user.click(trigger);
        screen.getByRole('link', { name: 'Access' }).focus();
        await user.click(document.body);
        expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument();
        expect(trigger).toHaveFocus();
    });

    it('returns focus to its button after an outside click on another focusable control', async () => {
        const { user } = renderWithProviders(<IdentityProvider>
            <IdentityBadge />
            <button type="button">Elsewhere on the page</button>
        </IdentityProvider>);
        const trigger = await screen.findByRole('button', { name: 'Account and access' });

        await user.click(trigger);
        await user.click(screen.getByRole('button', { name: 'Elsewhere on the page' }));

        expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument();
        expect(trigger).toHaveFocus();
    });

    it('keeps a right-aligned page header action visible and clickable while the menu is open', async () => {
        topBarMocks.summary.mockReturnValue({ iterations: [], ready: { done: 0, total: 0, pct: 0 } });
        topBarMocks.iterations.mockResolvedValue([]);
        topBarMocks.projects.mockResolvedValue([]);
        topBarMocks.triage.mockResolvedValue([]);
        const onExport = vi.fn();
        const { user } = renderWithProviders(<IdentityProvider>
            <AppTopNav />
            <main>
                <header className="flex items-center justify-between">
                    <h1>Projects</h1>
                    <button type="button" onClick={onExport}>Export projects</button>
                </header>
            </main>
        </IdentityProvider>, { initialEntries: ['/projects'] });

        await user.click(await screen.findByRole('button', { name: 'Account and access' }));
        const menu = screen.getByRole('dialog', { name: 'Account and access' });
        const action = screen.getByRole('button', { name: 'Export projects' });

        // The panel opens in the top bar's own row, which is in the page flow: it is not an overlay on the workspace.
        expect(menu.closest('[data-testid="app-navbar"] .topnav-account-row')).not.toBeNull();
        expect(menu.closest('main')).toBeNull();
        expect(action).toBeVisible();
        expect(action).toBeEnabled();

        await user.click(action);
        expect(onExport).toHaveBeenCalledTimes(1);
        expect(screen.queryByRole('dialog', { name: 'Account and access' })).not.toBeInTheDocument();
    });
});

describe('account menu in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const owner = (access: 'observe' | 'full') => ({
        mode: 'managed', authenticated: true, configured: true, principal: { id: 1, kind: 'human', display_name: 'Olga Owner' },
        profile: null, workspace_role: 'owner', projects: {}, csrf_token: 'csrf', admin: access === 'full', access,
    });

    beforeEach(() => {
        vi.resetAllMocks();
        sessionStorage.clear();
        team.getProfiles.mockResolvedValue([
            { id: 3, display_name: 'Ada', profile_kind: 'human' },
            { id: 4, display_name: 'Grace', profile_kind: 'human' },
        ]);
    });

    afterEach(() => {
        vi.restoreAllMocks();
    });

    it('keeps choosing a local profile and adding oneself off with the reason', async () => {
        service.get.mockResolvedValue({ ...localWorkspace, access: 'observe' });
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        expect(within(menu).getByText(READ_ONLY, { selector: 'p' })).toBeVisible();
        expect(within(menu).getByLabelText('Person profile')).toBeDisabled();
        for (const name of ['Work as this person', 'Add me', 'Stop working as Ada']) {
            const button = within(menu).getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription(READ_ONLY);
        }
        await user.click(within(menu).getByRole('button', { name: 'Stop working as Ada' }));
        expect(service.chooseLocalProfile).not.toHaveBeenCalled();
    });

    it('keeps linking a profile and bringing guest work off for an owner reading through a read-only session; signing out stays', async () => {
        service.get.mockResolvedValue(owner('observe'));
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        for (const name of ['Link this profile', 'Bring my guest views and shares']) {
            const button = within(menu).getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription(READ_ONLY);
        }
        expect(within(menu).getByRole('button', { name: 'Sign out' })).toBeEnabled();
        await user.click(within(menu).getByRole('button', { name: 'Bring my guest views and shares' }));
        expect(service.transferGuest).not.toHaveBeenCalled();
    });

    it('leaves the same choices open in an editable session', async () => {
        service.get.mockResolvedValue(owner('full'));
        const { user } = renderLocalMenu();
        const menu = await openMenu(user);

        expect(within(menu).getByRole('button', { name: 'Bring my guest views and shares' })).toBeEnabled();
        expect(within(menu).queryByText(READ_ONLY)).toBeNull();
    });
});
