import { useIdentity } from './identityContext';
import { isAdminIdentity } from './adminState';

/**
 * How a session could turn the admin view on, as the server's own answer allows it.
 * - `local_code`: a trusted-local browser, confirmed with a code from the server.
 * - `sign_in`: the session ended; signing in again restores it.
 * - `none`: nothing a person can press here would succeed (not an admin, a read-only session,
 *   or the view is already on). The explanation says who can change that.
 */
export type AdminUnlockPath = 'local_code' | 'sign_in' | 'none';
export type AdminUnlockReason = 'on' | 'observer' | 'not_admin' | 'local' | 'signed_out';

export const useAdminUnlockPath = (): { path: AdminUnlockPath; reason: AdminUnlockReason } => {
    const identity = useIdentity()?.identity;
    if (!identity) return { path: 'none', reason: 'not_admin' };
    if (isAdminIdentity(identity)) return { path: 'none', reason: 'on' };
    if (identity.access === 'observe') return { path: 'none', reason: 'observer' };
    if (identity.mode === 'trusted_local' && !identity.principal) return { path: 'local_code', reason: 'local' };
    if (identity.authentication_error === 'session_expired' || !identity.authenticated) return { path: 'sign_in', reason: 'signed_out' };
    return { path: 'none', reason: 'not_admin' };
};

/** Address that signs the person in again and returns them to this page. */
export const signInAgainUrl = () => `/api/auth/login?return_to=${encodeURIComponent(window.location.pathname + window.location.search)}`;

/**
 * For a sign-in link, on click: it was drawn with the address of that moment, and the page has to return to the
 * address it has when the link is followed.
 */
export const refreshSignInAgain = (event: { currentTarget: HTMLAnchorElement }) => { event.currentTarget.href = signInAgainUrl(); };
