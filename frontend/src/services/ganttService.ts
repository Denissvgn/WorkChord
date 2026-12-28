import api from './api';
import type {
    ExplainScheduleDetailLevel,
    ExplainScheduleRequest,
    ExplainScheduleResponse,
    GanttResponse,
    SchedulePreviewResponse,
    ScheduleResult,
} from '../types/gantt';
import type { TaskBatchUpdateItem } from '../types/task';

export const ganttService = {
    getChart: async (iterationId: number) => {
        const response = await api.get<GanttResponse>(`/iterations/${iterationId}/gantt`);
        return response.data;
    },

    /** Applies the schedule; a rebaseline reason (at least 8 characters) lets committed tasks take their new dates. */
    schedule: async (iterationId: number, expectedRevision?: number, expectedPlanningRevision?: number, rebaselineReason?: string) => {
        const response = await api.post<ScheduleResult>(`/iterations/${iterationId}/schedule`, {
            expected_revision: expectedRevision, expected_planning_revision: expectedPlanningRevision,
            ...(rebaselineReason ? { rebaseline_reason: rebaselineReason } : {}),
        });
        return response.data;
    },

    /**
     * Dry-run sandbox edits through the real backend scheduler.
     * Nothing is persisted; the response mirrors what applying the same
     * changes via batch-update (which auto-reschedules) would produce.
     * With a rebaseline reason the findings are those an apply with that reason would give.
     */
    previewSchedule: async (iterationId: number, changes: TaskBatchUpdateItem[], expectedRevision?: number,
        rebaseline?: { reason: string; expectedPlanningRevision?: number | null }) => {
        const response = await api.post<SchedulePreviewResponse>(
            `/iterations/${iterationId}/schedule/preview`,
            {
                changes, expected_revision: expectedRevision,
                ...(rebaseline ? {
                    expected_planning_revision: rebaseline.expectedPlanningRevision ?? undefined,
                    rebaseline_reason: rebaseline.reason,
                } : {}),
            }
        );
        return response.data;
    },

    explainSchedule: async (
        iterationId: number,
        detailLevel: ExplainScheduleDetailLevel = 'full'
    ) => {
        if (detailLevel === 'full') {
            const response = await api.post<ExplainScheduleResponse>(
                `/iterations/${iterationId}/explain-schedule`
            );
            return response.data;
        }

        const body: ExplainScheduleRequest = { detail_level: detailLevel };
        const response = await api.post<ExplainScheduleResponse>(
            `/iterations/${iterationId}/explain-schedule`,
            body
        );
        return response.data;
    }
};
