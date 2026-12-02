import type { WorkMetrics } from './workMetrics';
import type { TaskDisplayedState, TaskStatus } from './task';

export type ReleaseStatus = 'planned' | 'building' | 'shipped' | 'canceled';

export interface ReleaseTaskSummary {
    id: number;
    title: string;
    status: TaskStatus | string;
    displayed_state?: TaskDisplayedState | string;
    project_id?: number | null;
}

export type ReleaseAcceptanceDecision = 'accepted' | 'blocked' | 'not_run';

/** One recorded deployment of a release: safe facts and the digest of its acceptance receipt. */
export interface ReleaseDeployment {
    id: number;
    release_id: number;
    project_id: number;
    deployment_key: string;
    environment: string;
    source_revision: string;
    deployed_at: string;
    downtime_seconds?: number | null;
    recovery_point_reference?: string | null;
    acceptance_decision: ReleaseAcceptanceDecision | string;
    receipt_digest?: string | null;
    recorded_via: string;
    created_at: string;
}

export interface Release extends WorkMetrics {
    id: number;
    project_id: number;
    name: string;
    description?: string | null;
    status: ReleaseStatus;
    target_date?: string | null;
    shipped_at?: string | null;
    version?: string | null;
    environment?: string | null;
    task_ids: number[];
    tasks: ReleaseTaskSummary[];
    /** Newest first. Older servers omit it. */
    deployments?: ReleaseDeployment[];
    created_at: string;
    updated_at: string;
    archived_at?: string | null;
    archive_reason?: string | null;
    archived_by_principal_id?: number | null;
    superseded_by_release_id?: number | null;
    /** Whether automation may select this release by its project and version. */
    is_eligible?: boolean;
    history?: ReleaseHistoryEntry[];
}

export interface ReleaseHistoryEntry {
    id: number;
    kind: 'moved' | 'archived' | string;
    from_project_id?: number | null;
    to_project_id?: number | null;
    reason?: string | null;
    details: Record<string, unknown>;
    recorded_by_principal_id?: number | null;
    recorded_by_actor_id?: number | null;
    source?: string | null;
    created_at: string;
}

export interface ReleaseMoveRequest {
    target_project_id: number;
    expected_project_id?: number | null;
    unlink_task_ids?: number[];
    reason?: string | null;
}

export interface ReleaseArchiveRequest {
    reason: string;
    superseded_by_release_id?: number | null;
}

export interface ReleaseMoveRefusal {
    code: string;
    message: string;
    [key: string]: unknown;
}

export interface ReleaseMoveCheck {
    release_id: number;
    source_project_id: number;
    target_project_id: number;
    can_move: boolean;
    authorized: boolean;
    refusals: ReleaseMoveRefusal[];
    incompatible_tasks: { id: number; title: string; project_id?: number | null }[];
    /** Linked tasks in another project the person cannot read: counted, never named. */
    hidden_incompatible_task_count?: number;
    conflicting_release_ids: number[];
}

/** Canceled and archived releases are history, listed apart from live ones. */
export const isHistoricalRelease = (release: Pick<Release, 'status' | 'archived_at'>) => (
    release.status === 'canceled' || Boolean(release.archived_at)
);

export interface ReleaseCreateRequest {
    name: string;
    description?: string | null;
    status?: ReleaseStatus;
    target_date?: string | null;
    shipped_at?: string | null;
    version?: string | null;
    environment?: string | null;
    task_ids?: number[];
}

export interface ReleaseUpdateRequest {
    name?: string;
    description?: string | null;
    status?: ReleaseStatus;
    target_date?: string | null;
    shipped_at?: string | null;
    version?: string | null;
    environment?: string | null;
    task_ids?: number[];
}
