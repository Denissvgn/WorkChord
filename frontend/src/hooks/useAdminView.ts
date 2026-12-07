import { useAdminAccess } from './useAdminAccess';
import { useIdentity } from '../features/identity/identityContext';

/**
 * Whether the admin view is on in this browser tab. Every surface that explains why it is locked,
 * and the indicator in the page chrome, read this one answer, and the surface gates read the same
 * derivation through `useAdminAccess`, so the indicator and the unlocked state cannot disagree.
 * `agentReadOnly` marks an agent's read-only admin session: admin screens show read-only and
 * nothing unlocks.
 */
export const useAdminView = () => {
    const { hasAdminAccess } = useAdminAccess();
    const agentReadOnly = useAgentAdminSession() !== null;
    return { on: hasAdminAccess, agentReadOnly };
};

/** The agent's read-only admin browser session this tab runs in, or null. */
export const useAgentAdminSession = () => {
    const identity = useIdentity()?.identity;
    return identity?.principal?.kind === 'agent' ? identity.agent_admin_session ?? null : null;
};
