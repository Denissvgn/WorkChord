import type { QuotaDecimal, QuotaModelIdentity } from './quota';

export type SupplierAccountKind = 'subscription' | 'api';
export type SupplierWindowSource = 'measured' | 'person' | 'estimated' | 'window_reset';

/** How far the recorded quota evidence can be trusted for a start. Only `current` and `not_applicable` allow one. */
export interface QuotaObservation {
    state: 'current' | 'expired' | 'reset' | 'unavailable' | 'exhausted' | 'paused' | 'not_applicable' | 'restricted';
    reason: string | null;
    confidence: 'measured' | 'person' | 'estimated' | 'assumed' | 'booked' | 'none';
    source: SupplierWindowSource | null;
    observed_at: string | null;
    age_seconds: number | null;
    /** When this state ends by itself. */
    expires_at: string | null;
    resets_at: string | null;
    window_key: string | null;
    revision: number | null;
    next_action: 'none' | 'report_reading' | 'wait_for_reset' | 'wait_for_session' | 'link_account' | 'review_cost_limit';
}

export interface SupplierWindowState {
    starts_at: string;
    resets_at: string;
    used?: QuotaDecimal | null;
    estimated?: QuotaDecimal | null;
    reserved?: QuotaDecimal | null;
    remaining?: QuotaDecimal | null;
    used_percent: QuotaDecimal;
    remaining_percent: QuotaDecimal;
    source: SupplierWindowSource;
    observed_at?: string | null;
    age_seconds?: number | null;
    stale: boolean;
    reset_pending: boolean;
    revision?: number | null;
}

export interface SupplierWindow {
    key: string;
    applies_to: string[];
    limit?: QuotaDecimal | null;
    revision: number;
    state?: SupplierWindowState | null;
    observation?: QuotaObservation | null;
}

export interface SupplierActorSummary {
    id: number;
    name: string;
    display_name: string;
    enabled: boolean;
    session_limited_until?: string | null;
    assignment_source?: 'admin' | 'automatic' | 'unknown';
}

export interface SupplierAllocation {
    actor_id: number;
    actor_name: string;
    revision: number;
    amount?: QuotaDecimal | null;
    spent?: QuotaDecimal | null;
    reserved?: QuotaDecimal | null;
    remaining?: QuotaDecimal | null;
    share_of_total_percent: QuotaDecimal;
    spent_percent: QuotaDecimal;
    limit_reached: boolean;
    updated_at: string;
}

export interface SupplierCostLimits {
    currency?: string | null;
    resets_at: string;
    total?: QuotaDecimal | null;
    spent?: QuotaDecimal | null;
    reserved?: QuotaDecimal | null;
    remaining?: QuotaDecimal | null;
    min_reservation?: QuotaDecimal | null;
    allocated?: QuotaDecimal | null;
    unallocated?: QuotaDecimal | null;
    spent_percent: QuotaDecimal;
    reserved_percent: QuotaDecimal;
    allocated_percent: QuotaDecimal;
    limit_reached: boolean;
    allocations: SupplierAllocation[];
}

export interface SupplierDispatchHold {
    id: number;
    reason: 'weekly_exhausted';
    window_key: string;
    applies_to: string[];
    used_percent: QuotaDecimal;
    resets_at: string;
    since: string;
}

export interface SupplierAccount {
    id: number;
    key: string;
    name: string;
    provider: string;
    harness?: string | null;
    kind: SupplierAccountKind;
    quota_unit: 'percent' | 'cost';
    currency?: string | null;
    billing_cycle_day?: number | null;
    default_target_utilization_percent: QuotaDecimal;
    state: 'active' | 'disabled';
    created_by: 'auto' | 'person';
    revision: number;
    created_at: string;
    updated_at: string;
    amounts_visible: boolean;
    flagged_runs?: Record<string, number> | null;
    windows: SupplierWindow[];
    actors: SupplierActorSummary[];
    min_reservation?: QuotaDecimal | null;
    cost_limits?: SupplierCostLimits | null;
    dispatch_holds: SupplierDispatchHold[];
}

export interface SupplierAccountCreate {
    name: string;
    provider: string;
    kind: SupplierAccountKind;
    harness?: string;
    currency?: string;
    month_limit?: number;
    billing_cycle_day?: number;
    reason?: string;
}

export interface SupplierObservationCreate {
    window_key: string;
    used?: number;
    remaining?: number;
    reason?: string;
}

export interface SupplierLedgerEntry {
    id: number;
    window_key?: string | null;
    kind: string;
    amount: QuotaDecimal;
    used_after?: QuotaDecimal | null;
    estimate: boolean;
    actor_id?: number | null;
    principal_id?: number | null;
    reason?: string | null;
    details: Record<string, unknown>;
    created_at: string;
}

export interface SupplierLedgerPage {
    items: SupplierLedgerEntry[];
    has_more: boolean;
    next_before_id?: number | null;
    limit: number;
}

export interface SupplierCapacityWeight {
    weight_per_hour?: QuotaDecimal | null;
    source?: 'measured' | 'person' | null;
    person_weight?: QuotaDecimal | null;
    suggested_weight_per_hour?: QuotaDecimal | null;
    sample_count: number;
    samples_required: number;
    subscription_learning?: {
        confidence: 'insufficient' | 'coarse' | 'variable' | 'sufficient';
        active_hours: QuotaDecimal;
        censored_count: number;
        lower_per_hour?: QuotaDecimal | null;
        upper_per_hour?: QuotaDecimal | null;
    } | null;
    revision?: number | null;
}

export interface SupplierCapacity {
    status: 'available' | 'learning' | 'unknown';
    reason?: string | null;
    /** The agent, on the reads that answer per agent. */
    actor_id?: number | null;
    account_id?: number | null;
    quota_unit?: 'percent' | 'cost' | null;
    currency?: string | null;
    catalog_key?: string | null;
    configured_model_alias?: string | null;
    effort?: import('./agent').ModelEffort | null;
    available_units?: QuotaDecimal | null;
    weight?: SupplierCapacityWeight | null;
    available_hours?: QuotaDecimal | null;
    target_utilization_percent?: QuotaDecimal | null;
    observation?: QuotaObservation | null;
}

/** The quota an agent profile plans by, as the profile capacity read states it. */
export interface ProfileSupplierQuota {
    actor_id: number;
    account_id: number;
    catalog_key: string;
    observation?: QuotaObservation | null;
}

export interface SupplierCapacityRead {
    computed_at: string;
    models: SupplierCapacity[];
    agents: SupplierCapacity[];
}

export type AgentQuotaMode = SupplierAccountKind | 'free_local';

export interface AgentQuotaSource {
    account_id: number | null;
    free_local: boolean;
}

export interface AgentQuotaCoverage extends AgentQuotaSource {
    actor_id: number;
    name: string;
    role: string;
    enabled: boolean;
    revision: string;
    reason: string | null;
    mode: AgentQuotaMode | null;
    local_runs: number;
    local_seconds: number;
    bindings: Array<QuotaModelIdentity & {
        binding_id: number;
        local_first: boolean;
        mode: AgentQuotaMode | null;
        reason: string | null;
    }>;
}
