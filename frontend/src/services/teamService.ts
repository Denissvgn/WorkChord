import type { ProfileSupplierQuota } from '../types/supplierQuota';
import { revisionHeaders, type ObservedRevisions } from './planningInputService';
import api from './api';
import type {
    MemberCapacity,
    MemberWorkload,
    TeamMember,
    TeamMemberCreate,
    TeamMemberOption,
    TeamMemberProfile,
    TeamMemberProfileCreate,
    TeamMemberProfileMergePreview,
    TeamMemberProfileMergeResult,
    TeamMemberProfileSkill,
    TeamMemberProfileSkillCreate,
    TeamMemberProfileSkillUpdate,
    TeamMemberProfileUpdate,
    Vacation,
    VacationCreate,
    VacationImportResponse,
} from '../types/team';

export interface ModelCleanupPreview {
    revision: string;
    disabled: string[];
    duplicates: { remove: string; keep: string }[];
    bindings: number;
    remaining: number;
    blockers: string[];
}

export interface BindingCleanupPreview {
    revision: string;
    agents: { id: number; name: string; bindings: number }[];
    bindings: number;
    hidden_by_catalog: number;
    live_work: boolean;
}

export interface AgentDeletionPreview {
    task_events: number;
    assignments: number;
    action: 'delete' | 'archive' | 'blocked';
    protected_reason: 'profile' | 'enabled' | 'work' | 'archived' | null;
    revision: string;
    name: string;
    bindings: number;
    project_grants: number;
    setup_members: number;
    setup_receipts: number;
    blockers: string[];
}

export interface TeamCleanupPreview {
    revision: string;
    profiles: number;
    agents: number;
    people: number;
    assignments: number;
    runs: number;
}

export const teamService = {
    async previewAgentDeletion(id: number): Promise<AgentDeletionPreview> {
        return (await api.get<AgentDeletionPreview>(`/team-directory/agents/${id}/deletion`)).data;
    },

    async archiveAgent(id: number, revision: string): Promise<AgentDeletionPreview> {
        return (await api.post<AgentDeletionPreview>(`/team-directory/agents/${id}/archive`, { revision })).data;
    },

    async deleteAgent(id: number, revision: string): Promise<AgentDeletionPreview> {
        return (await api.post<AgentDeletionPreview>(`/team-directory/agents/${id}/deletion`, { revision })).data;
    },

    async previewBindingCleanup(): Promise<BindingCleanupPreview> {
        return (await api.get<BindingCleanupPreview>('/team-directory/binding-cleanup')).data;
    },

    async cleanBindings(revision: string): Promise<BindingCleanupPreview> {
        return (await api.post<BindingCleanupPreview>('/team-directory/binding-cleanup', { revision })).data;
    },

    async previewModelCleanup(): Promise<ModelCleanupPreview> {
        return (await api.get<ModelCleanupPreview>('/team-directory/model-cleanup')).data;
    },

    async cleanModels(revision: string): Promise<ModelCleanupPreview> {
        return (await api.post<ModelCleanupPreview>('/team-directory/model-cleanup', { revision })).data;
    },

    async previewCleanup(): Promise<TeamCleanupPreview> {
        return (await api.get<TeamCleanupPreview>('/team-directory/cleanup')).data;
    },

    async cleanDirectory(revision: string): Promise<TeamCleanupPreview> {
        return (await api.post<TeamCleanupPreview>('/team-directory/cleanup', { revision })).data;
    },

    getAll: async () => {
        const response = await api.get<TeamMemberOption[]>('/team-members');
        return response.data;
    },

    getByIteration: async (iterationId: number) => {
        const response = await api.get<TeamMember[]>(`/iterations/${iterationId}/team`);
        return response.data;
    },

    getUniqueEmployees: async () => {
        const response = await api.get<{ name: string; position: string }[]>('/employees/unique');
        return response.data;
    },

    getProfiles: async () => {
        const response = await api.get<TeamMemberProfile[]>('/team-member-profiles');
        return response.data;
    },

    getProfile: async (profileId: number) => {
        const response = await api.get<TeamMemberProfile>(`/team-member-profiles/${profileId}`);
        return response.data;
    },

    createProfile: async (data: TeamMemberProfileCreate) => {
        const response = await api.post<TeamMemberProfile>('/team-member-profiles', data);
        return response.data;
    },

    bindProfileKey: async (id: number, seedKey: string) =>
        (await api.post<TeamMemberProfile>(`/team-member-profiles/${id}/seed-key`, { seed_key: seedKey })).data,

    updateProfile: async (profileId: number, data: TeamMemberProfileUpdate, revisions: ObservedRevisions) => {
        const response = await api.put<TeamMemberProfile>(`/team-member-profiles/${profileId}`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    deleteProfile: async (profileId: number, revisions: ObservedRevisions) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/team-member-profiles/${profileId}`, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    /** Operator-only: what merging the source profile into the survivor would move, and every conflict. */
    getProfileMergePreview: async (survivorId: number, sourceProfileId: number) => {
        const response = await api.get<TeamMemberProfileMergePreview>(`/team-member-profiles/${survivorId}/merge-preview`, { params: { source_profile_id: sourceProfileId } });
        return response.data;
    },

    /** Operator-only: apply a previewed merge; the server refuses it if anything changed since the preview. */
    mergeProfile: async (survivorId: number, preview: TeamMemberProfileMergePreview, reason: string) => {
        const response = await api.post<TeamMemberProfileMergeResult>(`/team-member-profiles/${survivorId}/merge`, {
            source_profile_id: preview.source_profile_id,
            preview_digest: preview.preview_digest,
            expected_revisions: preview.expected_revisions,
            reason,
        });
        return response.data;
    },

    createProfileSkill: async (profileId: number, data: TeamMemberProfileSkillCreate, revisions: ObservedRevisions) => {
        const response = await api.post<TeamMemberProfileSkill>(`/team-member-profiles/${profileId}/skills`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    updateProfileSkill: async (profileId: number, skillId: number, data: TeamMemberProfileSkillUpdate, revisions: ObservedRevisions) => {
        const response = await api.put<TeamMemberProfileSkill>(`/team-member-profiles/${profileId}/skills/${skillId}`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    deleteProfileSkill: async (profileId: number, skillId: number, revisions: ObservedRevisions) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/team-member-profiles/${profileId}/skills/${skillId}`, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    create: async (iterationId: number, data: TeamMemberCreate, revisions: ObservedRevisions) => {
        const response = await api.post<TeamMember>(`/iterations/${iterationId}/team`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    update: async (memberId: number, data: Partial<TeamMemberCreate>, revisions: ObservedRevisions) => {
        const response = await api.put<TeamMember>(`/team-members/${memberId}`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    delete: async (memberId: number, revisions: ObservedRevisions) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/team-members/${memberId}`, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    getWorkload: async (memberId: number) => {
        const response = await api.get<MemberWorkload>(`/team-members/${memberId}/workload`);
        return response.data;
    },

    getCapacity: async (memberId: number) => {
        const response = await api.get<MemberCapacity>(`/team-members/${memberId}/capacity`);
        return response.data;
    },

    getProfileCapacity: async (profileId: number, start: string, end: string) => {
        const response = await api.get<{
            calendar_year: number | null;
            days: { date: string; allocated_hours: number; committed_effort_hours: number }[];
            supplier_quota?: ProfileSupplierQuota | null;
        }>(`/team-member-profiles/${profileId}/capacity`, { params: { start, end } });
        return response.data;
    },

    addVacation: async (memberId: number, data: VacationCreate, revisions: ObservedRevisions) => {
        const response = await api.post<Vacation>(`/team-members/${memberId}/vacations`, data, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    deleteVacation: async (vacationId: number, revisions: ObservedRevisions) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/vacations/${vacationId}`, { headers: revisionHeaders(revisions) });
        return response.data;
    },

    importVacationsCsv: async (iterationId: number, csvText: string, revisions: ObservedRevisions) => {
        const response = await api.post<VacationImportResponse>(
            `/iterations/${iterationId}/team/vacations/import`,
            { csv_text: csvText }, { headers: revisionHeaders(revisions) }
        );
        return response.data;
    },

    importFromText: async (iterationId: number, text: string, expectedRevisions: ObservedRevisions, profileIds?: number[], agentIds?: (number | null)[]) => {
        const response = await api.post<{ imported_count: number; members: TeamMember[] }>(
            `/iterations/${iterationId}/team/import`,
            { text, expected_revisions: expectedRevisions, ...(profileIds ? { profile_ids: profileIds } : {}), ...(agentIds ? { agent_ids: agentIds } : {}) }
        );
        return response.data;
    }
};
