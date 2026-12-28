/** The label lookups a list and a picker read: the active labels, and every label with the archived ones. */
import type { LabelGroup } from '../types/label';
import type { Task } from '../types/task';

const stamps = { created_at: '2026-01-01', updated_at: '2026-01-01' };
const label = (id: number, slug: string, name: string, color: string, isActive = true) => ({
    id, group_id: 1, slug, name, color, is_active: isActive, sort_order: id, ...stamps,
});
const area = (labels: LabelGroup['labels']): LabelGroup => ({
    id: 1, key: 'area', name: 'Area', color: '#000000', is_active: true, sort_order: 0, labels, ...stamps,
});

export const activeGroups: LabelGroup[] = [area([label(1, 'backend', 'Backend', '#112233')])];
export const allGroups: LabelGroup[] = [area([
    label(1, 'backend', 'Backend', '#112233'),
    label(2, 'legacy', 'Legacy', '#445566', false),
])];

export const SERVER_WORDS = 'SERVER WORDS';
/** A failed read as the HTTP client reports it, with words only the server chose. */
export const unavailable = () => Object.assign(new Error('Request failed with status code 503'), {
    isAxiosError: true,
    response: { status: 503, data: { detail: SERVER_WORDS } },
});
export const fails = () => Promise.reject(unavailable());

/** An answer the test gives when it chooses to. */
export const held = <T>() => {
    let resolve!: (value: T) => void;
    let reject!: (error: unknown) => void;
    const promise = new Promise<T>((done, failed) => { resolve = done; reject = failed; });
    return { promise, resolve, reject, answer: () => promise };
};

export type Answer<T> = () => Promise<T>;

export const answering = <T>(value: T): Answer<T> => () => Promise.resolve(value);

export const labelledTask = (id: number, title: string, overrides: Partial<Task> = {}): Task => ({
    id, iteration_id: 1, project_id: null, milestone_id: null, parent_id: null, title, description: '',
    priority: id, effort_days: 1, effort_hours: 8, project: null, milestone: null, assignee: null, status: 'planned',
    start_date: null, end_date: null, actual_start_date: null, actual_end_date: null, min_start_date: null,
    max_end_date: null, is_overdue: false, is_delayed: false, is_composite: false, is_optional: false,
    is_deferred: false, tags: [], sort_order: id, external_links: [], request_count: 0,
    agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] }, version: 1, children: [],
    dependencies: [], ...overrides,
});

export const labelledTasks = (): Task[] => [
    labelledTask(1, 'Alpha', { tags: ['backend', 'legacy'] }),
    labelledTask(2, 'Beta'),
    labelledTask(3, 'Gamma'),
];
