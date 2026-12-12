import { vi, type Mock } from 'vitest';
import type { taskService } from '../services/taskService';

/**
 * A complete stand-in for `taskService`: every method is a `vi.fn()`, and the reads a task page makes
 * on its own (reviews, approvals, brief and progress history, owner options and the plain lists)
 * resolve to empty results. A test overrides what it needs, so a new query on the page does not break
 * tests that never mention it. A method added to `taskService` fails type checking here until it has a
 * default.
 *
 * `vi.mock` factories run before imports, so build the mock inside `vi.hoisted`:
 *
 *     const service = await vi.hoisted(async () => (await import('../../test/taskServiceMock')).createTaskServiceMock());
 *     vi.mock('../../services/taskService', () => ({ taskService: service }));
 */
export type TaskServiceMock = { [Method in keyof typeof taskService]: Mock };

const emptyPage = () => ({ items: [], has_more: false, next_after_id: null });

export const createTaskServiceMock = (overrides: Partial<TaskServiceMock> = {}): TaskServiceMock => {
    const defaults: TaskServiceMock = {
        ownerOptions: vi.fn().mockResolvedValue({ items: [], has_more: false }),
        getDetail: vi.fn(),
        lookup: vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }),
        routingCheck: vi.fn(),
        tasksNeedingModel: vi.fn().mockResolvedValue({ items: [], next_after_id: null }),
        taskModelOptions: vi.fn(),
        saveTaskModel: vi.fn(),
        actions: vi.fn(),
        postpone: vi.fn(),
        supersede: vi.fn(),
        reactivate: vi.fn(),
        recordOwnerDecision: vi.fn(),
        command: vi.fn(),
        writeBrief: vi.fn(),
        convertBrief: vi.fn(),
        progress: vi.fn(),
        review: vi.fn(),
        ownerAccept: vi.fn(),
        recordAcceptance: vi.fn(),
        approvals: vi.fn(async (taskId: number) => ({ task_id: taskId, approval_gate: false, approvals: [], waiting_on: [], advisory: true })),
        recordApproval: vi.fn(),
        recordProvenance: vi.fn(),
        reviews: vi.fn().mockResolvedValue([]),
        briefHistory: vi.fn(async () => emptyPage()),
        progressHistory: vi.fn(async () => emptyPage()),
        getByIteration: vi.fn().mockResolvedValue([]),
        getById: vi.fn(),
        create: vi.fn(),
        createSubtask: vi.fn(),
        update: vi.fn(),
        move: vi.fn(),
        delete: vi.fn(),
        addDependency: vi.fn(),
        removeDependency: vi.fn(),
        formalize: vi.fn(),
        formalizeDraft: vi.fn(),
        improveDescription: vi.fn(),
        improveDescriptionDraft: vi.fn(),
        suggestWithAI: vi.fn(),
        reorder: vi.fn(),
        mergeTasks: vi.fn(),
        unmergeTask: vi.fn(),
        runBulkOperation: vi.fn(),
        importFromText: vi.fn(),
        getTasksAsText: vi.fn(),
        getTasksTextContext: vi.fn(),
        bulkUpdateTasks: vi.fn(),
        changeStatus: vi.fn(),
        getStatusHistory: vi.fn().mockResolvedValue([]),
        getIterationHistory: vi.fn().mockResolvedValue([]),
        getOverdueTasks: vi.fn().mockResolvedValue([]),
        getTimelinePage: vi.fn(),
        getTimeline: vi.fn(),
        getAssigneeRecommendations: vi.fn().mockResolvedValue([]),
        getExternalLinks: vi.fn().mockResolvedValue([]),
        createExternalLink: vi.fn(),
        createGitHubExternalLink: vi.fn(),
        refreshGitHubExternalLink: vi.fn(),
        updateExternalLink: vi.fn(),
        deleteExternalLink: vi.fn(),
        batchUpdate: vi.fn(),
        metricMatches: vi.fn(),
    };
    return { ...defaults, ...overrides };
};
