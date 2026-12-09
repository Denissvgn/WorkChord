import { describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, confirmedLocalIdentity, memberIdentity } from '../../test/identityFixtures';
import type { WorkspaceIdentity } from './identityService';
import { isReadOnlySession, useReadOnly } from './useReadOnly';

const Probe = () => {
    const { readOnly, reason } = useReadOnly();
    return <p>{readOnly ? `read-only: ${reason}` : `editable: ${String(reason)}`}</p>;
};

describe('isReadOnlySession', () => {
    it('matches the server: any session level but full is read-only, an agent admin session included', () => {
        expect(isReadOnlySession(memberIdentity({ access: 'observe' }))).toBe(true);
        expect(isReadOnlySession(adminIdentity({ access: 'observe' }))).toBe(true);
        expect(isReadOnlySession(memberIdentity({
            principal: { id: 3, kind: 'agent', display_name: 'Builder' }, access: 'observe',
            agent_admin_session: { actor_id: 4, expires_at: '2030-01-01T00:00:00Z', renewable: false },
        }))).toBe(true);
        // An unknown level fails closed, as UserSession.read_only does.
        expect(isReadOnlySession(memberIdentity({ access: 'later' as unknown as WorkspaceIdentity['access'] }))).toBe(true);
    });

    it('leaves full sessions, sessionless payloads and a missing identity editable', () => {
        expect(isReadOnlySession(memberIdentity({ access: 'full' }))).toBe(false);
        expect(isReadOnlySession(confirmedLocalIdentity({ access: 'full' }))).toBe(false);
        expect(isReadOnlySession(memberIdentity({ access: null }))).toBe(false);
        expect(isReadOnlySession(memberIdentity())).toBe(false);
        expect(isReadOnlySession(undefined)).toBe(false);
        expect(isReadOnlySession(null)).toBe(false);
    });
});

describe('useReadOnly', () => {
    it('gives observer and agent admin sessions the same reason', () => {
        const { unmount } = renderWithProviders(<Probe />, { identity: memberIdentity({ access: 'observe' }) });
        expect(screen.getByText('read-only: This session is read-only.')).toBeInTheDocument();
        unmount();
        renderWithProviders(<Probe />, { identity: memberIdentity({
            principal: { id: 3, kind: 'agent', display_name: 'Builder' }, access: 'observe',
            agent_admin_session: { actor_id: 4, expires_at: '2030-01-01T00:00:00Z', renewable: false },
        }) });
        expect(screen.getByText('read-only: This session is read-only.')).toBeInTheDocument();
    });

    it('gives no reason to an editable session', () => {
        renderWithProviders(<Probe />, { identity: memberIdentity({ access: 'full' }) });
        expect(screen.getByText('editable: null')).toBeInTheDocument();
    });

    it('says why in Russian', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        try {
            renderWithProviders(<Probe />, { identity: memberIdentity({ access: 'observe' }) });
            expect(screen.getByText('read-only: Этот сеанс только для чтения.')).toBeInTheDocument();
        } finally {
            await i18n.changeLanguage('en');
        }
    });
});
