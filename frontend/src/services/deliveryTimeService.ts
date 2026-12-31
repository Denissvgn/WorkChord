import api from './api';
import type { IterationDeliveryTime, TaskDeliveryTime } from '../types/deliveryTime';

/** The stored delivery times; these reads call no provider and change nothing. */
export const deliveryTimeService = {
    getForTask: async (taskId: number, signal?: AbortSignal) =>
        (await api.get<TaskDeliveryTime>(`/tasks/${taskId}/delivery-time`, { signal })).data,
    getForIteration: async (iterationId: number, signal?: AbortSignal) =>
        (await api.get<IterationDeliveryTime>(`/iterations/${iterationId}/delivery-time`, { signal })).data,
};
