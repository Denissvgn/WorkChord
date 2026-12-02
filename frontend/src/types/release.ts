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
}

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
