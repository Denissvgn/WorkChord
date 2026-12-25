import { useTranslation } from 'react-i18next';
import type { SupplierAccount, SupplierWindow } from '../../types/supplierQuota';
import { QuotaReading } from '../capacity/QuotaReading';
import { formatQuotaAmount, toNumber } from './quotaAdminModel';

export const QuotaWindowRow = ({ account, item, receivedAt, onQuotas }: {
    account: SupplierAccount; item: SupplierWindow; receivedAt: number; onQuotas?: boolean;
}) => {
    const { t, i18n } = useTranslation();
    const state = item.state;
    const money = (value: number | null) => formatQuotaAmount(value, account.quota_unit, account.currency, i18n.language);
    const scope = item.applies_to.length ? item.applies_to.join(', ') : t('quotaAdmin.window.allModels');
    const reading = <QuotaReading observation={item.observation} receivedAt={receivedAt} accountId={account.id}
        subject={`${account.name} · ${item.key}`} onQuotas={onQuotas} />;
    if (!state || state.reset_pending || state.source === 'window_reset') {
        return (
            <li className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                    <span className="font-medium">{item.key}</span>
                    <span className="min-w-0 wrap-break-word text-content-secondary">{scope}</span>
                </div>
                {reading}
            </li>
        );
    }
    const usedPercent = toNumber(state.used_percent) ?? 0;
    const used = toNumber(state.used);
    const remaining = toNumber(state.remaining);
    const estimated = toNumber(state.estimated);
    const reserved = toNumber(state.reserved);
    const breakdown = used !== null && remaining !== null && estimated !== null && reserved !== null
        && (estimated > 0 || reserved > 0)
        ? t('quotaAdmin.window.breakdown', {
            used: money(used), estimated: money(estimated), reserved: money(reserved), remaining: money(remaining),
        }) : null;
    const percentOnly = used === null || remaining === null;
    const summary = breakdown ?? (percentOnly
        ? t('quotaAdmin.window.usedRemainingPercent', { used: Math.round(usedPercent * 10) / 10, remaining: Math.round((toNumber(state.remaining_percent) ?? 0) * 10) / 10 })
        : t('quotaAdmin.window.usedRemainingAmount', { used: money(used), remaining: money(remaining) }));
    return (
        <li className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
            <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <span className="font-medium">{item.key}</span>
                <span className="min-w-0 wrap-break-word text-content-secondary">{scope}</span>
            </div>
            <div
                role="progressbar"
                aria-label={t(breakdown || percentOnly ? 'quotaAdmin.window.allocatedBar' : 'quotaAdmin.window.usedBar', { window: item.key })}
                aria-valuetext={summary}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.max(0, Math.min(100, Math.round(usedPercent)))}
                className="h-2 overflow-hidden rounded-full bg-surface-muted"
            >
                <div className="h-full bg-action" style={{ width: `${Math.max(0, Math.min(100, usedPercent))}%` }} />
            </div>
            <p data-testid={`quota-window-remaining-${item.key}`}>
                {summary}
            </p>
            {reading}
        </li>
    );
};
