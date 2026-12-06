import { describe, expect, it, vi } from 'vitest';
import { renderHook } from '@testing-library/react';
import type { ReactNode } from 'react';
import { IdentityContext } from '../features/identity/identityContext';
import type { WorkspaceIdentity } from '../features/identity/identityService';
import { clearAdminApiKey, setAdminApiKey } from '../utils/adminAccess';
import { useAdminView } from './useAdminView';

const identity = (overrides: Partial<WorkspaceIdentity>): WorkspaceIdentity => ({
    mode: 'managed', authenticated: true, configured: true, principal: null, profile: null,
    workspace_role: null, projects: {}, csrf_token: null, ...overrides,
});
const viewFor = (value: WorkspaceIdentity) => renderHook(() => useAdminView(), {
    wrapper: ({ children }: { children: ReactNode }) => (
        <IdentityContext.Provider value={{ identity: value, refresh: vi.fn(), signOut: async () => undefined }}>{children}</IdentityContext.Provider>
    ),
}).result.current.on;

describe('useAdminView', () => {
    it('follows the server when it says admin, even with no key and no role', () => {
        expect(viewFor(identity({ admin: true }))).toBe(true);
    });

    it('follows the server when it says not admin, even with an operator role or a key', () => {
        expect(viewFor(identity({ admin: false, workspace_role: 'operator' }))).toBe(false);
        setAdminApiKey('operator-key');
        expect(viewFor(identity({ admin: false }))).toBe(false);
        clearAdminApiKey();
    });

    it('falls back to key presence and role when the server gives no answer', () => {
        expect(viewFor(identity({}))).toBe(false);
        expect(viewFor(identity({ workspace_role: 'owner' }))).toBe(true);
    });
});
