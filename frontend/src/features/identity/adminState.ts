import type { WorkspaceIdentity } from './identityService';

/**
 * Whether this session holds the admin view. The server's own answer (`admin` on the identity) is
 * the one source; a server that gives none is read by the person's workspace role. The browser holds
 * no admin key, so nothing stored in the tab can switch the view on.
 */
export const isAdminIdentity = (identity: WorkspaceIdentity | undefined) => {
    if (!identity) return false;
    return identity.admin ?? (identity.workspace_role === 'owner' || identity.workspace_role === 'operator');
};
