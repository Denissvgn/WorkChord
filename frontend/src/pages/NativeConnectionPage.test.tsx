import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../test/renderWithProviders';
import { IdentityContext } from '../features/identity/identityContext';
import NativeConnectionPage from './NativeConnectionPage';
import { memberIdentity } from '../test/identityFixtures';

const service = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }));
vi.mock('../services/api', () => ({ default: service }));

const request = 'r'.repeat(43);
const content = (principal = 1) => <IdentityContext.Provider value={{ identity: {
    mode: 'managed', authenticated: true, configured: true, principal: { id: principal, kind: 'human', display_name: principal === 1 ? 'Sam' : 'Ada' },
    profile: null, workspace_role: null, projects: {}, csrf_token: 'csrf',
}, refresh: vi.fn(), signOut: async () => undefined }}><NativeConnectionPage /></IdentityContext.Provider>;
const renderPage = () => renderWithProviders(content(),
{ initialEntries: [`/mobile/connect?request=${request}`] });
const localContent = () => <IdentityContext.Provider value={{ identity: {
    mode: 'trusted_local', authenticated: false, configured: false, principal: null,
    profile: null, workspace_role: null, projects: {}, csrf_token: null,
}, refresh: vi.fn(), signOut: async () => undefined }}><NativeConnectionPage /></IdentityContext.Provider>;
const observerRequest = (access: 'observe' | 'full' = 'observe') => ({ data: {
    verification_code: 'WXYZ-2345', expires_at: new Date(Date.now() + 5 * 60_000).toISOString(), approved: false,
    access, client_label: 'Desk reader' } });

describe('native connection consent', () => {
    beforeEach(() => {
        vi.resetAllMocks();
        service.get.mockResolvedValue({ data: { verification_code: 'ABCD-EFGH', expires_at: new Date(Date.now() + 5 * 60_000).toISOString(), approved: false } });
        service.post.mockResolvedValue({ data: { approved: true } });
    });

    it('requires explicit code confirmation and shows the account before approval', async () => {
        const { user } = renderPage();
        await screen.findByText('ABCD-EFGH');
        expect(screen.getByText('Your device will sign in as Sam.')).toBeInTheDocument();
        const button = screen.getByRole('button', { name: 'Approve connection' });
        expect(button).toBeDisabled();
        await user.click(screen.getByRole('checkbox'));
        await user.click(button);
        await screen.findByText('Connection approved. Return to your device and check the connection.');
        expect(service.post).toHaveBeenCalledWith(`/auth/native-connections/${request}/approve`, { verification_code: 'ABCD-EFGH' });
    });

    it('shows the expiry and lets the user deny the request', async () => {
        service.post.mockResolvedValue({ data: { denied: true } });
        const { user } = renderPage();
        await screen.findByText('ABCD-EFGH');
        expect(screen.getByText(/^Expires in [45]:\d\d$/)).toBeInTheDocument();
        expect(screen.getByText(/gets your access to this workspace/)).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Deny' }));
        await screen.findByText('Connection denied. Your device was not connected.');
        expect(service.post).toHaveBeenCalledWith(`/auth/native-connections/${request}/deny`, undefined);
    });

    it('says when the request has expired instead of offering approval', async () => {
        service.get.mockResolvedValue({ data: { verification_code: 'ABCD-EFGH', expires_at: new Date(Date.now() - 1000).toISOString(), approved: false } });
        renderPage();
        await screen.findByText('This request has expired. Start again on your device.');
        expect(screen.queryByRole('button', { name: 'Approve connection' })).not.toBeInTheDocument();
    });

    it('keeps failed approval recoverable without claiming success', async () => {
        service.post.mockRejectedValue(new Error('Connection expired'));
        const { user } = renderPage();
        await screen.findByText('ABCD-EFGH');
        await user.click(screen.getByRole('checkbox'));
        await user.click(screen.getByRole('button', { name: 'Approve connection' }));
        await waitFor(() => expect(screen.getByRole('alert')).toBeInTheDocument());
        expect(screen.getByRole('button', { name: 'Approve connection' })).toBeEnabled();
        expect(screen.queryByText('Connection approved. Return to your device and check the connection.')).not.toBeInTheDocument();
    });

    it('explains a read-only reader before a signed-in person approves it', async () => {
        service.get.mockResolvedValue(observerRequest());
        const { user } = renderPage();
        await screen.findByText('WXYZ-2345');
        expect(screen.getByRole('heading', { name: 'Connect a read-only reader' })).toBeInTheDocument();
        expect(screen.getByText('Desk reader will read this workspace as Sam.')).toBeInTheDocument();
        expect(screen.getByText(/cannot change anything/)).toBeInTheDocument();
        await user.click(screen.getByRole('checkbox', { name: 'I started this reader and the code matches what it shows.' }));
        await user.click(screen.getByRole('button', { name: 'Approve connection' }));
        await screen.findByText('Reader approved. It can start reading now.');
    });

    it('lets a trusted-local browser approve a reader with its own session', async () => {
        service.get.mockImplementation(async (url: string) => url === '/session/whoami' ? { data: {} } : observerRequest());
        const { user } = renderWithProviders(localContent(), { initialEntries: [`/mobile/connect?request=${request}`] });
        await screen.findByText('Desk reader will read this trusted-local workspace.');
        expect(service.get).toHaveBeenNthCalledWith(1, '/session/whoami', expect.anything());
        expect(screen.getByText(/can read everything in this workspace/)).toBeInTheDocument();
        await user.click(screen.getByRole('checkbox'));
        await user.click(screen.getByRole('button', { name: 'Approve connection' }));
        await screen.findByText('Reader approved. It can start reading now.');
        expect(service.post).toHaveBeenCalledWith(`/auth/native-connections/${request}/approve`, { verification_code: 'WXYZ-2345' });
    });

    it('does not let a trusted-local browser approve full device access', async () => {
        service.get.mockImplementation(async (url: string) => url === '/session/whoami' ? { data: {} } : observerRequest('full'));
        renderWithProviders(localContent(), { initialEntries: [`/mobile/connect?request=${request}`] });
        await screen.findByText('Sign in with a human account to connect your device.');
        expect(screen.queryByRole('button', { name: 'Approve connection' })).not.toBeInTheDocument();
    });

    it('requires confirmation again after the signed-in account changes', async () => {
        const { user, rerender } = renderPage();
        await screen.findByText('ABCD-EFGH');
        await user.click(screen.getByRole('checkbox'));
        expect(screen.getByRole('button', { name: 'Approve connection' })).toBeEnabled();
        rerender(content(2));
        await screen.findByText('Your device will sign in as Ada.');
        expect(screen.getByRole('checkbox')).not.toBeChecked();
        expect(screen.getByRole('button', { name: 'Approve connection' })).toBeDisabled();
    });
});

describe('native connection consent in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const session = (access: 'observe' | 'full') => memberIdentity({ access, principal: { id: 1, kind: 'human', display_name: 'Sam' } });

    beforeEach(() => {
        vi.resetAllMocks();
        service.get.mockResolvedValue({ data: { verification_code: 'ABCD-EFGH', expires_at: new Date(Date.now() + 5 * 60_000).toISOString(), approved: false } });
        service.post.mockResolvedValue({ data: { approved: true } });
    });

    it('keeps Approve and Deny off and says why, even after the code is confirmed', async () => {
        const { user } = renderWithProviders(<NativeConnectionPage />, { initialEntries: [`/mobile/connect?request=${request}`], identity: session('observe') });
        await screen.findByText('ABCD-EFGH');
        await user.click(screen.getByRole('checkbox'));
        for (const name of ['Approve connection', 'Deny']) {
            const button = screen.getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription(READ_ONLY);
        }
        expect(screen.getByText(READ_ONLY, { selector: 'p' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Deny' }));
        expect(service.post).not.toHaveBeenCalled();
    });

    it('leaves both open in an editable session', async () => {
        const { user } = renderWithProviders(<NativeConnectionPage />, { initialEntries: [`/mobile/connect?request=${request}`], identity: session('full') });
        await screen.findByText('ABCD-EFGH');
        await user.click(screen.getByRole('checkbox'));
        expect(screen.getByRole('button', { name: 'Approve connection' })).toBeEnabled();
        expect(screen.getByRole('button', { name: 'Deny' })).toBeEnabled();
        expect(screen.queryByText(READ_ONLY)).toBeNull();
    });
});
