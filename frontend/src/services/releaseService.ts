import api from './api';
import type {
    Release,
    ReleaseArchiveRequest,
    ReleaseCreateRequest,
    ReleaseMoveCheck,
    ReleaseMoveRequest,
    ReleaseUpdateRequest,
} from '../types/release';

export const releaseService = {
    getForProject: async (projectId: number) => {
        const response = await api.get<Release[]>(`/projects/${projectId}/releases`);
        return response.data;
    },

    createForProject: async (projectId: number, data: ReleaseCreateRequest) => {
        const response = await api.post<Release>(`/projects/${projectId}/releases`, data);
        return response.data;
    },

    getById: async (releaseId: number) => {
        const response = await api.get<Release>(`/releases/${releaseId}`);
        return response.data;
    },

    update: async (releaseId: number, data: ReleaseUpdateRequest) => {
        const response = await api.put<Release>(`/releases/${releaseId}`, data);
        return response.data;
    },

    checkMove: async (releaseId: number, data: ReleaseMoveRequest) => {
        const response = await api.get<ReleaseMoveCheck>(`/releases/${releaseId}/move-check`, {
            params: {
                target_project_id: data.target_project_id,
                expected_project_id: data.expected_project_id ?? undefined,
                unlink_task_ids: data.unlink_task_ids?.length ? data.unlink_task_ids : undefined,
            },
            paramsSerializer: { indexes: null },
        });
        return response.data;
    },

    move: async (releaseId: number, data: ReleaseMoveRequest) => {
        const response = await api.post<Release>(`/releases/${releaseId}/move`, data);
        return response.data;
    },

    archive: async (releaseId: number, data: ReleaseArchiveRequest) => {
        const response = await api.post<Release>(`/releases/${releaseId}/archive`, data);
        return response.data;
    },

    getByVersion: async (projectId: number, version: string) => {
        const response = await api.get<Release>(`/projects/${projectId}/releases/by-version`, { params: { version } });
        return response.data;
    },
};
