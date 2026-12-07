import type { WorkspaceIdentity } from '../features/identity/identityService';

const base: WorkspaceIdentity = {
    mode: 'managed', authenticated: true, configured: true, principal: null, profile: null,
    workspace_role: null, projects: {}, csrf_token: null,
};

/** A signed-in workspace admin whose elevation has expired or never began. */
export const adminIdentity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => ({
    ...base, principal: { id: 7, kind: 'human', display_name: 'Ada Admin' }, workspace_role: 'operator',
    admin: true, elevated_until: null, local_admin_confirmed: false, csrf_token: 'csrf', ...overrides,
});

/** A signed-in workspace owner. */
export const ownerIdentity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => adminIdentity({
    principal: { id: 1, kind: 'human', display_name: 'Olga Owner' }, workspace_role: 'owner', ...overrides,
});

/** A signed-in member without the admin capability. */
export const memberIdentity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => ({
    ...base, principal: { id: 9, kind: 'human', display_name: 'Mia Member' }, workspace_role: 'member',
    admin: false, elevated_until: null, local_admin_confirmed: false, csrf_token: 'csrf', ...overrides,
});

/** A trusted-local browser that has not been confirmed with a server code. */
export const localIdentity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => ({
    ...base, mode: 'trusted_local', authenticated: false, admin: false, elevated_until: null, local_admin_confirmed: false, ...overrides,
});

/** A trusted-local browser confirmed with a server code. */
export const confirmedLocalIdentity = (overrides: Partial<WorkspaceIdentity> = {}): WorkspaceIdentity => localIdentity({
    admin: true, local_admin_confirmed: true, csrf_token: 'local-csrf', ...overrides,
});
