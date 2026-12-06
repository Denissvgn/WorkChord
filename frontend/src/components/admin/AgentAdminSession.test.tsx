import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderHook } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import { adminViewEnglish, adminViewRussian } from '../../i18n/adminView';
import { setAdminApiKey, clearAdminApiKey } from '../../utils/adminAccess';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import { useAdminAccess, useKeylessReader } from '../../hooks/useAdminAccess';
import { AdminViewIndicator } from './AdminViewIndicator';
import { AdminLockedSurface } from './AdminLockedSurface';
import { AgentAdminSessionBanner } from './AgentAdminSessionBanner';
import { AdminAccessGate } from '../settings/AdminAccessGate';
import { AdminAccessPanel } from '../settings/AdminAccessPanel';

const EXPIRES_AT = '2026-12-06T15:30:00Z';
const agentSession: WorkspaceIdentity = {
    mode: 'managed', authenticated: true, configured: true,
    principal: { id: 7, kind: 'agent', display_name: 'Coordinator' },
    profile: null, workspace_role: null, projects: {}, csrf_token: 'csrf', access: 'observe',
    observer: { client_label: 'agent admin view', expires_at: EXPIRES_AT, renewable_until: EXPIRES_AT },
    admin: false, agent_admin_session: { actor_id: 3, expires_at: EXPIRES_AT, renewable: false },
};

vi.mock('../../features/identity/identityContext', () => ({ useIdentity: () => ({ identity: agentSession }) }));

const copy = adminViewEnglish.agentSession;

describe('an agent read-only admin session in the browser', () => {
    it('shows its own state in the page chrome, announced as a status', () => {
        renderWithProviders(<AdminViewIndicator />);
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveAttribute('data-admin-view', 'read-only-agent');
        expect(indicator).toHaveTextContent(copy.indicator);
        expect(indicator).toHaveAttribute('title', copy.indicatorDetail);
    });

    it('carries a banner that names the agent, says nothing can change and when the session ends', () => {
        renderWithProviders(<AgentAdminSessionBanner />);
        const banner = screen.getByRole('status');
        expect(banner).toHaveTextContent('Read-only admin view (agent)');
        expect(banner).toHaveTextContent('agent Coordinator');
        expect(banner).toHaveTextContent('the server turns away every change');
        expect(banner).toHaveTextContent(/It ends at .*UTC and is not renewed\./);
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<><AdminViewIndicator /><AgentAdminSessionBanner /></>);
        const [indicator, banner] = screen.getAllByRole('status');
        expect(indicator).toHaveTextContent(adminViewRussian.agentSession.indicator);
        expect(banner).toHaveTextContent(adminViewRussian.agentSession.title);
        expect(banner.textContent).not.toMatch(/adminView\./);
        await changeAppLanguage('en');
    });

    it('never unlocks: the unlock control is disabled, says why, and opens no key entry', async () => {
        const { user } = renderWithProviders(<AdminLockedSurface surface="connect" defaultOpen />);
        const region = screen.getByTestId('admin-locked-surface');
        expect(region).toHaveTextContent(copy.lockedWhy);
        expect(region).not.toHaveTextContent(adminViewEnglish.unlockHow);
        const unlock = within(region).getByRole('button', { name: adminViewEnglish.unlockAction });
        expect(unlock).toBeDisabled();
        expect(unlock).toHaveAttribute('title', copy.unlockUnavailable);
        await user.click(unlock);
        expect(screen.queryByLabelText(/admin key/i)).not.toBeInTheDocument();
    });

    it('takes no admin key in the access panel', () => {
        renderWithProviders(<AdminAccessPanel />);
        const field = screen.getByLabelText(/admin key/i);
        expect(field).toBeDisabled();
        expect(field).toHaveAccessibleDescription(copy.keyEntryUnavailable);
        expect(screen.getByRole('button', { name: /save/i })).toBeDisabled();
    });

    it('reads settings read-only, with every control inside disabled and described by the note', () => {
        renderWithProviders(
            <AdminAccessGate readable showPanel={false}>
                <label>Sender<input defaultValue="ops@example.com" /></label>
                <button type="button">Save settings</button>
            </AdminAccessGate>,
        );
        expect(screen.getByLabelText('Sender')).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Save settings' })).toBeDisabled();
        expect(screen.getByRole('group')).toHaveAccessibleDescription(/read-only/i);
        expect(screen.getByRole('button', { name: adminViewEnglish.unlockAction })).toBeDisabled();
    });

    it('is a reader of settings and work views, and a key stored in the tab never makes it an admin', () => {
        setAdminApiKey('stored-operator-key');
        try {
            expect(renderHook(() => useKeylessReader()).result.current).toEqual({ settings: true, workViews: true });
            const access = renderHook(() => useAdminAccess()).result.current;
            expect(access.hasAdminAccess).toBe(false);
            expect(access.hasAdminKey).toBe(false);
        } finally {
            clearAdminApiKey();
        }
    });
});
