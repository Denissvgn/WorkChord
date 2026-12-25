/** Amounts arrive as decimal strings (exact on every database); numbers are accepted too. */
export type QuotaDecimal = string | number;

/** The key stays stable when an operator changes the runtime. */
export interface QuotaModelIdentity {
    catalog_key: string;
    configured_model_alias?: string | null;
    effort?: import('./agent').ModelEffort | null;
}

/** One supplier model's planned utilization in an iteration whose agent rows plan by supplier quota. */
export interface QuotaUtilization extends QuotaModelIdentity {
    account_id: number;
    account_key: string;
    account_name: string;
    account_kind: 'subscription' | 'api';
    quota_unit: 'percent' | 'cost';
    currency?: string | null;
    catalog_entry_id: number;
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
    observation?: import('./supplierQuota').QuotaObservation | null;
}

export type SupplierQuotaIssueCode =
    | 'supplier_quota_overcommitted' | 'supplier_quota_shared_overcommit'
    | 'supplier_quota_drift' | 'supplier_quota_unknown';

/** How a finding is worded: its code, with the over-commitment of the iteration's models together told apart. */
export type SupplierQuotaMessageKey = SupplierQuotaIssueCode | 'supplier_quota_overcommitted_account';

/**
 * What 100% of a finding's quota amounts stands for: one weekly window of a subscription account. Null when the
 * amounts are money (API accounts).
 */
export type SupplierQuotaPercentBase = 'weekly_window';

/** The values a finding is worded from: raw numbers and ISO 8601 times, formatted by the reader's locale. */
export interface SupplierQuotaIssueParams {
    supplier: string;
    quota_unit: 'percent' | 'cost';
    percent_base?: SupplierQuotaPercentBase | null;
    currency?: string | null;
    model?: string | null;
    planned_hours?: number | null;
    available_hours?: number | null;
    planned_units?: number | null;
    available_units?: number | null;
    /** The planned amount as a percentage of what the window has (available_units). */
    planned_percent?: number | null;
    target_percent?: number | null;
    utilization_percent?: number | null;
    window?: string | null;
    resets_at?: string | null;
    iterations?: string[];
    hidden_iteration_count?: number;
    task_ids?: number[];
    reason?: string | null;
}

/** A supplier quota finding as planning readiness reports it; money is null for planning readers. */
export interface SupplierQuotaIssue {
    code: SupplierQuotaIssueCode;
    message_key: SupplierQuotaMessageKey;
    params: SupplierQuotaIssueParams;
    /** The finding worded in the workspace language. */
    message?: string;
    account_id: number;
    account_key: string;
    account_name: string;
    /** Null for findings about the account as a whole. */
    catalog_key?: string | null;
    quota_unit: 'percent' | 'cost';
    percent_base?: SupplierQuotaPercentBase | null;
    currency?: string | null;
    planned_hours?: number | null;
    available_hours?: number | null;
    planned_units?: number | null;
    available_units?: number | null;
    planned_percent?: number | null;
    reason?: string | null;
    window_key?: string | null;
    instance_resets_at?: string | null;
    iterations?: Array<{
        iteration_id: number; name: string; start_date: string; end_date: string;
        is_current: boolean; planned_units?: number | null;
    }>;
    hidden_iteration_count?: number;
    tasks_at_risk?: Array<QuotaModelIdentity & {
        task_id: number; title: string; start_date: string; planned_units?: number | null;
    }>;
    observation?: import('./supplierQuota').QuotaObservation | null;
}

export interface IterationModelTargetUpdate {
    /** Null clears the stored target: the model's whole projected quota is its share again. */
    target_utilization_percent: number | null;
    account_id?: number;
    expected_revision?: number;
}
