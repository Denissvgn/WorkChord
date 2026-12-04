import type { AgentModelBinding } from '../../types/agent';

export type AuditedScope = 'catalog' | 'binding';
export type AuditedOperation = 'create' | 'edit' | 'disable' | 'enable';

/**
 * One audited model change, as its confirmation names it: the operation, the exact catalog entry (and the
 * actor for a binding), and how many live assignments it touches.
 */
export interface AuditedChange {
    scope: AuditedScope;
    operation: AuditedOperation;
    /** The model's display name, from `catalogModelName`. */
    modelName: string;
    /** The stable catalog key, which tells apart entries that share a name. */
    modelKey: string;
    /** The binding's actor, from `rosterActorLabel`; binding changes only. */
    actorLabel?: string;
    /**
     * Queued or accepted assignments the change would touch, as last loaded. Null when the request cannot
     * reconcile them (a create), so the confirmation offers no reconciliation.
     */
    liveAssignments: number | null;
}

/** Live assignments of every binding that runs one catalog entry. */
export const catalogLiveAssignments = (catalogId: number, bindings: AgentModelBinding[]) => bindings
    .filter(binding => binding.model_catalog_id === catalogId)
    .reduce((total, binding) => total + binding.live_assignment_count, 0);
