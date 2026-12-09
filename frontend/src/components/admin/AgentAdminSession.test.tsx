/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderHook } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import { adminViewEnglish, adminViewRussian } from '../../i18n/adminView';
import type { WorkspaceIdentity } from '../../features/identity/identityService';
import { useAdminAccess, useKeylessReader } from '../../hooks/useAdminAccess';
import { AdminViewIndicator } from './AdminViewIndicator';
import { AdminLockedSurface } from './AdminLockedSurface';
import { AgentAdminSessionBanner } from './AgentAdminSessionBanner';
import { AdminAccessGate } from '../settings/AdminAccessGate';
import { AdminAccessPanel } from '../settings/AdminAccessPanel';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { Modal } from '../common/Modal';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { getApiErrorMessage } from '../../utils/apiError';
import { setAgentAdminSessionMode } from '../../utils/sessionMode';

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

    it('keeps only its title and a Details control on a narrow screen, with the rest one tap away', async () => {
        const { user } = renderWithProviders(<AgentAdminSessionBanner />);
        const banner = screen.getByRole('status');
        const details = within(banner).getByRole('button', { name: copy.showDetails });
        expect(details).toHaveAttribute('aria-expanded', 'false');
        expect(banner).toHaveAttribute('data-expanded', 'false');
        // Screen readers still get the whole text while it is folded away.
        expect(banner).toHaveTextContent('the server turns away every change');
        await user.click(details);
        expect(banner).toHaveAttribute('data-expanded', 'true');
        // The control keeps its words; only aria-expanded changes, so the status region is not re-announced.
        expect(details).toHaveAttribute('aria-expanded', 'true');
        expect(details).toHaveTextContent(copy.showDetails);
        await user.click(details);
        expect(details).toHaveAttribute('aria-expanded', 'false');
        expect(details).toHaveTextContent(copy.showDetails);

        // The control only shows below 640px; there the folded text is visually hidden, not removed.
        const css = readFileSync(resolve(process.cwd(), 'src/styles/planning-masters.css'), 'utf8');
        expect(css).toMatch(/\.wc \.agent-admin-session-banner-toggle \{ display: none; \}/);
        const narrow = /@media \(max-width: 639px\) \{\s*\.wc \.agent-admin-session-banner \{[\s\S]*?\n\}/.exec(css)?.[0] ?? '';
        expect(narrow).toMatch(/\.agent-admin-session-banner-toggle \{ display: inline-flex;/);
        expect(narrow).toMatch(/\[data-expanded="false"\] \.agent-admin-session-banner-detail \{\s*display: block; position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset\(50%\)/);
        expect(narrow).not.toMatch(/display: none/);
    });

    it('keeps its full height inside the full-height app shell', () => {
        renderWithProviders(<AgentAdminSessionBanner />);
        expect(screen.getByRole('status')).toHaveClass('shrink-0');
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
        expect(region).not.toHaveTextContent(adminViewEnglish.unlockHow.local);
        expect(region).not.toHaveTextContent(adminViewEnglish.unlockHow.observer);
        const unlock = within(region).getByRole('button', { name: adminViewEnglish.unlockAction });
        expect(unlock).toBeDisabled();
        expect(unlock).toHaveAttribute('title', copy.unlockUnavailable);
        await user.click(unlock);
        expect(screen.queryByLabelText(/admin key/i)).not.toBeInTheDocument();
    });

    it('offers no admin access in the access panel and says why', () => {
        renderWithProviders(<AdminAccessPanel />);
        expect(screen.queryByLabelText(/admin key/i)).not.toBeInTheDocument();
        expect(screen.getByText(copy.accessUnavailable)).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: adminViewEnglish.access.confirmNow })).not.toBeInTheDocument();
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

    it('is a reader of settings and work views, and never an admin', () => {
        expect(renderHook(() => useKeylessReader()).result.current).toEqual({ settings: true, workViews: true });
        expect(renderHook(() => useAdminAccess()).result.current.hasAdminAccess).toBe(false);
    });

    it('disables the commit controls of drawers and dialogs and says why, keeping view-only footers usable', () => {
        const noop = () => undefined;
        const { unmount } = renderWithProviders(
            <SlideOverDrawer open title="Edit task" onClose={noop} footer={<button type="submit">Save task</button>}>
                <p>Task body</p>
            </SlideOverDrawer>,
        );
        const save = screen.getByRole('button', { name: 'Save task' });
        expect(save).toBeDisabled();
        expect(screen.getByTestId('read-only-session-fieldset')).toHaveAccessibleDescription(copy.writeRefused);
        expect(screen.getByRole('button', { name: /close/i })).toBeEnabled();
        unmount();
        renderWithProviders(<>
            <Modal open title="Import" closeLabel="Close" onClose={noop} footer={<button type="button">Import tasks</button>} />
            <Modal open title="Menu" closeLabel="Close menu" onClose={noop} footerCommits={false} footer={<button type="button">Shortcut setting</button>} />
        </>);
        expect(screen.getByRole('button', { name: 'Import tasks' })).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Shortcut setting' })).toBeEnabled();
    });

    it('lets a confirmation be read and cancelled but not confirmed', () => {
        const noop = () => undefined;
        renderWithProviders(<ConfirmDialog open title="Delete project?" description="It goes for good." confirmLabel="Delete"
            cancelLabel="Keep" closeLabel="Close" onConfirm={noop} onCancel={noop} />);
        const confirm = screen.getByRole('button', { name: 'Delete' });
        expect(confirm).toBeDisabled();
        expect(confirm).toHaveAccessibleDescription(copy.writeRefused);
        expect(screen.getByRole('button', { name: 'Keep' })).toBeEnabled();
    });

    it.each([
        ['en', true, adminViewEnglish.agentSession.writeRefused],
        ['en', false, adminViewEnglish.readOnlyRefused],
        ['ru', true, adminViewRussian.agentSession.writeRefused],
        ['ru', false, adminViewRussian.readOnlyRefused],
    ])('words the server refusal of a read-only session in %s (agent session: %s)', async (language, agent, expected) => {
        await changeAppLanguage(language);
        setAgentAdminSessionMode(agent);
        try {
            const refusal = { response: { status: 403, data: { detail: { code: 'read_only_credential', message: 'This agent session can only read.' } } } };
            expect(getApiErrorMessage(refusal, 'fallback')).toBe(expected);
        } finally {
            setAgentAdminSessionMode(false);
            await changeAppLanguage('en');
        }
    });
});
