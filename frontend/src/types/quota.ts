/** Amounts arrive as decimal strings (exact on every database); numbers are accepted too. */
export type QuotaDecimal = string | number;

/** One supplier model's planned utilization in an iteration whose agent rows plan by supplier quota. */
export interface QuotaUtilization {
    account_id: number;
    account_key: string;
    account_name: string;
    account_kind: 'subscription' | 'api';
    quota_unit: 'percent' | 'cost';
    currency?: string | null;
    catalog_entry_id: number;
    catalog_key: string;
    team_member_ids: number[];
    status: 'available' | 'unknown';
    reason?: string | null;
    /** The iteration's share of the supplier's projected quota for the model (100 without a stored target). */
    target_percent: QuotaDecimal;
    target_source: 'iteration' | 'default';
    target_revision?: number | null;
    /** How much of that share the scheduler fills (the supplier's default of 80%). */
    utilization_percent: QuotaDecimal;
    weight_per_hour?: QuotaDecimal | null;
    binding_window?: string | null;
    projected_units?: QuotaDecimal | null;
    allotment_units?: QuotaDecimal | null;
    capacity_hours?: QuotaDecimal | null;
    available_units?: QuotaDecimal | null;
    available_hours?: QuotaDecimal | null;
    planned_hours: QuotaDecimal;
    planned_units?: QuotaDecimal | null;
    planned_percent?: QuotaDecimal | null;
    unknown_effort_task_count: number;
    pace_hours: QuotaDecimal;
    limited_by?: 'quota' | 'pace' | null;
}

export type SupplierQuotaIssueCode =
    | 'supplier_quota_overcommitted' | 'supplier_quota_shared_overcommit'
    | 'supplier_quota_drift' | 'supplier_quota_unknown';

/** A supplier quota finding as planning readiness reports it; money is null for planning readers. */
export interface SupplierQuotaIssue {
    code: SupplierQuotaIssueCode;
    account_id: number;
    account_key: string;
    account_name: string;
    /** Null for findings about the account as a whole. */
    catalog_key?: string | null;
    quota_unit: 'percent' | 'cost';
    planned_hours?: number | null;
    available_hours?: number | null;
    planned_units?: number | null;
    available_units?: number | null;
    reason?: string | null;
    window_key?: string;
    instance_resets_at?: string;
    iterations?: Array<{
        iteration_id: number; name: string; start_date: string; end_date: string;
        is_current: boolean; planned_units?: number | null;
    }>;
    hidden_iteration_count?: number;
    tasks_at_risk?: Array<{
        task_id: number; title: string; catalog_key: string; start_date: string; planned_units?: number | null;
    }>;
    message?: string;
}

export interface IterationModelTargetUpdate {
    /** Null clears the stored target: the model's whole projected quota is its share again. */
    target_utilization_percent: number | null;
    account_id?: number;
    expected_revision?: number;
}
