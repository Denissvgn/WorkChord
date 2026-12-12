import type { TFunction } from 'i18next';
import type { QuotaDecimal, QuotaModelIdentity } from '../../types/quota';
import { catalogModelName } from './directoryModel';
import type { QueryClient } from '@tanstack/react-query';
import type { SupplierAccount, SupplierWindow } from '../../types/supplierQuota';

/** How often the account list is read again while the page is visible. */
export const QUOTA_POLL_MS = 30_000;

export const supplierAccountLabel = (account: SupplierAccount) => (
    [`${account.name} (#${account.id})`, account.provider, account.harness].filter(Boolean).join(' · ')
);

export async function invalidateSupplierAssignments(queryClient: QueryClient) {
    await Promise.all([
        ['supplier-accounts'], ['supplier-resolution'], ['supplier-ledger'], ['supplier-capacity'],
        ['agent-model-catalog'], ['agent-model-bindings'], ['agent-actor-roster'], ['capacity'],
    ].map(key => queryClient.invalidateQueries({ queryKey: key })));
}

export const toNumber = (value: QuotaDecimal | null | undefined): number | null => {
    if (value === null || value === undefined || value === '') return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
};

/** A typed amount as a number, or null when it is empty, not a number or negative. */
export const parseAmount = (text: string): number | null => {
    const trimmed = text.trim().replace(',', '.');
    if (!trimmed) return null;
    const parsed = Number(trimmed);
    return Number.isFinite(parsed) && parsed >= 0 ? parsed : null;
};

/** An amount of an account's own unit: money in the account currency, or a percent of the window. */
export const formatQuotaAmount = (
    value: number | null | undefined,
    unit: 'percent' | 'cost' | null | undefined,
    currency: string | null | undefined,
    locale: string,
): string | null => {
    if (value === null || value === undefined || !Number.isFinite(value)) return null;
    if (unit === 'cost' && currency) {
        try {
            return new Intl.NumberFormat(locale, { style: 'currency', currency, maximumFractionDigits: 2 }).format(value);
        } catch {
            return `${new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }).format(value)} ${currency}`;
        }
    }
    return `${new Intl.NumberFormat(locale, { maximumFractionDigits: 1 }).format(value)}%`;
};

const CENT = 1e-6;

export interface AllocationCheck {
    total: number;
    /** What the shares sum to with every draft applied. */
    allocated: number;
    /** Amount above the total; 0 when the shares fit. */
    over: number;
    ok: boolean;
}

/**
 * The client-side sum check: the saved shares of every agent, replaced by the typed draft where there is
 * one, must not exceed the account's total. The server refuses the same case; this refuses it before sending.
 */
export const checkAllocations = (
    total: number | null,
    saved: Array<{ actorId: number; amount: number | null }>,
    drafts: Record<number, string>,
): AllocationCheck => {
    const allocated = saved.reduce((sum, row) => {
        const draft = drafts[row.actorId];
        const amount = draft === undefined ? row.amount : parseAmount(draft);
        return sum + (amount ?? 0);
    }, 0);
    const limit = total ?? 0;
    const over = allocated > limit + CENT ? allocated - limit : 0;
    return { total: limit, allocated, over, ok: total !== null && over === 0 };
};

export const monthWindow = (account: SupplierAccount): SupplierWindow | undefined => (
    account.windows.find(window => window.key === 'month') ?? account.windows[0]
);

/** An actor whose session limit has not passed yet. */
export const sessionLimited = (until: string | null | undefined, now: number) => (
    Boolean(until) && Date.parse(until as string) > now
);

export interface AgeParts {
    unit: 'minutes' | 'hours' | 'days';
    count: number;
}

export const ageParts = (seconds: number): AgeParts => {
    if (seconds < 3600) return { unit: 'minutes', count: Math.max(0, Math.floor(seconds / 60)) };
    if (seconds < 86400) return { unit: 'hours', count: Math.floor(seconds / 3600) };
    return { unit: 'days', count: Math.floor(seconds / 86400) };
};

/** Older servers supply only the storage key. Keep it as a fallback and a link target. */
export const quotaModelName = (model: QuotaModelIdentity, t: TFunction) => {
    const alias = model.configured_model_alias;
    if (!alias) return model.catalog_key;
    return catalogModelName({ configured_model_alias: alias, effort: model.effort ?? 'unknown' },
        effort => t(`modelAdministration.effort_${effort}`));
};
