import { useEffect, useState } from 'react';
import { ADMIN_API_KEY_CHANGED_EVENT, hasAdminApiKey } from '../utils/adminAccess';
import { useIdentity } from '../features/identity/identityContext';

export const useAdminAccess = () => {
    const identity = useIdentity();
    const [hasAdminKey, setHasAdminKey] = useState(hasAdminApiKey());

    useEffect(() => {
        const refreshAdminKeyState = () => setHasAdminKey(hasAdminApiKey());
        window.addEventListener(ADMIN_API_KEY_CHANGED_EVENT, refreshAdminKeyState);
        window.addEventListener('storage', refreshAdminKeyState);
        return () => {
            window.removeEventListener(ADMIN_API_KEY_CHANGED_EVENT, refreshAdminKeyState);
            window.removeEventListener('storage', refreshAdminKeyState);
        };
    }, []);

    const current = identity?.identity;
    const role = current?.workspace_role;
    // A person's session and an agent's read-only admin session never send a stored admin key (services/api.ts).
    const effectiveKey = hasAdminKey && current?.principal?.kind !== 'human' && current?.principal?.kind !== 'agent';
    const actingAsOperator = effectiveKey && current?.mode === 'trusted_local' && !current.principal;
    const hasAdminAccess = effectiveKey || role === 'owner' || role === 'operator';
    return { hasAdminKey: hasAdminAccess, hasAdminAccess, actingAsOperator };
};

/**
 * Whether this person may read settings and views of work without the admin key:
 * a trusted-local session, a workspace member, or an agent's read-only admin session. The server applies the same rule
 * and withholds sensitive values; every change still needs the key.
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

/** Settings panels load for key holders and for keyless readers, who see them read-only. */
export const useCanReadSettings = () => {
    const { hasAdminKey } = useAdminAccess();
    const reader = useKeylessReader();
    return hasAdminKey || reader.settings;
};
