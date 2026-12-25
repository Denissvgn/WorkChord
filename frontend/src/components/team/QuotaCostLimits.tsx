import { useMemo, useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { useToast } from '../feedback/toast';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { getApiErrorMessage } from '../../utils/apiError';
import type { SupplierAccount } from '../../types/supplierQuota';
import { QuotaChangeDialog, type QuotaChange } from './QuotaChangeDialog';
import { checkAllocations, formatQuotaAmount, monthWindow, parseAmount, toNumber } from './quotaAdminModel';

type Pending =
    | { kind: 'total'; revision: number; amount: number; change: QuotaChange }
    | { kind: 'allocation'; revision: number; actorId: number; amount: number; change: QuotaChange };

/**
 * An API account's total cost limit and each agent's share of it. The page refuses shares that sum above the
 * total before anything is sent, and every change to a limit is confirmed with the old and new amounts.
 */
export const QuotaCostLimits = ({ account, canEdit, actorId }: { actorId?: number; account: SupplierAccount; canEdit: boolean }) => {
    const { t, i18n } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const limits = account.cost_limits;
    const window = monthWindow(account);
    const [totalDraft, setTotalDraft] = useState('');
    const [drafts, setDrafts] = useState<Record<number, string>>({});
    const [pending, setPending] = useState<Pending | null>(null);

    const money = (value: number | null | undefined) => formatQuotaAmount(value, 'cost', account.currency, i18n.language);
    const total = toNumber(limits?.total);
    const shown = (value: number | null) => money(value) ?? t('quotaAdmin.unknown');

    const rows = useMemo(() => account.actors.map(actor => {
        const saved = limits?.allocations.find(allocation => allocation.actor_id === actor.id);
        return { actor, saved, amount: toNumber(saved?.amount) };
    }), [account.actors, limits?.allocations]);
    const check = checkAllocations(total, rows.map(row => ({ actorId: row.actor.id, amount: row.amount })), drafts);

    // feedback-policy: mutation pending,toast
    const save = useMutation({
        mutationFn: async (next: Pending & { reason: string }) => {
            if (next.kind === 'total') {
                return supplierQuotaService.setMonthLimit(account.id, window?.key ?? 'month', next.amount, next.revision, next.reason || undefined);
            }
            return supplierQuotaService.setAllocation(account.id, next.actorId, next.amount, next.revision, next.reason || undefined);
        },
        onSuccess: (_data, next) => {
            toast.success(t(next.kind === 'total' ? 'quotaAdmin.limits.totalSaved' : 'quotaAdmin.limits.allocationSaved'));
            if (next.kind === 'total') setTotalDraft('');
            else setDrafts(current => Object.fromEntries(Object.entries(current).filter(([key]) => Number(key) !== next.actorId)));
            setPending(null);
            for (const key of [['supplier-accounts'], ['supplier-capacity', account.id], ['supplier-ledger', account.id],
                ['agent-model-catalog'], ['agent-model-bindings'], ['agent-actor-roster'], ['agent-assignments'],
                ['tasks', 'assignee-detail'], ['routing-preview'], ['capacity'],
                ['tasks', 'model-choice'], ['profile-capacity'], ['planning-navigation-summary']]) {
                void queryClient.invalidateQueries({ queryKey: key });
            }
        },
        onError: error => {
            toast.error(getApiErrorMessage(error, t('quotaAdmin.limits.saveFailed')));
            setPending(null);
            void queryClient.invalidateQueries({ queryKey: ['supplier-accounts'] });
        },
    });

    if (!limits) return null;
    const draftTotal = parseAmount(totalDraft);
    // Saved shares already above the new total would be refused by the server; refuse before sending.
    const belowAllocated = draftTotal !== null && draftTotal + 1e-6 < rows.reduce((sum, row) => sum + (row.amount ?? 0), 0);

    const askTotal = () => {
        const amount = parseAmount(totalDraft);
        if (amount === null || amount <= 0) return;
        setPending({
            kind: 'total', revision: account.revision, amount,
            change: {
                subject: t('quotaAdmin.limits.total'), from: total === null ? null : shown(total), to: shown(amount),
                raises: total !== null && amount > total, sensitive: true,
            },
        });
    };
    const askAllocation = (actorId: number, label: string, previous: number | null) => {
        const amount = parseAmount(drafts[actorId] ?? '');
        if (amount === null) return;
        setPending({
            kind: 'allocation', revision: account.revision, actorId, amount,
            change: { subject: label, from: previous === null ? null : shown(previous), to: shown(amount), raises: previous === null || amount > previous, sensitive: true },
        });
    };

    return (
        <section aria-label={t('quotaAdmin.limits.title')} className="space-y-3">
            <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.limits.title')}</h4>
            <dl className="grid gap-2 text-sm sm:grid-cols-2 lg:grid-cols-4">
                {(total !== null
                    ? [['total', money(total)], ['spent', money(toNumber(limits.spent))], ['reserved', money(toNumber(limits.reserved))], ['remaining', money(toNumber(limits.remaining))]]
                    : [['spent', `${toNumber(limits.spent_percent) ?? 0}%`], ['reserved', `${toNumber(limits.reserved_percent) ?? 0}%`], ['allocated', `${toNumber(limits.allocated_percent) ?? 0}%`]]
                ).map(([key, value]) => (
                    <div key={key} className="min-w-0 rounded-md border border-border p-2">
                        <dt className="text-xs text-content-secondary">{t(`quotaAdmin.limits.${key}`)}</dt>
                        <dd className="wrap-break-word font-medium" data-testid={`quota-limit-${key}`}>{value ?? t('quotaAdmin.unknown')}</dd>
                    </div>
                ))}
            </dl>
            {limits.limit_reached && <p role="status" className="text-sm text-feedback-warning-foreground">{t('quotaAdmin.limits.reached')}</p>}
            {canEdit && (
                <div className="flex flex-wrap items-end gap-2">
                    <div className="min-w-40 flex-1">
                        <Input
                            label={t('quotaAdmin.limits.newTotal', { currency: account.currency ?? '' })}
                            inputMode="decimal"
                            value={totalDraft}
                            onChange={event => setTotalDraft(event.target.value)}
                        />
                    </div>
                    <Button type="button" onClick={askTotal} disabled={parseAmount(totalDraft) === null || belowAllocated || save.isPending}>{t('quotaAdmin.limits.setTotal')}</Button>
                </div>
            )}
            {belowAllocated && <p role="alert" className="text-sm text-feedback-danger-foreground">{t('quotaAdmin.limits.totalBelowAllocated')}</p>}
            <h5 className="text-sm font-medium text-content-primary">{t('quotaAdmin.limits.allocations')}</h5>
            {rows.length === 0 ? (
                <p className="text-sm text-content-secondary">{t('quotaAdmin.limits.noAgents')}</p>
            ) : (
                <ul className="space-y-2">
                    {rows.filter(row => actorId === undefined || row.actor.id === actorId).map(({ actor, saved, amount }) => {
                        const draft = drafts[actor.id];
                        const label = actor.display_name || actor.name;
                        const parsed = draft === undefined ? null : parseAmount(draft);
                        return (
                            <li key={actor.id} className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-allocation-${actor.id}`}>
                                <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                                    <span className="wrap-break-word font-medium">{label}</span>
                                    <span className="text-content-secondary">
                                        {saved
                                            ? (amount !== null
                                                ? t('quotaAdmin.limits.allocationLine', { amount: shown(amount), spent: money(toNumber(saved.spent)) ?? `${toNumber(saved.spent_percent)}%` })
                                                : t('quotaAdmin.limits.shareLine', { share: toNumber(saved.share_of_total_percent) ?? 0, spent: toNumber(saved.spent_percent) ?? 0 }))
                                            : t('quotaAdmin.limits.noAllocation')}
                                    </span>
                                </div>
                                {saved?.limit_reached && <p role="status" className="text-feedback-warning-foreground">{t('quotaAdmin.limits.allocationReached')}</p>}
                                {canEdit && (
                                    <div className="flex flex-wrap items-end gap-2">
                                        <div className="min-w-32 flex-1">
                                            <Input
                                                label={t('quotaAdmin.limits.allocationFor', { name: label })}
                                                inputMode="decimal"
                                                value={draft ?? ''}
                                                onChange={event => setDrafts(current => ({ ...current, [actor.id]: event.target.value }))}
                                            />
                                        </div>
                                        <Button
                                            type="button"
                                            variant="secondary"
                                            disabled={parsed === null || !check.ok || save.isPending}
                                            onClick={() => askAllocation(actor.id, label, amount)}
                                        >
                                            {t('quotaAdmin.limits.setAllocation')}
                                        </Button>
                                    </div>
                                )}
                            </li>
                        );
                    })}
                </ul>
            )}
            {total !== null && (
                <p
                    className={check.over > 0 ? 'text-sm text-feedback-danger-foreground' : 'text-sm text-content-secondary'}
                    role={check.over > 0 ? 'alert' : undefined}
                    data-testid="quota-allocation-sum"
                >
                    {check.over > 0
                        ? t('quotaAdmin.limits.sumOver', { allocated: shown(check.allocated), total: shown(total), over: shown(check.over) })
                        : t('quotaAdmin.limits.sum', { allocated: shown(check.allocated), total: shown(total) })}
                </p>
            )}
            <QuotaChangeDialog
                key={pending ? `${pending.kind}:${pending.change.subject}:${pending.amount}` : 'none'}
                change={pending?.change ?? null}
                busy={save.isPending}
                onCancel={() => setPending(null)}
                onConfirm={reason => pending && save.mutate({ ...pending, reason })}
            />
        </section>
    );
};
