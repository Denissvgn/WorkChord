import api from '../../services/api';

/** A linked profile is verified; a trusted-local session's own choice is not. */
export interface WorkProfile { id: number; display_name: string; verified?: boolean }

export interface WorkspaceIdentity {
    mode: 'managed' | 'trusted_local';
    authenticated: boolean;
    configured: boolean;
    principal: { id: number; kind: 'human' | 'agent' | 'system'; display_name: string } | null;
    profile: WorkProfile | null;
    workspace_role: 'owner' | 'operator' | 'member' | null;
    projects: Record<string, string>;
    csrf_token: string | null;
    authentication_error?: string | null;
    /** The workspace language every session uses, also before sign-in; absent on servers that do not say. */
    ui_language?: 'en' | 'ru';
    /** "observe" for a paired read-only reader; null with no session. */
    access?: 'full' | 'observe' | null;
    observer?: { client_label: string | null; expires_at: string; renewable_until: string } | null;
    /** Server features a client may use, such as `person-run-reads-v1`. */
    features?: string[];
    /** Whether the server grants the admin view to this session; absent on servers that do not say. */
    admin?: boolean;
    /** Until when sensitive admin changes need no new confirmation; null when none is live or the person is not an admin. */
    elevated_until?: string | null;
    /** True once this trusted-local browser was confirmed with a code from the server. */
    local_admin_confirmed?: boolean;
    /** Set on an agent's short read-only admin browser session: it reads admin screens and changes nothing. */
    agent_admin_session?: { actor_id: number; expires_at: string; renewable: false } | null;
}

/** A person known to the workspace, as an admin sees them. */
export interface WorkspacePrincipal {
    id: number; kind: 'human' | 'agent' | 'system'; display_name: string; enabled: boolean; agent_actor_id: number | null;
    /** The person's workspace role; null when they hold none. */
    workspace_role: 'owner' | 'operator' | 'member' | null;
    granted_by_principal_id: number | null;
    granted_at: string | null;
}

/** Whether the static admin key (kept for scripts) is set, and its last use. */
export interface AdminKeyUsage { configured: boolean; last_used_at: string | null; last_client: 'cli' | 'script' | 'browser' | 'other' | null }

export type WorkspaceRole = 'owner' | 'operator' | 'member' | null;

/** One session of this account, or on a trusted-local server, one paired reader. */
export interface AccountSession {
    public_id: string;
    created_at: string;
    expires_at: string | null;
    revoked_at: string | null;
    user_agent: string | null;
    current: boolean;
    access: 'full' | 'observe';
    client_label: string | null;
}

export const identityService = {
    get: async (signal?: AbortSignal) => (await api.get<WorkspaceIdentity>('/auth/me', { signal })).data,
    logout: async () => { await api.post('/auth/logout'); },
    transferGuest: async () => (await api.post('/auth/transfer-guest', {})).data,
    chooseLocalProfile: async (profileId: number | null) =>
        (await api.put<{ profile: WorkProfile | null }>('/auth/local-profile', { profile_id: profileId })).data,
    sessions: async (signal?: AbortSignal) => (await api.get<AccountSession[]>('/auth/sessions', { signal })).data,
    /** Confirm this trusted-local browser as admin with a code minted on the server. */
    confirmLocalAdmin: async (code: string) =>
        (await api.post<{ local_admin_confirmed: boolean; elevated_until: string | null; csrf_token: string | null }>(
            '/auth/local-admin/confirm', { code }, { skipIdentityExpiry: true, stepUpRetried: true })).data,
    adminKeyUsage: async (signal?: AbortSignal) => (await api.get<AdminKeyUsage>('/auth/admin-key-usage', { signal })).data,
    principals: async (signal?: AbortSignal) => (await api.get<WorkspacePrincipal[]>('/auth/principals', { params: { limit: 500 }, signal })).data,
    setWorkspaceRole: async (principalId: number, role: WorkspaceRole, reason: string) =>
        (await api.put<{ principal_id: number; role: WorkspaceRole }>(`/auth/workspace-members/${principalId}`, { role, reason })).data,
    revokeSession: async (publicId: string) => { await api.delete(`/auth/sessions/${encodeURIComponent(publicId)}`); },
};
