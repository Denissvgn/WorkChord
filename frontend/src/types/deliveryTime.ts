/** The parts of the delivery time reads that the pages show. Every figure comes from the server. */
export interface DeliveryTimeEntry {
    task_id: number;
    stage: string;
    state: 'timed' | 'unfinished' | 'unknown' | 'released' | 'voided' | 'moment';
    reason?: string | null;
    started_at?: string | null;
    finished_at?: string | null;
    seconds?: number | null;
    alone_seconds?: number | null;
    outcome?: string | null;
    revision?: string | null;
    origin: 'workchord' | 'github' | 'reported';
    source: string;
    name?: string | null;
    external_id?: string | null;
    code?: string | null;
    run_id?: number | null;
    assignment_id?: number | null;
    /** Of a revision that is neither the submitted commit nor its merge. */
    superseded?: boolean;
    evidence_url?: string | null;
}

export interface TaskDeliveryTime {
    task_id: number;
    history: 'complete' | 'incomplete';
    missing: { stage: string; code: string; runs?: number | null }[];
    submitted_at?: string | null;
    merged_at?: string | null;
    largest_waits: DeliveryTimeEntry[];
    open_waits: DeliveryTimeEntry[];
    entries: DeliveryTimeEntry[];
    /** More entries exist than are listed, the newest among them. */
    entries_truncated?: boolean;
}

export interface DeliverySpanSample {
    count: number;
    median_seconds?: number | null;
    longest_seconds?: number | null;
    unknown: number;
    open: number;
}

export interface IterationDeliveryTime {
    iteration_id: number;
    tasks_counted: number;
    first_commit_to_acceptance: DeliverySpanSample;
    acceptance_to_deployment: DeliverySpanSample;
    waits: { reason: string; count: number; median_seconds?: number | null; longest_seconds?: number | null; open: number }[];
    largest_waits: DeliveryTimeEntry[];
    open_waits: DeliveryTimeEntry[];
}
