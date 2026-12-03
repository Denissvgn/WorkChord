import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { TaskForm } from './TaskForm';
import { emptyTaskBrief } from './taskEditorContract';
import type { Task } from '../../types/task';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn() }));
vi.mock('../../services/api', () => ({ default: api }));
vi.mock('./TaskWorkPanel', () => ({ TaskWorkPanel: () => null }));

const existing = {
    id: 11, iteration_id: 3, project_id: 1, title: 'Build the importer', priority: 5, effort_days: 1, effort_hours: 8,
    status: 'planned', execution_mode: 'scheduled', is_overdue: false, is_delayed: false, is_composite: false,
    is_optional: false, is_deferred: false, tags: [], sort_order: 0, external_links: [], request_count: 0,
    version: 1, children: [], dependencies: [], brief_revision: 1, artifact_revision: 1, brief: emptyTaskBrief(),
    agent_readiness: { is_ready: false, definition_ready: false, blockers: [], warnings: [], criteria: [] },
} as unknown as Task;

describe('editor field focus', () => {
    api.get.mockImplementation(async (path: string) => {
        if (path === '/tasks/owner-options' || path === '/tasks/lookup') return { data: { items: [], has_more: false } };
        return { data: [] };
    });

    it.each([
        ['labels'],
        ['brief'],
        ['effort'],
    ] as const)('focuses the %s field named by the link', async (field) => {
        renderWithProviders(<TaskForm iterationId={3} initialData={existing} focusField={field} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await screen.findByDisplayValue('Build the importer');
        await waitFor(() => {
            const target = document.querySelector(`[data-task-field="${field}"]`);
            expect(target).not.toBeNull();
            expect(target!.contains(document.activeElement)).toBe(true);
        }, { timeout: 4000 });
    });
});
