import { describe, expect, it, vi } from 'vitest';
import { taskService } from '../services/taskService';
import { createTaskServiceMock } from './taskServiceMock';

vi.mock('../services/api', () => ({ default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() } }));

describe('the shared taskService mock', () => {
    it('stands in for every taskService method', () => {
        const mock = createTaskServiceMock();
        expect(Object.keys(mock).sort()).toEqual(Object.keys(taskService).sort());
        for (const method of Object.values(mock)) expect(vi.isMockFunction(method)).toBe(true);
    });

    it('answers the reads a task page makes on its own with empty results', async () => {
        const mock = createTaskServiceMock();
        await expect(mock.reviews(42)).resolves.toEqual([]);
        await expect(mock.briefHistory(42)).resolves.toEqual({ items: [], has_more: false, next_after_id: null });
        await expect(mock.progressHistory(42)).resolves.toEqual({ items: [], has_more: false, next_after_id: null });
        await expect(mock.approvals(42)).resolves.toEqual({ task_id: 42, approval_gate: false, approvals: [], waiting_on: [], advisory: true });
    });

    it('keeps the other defaults when a test overrides one method', async () => {
        const reviews = vi.fn().mockResolvedValue([{ id: 1 }]);
        const mock = createTaskServiceMock({ reviews });
        expect(mock.reviews).toBe(reviews);
        await expect(mock.reviews(42)).resolves.toEqual([{ id: 1 }]);
        await expect(mock.approvals(7)).resolves.toMatchObject({ task_id: 7, approvals: [] });
        await expect(mock.briefHistory(7)).resolves.toMatchObject({ items: [] });
    });

    it('builds a fresh mock each time', () => {
        const first = createTaskServiceMock();
        first.actions.mockResolvedValue({ actions: [] });
        expect(createTaskServiceMock().actions).not.toBe(first.actions);
    });
});
