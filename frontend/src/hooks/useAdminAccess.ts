import { useIdentity } from '../features/identity/identityContext';
import { isAdminIdentity } from '../features/identity/adminState';

/** Whether this session holds the admin view; see `isAdminIdentity` for the one rule. */
export const useAdminAccess = () => {
    const hasAdminAccess = isAdminIdentity(useIdentity()?.identity);
    return { hasAdminAccess };
};

/**
 * Whether this person may read settings and views of work without the admin view:
 * a trusted-local session, a workspace member, or an agent's read-only admin session. The server applies the same rule
 * and withholds sensitive values; every change still needs the admin view.
 */
export const useKeylessReader = () => {
    const identity = useIdentity()?.identity;
    if (!identity) return { settings: false, workViews: false };
    const local = identity.mode === 'trusted_local' && !identity.principal;
    // `!= null`: an absent role is not membership, matching the server's `is not None`.
    const member = identity.principal?.kind === 'human' && identity.workspace_role != null;
    const projectMember = identity.principal?.kind === 'human' && Object.keys(identity.projects ?? {}).length > 0;
    // An agent's read-only admin session reads settings and work views like a member, redacted by the server.
    const agentReader = identity.principal?.kind === 'agent' && Boolean(identity.agent_admin_session);
    return { settings: local || member || agentReader, workViews: local || member || projectMember || agentReader };
};

/** Settings panels load for admins and for readers without the admin view, who see them read-only. */
export const useCanReadSettings = () => {
    const { hasAdminAccess } = useAdminAccess();
    const reader = useKeylessReader();
    return hasAdminAccess || reader.settings;
};
