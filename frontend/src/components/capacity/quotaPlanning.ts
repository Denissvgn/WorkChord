import type { QuotaDecimal, QuotaUtilization } from '../../types/quota';

/** Above this share of a supplier account's projected quota there is no room left for review, PM work and rework. */
export const PLANNED_SHARE_WARNING_PERCENT = 90;

const EPSILON = 1e-6;

export const quotaNumber = (value: QuotaDecimal | null | undefined): number | null => {
    if (value === null || value === undefined || value === '') return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
};

export interface QuotaEffect {
    /** Hours the model's share of the projected quota gives at this target. */
    capacityHours: number;
    /** The part of it the scheduler fills (the supplier's utilization). */
    availableHours: number;
    plannedHours: number;
    /** Hours planned beyond what is available; 0 when the work fits. */
    overHours: number;
}

/**
 * What the model's quota would look like at another target, from the figures the server already returned.
 * Available hours are the projected quota × target × utilization ÷ weight, so they scale with the target:
 * the same arithmetic the schedule preview applies once the target is saved. Null while the quota is unknown.
 */
export const effectAtTarget = (item: QuotaUtilization, target: number): QuotaEffect | null => {
    const current = quotaNumber(item.target_percent);
    const capacity = quotaNumber(item.capacity_hours);
    const available = quotaNumber(item.available_hours);
    const planned = quotaNumber(item.planned_hours) ?? 0;
    if (item.status !== 'available' || current === null || current <= 0 || capacity === null || available === null) return null;
    const factor = target / current;
    const capacityHours = capacity * factor;
    const availableHours = available * factor;
    return {
        capacityHours,
        availableHours,
        plannedHours: planned,
        overHours: planned > availableHours + EPSILON ? planned - availableHours : 0,
    };
};

/** The effect at the stored target. */
export const currentEffect = (item: QuotaUtilization): QuotaEffect | null => {
    const target = quotaNumber(item.target_percent);
    return target === null ? null : effectAtTarget(item, target);
};

export const quotaKey = (item: Pick<QuotaUtilization, 'account_id' | 'catalog_key'>) => `${item.account_id}:${item.catalog_key}`;

/** The row of each capacity member that plans by quota, by the member's id. */
export const quotaByMember = (items: QuotaUtilization[] | undefined) => {
    const rows = new Map<number, QuotaUtilization>();
    for (const item of items ?? []) for (const id of item.team_member_ids) rows.set(id, item);
    return rows;
};

export interface AccountShare {
    /** The account's models' planned work as a percentage of its projected quota for the iteration. */
    plannedSharePercent: number;
    warnsPlanned: boolean;
    /** The explicitly set targets of the account's models added up (models on the default share are not counted). */
    targetSum: number;
}

export const TARGET_SUM_LIMIT_PERCENT = 100;

/**
 * One supplier account across its models. A model's planned units over the account's projected units is its
 * planned percent of its share times the share; that needs no units, so it also holds where money is masked.
 * ``draft`` replaces one model's stored target in the target sum.
 */
export const accountShare = (items: QuotaUtilization[], accountId: number,
    draft?: { catalogKey: string; target: number | null }): AccountShare => {
    let planned = 0;
    let targetSum = 0;
    for (const item of items) {
        if (item.account_id !== accountId) continue;
        const share = quotaNumber(item.planned_percent);
        const target = quotaNumber(item.target_percent) ?? 100;
        if (share !== null) planned += share * target / 100;
        if (draft?.catalogKey === item.catalog_key) targetSum += draft.target ?? 0;
        else if (item.target_source === 'iteration') targetSum += target;
    }
    return { plannedSharePercent: planned, warnsPlanned: planned > PLANNED_SHARE_WARNING_PERCENT + EPSILON, targetSum };
};

export const targetSumExceeds = (share: AccountShare) => share.targetSum > TARGET_SUM_LIMIT_PERCENT + EPSILON;
