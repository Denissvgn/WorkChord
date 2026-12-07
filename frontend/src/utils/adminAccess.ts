import { getApiErrorMessage, getApiErrorStatus } from './apiError';

/**
 * Earlier versions kept a pasted admin key in this tab's session storage. The browser no longer
 * stores or sends the key; this is the name that stored copy used, kept only to remove it.
 */
const LEGACY_ADMIN_API_KEY_STORAGE_KEY = 'workchord_admin_api_key';

export interface AdminAccessErrorMessages {
    missingOrInvalid: string;
    backendNotConfigured: string;
    fallback: string;
}

/** Remove a key stored by an earlier version, from this tab and from any local storage. */
export const removeLegacyAdminApiKey = () => {
    if (typeof window === 'undefined') return;
    for (const storage of [() => window.sessionStorage, () => window.localStorage]) {
        try { storage().removeItem(LEGACY_ADMIN_API_KEY_STORAGE_KEY); } catch { /* storage unavailable */ }
    }
};

export const getAdminAccessErrorMessage = (
    error: unknown,
    messages: AdminAccessErrorMessages,
) => {
    const status = getApiErrorStatus(error);
    if (status === 401) return messages.missingOrInvalid;
    if (status === 503) return messages.backendNotConfigured;
    return getApiErrorMessage(error, messages.fallback);
};
