import { useTranslation } from 'react-i18next';
import { useIdentity } from './identityContext';
import type { WorkspaceIdentity } from './identityService';

/** Whether this browser session may change nothing, and the one reason a disabled control gives for it. */
export interface ReadOnlyState {
    readOnly: boolean;
    /** The text a control shows while it is disabled for this session; null when the session may edit. */
    reason: string | null;
}

/**
 * Whether the identity payload describes a read-only session. It mirrors the server, which treats any
 * session whose `access` is not "full" as read-only (`UserSession.read_only`) and refuses its writes:
 * a paired observer and an agent's read-only admin session alike. An unknown level counts as read-only,
 * as on the server; a payload without a session (`access` null) is not a read-only session.
 */
export const isReadOnlySession = (identity: WorkspaceIdentity | null | undefined): boolean => {
    if (!identity) return false;
    if (identity.agent_admin_session) return true;
    return identity.access != null && identity.access !== 'full';
};

/**
 * The one read-only signal for controls that change data. Read it where a control is drawn and pass
 * `reason` to `DisabledControl` (or a menu item's `disabledReason`), so every disabled control says why
 * in the same words. The server remains the authority; this only keeps controls from offering a change
 * it will refuse.
 */
export const useReadOnly = (): ReadOnlyState => {
    const identity = useIdentity()?.identity;
    const { t } = useTranslation();
    const readOnly = isReadOnlySession(identity);
    return { readOnly, reason: readOnly ? t('disabledReasons.readOnlySession') : null };
};
