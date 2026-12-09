import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ganttService } from './ganttService';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }));
vi.mock('./api', () => ({ default: api }));

beforeEach(() => {
    api.post.mockReset().mockResolvedValue({ data: { success: true, decisions: [] } });
});

describe('ganttService.schedule', () => {
    it('sends a rebaseline reason as rebaseline_reason in the request body', async () => {
        await ganttService.schedule(3, 7, 19, 'Customer moved the launch');
        expect(api.post).toHaveBeenCalledWith('/iterations/3/schedule',
            { expected_revision: 7, expected_planning_revision: 19, rebaseline_reason: 'Customer moved the launch' });
    });

    it('leaves rebaseline_reason out without a reason', async () => {
        await ganttService.schedule(3, 7, 19);
        expect(api.post).toHaveBeenCalledWith('/iterations/3/schedule', { expected_revision: 7, expected_planning_revision: 19 });
    });
});
