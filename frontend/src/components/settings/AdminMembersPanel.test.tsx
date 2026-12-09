import { screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, memberIdentity, ownerIdentity } from '../../test/identityFixtures';
import { identityService } from '../../features/identity/identityService';
import { changeAppLanguage } from '../../i18n/i18n';
import { AdminMembersPanel } from './AdminMembersPanel';

const people = [
    { id: 1, kind: 'human' as const, display_name: 'Olga Owner', enabled: true, agent_actor_id: null, workspace_role: null, granted_by_principal_id: null, granted_at: null },
    { id: 11, kind: 'human' as const, display_name: 'Pavel Peer', enabled: true, agent_actor_id: null, workspace_role: 'member' as const, granted_by_principal_id: null, granted_at: null },
    { id: 13, kind: 'human' as const, display_name: 'Rita Runner', enabled: true, agent_actor_id: null, workspace_role: 'operator' as const, granted_by_principal_id: 1, granted_at: '2026-12-01T09:00:00Z' },
    { id: 12, kind: 'human' as const, display_name: 'Disabled Dan', enabled: false, agent_actor_id: null, workspace_role: null, granted_by_principal_id: null, granted_at: null },
    { id: 20, kind: 'agent' as const, display_name: 'Builder Bot', enabled: true, agent_actor_id: 5, workspace_role: null, granted_by_principal_id: null, granted_at: null },
];

describe('AdminMembersPanel', () => {
    beforeEach(() => {
        vi.spyOn(identityService, 'principals').mockResolvedValue(people);
    });
    afterEach(() => { vi.restoreAllMocks(); });

    it('lists the other people, not the owner themself, agents or disabled accounts', async () => {
        renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        expect(await screen.findByText('Pavel Peer')).toBeVisible();
        expect(screen.queryByText('Olga Owner')).not.toBeInTheDocument();
        expect(screen.queryByText('Builder Bot')).not.toBeInTheDocument();
        expect(screen.queryByText('Disabled Dan')).not.toBeInTheDocument();
    });

    it('grants admin only after a confirmation that names the person, and sends the reason', async () => {
        const set = vi.spyOn(identityService, 'setWorkspaceRole').mockResolvedValue({ principal_id: 11, role: 'operator' });
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        expect(screen.getByRole('button', { name: 'Change access: Pavel Peer' })).toBeDisabled();
        await user.selectOptions(screen.getByLabelText('Access: Pavel Peer'), 'operator');
        await user.click(screen.getByRole('button', { name: 'Change access: Pavel Peer' }));

        const dialog = await screen.findByRole('dialog', { name: 'Change access for Pavel Peer?' });
        expect(dialog).toHaveTextContent('Make Pavel Peer an admin (operator)');
        expect(set).not.toHaveBeenCalled();
        await user.clear(within(dialog).getByLabelText('Reason (kept in the audit log)'));
        await user.type(within(dialog).getByLabelText('Reason (kept in the audit log)'), 'Pavel runs the release');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        await waitFor(() => expect(set).toHaveBeenCalledWith(11, 'operator', 'Pavel runs the release'));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(await screen.findByText('Access changed for Pavel Peer.')).toBeVisible();
    });

    it('keeps the access choice and Change off with the reason for an owner reading through a read-only session', async () => {
        renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity({ access: 'observe', admin: false }) });
        await screen.findByText('Pavel Peer');
        expect(screen.getByLabelText('Access: Pavel Peer')).toBeDisabled();
        const change = screen.getByRole('button', { name: 'Change access: Pavel Peer' });
        expect(change).toBeDisabled();
        expect(change).toHaveAccessibleDescription('This session is read-only.');
    });

    it('leaves the access choice open to an owner in an editable session', async () => {
        renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity({ access: 'full' }) });
        await screen.findByText('Pavel Peer');
        expect(screen.getByLabelText('Access: Pavel Peer')).toBeEnabled();
        expect(screen.getByRole('button', { name: 'Change access: Pavel Peer' })).not.toHaveAccessibleDescription('This session is read-only.');
    });

    it('revokes admin to member with a confirmation that says what stays', async () => {
        const set = vi.spyOn(identityService, 'setWorkspaceRole').mockResolvedValue({ principal_id: 13, role: 'member' });
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Rita Runner');
        await user.selectOptions(screen.getByLabelText('Access: Rita Runner'), 'member');
        await user.click(screen.getByRole('button', { name: 'Change access: Rita Runner' }));
        const dialog = await screen.findByRole('dialog', { name: 'Change access for Rita Runner?' });
        expect(dialog).toHaveTextContent('End admin access for Rita Runner. They stay a workspace member');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        await waitFor(() => expect(set).toHaveBeenCalledWith(13, 'member', 'Owner changed admin access in Settings'));
    });

    it('does not send a change when cancelled, and asks for a real reason', async () => {
        const set = vi.spyOn(identityService, 'setWorkspaceRole');
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        await user.selectOptions(screen.getByLabelText('Access: Pavel Peer'), 'owner');
        await user.click(screen.getByRole('button', { name: 'Change access: Pavel Peer' }));
        const dialog = await screen.findByRole('dialog', { name: 'Change access for Pavel Peer?' });
        expect(dialog).toHaveTextContent('Make Pavel Peer an owner');
        await user.clear(within(dialog).getByLabelText('Reason (kept in the audit log)'));
        await user.type(within(dialog).getByLabelText('Reason (kept in the audit log)'), 'short');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        expect(await within(dialog).findByText('Give a reason of at least 8 characters.')).toBeVisible();
        await user.click(within(dialog).getByRole('button', { name: 'Cancel' }));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(set).not.toHaveBeenCalled();
    });

    it('keeps the dialog and its reason open and shows the server refusal in place', async () => {
        vi.spyOn(identityService, 'setWorkspaceRole').mockRejectedValue({ response: { status: 409, data: { detail: { code: 'last_owner_required', message: 'Server English text' } } } });
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Rita Runner');
        await user.selectOptions(screen.getByLabelText('Access: Rita Runner'), 'member');
        await user.click(screen.getByRole('button', { name: 'Change access: Rita Runner' }));
        const dialog = await screen.findByRole('dialog');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        expect(await within(dialog).findByRole('alert')).toHaveTextContent('Keep at least one owner');
        expect(within(dialog).getByLabelText('Reason (kept in the audit log)')).toHaveValue('Owner changed admin access in Settings');
    });

    it('shows each person\'s current role and offers only changes that mean something', async () => {
        renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        expect(screen.getByText('Now: Member, no admin access')).toBeVisible();
        expect(screen.getByText('Now: Admin (operator)')).toBeVisible();
        const optionsOf = (name: string) => within(screen.getByLabelText(`Access: ${name}`)).getAllByRole('option').map(option => option.textContent);
        // A member has no admin access to end, and is already a member.
        expect(optionsOf('Pavel Peer')).toEqual(['Choose access', 'Admin (operator)', 'Owner']);
        expect(optionsOf('Rita Runner')).toEqual(['Choose access', 'Owner', 'No admin access (member)']);
    });

    it('tells an operator that only an owner grants or revokes admin access, and loads nobody', () => {
        renderWithProviders(<AdminMembersPanel />, { identity: adminIdentity() });
        expect(screen.getByText('Only a workspace owner can grant or revoke admin access.')).toBeVisible();
        expect(screen.queryByRole('button')).not.toBeInTheDocument();
        expect(identityService.principals).not.toHaveBeenCalled();
    });

    it('shows nothing to a member', () => {
        renderWithProviders(<AdminMembersPanel />, { identity: memberIdentity() });
        expect(screen.queryByRole('heading')).not.toBeInTheDocument();
        expect(identityService.principals).not.toHaveBeenCalled();
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        await user.selectOptions(screen.getByLabelText('Доступ: Pavel Peer'), 'operator');
        await user.click(screen.getByRole('button', { name: 'Изменить доступ: Pavel Peer' }));
        expect(await screen.findByRole('dialog', { name: 'Изменить доступ для Pavel Peer?' })).toHaveTextContent('Pavel Peer станет администратором');
        await changeAppLanguage('en');
    });
});
