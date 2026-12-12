import api from './api';
import type {
    Task,
    TaskCreate,
    ExternalLink,
    ExternalLinkCreate,
    ExternalLinkUpdate,
    GitHubExternalLinkCreate,
    GroundedAISuggestionResponse,
    TaskFormalizeResponse,
    TaskAISuggestRequest,
    TaskBulkOperationRequest,
    TaskBulkOperationResponse,
    TaskImportDestination,
    TaskImproveDescriptionResponse,
    TaskMoveRequest,
    TaskUpdate,
    TaskMergeRequest,
    TaskStatus,
    TaskStatusChangeResponse,
    TaskStatusLog,
    TaskTimelineResponse,
    TasksImportRequest,
    TasksImportResponse,
    TaskTextContext,
    TaskBatchUpdateRequest,
    TaskBatchUpdateResponse,
} from '../types/task';
import type { ModelTaskPage, RoutingCheck, TaskModelChoiceRequest, TaskModelOptions, TaskModelSaved, TaskRouting } from '../types/task';
import type { TaskActions, TaskCommand, TaskDetail, TaskBrief, CriterionProgress, TaskProgressHistoryEntry, TaskReferencePage, TaskReviewRecord, ManualProvenanceWrite, TaskPostponementResponse, ReactivationRequirementInput, TaskApprovals, TaskApprovalRecord, TaskApprovalWrite } from '../types/task';
import type { AssigneeRecommendation } from '../types/team';

export const taskService = {
    ownerOptions: async (projectId?: number) => (await api.get<{ items: { id: number; name: string }[]; has_more: boolean }>("/tasks/owner-options", { params: { project_id: projectId } })).data,
    getDetail: async (taskId: number, params: { limit?: number; children_after_id?: number; dependencies_after_id?: number } = {}, signal?: AbortSignal, agentCredential = false) => (await api.get<TaskDetail>(`/tasks/${taskId}/detail`, { params, signal, ...(agentCredential ? { agentCredential, skipIdentityExpiry: true } : {}) })).data,
    lookup: async (params: { project_id?: number; iteration_id?: number; q?: string; backlog_only?: boolean; after_id?: number; limit?: number; task_status?: string; parent_id?: number; roots_only?: boolean; leaf_only?: boolean }, signal?: AbortSignal) => {
        const page = (await api.get<TaskReferencePage>('/tasks/lookup', { params, signal })).data;
        if (!Array.isArray(page.items) || typeof page.has_more !== 'boolean'
            || page.items.some(item => !Number.isSafeInteger(item.id) || item.id <= (params.after_id ?? 0))
            || (page.has_more && (!Number.isSafeInteger(page.next_after_id) || (page.next_after_id ?? 0) <= (params.after_id ?? 0)))) {
            throw new Error('Incomplete or invalid task page. Refresh the workset.');
        }
        return page;
    },
    /** Checks the stored routing, or a proposed one, for the current or a proposed assignee. Nothing is saved. */
    routingCheck: async (taskId: number, assigneeId?: number | null, routing?: TaskRouting | null, transport?: { agentCredential?: boolean; signal?: AbortSignal }) => (routing
        ? (await api.post<RoutingCheck>(`/tasks/${taskId}/routing/check`, { ...(assigneeId ? { assignee_id: assigneeId } : {}), routing }, transport && { ...transport, skipIdentityExpiry: transport.agentCredential })).data
        : (await api.get<RoutingCheck>(`/tasks/${taskId}/routing/check`, { params: assigneeId ? { assignee_id: assigneeId } : {} })).data),
    tasksNeedingModel: async (params: { project_id?: number; after_id: number }, signal?: AbortSignal) => {
        const page = (await api.get<ModelTaskPage>('/tasks/routing/unassigned', { params, signal, agentCredential: true, skipIdentityExpiry: true })).data;
        if (!Array.isArray(page.items) || (page.next_after_id !== null && !(page.next_after_id > params.after_id))) {
            throw new Error('Invalid model task page');
        }
        return page;
    },
    taskModelOptions: async (taskId: number, afterBindingId: number, signal?: AbortSignal) => {
        const page = (await api.get<TaskModelOptions>(`/tasks/${taskId}/model-choice`, {
            params: afterBindingId ? { after_binding_id: afterBindingId } : undefined,
            signal, agentCredential: true, skipIdentityExpiry: true,
        })).data;
        if (!Array.isArray(page.options) || (page.next_after_binding_id != null && !(page.next_after_binding_id > afterBindingId))) {
            throw new Error('Invalid model options page');
        }
        return page;
    },
    saveTaskModel: async (taskId: number, data: TaskModelChoiceRequest) => (await api.post<TaskModelSaved>(
        `/tasks/${taskId}/model-choice`, data, { agentCredential: true, skipIdentityExpiry: true },
    )).data,
    actions: async (taskId: number) => (await api.get<TaskActions>(`/tasks/${taskId}/actions`)).data,
    postpone: async (taskId: number, data: { expected_version: number; reason: string; requirements: ReactivationRequirementInput[];
        expected_claim_generation?: number; expected_running_run_ids?: number[]; expected_live_assignment_ids?: number[] }) => (await api.post<TaskPostponementResponse>(`/tasks/${taskId}/postpone`, data)).data,
    /** Records that a closed or accepted successor already delivered this task's work. */
    supersede: async (taskId: number, data: { successor_task_id: number; expected_original_version: number; expected_successor_version: number; reason: string }) =>
        (await api.post<{ id: number; disposition: 'replacement' | 'supersession'; original_task_id: number; replacement_task_id: number }>(`/tasks/${taskId}/supersession`, data)).data,
    reactivate: async (taskId: number, data: { expected_version: number; reason: string }) => (await api.post<TaskPostponementResponse>(`/tasks/${taskId}/reactivate`, data)).data,
    recordOwnerDecision: async (taskId: number, requirementId: number, data: { expected_version: number; decision: string }) => (await api.post<TaskPostponementResponse>(`/tasks/${taskId}/postponement/requirements/${requirementId}/decision`, data)).data,
    command: async (taskId: number, data: TaskCommand) => (await api.post<Task>(`/tasks/${taskId}/commands`, data)).data,
    writeBrief: async (taskId: number, expected_version: number, brief: TaskBrief) => (await api.put<Task>(`/tasks/${taskId}/brief`, { expected_version, brief })).data,
    convertBrief: async (taskId: number, expected_version: number, apply: boolean) => (await api.post<{ brief: TaskBrief; notes: string[]; already_converted: boolean }>(`/tasks/${taskId}/brief/convert`, { expected_version, apply })).data,
    progress: async (taskId: number, data: { expected_version: number; criteria: CriterionProgress[]; artifacts: string[] }) => (await api.post<Task>(`/tasks/${taskId}/progress`, data)).data,
    review: async (taskId: number, data: { expected_version: number; brief_revision: number; artifact_revision: number; verdict: 'accept' | 'reject'; reason: string; evidence?: string }) => (await api.post<Task>(`/tasks/${taskId}/review`, data)).data,
    ownerAccept: async (taskId: number, data: { expected_version: number; brief_revision: number; artifact_revision: number; reason: string; evidence?: string }) => (await api.post<Task>(`/tasks/${taskId}/owner-acceptance`, data)).data,
    recordAcceptance: async (taskId: number, data: { expected_version: number; brief_revision: number; artifact_revision: number; verdict: 'accept'; reason: string; evidence: string }) => (await api.post<Task>(`/tasks/${taskId}/acceptance`, data)).data,
    approvals: async (taskId: number) => (await api.get<TaskApprovals>(`/tasks/${taskId}/approvals`)).data,
    /** Records the owner's approval on the owner's instruction; only an operator or the project's PM agent may. */
    recordApproval: async (taskId: number, data: TaskApprovalWrite) => (await api.post<TaskApprovalRecord>(`/tasks/${taskId}/approvals`, data)).data,
    recordProvenance: async (taskId: number, data: ManualProvenanceWrite) => (await api.post<{ event_id: number; task_version: number }>(`/tasks/${taskId}/manual-provenance`, data)).data,
    reviews: async (taskId: number, params: { limit?: number; after_id?: number } = {}) => (await api.get<TaskReviewRecord[]>(`/tasks/${taskId}/reviews`, { params })).data,
    briefHistory: async (taskId: number, after_id = 0) => (await api.get<{ items: { id: number; revision: number; payload: TaskBrief }[]; has_more: boolean; next_after_id: number | null }>(`/tasks/${taskId}/brief/history`, { params: { limit: 20, after_id } })).data,
    progressHistory: async (taskId: number, after_id = 0) => (await api.get<{ items: TaskProgressHistoryEntry[]; has_more: boolean; next_after_id: number | null }>(`/tasks/${taskId}/progress/history`, { params: { limit: 20, after_id } })).data,

    getByIteration: async (iterationId: number) => {
        const response = await api.get<Task[]>(`/iterations/${iterationId}/tasks`);
        return response.data;
    },

    getById: async (taskId: number) => {
        const detail = (await api.get<TaskDetail>(`/tasks/${taskId}/detail`)).data;
        return { ...detail.task, dependencies: detail.dependencies.items.map(item => item.id), detail_context: detail };
    },

    create: async (iterationId: number | null, data: TaskCreate) => {
        const response = await api.post<Task>(iterationId ? `/iterations/${iterationId}/tasks` : `/projects/${data.project_id}/backlog`, data);
        return response.data;
    },

    createSubtask: async (parentId: number, data: TaskCreate) => {
        const response = await api.post<Task>(`/tasks/${parentId}/subtasks`, data);
        return response.data;
    },

    update: async (taskId: number, data: TaskUpdate) => {
        const response = await api.put<Task>(`/tasks/${taskId}`, data);
        return response.data;
    },

    move: async (taskId: number, data: TaskMoveRequest) => {
        const response = await api.post<Task>(`/tasks/${taskId}/move`, data);
        return response.data;
    },

    delete: async (taskId: number, expectedVersion?: number, expectedRevision?: number) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/tasks/${taskId}`, { params: { expected_version: expectedVersion, expected_revision: expectedRevision } });
        return response.data;
    },

    addDependency: async (taskId: number, dependsOnId: number, expectedVersion: number) => {
        const response = await api.post(`/tasks/${taskId}/dependencies`, { depends_on_id: dependsOnId, expected_version: expectedVersion });
        return response.data;
    },

    removeDependency: async (taskId: number, dependsOnId: number, expectedVersion: number) => {
        const response = await api.delete(`/tasks/${taskId}/dependencies/${dependsOnId}`, { params: { expected_version: expectedVersion } });
        return response.data;
    },

    formalize: async (taskId: number, context?: string) => {
        const response = await api.post<TaskFormalizeResponse>(`/tasks/${taskId}/formalize`, { context });
        return response.data;
    },

    formalizeDraft: async (title: string, description?: string, context?: string) => {
        const response = await api.post<TaskFormalizeResponse>('/tasks/draft/formalize', {
            title,
            description,
            context,
        });
        return response.data;
    },

    improveDescription: async (taskId: number, currentDescription?: string, context?: string) => {
        const response = await api.post<TaskImproveDescriptionResponse>(`/tasks/${taskId}/improve-description`, {
            current_description: currentDescription,
            context,
        });
        return response.data;
    },

    improveDescriptionDraft: async (currentDescription: string, context?: string) => {
        const response = await api.post<TaskImproveDescriptionResponse>('/tasks/draft/improve-description', {
            current_description: currentDescription,
            context,
        });
        return response.data;
    },

    suggestWithAI: async (data: TaskAISuggestRequest, taskId?: number) => {
        const path = taskId ? `/tasks/${taskId}/ai/suggest` : '/tasks/ai/suggest';
        const response = await api.post<GroundedAISuggestionResponse>(path, data);
        return response.data;
    },

    reorder: async (data: { taskIds: number[]; iterationId: number; parentId?: number | null; expectedRevision?: number }) => {
        const response = await api.post(`/tasks/reorder`, {
            task_ids: data.taskIds,
            iteration_id: data.iterationId,
            parent_id: data.parentId ?? null,
            expected_revision: data.expectedRevision,
        });
        return { ...response.data, iteration_revision: Number(response.headers["x-iteration-revision"]) || undefined };
    },

    mergeTasks: async (iterationId: number, data: TaskMergeRequest) => {
        const response = await api.post<Task>(`/iterations/${iterationId}/tasks/merge`, data);
        return response.data;
    },

    unmergeTask: async (taskId: number, deleteParent: boolean = true, expectedRevision?: number) => {
        const response = await api.post<Task[]>(`/tasks/${taskId}/unmerge`, { delete_parent: deleteParent, expected_revision: expectedRevision });
        return response.data;
    },

    runBulkOperation: async (data: TaskBulkOperationRequest) => {
        const response = await api.post<TaskBulkOperationResponse>('/tasks/bulk-operations', data);
        return response.data;
    },

    importFromText: async (
        iterationId: number,
        text: string,
        options: { destination?: TaskImportDestination; expectedRevision?: number } = {}
    ) => {
        const payload: TasksImportRequest = { text, destination: options.destination, expected_revision: options.expectedRevision };
        const response = await api.post<TasksImportResponse>(
            `/iterations/${iterationId}/tasks/import`,
            payload
        );
        return response.data;
    },

    getTasksAsText: async (iterationId: number) => {
        const response = await api.get<string>(`/iterations/${iterationId}/tasks/text`);
        return response.data;
    },

    getTasksTextContext: async (iterationId: number) => (
        await api.get<TaskTextContext>(`/iterations/${iterationId}/tasks/text-context`)
    ).data,

    bulkUpdateTasks: async (
        iterationId: number,
        text: string,
        options: { destination?: TaskImportDestination; expectedRevision?: number } = {}
    ) => {
        const payload: TasksImportRequest = { text, destination: options.destination, expected_revision: options.expectedRevision };
        const response = await api.post<TasksImportResponse>(
            `/iterations/${iterationId}/tasks/bulk-update`,
            payload
        );
        return response.data;
    },

    changeStatus: async (
        taskId: number,
        status: TaskStatus,
        reason?: string,
        expectedVersion?: number,
    ) => {
        const response = await api.put<TaskStatusChangeResponse>(
            `/tasks/${taskId}/status`,
            { status, reason, expected_version: expectedVersion }
        );
        return response.data;
    },

    getStatusHistory: async (taskId: number) => {
        const response = await api.get<TaskStatusLog[]>(`/tasks/${taskId}/status-history`);
        return response.data;
    },

    getIterationHistory: async (iterationId: number) => {
        const response = await api.get<TaskStatusLog[]>(`/iterations/${iterationId}/history`);
        return response.data;
    },

    getOverdueTasks: async (iterationId: number) => {
        const response = await api.get<Task[]>(`/iterations/${iterationId}/overdue`);
        return response.data;
    },

    getTimelinePage: async (taskId: number, cursor?: string) => (await api.get<TaskTimelineResponse & { has_more: boolean; next_cursor: string | null; limit: number; consistency: string }>(`/tasks/${taskId}/timeline/page`, { params: { cursor, limit: 50 } })).data,

    getTimeline: async (taskId: number) => {
        const response = await api.get<TaskTimelineResponse>(`/tasks/${taskId}/timeline`);
        return response.data;
    },

    getAssigneeRecommendations: async (taskId: number) => {
        const response = await api.get<AssigneeRecommendation[]>(`/tasks/${taskId}/assignee-recommendations`);
        return response.data;
    },

    getExternalLinks: async (taskId: number) => {
        const response = await api.get<ExternalLink[]>(`/tasks/${taskId}/external-links`);
        return response.data;
    },

    createExternalLink: async (taskId: number, data: ExternalLinkCreate) => {
        const response = await api.post<ExternalLink>(`/tasks/${taskId}/external-links`, data);
        return response.data;
    },

    createGitHubExternalLink: async (taskId: number, data: GitHubExternalLinkCreate) => {
        const response = await api.post<ExternalLink>(`/tasks/${taskId}/external-links/github`, data);
        return response.data;
    },

    refreshGitHubExternalLink: async (linkId: number) => {
        const response = await api.post<ExternalLink>(`/external-links/${linkId}/refresh-github`);
        return response.data;
    },

    updateExternalLink: async (linkId: number, data: ExternalLinkUpdate) => {
        const response = await api.put<ExternalLink>(`/external-links/${linkId}`, data);
        return response.data;
    },

    deleteExternalLink: async (linkId: number) => {
        const response = await api.delete<{ success: boolean; message: string }>(`/external-links/${linkId}`);
        return response.data;
    },

    batchUpdate: async (iterationId: number, data: TaskBatchUpdateRequest) => {
        const response = await api.post<TaskBatchUpdateResponse>(`/iterations/${iterationId}/tasks/batch-update`, data);
        return response.data;
    },

    /** The tasks behind one work-metric count, chosen by the predicate that counts them. */
    metricMatches: async (params: MetricScope & { metric: WorkMetricName; limit?: number; after_id?: number }, signal?: AbortSignal) => {
        const response = await api.get<MetricMatchPage>('/tasks/metric-matches', { params, signal });
        return response.data;
    },
};

export type WorkMetricName = 'total' | 'planned' | 'active' | 'resolved' | 'closed' | 'postponed' | 'canceled' | 'superseded' | 'implemented' | 'accepted' | 'blocked'
    | 'overdue' | 'late_start' | 'iteration_overflow' | 'acceptance_unknown' | 'unknown_estimate';
export type MetricScope = { project_id: number } | { iteration_id: number } | { release_id: number };
export interface MetricMatchPage {
    metric: WorkMetricName;
    items: Array<{ id: number; title: string; status: string; displayed_state?: string; project_name: string | null; iteration_name: string | null }>;
    has_more: boolean;
    next_after_id?: number | null;
}
