import { describe, expect, it, vi } from 'vitest';
import { renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { IdentityContext } from '../features/identity/identityContext';
import type { WorkspaceIdentity } from '../features/identity/identityService';
import { useAdminAccess } from './useAdminAccess';
import { useAdminView } from './useAdminView';

const identity = (overrides: Partial<WorkspaceIdentity>): WorkspaceIdentity => ({
    mode: 'managed', authenticated: true, configured: true, principal: null, profile: null,
    workspace_role: null, projects: {}, csrf_token: null, ...overrides,
});
const wrapper = (value: WorkspaceIdentity) => ({ children }: { children: ReactNode }) => (
    <IdentityContext.Provider value={{ identity: value, refresh: vi.fn(), signOut: async () => undefined }}>{children}</IdentityContext.Provider>
);
const viewFor = (value: WorkspaceIdentity) => renderHook(() => useAdminView(), { wrapper: wrapper(value) }).result.current.on;
const accessFor = (value: WorkspaceIdentity) => renderHook(() => useAdminAccess(), { wrapper: wrapper(value) }).result.current.hasAdminAccess;

describe('useAdminView', () => {
    it('follows the server when it says admin, even with no role', () => {
        expect(viewFor(identity({ admin: true }))).toBe(true);
    });

    it('follows the server when it says not admin, even with an operator role or a stored key', () => {
        expect(viewFor(identity({ admin: false, workspace_role: 'operator' }))).toBe(false);
        sessionStorage.setItem('workchord_admin_api_key', 'operator-key');
        expect(viewFor(identity({ admin: false }))).toBe(false);
        sessionStorage.clear();
    });

    it('falls back to the workspace role when the server gives no answer', () => {
        expect(viewFor(identity({}))).toBe(false);
        expect(viewFor(identity({ workspace_role: 'owner' }))).toBe(true);
    });

    it('agrees with the gates that read useAdminAccess in every case', () => {
        const cases = [identity({ admin: true }), identity({ admin: false, workspace_role: 'owner' }), identity({}), identity({ workspace_role: 'operator' })];
        for (const value of cases) expect(viewFor(value)).toBe(accessFor(value));
    });

    it('is off with no identity at all', () => {
        expect(renderHook(() => useAdminView()).result.current.on).toBe(false);
    });
});
