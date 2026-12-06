import { screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, memberIdentity, ownerIdentity } from '../../test/identityFixtures';
import { identityService } from '../../features/identity/identityService';
import { changeAppLanguage } from '../../i18n/i18n';
import { AdminMembersPanel } from './AdminMembersPanel';

const people = [
    { id: 1, kind: 'human' as const, display_name: 'Olga Owner', enabled: true, agent_actor_id: null },
    { id: 11, kind: 'human' as const, display_name: 'Pavel Peer', enabled: true, agent_actor_id: null },
    { id: 12, kind: 'human' as const, display_name: 'Disabled Dan', enabled: false, agent_actor_id: null },
    { id: 20, kind: 'agent' as const, display_name: 'Builder Bot', enabled: true, agent_actor_id: 5 },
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

    it('revokes admin to member with a confirmation that says what stays', async () => {
        const set = vi.spyOn(identityService, 'setWorkspaceRole').mockResolvedValue({ principal_id: 11, role: 'member' });
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        await user.selectOptions(screen.getByLabelText('Access: Pavel Peer'), 'member');
        await user.click(screen.getByRole('button', { name: 'Change access: Pavel Peer' }));
        const dialog = await screen.findByRole('dialog', { name: 'Change access for Pavel Peer?' });
        expect(dialog).toHaveTextContent('End admin access for Pavel Peer. They stay a workspace member');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        await waitFor(() => expect(set).toHaveBeenCalledWith(11, 'member', 'Owner changed admin access in Settings'));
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
        vi.spyOn(identityService, 'setWorkspaceRole').mockRejectedValue({ response: { status: 409, data: { detail: { code: 'last_owner_required', message: 'Keep at least one owner: make someone else an owner first.' } } } });
        const { user } = renderWithProviders(<AdminMembersPanel />, { identity: ownerIdentity() });
        await screen.findByText('Pavel Peer');
        await user.selectOptions(screen.getByLabelText('Access: Pavel Peer'), 'member');
        await user.click(screen.getByRole('button', { name: 'Change access: Pavel Peer' }));
        const dialog = await screen.findByRole('dialog');
        await user.click(within(dialog).getByRole('button', { name: 'Change access' }));
        expect(await within(dialog).findByRole('alert')).toHaveTextContent('Keep at least one owner');
        expect(within(dialog).getByLabelText('Reason (kept in the audit log)')).toHaveValue('Owner changed admin access in Settings');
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
