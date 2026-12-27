import { beforeEach, describe, expect, it, vi } from 'vitest';
import { expectContractCall, loadContract } from '../test/apiContract';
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

describe('ganttService.previewSchedule', () => {
    it('sends the reason with both observed revisions', async () => {
        await ganttService.previewSchedule(3, [], 7, { expectedPlanningRevision: 19, reason: 'Customer moved the launch' });
        expect(api.post).toHaveBeenCalledWith('/iterations/3/schedule/preview',
            { changes: [], expected_revision: 7, expected_planning_revision: 19, rebaseline_reason: 'Customer moved the launch' });
    });

    it('adds neither a reason nor a planning revision for a caller without a reason', async () => {
        await ganttService.previewSchedule(3, [], 7);
        expect(api.post.mock.calls[0][1]).toStrictEqual({ changes: [], expected_revision: 7 });
    });

    it('sends what the server contract accepts', async () => {
        await ganttService.previewSchedule(3, [], 7, { expectedPlanningRevision: 19, reason: 'Customer moved the launch' });
        const [url, data] = api.post.mock.calls[0];
        expectContractCall(loadContract('admin-client-contract-v1'), { method: 'post', url, data });
    });
});
