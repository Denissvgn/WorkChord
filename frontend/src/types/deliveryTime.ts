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
