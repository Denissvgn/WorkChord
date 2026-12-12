import axios, { AxiosHeaders } from 'axios';
import { removeLegacyAdminApiKey } from '../utils/adminAccess';
import { getAgentApiKey } from '../utils/agentAccess';
import { requestStepUp, stepUpRequestFrom } from './stepUp';

declare module 'axios' {
    interface AxiosRequestConfig {
        /** Set on a request whose 401 must not be read as an expired session (for example a pairing check). */
        skipIdentityExpiry?: boolean;
        /** Opt an individual non-agent route into the browser's agent key transport. */
        agentCredential?: boolean;
        /** Set once a refused sensitive write has been sent again after the person confirmed. */
        stepUpRetried?: boolean;
    }
}

// An earlier version kept a pasted admin key in this tab. The browser administers with its own
// session and no longer stores or sends that key, so a stored copy is removed on first load.
removeLegacyAdminApiKey();

export const IDENTITY_EXPIRED_EVENT = 'workchord-identity-expired';
let csrfToken: string | null = null;
let humanSession = false;
/**
 * `sessionOnly`: the session is the credential (a person's, or an agent's read-only admin session),
 * so no key stored in this tab is sent beside it.
 */
export const setSessionIntegrity = (token: string | null, sessionOnly: boolean) => {
    csrfToken = token;
    humanSession = sessionOnly;
};

const api = axios.create({
    baseURL: '/api',
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
});

api.interceptors.request.use((config) => {
    const agentApiKey = getAgentApiKey();
    const sendsAgentCredential = config.agentCredential || config.url?.startsWith('/agent');
    if (
        (csrfToken || (agentApiKey && sendsAgentCredential))
        && (!config.headers || typeof config.headers.set !== 'function')
    ) {
        config.headers = new AxiosHeaders(config.headers);
    }
    // The static admin key is for scripts. A browser never sends it.
    config.headers?.delete?.('X-Admin-API-Key');
    // A person's session sends no agent key, so a refusal of an /agent request is the session being rejected, whatever the caller asked.
    if (humanSession && sendsAgentCredential) config.skipIdentityExpiry = false;
    if (agentApiKey && sendsAgentCredential && !humanSession) {
        config.headers.set('X-Agent-API-Key', agentApiKey);
    }
    if (csrfToken && !['get', 'head', 'options'].includes((config.method ?? 'get').toLowerCase())) {
        config.headers.set('X-CSRF-Token', csrfToken);
    }
    return config;
});

api.interceptors.response.use(response => response, async error => {
    // A sensitive write the server wants confirmed is confirmed first, then sent again unchanged.
    const stepUp = stepUpRequestFrom(error);
    if (stepUp && error.config && !error.config.stepUpRetried && typeof window !== 'undefined') {
        if (await requestStepUp(stepUp)) return api.request({ ...error.config, stepUpRetried: true });
        return Promise.reject(error);
    }
    // A request that checks one credential reports its own rejection; it does not mean the session ended.
    if (error.response?.status === 401 && error.config?.url !== '/auth/me' && !error.config?.skipIdentityExpiry && typeof window !== 'undefined') {
        window.dispatchEvent(new Event(IDENTITY_EXPIRED_EVENT));
    }
    return Promise.reject(error);
});

export default api;
