import api from './api';
import type {
    AgentActorRosterItem,
    AgentAssignmentListParams,
    AgentAssignmentReadItem,
    AgentCapabilities,
    AgentCommandMetadata,
    AgentTeamRuntimeIdentityChangeReceipt,
    AgentModelBinding,
    AgentModelBindingCreate,
    AgentModelBindingDisable,
    AgentModelBindingListParams,
    AgentModelBindingUpdate,
    AgentModelCatalogCreate,
    AgentModelCatalogDisable,
    AgentModelCatalogEntry,
    AgentModelCatalogUpdate,
    ModelCard,
    ModelCardImportReport,
    ModelCardImportRequest,
    ModelCardRetire,
    AgentModelMutationReceipt,
    AgentPipelinePage,
    AgentProfileSkillCatalogItem,
    AgentRoutingPreviewCreate,
    AgentRoutingPreviewResponse,
    AgentRun,
    AgentTaskAssignment,
    AgentTeamApplyResponse,
    AgentTeamConnectRequest,
    AgentTeamMaster,
    PMHarnessAttach,
    PMHarnessHandoff,
    PMHarnessStatus,
    PMProjectOwner,
    AgentTeamPlan,
    AgentTeamRemovalPreview,
    AgentTeamSetupTarget,
    AgentTeamStartingPoints,
    AgentTeamWaitingRemovalPreview,
    AgentTeamStatus,
    AgentTeamTopology,
    AgentTeamValidation,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    RoutingQualificationKey,
    RoutingQualificationKeyDeclare,
    RoutingQualificationKeyDetail,
    RoutingQualificationKeyRegistry,
    RoutingQualificationKeyRevise,
    ReviewerFeasibility,
    ReviewerFeasibilityRequest,
    TaskRoutingAssessmentCommand,
    TaskRoutingAssessmentHistory,
    TaskRoutingAssessmentMutationReceipt,
    TaskRoutingAssessmentState,
    TaskTimelineResponse,
} from '../types/agent';
import { agentReasonHeaders } from '../utils/agentReason';

const commandHeaders = (metadata: AgentCommandMetadata) => ({
    'Idempotency-Key': metadata.idempotencyKey,
    ...agentReasonHeaders(metadata.rationale),
    'X-Correlation-ID': metadata.correlationId,
});

/**
 * Reads under /agent are gated by an admin or agent key. A refused key is reported to the
 * caller, which shows its unknown or locked state; it does not mean the signed-in session ended.
 */
const keyGatedRead = { skipIdentityExpiry: true } as const;

export const agentService = {
    async getCapabilities(): Promise<AgentCapabilities> {
        const response = await api.get<AgentCapabilities>('/agent/capabilities', keyGatedRead);
        return response.data;
    },

    async getAgentTeamStatus(topologyKey?: string): Promise<AgentTeamStatus> {
        const response = await api.get<AgentTeamStatus>('/agent/team-setup/status', {
            params: topologyKey ? { topology_key: topologyKey } : undefined,
            ...keyGatedRead,
        });
        return response.data;
    },

    async getAgentTeamTopology(topologyKey: string): Promise<AgentTeamTopology> {
        const response = await api.get<AgentTeamTopology>('/agent/team-setup/topology', {
            params: { topology_key: topologyKey },
            ...keyGatedRead,
        });
        return response.data;
    },

    async validateAgentTeamMaster(
        manifest: AgentTeamMaster,
    ): Promise<AgentTeamValidation> {
        const response = await api.post<AgentTeamValidation>(
            '/agent/team-setup/validate',
            { manifest },
        );
        return response.data;
    },

    async planAgentTeamMaster(
        manifest: AgentTeamMaster,
        expectedTopologyRevision: number,
        // The configured team the dry run is meant for; a draft naming another
        // topology is then refused as an identity mismatch, not a stale revision.
        expectedTopologyKey?: string | null,
        reviewTeamSettings = false,
    ): Promise<AgentTeamPlan> {
        const response = await api.post<AgentTeamPlan>(
            '/agent/team-setup/plan',
            {
                manifest,
                expected_topology_revision: expectedTopologyRevision,
                ...(expectedTopologyKey ? { expected_topology_key: expectedTopologyKey } : {}),
                ...(reviewTeamSettings ? { review_team_settings: true } : {}),
            },
        );
        return response.data;
    },

    async applyAgentTeamAction(
        manifest: AgentTeamMaster,
        plan: AgentTeamPlan,
        actionId: string,
        confirmed: boolean,
        metadata: AgentCommandMetadata,
        reviewTeamSettings = false,
    ): Promise<AgentTeamApplyResponse> {
        const response = await api.post<AgentTeamApplyResponse>(
            '/agent/team-setup/apply',
            {
                manifest,
                expected_topology_revision: plan.expected_topology_revision,
                plan_digest: plan.plan_digest,
                approved_action_ids: [actionId],
                confirmed_action_ids: confirmed ? [actionId] : [],
                ...(reviewTeamSettings ? { review_team_settings: true } : {}),
            },
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async planAgentTeamConnection(connection: AgentTeamConnectRequest): Promise<AgentTeamPlan> {
        const response = await api.post<AgentTeamPlan>('/agent/team-setup/connection/plan', connection);
        return response.data;
    },

    async applyAgentTeamConnection(
        connection: AgentTeamConnectRequest,
        plan: AgentTeamPlan,
        actionId: string,
        metadata: AgentCommandMetadata,
    ): Promise<AgentTeamApplyResponse> {
        const response = await api.post<AgentTeamApplyResponse>(
            '/agent/team-setup/connection/apply',
            { ...connection, plan_digest: plan.plan_digest, confirmed_action_id: actionId },
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    /** Apply several actions from one plan with their exact confirmations. */
    async applyAgentTeamActions(
        manifest: AgentTeamMaster,
        plan: AgentTeamPlan,
        actionIds: string[],
        metadata: AgentCommandMetadata,
        confirmedActionIds: string[] = [],
        reviewTeamSettings = false,
    ): Promise<AgentTeamApplyResponse> {
        const response = await api.post<AgentTeamApplyResponse>(
            '/agent/team-setup/apply',
            {
                manifest,
                expected_topology_revision: plan.expected_topology_revision,
                plan_digest: plan.plan_digest,
                approved_action_ids: actionIds,
                confirmed_action_ids: confirmedActionIds,
                ...(reviewTeamSettings ? { review_team_settings: true } : {}),
            },
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    /** Settle a member's changed runtime identity, naming both identities as the team status shows them. */
    async acknowledgeRuntimeIdentityChange(
        actorKey: string,
        identities: { topologyKey: string | null; previousInstanceId: string; acknowledgedInstanceId: string | null },
        metadata: AgentCommandMetadata,
    ): Promise<AgentTeamRuntimeIdentityChangeReceipt> {
        const response = await api.post<AgentTeamRuntimeIdentityChangeReceipt>(
            `/agent/team-setup/members/${encodeURIComponent(actorKey)}/runtime-identity/acknowledge-change`,
            {
                topology_key: identities.topologyKey,
                previous_instance_id: identities.previousInstanceId,
                acknowledged_instance_id: identities.acknowledgedInstanceId,
            },
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    /** The applied manifest and a catalog-filled template to start editing from. */
    async getAgentTeamStartingPoints(topologyKey?: string): Promise<AgentTeamStartingPoints> {
        const response = await api.get<AgentTeamStartingPoints>('/agent/team-setup/starting-points', {
            ...keyGatedRead,
            params: topologyKey ? { topology_key: topologyKey } : undefined,
        });
        return response.data;
    },

    async getAgentTeamSetupTargets(): Promise<AgentTeamSetupTarget[]> {
        const response = await api.get<AgentTeamSetupTarget[]>('/agent/team-setup/teams', keyGatedRead);
        return response.data;
    },

    async renameAgentTeam(topologyKey: string, name: string, revision: number): Promise<AgentTeamSetupTarget> {
        return (await api.put<AgentTeamSetupTarget>(`/agent/team-setup/teams/${encodeURIComponent(topologyKey)}/name`, {
            display_name: name, expected_name_revision: revision,
        })).data;
    },

    async previewWaitingAgentRemoval(topologyKey: string, actorKey: string): Promise<AgentTeamWaitingRemovalPreview> {
        return (await api.get<AgentTeamWaitingRemovalPreview>(
            `/agent/team-setup/teams/${encodeURIComponent(topologyKey)}/waiting/${encodeURIComponent(actorKey)}/removal`,
            keyGatedRead,
        )).data;
    },

    async removeWaitingAgent(topologyKey: string, actorKey: string, revision: string): Promise<void> {
        await api.post(
            `/agent/team-setup/teams/${encodeURIComponent(topologyKey)}/waiting/${encodeURIComponent(actorKey)}/removal`,
            { revision },
        );
    },
    async getPMHarnesses(actorId: number): Promise<PMHarnessStatus> {
        return (await api.get<PMHarnessStatus>(`/agent/actors/${actorId}/pm-harnesses`, keyGatedRead)).data;
    },

    async attachPMHarness(actorId: number, data: PMHarnessAttach): Promise<PMHarnessHandoff> {
        return (await api.post<PMHarnessHandoff>(`/agent/actors/${actorId}/pm-harnesses`, data)).data;
    },

    async revokePMHarness(actorId: number, installation: string): Promise<void> {
        await api.delete(`/agent/actors/${actorId}/pm-harnesses/${encodeURIComponent(installation)}`);
    },

    async getPMProjectOwners(topology: string): Promise<PMProjectOwner[]> {
        return (await api.get<PMProjectOwner[]>(`/agent/team-setup/teams/${encodeURIComponent(topology)}/project-owners`, keyGatedRead)).data;
    },

    async setPMProjectOwner(topology: string, projectId: number, actorKey: string | null, revision: number,
        topologyRevision: number): Promise<PMProjectOwner> {
        return (await api.put<PMProjectOwner>(`/agent/team-setup/teams/${encodeURIComponent(topology)}/project-owners/${projectId}`, {
            actor_key: actorKey, expected_revision: revision, expected_topology_revision: topologyRevision,
        })).data;
    },

    async transferPrimaryPM(topology: string, actorKey: string, revision: number): Promise<AgentTeamSetupTarget> {
        return (await api.put<AgentTeamSetupTarget>(`/agent/team-setup/teams/${encodeURIComponent(topology)}/primary-pm`, {
            actor_key: actorKey, expected_topology_revision: revision,
        })).data;
    },

    async previewAgentTeamRemoval(topologyKey: string): Promise<AgentTeamRemovalPreview> {
        const response = await api.get<AgentTeamRemovalPreview>(
            `/agent/team-setup/teams/${encodeURIComponent(topologyKey)}/removal`,
            keyGatedRead,
        );
        return response.data;
    },

    async removeAgentTeam(topologyKey: string, revision: string): Promise<void> {
        await api.post(`/agent/team-setup/teams/${encodeURIComponent(topologyKey)}/removal`, { revision });
    },

    async getActorRoster(includeDisabled = false, directoryOnly = false): Promise<AgentActorRosterItem[]> {
        const response = await api.get<AgentActorRosterItem[]>('/agent/actors', {
            params: { include_disabled: includeDisabled, ...(directoryOnly && { directory_only: true }) },
            ...keyGatedRead,
        });
        return response.data;
    },

    /** Links an existing team profile to an agent actor (admin key required). */
    async linkActorProfile(actorId: number, profileId: number): Promise<void> {
        await api.patch(`/agent/actors/${actorId}`, { profile_id: profileId });
    },

    async getProfileSkillCatalog(): Promise<AgentProfileSkillCatalogItem[]> {
        const response = await api.get<AgentProfileSkillCatalogItem[]>(
            '/agent/profile-skill-catalog',
            keyGatedRead,
        );
        return response.data;
    },

    /** Reusable agent profile presets; a preset's display name is the name of the profile the server creates from it. */
    async getProfilePresets(): Promise<{ key: string; display_name: string }[]> {
        const response = await api.get<{ key: string; display_name: string }[]>('/agent/profile-presets', keyGatedRead);
        return response.data;
    },

    async getModelCatalog(includeDisabled = false): Promise<AgentModelCatalogEntry[]> {
        const response = await api.get<AgentModelCatalogEntry[]>('/agent/model-catalog', {
            params: { include_disabled: includeDisabled },
            ...keyGatedRead,
        });
        return response.data;
    },

    /** Model cards, retired ones included; filtering is done by the caller so a retired card can be shown marked. */
    async getModelCards(): Promise<ModelCard[]> {
        const response = await api.get<ModelCard[]>('/agent/model-cards', {
            params: { include_retired: true },
            ...keyGatedRead,
        });
        return response.data;
    },

    async importModelCards(data: ModelCardImportRequest, metadata: AgentCommandMetadata): Promise<ModelCardImportReport> {
        const response = await api.post<ModelCardImportReport>('/agent/model-cards/import', data, {
            skipIdentityExpiry: true,
            headers: commandHeaders(metadata),
        });
        return response.data;
    },

    async retireModelCard(
        cardKey: string,
        data: ModelCardRetire,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<ModelCard>> {
        const response = await api.post<AgentModelMutationReceipt<ModelCard>>(
            `/agent/model-cards/${encodeURIComponent(cardKey)}/retire`,
            data,
            { skipIdentityExpiry: true, headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async getModelCatalogEntry(catalogKey: string): Promise<AgentModelCatalogEntry> {
        const response = await api.get<AgentModelCatalogEntry>(
            `/agent/model-catalog/${encodeURIComponent(catalogKey)}`,
            keyGatedRead,
        );
        return response.data;
    },

    async createModelCatalogEntry(
        data: AgentModelCatalogCreate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelCatalogEntry>> {
        const response = await api.post<AgentModelMutationReceipt<AgentModelCatalogEntry>>(
            '/agent/model-catalog',
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async updateModelCatalogEntry(
        catalogId: number,
        data: AgentModelCatalogUpdate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelCatalogEntry>> {
        const response = await api.patch<AgentModelMutationReceipt<AgentModelCatalogEntry>>(
            `/agent/model-catalog/${catalogId}`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async disableModelCatalogEntry(
        catalogId: number,
        data: AgentModelCatalogDisable,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelCatalogEntry>> {
        const response = await api.post<AgentModelMutationReceipt<AgentModelCatalogEntry>>(
            `/agent/model-catalog/${catalogId}/disable`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async getQualificationKeys(includeRetired = false): Promise<RoutingQualificationKeyRegistry> {
        const response = await api.get<RoutingQualificationKeyRegistry>('/agent/routing-qualification-keys', {
            params: { include_retired: includeRetired },
            ...keyGatedRead,
        });
        return response.data;
    },

    async getQualificationKey(key: string): Promise<RoutingQualificationKeyDetail> {
        const response = await api.get<RoutingQualificationKeyDetail>(
            `/agent/routing-qualification-keys/${encodeURIComponent(key)}`,
            keyGatedRead,
        );
        return response.data;
    },

    async declareQualificationKey(
        data: RoutingQualificationKeyDeclare,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<RoutingQualificationKey>> {
        const response = await api.post<AgentModelMutationReceipt<RoutingQualificationKey>>(
            '/agent/routing-qualification-keys',
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async reviseQualificationKey(
        key: string,
        data: RoutingQualificationKeyRevise,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<RoutingQualificationKey>> {
        const response = await api.patch<AgentModelMutationReceipt<RoutingQualificationKey>>(
            `/agent/routing-qualification-keys/${encodeURIComponent(key)}`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async retireQualificationKey(
        key: string,
        expectedRevision: number,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<RoutingQualificationKey>> {
        const response = await api.post<AgentModelMutationReceipt<RoutingQualificationKey>>(
            `/agent/routing-qualification-keys/${encodeURIComponent(key)}/retire`,
            { expected_revision: expectedRevision },
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async getModelBindings(
        filters: AgentModelBindingListParams = {},
    ): Promise<AgentModelBinding[]> {
        const response = await api.get<AgentModelBinding[]>('/agent/model-bindings', {
            params: {
                actor_id: filters.actorId,
                include_disabled: filters.includeDisabled ?? false,
            },
            ...keyGatedRead,
        });
        return response.data;
    },

    async getModelBinding(bindingId: number): Promise<AgentModelBinding> {
        const response = await api.get<AgentModelBinding>(
            `/agent/model-bindings/${bindingId}`,
            keyGatedRead,
        );
        return response.data;
    },

    async createModelBinding(
        data: AgentModelBindingCreate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelBinding>> {
        const response = await api.post<AgentModelMutationReceipt<AgentModelBinding>>(
            '/agent/model-bindings',
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async updateModelBinding(
        bindingId: number,
        data: AgentModelBindingUpdate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelBinding>> {
        const response = await api.patch<AgentModelMutationReceipt<AgentModelBinding>>(
            `/agent/model-bindings/${bindingId}`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async disableModelBinding(
        bindingId: number,
        data: AgentModelBindingDisable,
        metadata: AgentCommandMetadata,
    ): Promise<AgentModelMutationReceipt<AgentModelBinding>> {
        const response = await api.post<AgentModelMutationReceipt<AgentModelBinding>>(
            `/agent/model-bindings/${bindingId}/disable`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async getReviewerFeasibility(taskId: number, params: ReviewerFeasibilityRequest, signal?: AbortSignal): Promise<ReviewerFeasibility> {
        const response = await api.get<ReviewerFeasibility>(
            `/agent/tasks/${taskId}/reviewer-feasibility`,
            { params, signal, ...keyGatedRead },
        );
        return response.data;
    },

    async getTaskRoutingAssessment(taskId: number): Promise<TaskRoutingAssessmentState> {
        const response = await api.get<TaskRoutingAssessmentState>(
            `/agent/planning/tasks/${taskId}/routing-assessment`,
            keyGatedRead,
        );
        return response.data;
    },

    async getTaskRoutingAssessmentHistory(
        taskId: number,
        limit = 100,
    ): Promise<TaskRoutingAssessmentHistory> {
        const response = await api.get<TaskRoutingAssessmentHistory>(
            `/agent/planning/tasks/${taskId}/routing-assessments`,
            { params: { limit }, ...keyGatedRead },
        );
        return response.data;
    },

    async createTaskRoutingAssessment(
        taskId: number,
        data: TaskRoutingAssessmentCommand,
        metadata: AgentCommandMetadata,
    ): Promise<TaskRoutingAssessmentMutationReceipt> {
        const response = await api.post<TaskRoutingAssessmentMutationReceipt>(
            `/agent/planning/tasks/${taskId}/routing-assessment`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async previewTaskRouting(
        taskId: number,
        data: AgentRoutingPreviewCreate,
    ): Promise<AgentRoutingPreviewResponse> {
        const response = await api.post<AgentRoutingPreviewResponse>(
            `/agent/tasks/${taskId}/routing-preview`,
            data,
        );
        return response.data;
    },

    async createAssignment(
        data: ModelAwareAgentTaskAssignmentCreate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentTaskAssignment> {
        const response = await api.post<AgentTaskAssignment>(
            '/agent/assignments',
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async updateAssignment(
        assignmentId: number,
        data: ModelAwareAgentTaskAssignmentUpdate,
        metadata: AgentCommandMetadata,
    ): Promise<AgentTaskAssignment> {
        const response = await api.patch<AgentTaskAssignment>(
            `/agent/assignments/${assignmentId}`,
            data,
            { headers: commandHeaders(metadata) },
        );
        return response.data;
    },

    async listAssignments(
        filters: AgentAssignmentListParams = {},
    ): Promise<AgentTaskAssignment[]> {
        const response = await api.get<AgentTaskAssignment[]>('/agent/assignments', {
            params: {
                task_id: filters.taskId,
                actor_id: filters.actorId,
                purpose: filters.purpose,
                state: filters.state,
                limit: filters.limit ?? 200,
            },
            ...keyGatedRead,
        });
        return response.data;
    },

    /** Without an agent key: the assignments of a task this person can see. */
    async listTaskAssignmentsAsPerson(taskId: number, signal?: AbortSignal): Promise<AgentAssignmentReadItem[]> {
        const response = await api.get<AgentAssignmentReadItem[]>('/agent/assignments', {
            params: { task_id: taskId, limit: 50 },
            signal,
        });
        return response.data;
    },

    async getPipelinePage(params: Record<string, unknown>, signal?: AbortSignal): Promise<AgentPipelinePage> {
        const response = await api.get<AgentPipelinePage>('/agent/pipeline/page', {
            ...keyGatedRead, params, signal, paramsSerializer: { indexes: null },
        });
        return response.data;
    },

    async getRunDetail(runId: number): Promise<AgentRun> {
        const response = await api.get<AgentRun>(`/agent/runs/${runId}`, keyGatedRead);
        return response.data;
    },

    async getTaskTimeline(taskId: number): Promise<TaskTimelineResponse> {
        const response = await api.get<TaskTimelineResponse>(`/tasks/${taskId}/timeline`);
        return response.data;
    }
};
