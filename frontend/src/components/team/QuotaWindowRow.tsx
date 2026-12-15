import { useTranslation } from 'react-i18next';
import type { SupplierAccount, SupplierWindow } from '../../types/supplierQuota';
import { formatDateTime } from '../../utils/formatDate';
import { Pill } from '../ui/Pill';
import { ageParts, formatQuotaAmount, toNumber } from './quotaAdminModel';

const localTime = (value: string, language: string) => {
    const date = new Date(value);
    if (Number.isNaN(date.valueOf())) return '—';
    return new Intl.DateTimeFormat(language, {
        day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit',
        second: '2-digit', timeZoneName: 'short',
    }).format(date);
};

export const QuotaWindowRow = ({ account, item }: { account: SupplierAccount; item: SupplierWindow }) => {
    const { t, i18n } = useTranslation();
    const state = item.state;
    const money = (value: number | null) => formatQuotaAmount(value, account.quota_unit, account.currency, i18n.language);
    const scope = item.applies_to.length ? item.applies_to.join(', ') : t('quotaAdmin.window.allModels');
    if (!state || state.reset_pending || state.source === 'window_reset') {
        return (
            <li className="rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                    <span className="font-medium">{item.key}</span>
                    <span className="min-w-0 wrap-break-word text-content-secondary">{scope}</span>
                    {state && <Pill tone="yellow">{t('quotaAdmin.window.resetPending')}</Pill>}
                </div>
                <p>{state ? t('quotaAdmin.window.confirmReset') : t('quotaAdmin.window.notMeasured')}</p>
                {state && <time dateTime={state.resets_at}>{t('quotaAdmin.window.resets', {
                    at: localTime(state.resets_at, i18n.language),
                })}</time>}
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
    const action = state.stale ? 'refresh'
        : toNumber(state.remaining_percent) !== null && Number(state.remaining_percent) <= 0
            ? account.kind === 'api' ? 'checkAllocation' : Number(state.used) >= 100 ? 'wait' : 'checkEstimates'
            : null;
    const age = state.age_seconds == null ? null : ageParts(state.age_seconds);
    return (
        <li className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
            <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <span className="font-medium">{item.key}</span>
                {state.stale && <Pill tone="yellow">{t('quotaAdmin.window.stale')}</Pill>}
                <span className="min-w-0 wrap-break-word text-content-secondary">{scope}</span>
                <Pill tone="gray">{t(`quotaAdmin.window.source.${state.source}`)}</Pill>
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
            <p className="text-content-secondary">
                <time dateTime={state.resets_at} title={formatDateTime(state.resets_at, i18n.language)}>
                    {t('quotaAdmin.window.resets', { at: localTime(state.resets_at, i18n.language) })}
                </time>
                {' · '}
                <span data-testid={`quota-window-age-${item.key}`}>
                    {age ? t('quotaAdmin.window.observed', { age: t(`quotaAdmin.age.${age.unit}`, { count: age.count }) }) : t('quotaAdmin.window.neverObserved')}
                </span>
                {state.observed_at && <time dateTime={state.observed_at}> · {localTime(state.observed_at, i18n.language)}</time>}
            </p>
            {action && <p className="text-sm font-medium text-feedback-warning-foreground">
                {t(`quotaAdmin.window.${action}`)}
            </p>}
        </li>
    );
};
