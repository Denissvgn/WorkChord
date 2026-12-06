import type { QuotaDecimal, QuotaUtilization } from '../../types/quota';

/** Above this share of a supplier model's projected quota there is no room left for review, PM work and rework. */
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
    /** Planned hours as a percentage of the model's whole projected quota, whatever the target. */
    plannedShareOfProjected: number | null;
    warnsShare: boolean;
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
    const projectedHours = capacity * 100 / current;
    const plannedShareOfProjected = projectedHours > 0 ? planned * 100 / projectedHours : null;
    return {
        capacityHours,
        availableHours,
        plannedHours: planned,
        overHours: planned > availableHours + EPSILON ? planned - availableHours : 0,
        plannedShareOfProjected,
        warnsShare: plannedShareOfProjected !== null && plannedShareOfProjected > PLANNED_SHARE_WARNING_PERCENT + EPSILON,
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
