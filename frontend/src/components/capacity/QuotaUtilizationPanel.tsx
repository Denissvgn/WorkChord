import { PlanQuotaWindows } from './PlanQuotaWindows';
import { QuotaReading } from './QuotaReading';
import { quotaModelName } from '../team/quotaAdminModel';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import type { TFunction } from 'i18next';
import { ArrowRight } from 'lucide-react';
import { Button } from '../common/Button';
import { useScopeLink } from '../../features/scope/useScopeLink';
import type { QuotaUtilization, SupplierQuotaIssue, SupplierQuotaIssueParams } from '../../types/quota';
import { formatDate } from '../../utils/formatDate';
import { formatDecimal } from '../../utils/workNumbers';
import { accountShare, currentEffect, PLANNED_SHARE_WARNING_PERCENT, quotaKey, quotaNumber } from './quotaPlanning';

/** An amount of supplier quota with its base: a percentage of a weekly window, or money for a reader allowed to see it. */
const units = (value: number | null | undefined, params: SupplierQuotaIssueParams, currency: string | null | undefined,
    locale: string, t: TFunction) => {
    if (value === null || value === undefined) return null;
    if (params.quota_unit === 'percent') {
        const percent = formatDecimal(value, locale, 1);
        return params.percent_base === 'weekly_window' ? t('capacity.quota.issue.percentOfWeeklyWindow', { percent }) : `${percent}%`;
    }
    try {
        return new Intl.NumberFormat(locale, { style: 'currency', currency: currency ?? 'USD' }).format(value);
    } catch {
        return formatDecimal(value, locale, 2);
    }
};

const hoursText = (value: number | null | undefined, locale: string, t: TFunction) =>
    t('capacity.quota.hours', { hours: formatDecimal(value ?? 0, locale, 1) });

/** One finding in words, from its message key and values: which supplier, which model, the quantities and what to do next. */
const IssueItem = ({ issue, quota, onEditTarget, receivedAt }: {
    issue: SupplierQuotaIssue; quota: QuotaUtilization[]; onEditTarget?: (key: string) => void; receivedAt: number;
}) => {
    const { t, i18n } = useTranslation();
    const scopeLink = useScopeLink();
    const locale = i18n.resolvedLanguage ?? i18n.language;
    const params = issue.params;
    const currency = params.currency ?? quota.find(item => item.account_id === issue.account_id)?.currency;
    const amount = (value: number | null | undefined) => units(value, params, currency, locale, t);
    const supplier = params.supplier || issue.account_name || issue.account_key;
    const key = params.model ?? '';
    const planned = amount(params.planned_units);
    const available = amount(params.available_units);
    // Money hidden from a planning reader: the planned share of what the window has still states the quantity.
    const quantities = planned !== null && available !== null ? t('capacity.quota.issue.quantities', { planned, available })
        : params.planned_percent !== null && params.planned_percent !== undefined
            ? t('capacity.quota.issue.plannedShareOfWindow', { percent: formatDecimal(params.planned_percent, locale, 1) }) : null;
    const resets = params.resets_at ? formatDate(params.resets_at, i18n.language) : '';
    const match = quota.find(item => item.account_id === issue.account_id && item.catalog_key === key);
    const model = match ? quotaModelName(match, t) : key;
    const base = `capacity.quota.issue.${issue.code}`;
    const accountWide = issue.message_key === 'supplier_quota_overcommitted_account';
    const title = accountWide ? t(`${base}.accountTitle`) : t(`${base}.title`);
    const action = accountWide ? t(`${base}.accountAction`) : t(`${base}.action`);
    let body: string;
    if (issue.message_key === 'supplier_quota_overcommitted') {
        body = t(`${base}.body`, {
            supplier, model, planned: hoursText(params.planned_hours, locale, t), available: hoursText(params.available_hours, locale, t),
        }) + (quantities ? ` (${quantities})` : '');
    } else if (accountWide) {
        body = t(`${base}.accountBody`, { supplier }) + (quantities ? ` ${quantities}.` : '');
    } else if (issue.message_key === 'supplier_quota_shared_overcommit') {
        const hidden = params.hidden_iteration_count ?? 0;
        body = t(`${base}.body`, { supplier, window: params.window, resets }) + (quantities ? ` ${quantities}.` : '')
            + (hidden ? ` ${t(`${base}.hidden`, { count: hidden })}` : '');
    } else if (issue.message_key === 'supplier_quota_drift') {
        body = t(`${base}.body`, { supplier, window: params.window, resets }) + (quantities ? ` ${quantities}.` : '');
    } else {
        body = t(`${base}.body`, { supplier, model, reason: t(`capacity.quota.reason.${params.reason ?? 'unknown'}`, { defaultValue: t('capacity.quota.reason.unknown') }) });
    }
    return (
        <li className="space-y-1 py-3">
            <p className="font-medium">{title}</p>
            <p className="text-sm">{body}</p>
            <QuotaReading observation={issue.observation} receivedAt={receivedAt} accountId={issue.account_id}
                subject={[supplier, issue.catalog_key ? model : issue.window_key].filter(Boolean).join(' · ')} compact />
            {issue.code === 'supplier_quota_shared_overcommit' && <ul className="list-disc space-y-0.5 pl-5 text-sm">
                {(issue.iterations ?? []).map(row => <li key={row.iteration_id}>
                    {row.is_current ? t(`${base}.thisIteration`, { name: row.name })
                        : <Link className="text-action underline" to={scopeLink('/plan', { iteration: row.iteration_id })}>{row.name}</Link>}
                    {' · '}{formatDate(row.start_date, i18n.language)} – {formatDate(row.end_date, i18n.language)}
                    {amount(row.planned_units) !== null && <>{' · '}{amount(row.planned_units)}</>}
                </li>)}
            </ul>}
            {issue.code === 'supplier_quota_drift' && <ul className="list-disc space-y-0.5 pl-5 text-sm">
                {(issue.tasks_at_risk ?? []).map(row => <li key={row.task_id}>
                    {t(`${base}.task`, { id: row.task_id, title: row.title, model: quotaModelName(row, t), date: formatDate(row.start_date, i18n.language) })}
                </li>)}
            </ul>}
            <p className="flex flex-wrap items-center gap-2 text-sm text-content-secondary">
                <span><span className="font-medium text-content-primary">{t('capacity.quota.issue.nextAction')}</span> {action}</span>
                {issue.code === 'supplier_quota_overcommitted' && match && onEditTarget && <Button size="sm" variant="secondary" onClick={() => onEditTarget(quotaKey(match))}>
                    {t('capacity.quota.editTarget', { model })}
                </Button>}
                {issue.code === 'supplier_quota_unknown' && <Link className="inline-flex items-center gap-1 text-action underline" to={scopeLink(issue.account_id ? `/team?tab=quotas&accountId=${issue.account_id}&fromPlanStep=team` : '/team?tab=quotas&fromPlanStep=team')}>
                    {t('capacity.quota.issue.supplier_quota_unknown.open')}<ArrowRight aria-hidden="true" size={13} />
                </Link>}
            </p>
        </li>
    );
};

const ModelLine = ({ item, onEditTarget, t, locale, receivedAt }: {
    item: QuotaUtilization; onEditTarget?: (key: string) => void; t: TFunction; locale: string; receivedAt: number;
}) => {
    const effect = currentEffect(item);
    const width = effect ? Math.min(100, effect.availableHours > 0 ? effect.plannedHours / effect.availableHours * 100 : 100) : 0;
    return (
        <li className="space-y-1 py-3" data-testid="quota-model">
            <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
                <span className="font-medium" title={item.catalog_key}>{quotaModelName(item, t)}</span>
                <span className="flex flex-wrap items-center gap-x-2 text-xs text-content-secondary">
                    <span>
                        {t('capacity.quota.target', { percent: formatDecimal(quotaNumber(item.target_percent), locale, 1) })}
                        {' · '}{t('capacity.quota.fill', { fill: formatDecimal(quotaNumber(item.utilization_percent), locale, 0) })}
                    </span>
                    {onEditTarget && <Button size="sm" variant="ghost" onClick={() => onEditTarget(quotaKey(item))}
                        aria-label={t('capacity.quota.editTarget', { model: quotaModelName(item, t) })}>{t('capacity.quota.edit')}</Button>}
                </span>
            </div>
            {effect ? <>
                <div className="relative h-2 rounded-full bg-surface-subtle" aria-hidden="true">
                    <span className={`absolute inset-y-0 left-0 rounded-full ${effect.overHours > 0 ? 'bg-feedback-danger' : 'bg-action'}`} style={{ width: `${width}%` }} />
                </div>
                <p className={`text-sm tabular-nums ${effect.overHours > 0 ? 'text-feedback-danger-foreground' : ''}`}>
                    {t('capacity.quota.plannedOfAvailable', { planned: hoursText(effect.plannedHours, locale, t), available: hoursText(effect.availableHours, locale, t) })}
                    {effect.overHours > 0 && <>{' · '}{t('teamCapacity.hoursOver', { hours: formatDecimal(effect.overHours, locale, 1) })}</>}
                </p>
                {item.unknown_effort_task_count > 0 && <p className="text-xs text-content-secondary">{t('capacity.quota.unknownEffort', { count: item.unknown_effort_task_count })}</p>}
            </> : <p className="text-sm text-content-secondary">{t('capacity.quota.unknown', { reason: t(`capacity.quota.reason.${item.reason ?? 'unknown'}`, { defaultValue: t('capacity.quota.reason.unknown') }) })}</p>}
            <QuotaReading observation={item.observation} receivedAt={receivedAt} accountId={item.account_id}
                subject={`${item.account_name} · ${quotaModelName(item, t)}`} />
        </li>
    );
};

/**
 * Planned work against what each supplier model allows in this iteration, with the over-commitment, sharing,
 * drift and unknown-quota findings and what to do about each. Reported, not enforced here: planning readiness
 * carries the findings and a schedule commitment refuses an over-commitment on its own.
 */
export const QuotaUtilizationPanel = ({ quota, issues, onEditTarget, receivedAt }: {
    quota: QuotaUtilization[]; issues: SupplierQuotaIssue[];
    /** When planning readiness answered; the readings' ages grow from it. */
    receivedAt: number;
    /** Absent for a reader who may not manage the iteration: the targets are then read-only. */
    onEditTarget?: (key: string) => void;
}) => {
    const { t, i18n } = useTranslation();
    const locale = i18n.resolvedLanguage ?? i18n.language;
    if (quota.length === 0 && issues.length === 0) return null;
    const accounts = [...new Map(quota.map(item => [item.account_id, item.account_name])).entries()];
    const attention = issues.length > 0;
    return (
        <section aria-labelledby="capacity-quota" role="status"
            className={`space-y-3 rounded-md border p-4 ${attention ? 'border-feedback-warning-border bg-feedback-warning-muted' : 'border-border bg-surface-muted'}`}>
            <div className="space-y-1">
                <h3 id="capacity-quota" className="font-semibold">{t('capacity.quota.title')}{attention && <> · {issues.length}</>}</h3>
                <p className="text-sm text-content-secondary">{t('capacity.quota.intro')}</p>
                <p className="text-sm text-content-secondary">{t('quotaAdmin.reading.planScope')}</p>
            </div>
            {accounts.map(([accountId, name]) => {
                const share = accountShare(quota, accountId);
                return <div key={accountId} className="space-y-1">
                <h4 className="text-sm font-semibold text-content-secondary">{name}</h4>
                <p className={`text-sm ${share.warnsPlanned ? 'text-feedback-warning-foreground' : 'text-content-secondary'}`} data-testid="quota-account-share">
                    {t('capacity.quota.accountShare', { share: formatDecimal(share.plannedSharePercent, locale, 1) })}
                    {share.warnsPlanned && <>{' · '}{t('capacity.quota.accountShareWarning', { supplier: name, share: formatDecimal(share.plannedSharePercent, locale, 1), limit: PLANNED_SHARE_WARNING_PERCENT })}</>}
                </p>
                <PlanQuotaWindows id={accountId} name={name} />
                <ul className="divide-y divide-border">
                    {quota.filter(item => item.account_id === accountId).map(item =>
                        <ModelLine key={quotaKey(item)} item={item} onEditTarget={onEditTarget} t={t} locale={locale} receivedAt={receivedAt} />)}
                </ul>
                </div>;
            })}
            {attention && <div className="space-y-1">
                <h4 className="text-sm font-semibold text-feedback-warning-foreground">{t('capacity.quota.issuesTitle')}</h4>
                <ul className="divide-y divide-border">
                    {issues.map((issue, index) => <IssueItem key={`${issue.code}-${issue.account_id}-${issue.catalog_key ?? ''}-${issue.window_key ?? ''}-${index}`}
                        issue={issue} quota={quota} onEditTarget={onEditTarget} receivedAt={receivedAt} />)}
                </ul>
            </div>}
        </section>
    );
};
