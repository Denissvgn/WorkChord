import type { Task, TaskStatus } from '../../types/task';
import { isStoppedState, stateOf } from '../../utils/taskState';
import { deliveryStateOf } from '../../features/deliveryState';
import type { DeliveryState } from '../../features/deliveryState';

/** The one state a row names, chosen by priority: Blocked, Prerequisite acceptance changed, Needs definition, Waits for n,
 * Ready to start, then where the work stands (see `DeliveryState`). Closed work names only its acceptance. */
export type TaskStateChip =
    | { kind: 'blocked' }
    | { kind: 'needsDefinition'; taskId: number; reasons: DefinitionReason[] }
    | { kind: 'waits'; count: number }
    | { kind: 'ready' }
    | { kind: DeliveryState }
    | { kind: 'prerequisiteAcceptanceChanged'; count: number };

/** The task link's parameter naming the editor field to open the full form at. */
export const TASK_FIELD_PARAM = 'field';

/** The editor field a definition reason is fixed in; null when no single field fixes it. */
export type DefinitionField = 'labels' | 'brief' | 'effort';

/** One failed definition criterion, worded by the server as the task's own readiness states it. */
export interface DefinitionReason { key: string; label: string; reason: string; field: DefinitionField | null }

const DEFINITION_FIELD: Readonly<Record<string, DefinitionField>> = { labels: 'labels', description: 'brief', effort_priority: 'effort' };
const DEFINITION_KEYS = ['status', 'leaf', 'labels', 'description', 'effort_priority'];

/** The failed definition criteria of a task, from the same readiness result the server reports. */
export const definitionReasons = (task: Task): DefinitionReason[] => task.agent_readiness.criteria
    .filter(item => !item.passed && DEFINITION_KEYS.includes(item.key))
    .map(item => ({ key: item.key, label: item.label, reason: item.reason, field: DEFINITION_FIELD[item.key] ?? null }));

export const isDone = (status: TaskStatus | undefined) => status === 'resolved' || status === 'closed';

/** Chooses the single state chip for a task; `taskMap` lets Waits count only the dependencies still open. */
export const taskStateChip = (task: Task, taskMap?: Map<number, Task>): TaskStateChip | null => {
    // Stopped work is not waiting on anything: it names its own state instead of a readiness chip.
    if (isStoppedState(stateOf(task))) return null;
    const delivery = deliveryStateOf(task);
    if (task.status === 'closed') return delivery ? { kind: delivery } : null;
    if (task.blocked_reason) return { kind: 'blocked' };
    // Work started on a prerequisite whose acceptance was later withdrawn or replaced; nothing changed it.
    const changed = task.prerequisite_acceptance_flags?.length ?? 0;
    if (changed > 0 && (task.status === 'active' || task.status === 'resolved')) return { kind: 'prerequisiteAcceptanceChanged', count: changed };
    const startReady = task.agent_readiness.start_ready ?? task.agent_readiness.is_ready;
    if (task.status === 'planned' && !startReady && !task.agent_readiness.definition_ready) return { kind: 'needsDefinition', taskId: task.id, reasons: definitionReasons(task) };
    if (task.status === 'planned' || task.status === 'active') {
        const waiting = startReady && task.status === 'planned' ? 0
            : task.dependencies.filter(id => !isDone(taskMap?.get(id)?.status)).length;
        if (waiting > 0) return { kind: 'waits', count: waiting };
    }
    if (task.status === 'planned' && startReady) return { kind: 'ready' };
    return delivery ? { kind: delivery } : null;
};
