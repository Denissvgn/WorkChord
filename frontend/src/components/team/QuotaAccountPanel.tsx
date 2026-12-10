import { useState, type FormEvent } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { Pill } from '../ui/Pill';
import { useToast } from '../feedback/toast';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { getApiErrorMessage } from '../../utils/apiError';
import { formatDateTime } from '../../utils/formatDate';
import type { SupplierAccount, SupplierWindow } from '../../types/supplierQuota';
import { TeamRecordLink } from './TeamRecordLink';
import { QuotaCostLimits } from './QuotaCostLimits';
import { QuotaLedger } from './QuotaLedger';
import { QuotaModelWeights } from './QuotaModelWeights';
import { ageParts, formatQuotaAmount, parseAmount, sessionLimited, toNumber } from './quotaAdminModel';

type Dialog = 'rename' | 'merge' | 'observe' | null;

const WindowRow = ({ account, item }: { account: SupplierAccount; item: SupplierWindow }) => {
    const { t, i18n } = useTranslation();
    const state = item.state;
    const money = (value: number | null) => formatQuotaAmount(value, account.quota_unit, account.currency, i18n.language);
    if (!state) {
        return (
            <li className="rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
                <span className="font-medium">{item.key}</span>
                <span className="text-content-secondary"> · {t('quotaAdmin.window.notMeasured')}</span>
            </li>
        );
    }
    const usedPercent = toNumber(state.used_percent) ?? 0;
    const used = toNumber(state.used);
    const remaining = toNumber(state.remaining);
    const age = state.age_seconds == null ? null : ageParts(state.age_seconds);
    return (
        <li className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-window-${item.key}`}>
            <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <span className="font-medium">{item.key}</span>
                {state.stale && <Pill tone="yellow">{t('quotaAdmin.window.stale')}</Pill>}
                {state.reset_pending && <Pill tone="gray">{t('quotaAdmin.window.resetPending')}</Pill>}
                <Pill tone="gray">{t(`quotaAdmin.window.source.${state.source}`)}</Pill>
            </div>
            <div
                role="progressbar"
                aria-label={t('quotaAdmin.window.usedBar', { window: item.key })}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.min(100, Math.round(usedPercent))}
                className="h-2 overflow-hidden rounded-full bg-surface-muted"
            >
                <div className="h-full bg-action" style={{ width: `${Math.min(100, usedPercent)}%` }} />
            </div>
            <p data-testid={`quota-window-remaining-${item.key}`}>
                {used !== null && remaining !== null
                    ? t('quotaAdmin.window.usedRemainingAmount', { used: money(used), remaining: money(remaining) })
                    : t('quotaAdmin.window.usedRemainingPercent', { used: Math.round(usedPercent * 10) / 10, remaining: Math.round((toNumber(state.remaining_percent) ?? 0) * 10) / 10 })}
            </p>
            <p className="text-content-secondary">
                {t('quotaAdmin.window.resets', { at: formatDateTime(state.resets_at, i18n.language) })}
                {' · '}
                <span data-testid={`quota-window-age-${item.key}`}>
                    {age ? t('quotaAdmin.window.observed', { age: t(`quotaAdmin.age.${age.unit}`, { count: age.count }) }) : t('quotaAdmin.window.neverObserved')}
                </span>
            </p>
        </li>
    );
};

/** One supplier account: its windows, holds, agents, limits, model weights and ledger, with the admin commands when the person may use them. */
export const QuotaAccountPanel = ({
    account, others, canEdit, now, actorId,
}: {
    actorId?: number;
    account: SupplierAccount;
    /** The other active accounts, the sources a merge can take agents from. */
    others: SupplierAccount[];
    canEdit: boolean;
    now: number;
}) => {
    const { t, i18n } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const [dialog, setDialog] = useState<Dialog>(null);
    const [name, setName] = useState(account.name);
    const [source, setSource] = useState('');
    const [windowKey, setWindowKey] = useState(account.windows[0]?.key ?? '');
    const [mode, setMode] = useState<'used' | 'remaining'>('used');
    const [amount, setAmount] = useState('');
    const [reason, setReason] = useState('');
    const [resetsAt, setResetsAt] = useState('');
    const close = () => { setDialog(null); setReason(''); setAmount(''); setResetsAt(''); };
    const refresh = () => queryClient.invalidateQueries({ queryKey: ['supplier-accounts'] });
    // A refused write may have used a stale revision, so every failure reads the accounts again.
    const failed = (fallback: string) => (error: unknown) => {
        toast.error(getApiErrorMessage(error, fallback));
        void refresh();
    };

    const needsReset = account.kind === 'subscription' && !account.windows.find(item => item.key === windowKey)?.state;
    const resetValid = !needsReset || (resetsAt !== '' && !Number.isNaN(Date.parse(resetsAt)));
    // feedback-policy: mutation pending,toast
    const rename = useMutation({
        mutationFn: () => supplierQuotaService.rename(account.id, account.revision, name.trim()),
        onSuccess: () => { toast.success(t('quotaAdmin.account.renamed')); close(); void refresh(); },
        onError: failed(t('quotaAdmin.account.renameFailed')),
    });
    // feedback-policy: mutation pending,toast
    const merge = useMutation({
        mutationFn: () => supplierQuotaService.merge(account.id, Number(source), account.revision, reason.trim() || undefined),
        onSuccess: () => { toast.success(t('quotaAdmin.account.merged')); close(); void refresh(); },
        onError: failed(t('quotaAdmin.account.mergeFailed')),
    });
    // feedback-policy: mutation pending,toast
    const observe = useMutation({
        mutationFn: () => supplierQuotaService.observe(account.id, {
            window_key: windowKey, [mode]: parseAmount(amount) as number, ...(needsReset ? { resets_at: new Date(resetsAt).toISOString() } : {}), ...(reason.trim() ? { reason: reason.trim() } : {}),
        }),
        onSuccess: () => { toast.success(t('quotaAdmin.observation.saved')); close(); void refresh(); },
        onError: failed(t('quotaAdmin.observation.failed')),
    });

    const submit = (event: FormEvent, run: () => void, ready: boolean) => {
        event.preventDefault();
        if (ready) run();
    };
    const limited = account.actors.filter(actor => sessionLimited(actor.session_limited_until, now));
    const observationUnit = account.quota_unit === 'cost' ? (account.currency ?? '') : '%';
    const flagged = Object.entries(account.flagged_runs ?? {}).filter(([, count]) => count > 0);
    const busy = rename.isPending || merge.isPending || observe.isPending;

    return (
        <article className="card space-y-3 p-3" data-testid={`quota-account-${account.id}`} aria-labelledby={`quota-account-title-${account.id}`}>
            <header className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0">
                    <h3 id={`quota-account-title-${account.id}`} className="wrap-break-word text-base font-semibold text-content-primary">{account.name}</h3>
                    <p className="wrap-break-word text-xs text-content-secondary">
                        {[account.key, t(`quotaAdmin.kind.${account.kind}`), account.provider, account.created_by === 'auto' ? t('quotaAdmin.account.autoCreated') : null].filter(Boolean).join(' · ')}
                    </p>
                </div>
                <div className="flex flex-wrap gap-1">
                    {account.state === 'disabled' && <Pill tone="gray">{t('quotaAdmin.account.disabled')}</Pill>}
                    {account.windows.some(item => item.state?.stale) && <Pill tone="yellow">{t('quotaAdmin.window.stale')}</Pill>}
                    {limited.length > 0 && <Pill tone="yellow">{t('quotaAdmin.account.sessionLimited', { count: limited.length })}</Pill>}
                    {account.dispatch_holds.length > 0 && <Pill tone="red">{t('quotaAdmin.account.onHold')}</Pill>}
                </div>
            </header>

            {account.dispatch_holds.map(hold => (
                <p key={hold.id} role="status" className="rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-2 text-sm text-feedback-warning-foreground" data-testid="quota-hold-banner">
                    {t('quotaAdmin.account.holdBanner', { window: hold.window_key, at: formatDateTime(hold.resets_at, i18n.language) })}
                </p>
            ))}

            {canEdit && (
                <div className="flex flex-wrap gap-2">
                    <Button type="button" variant="secondary" onClick={() => { setName(account.name); setDialog('rename'); }}>{t('quotaAdmin.account.rename')}</Button>
                    {others.length > 0 && <Button type="button" variant="secondary" onClick={() => { setSource(String(others[0].id)); setDialog('merge'); }}>{t('quotaAdmin.account.merge')}</Button>}
                    {account.windows.length > 0 && <Button type="button" variant="secondary" onClick={() => { setWindowKey(account.windows[0].key); setDialog('observe'); }}>{t('quotaAdmin.observation.open')}</Button>}
                </div>
            )}

            <section aria-label={t('quotaAdmin.window.title')} className="space-y-2">
                <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.window.title')}</h4>
                {account.windows.length === 0 ? (
                    <p className="text-sm text-content-secondary">{t('quotaAdmin.window.none')}</p>
                ) : (
                    <ul className="space-y-2">{account.windows.map(item => <WindowRow key={item.key} account={account} item={item} />)}</ul>
                )}
            </section>

            <section aria-label={t('quotaAdmin.agents.title')} className="space-y-1">
                <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.agents.title')}</h4>
                {account.actors.length === 0 ? <p className="text-sm text-content-secondary">{t('quotaAdmin.agents.none')}</p> : (
                    <ul className="space-y-1 text-sm">
                        {account.actors.map(actor => (
                            <li key={actor.id} className="flex flex-wrap items-center gap-x-2">
                                <TeamRecordLink target={{ tab: 'members', actorId: actor.id }}>{actor.display_name || actor.name}</TeamRecordLink>
                                {!actor.enabled && <Pill tone="gray">{t('quotaAdmin.account.disabled')}</Pill>}
                                {sessionLimited(actor.session_limited_until, now) && (
                                    <Pill tone="yellow">{t('quotaAdmin.agents.sessionLimitedUntil', { at: formatDateTime(actor.session_limited_until, i18n.language) })}</Pill>
                                )}
                            </li>
                        ))}
                    </ul>
                )}
                {flagged.length > 0 && <p className="text-sm text-content-secondary">{flagged.map(([flag, count]) => t('quotaAdmin.agents.flagged', { count, flag: t(`quotaAdmin.flag.${flag}`, { defaultValue: flag }) })).join(' · ')}</p>}
            </section>

            {account.kind === 'api' && <QuotaCostLimits actorId={actorId} account={account} canEdit={canEdit} />}
            <QuotaModelWeights account={account} canEdit={canEdit} />
            {canEdit && <QuotaLedger account={account} />}

            <Modal open={dialog === 'rename'} title={t('quotaAdmin.account.rename')} onClose={close} closeLabel={t('actions.close')}>
                <form className="space-y-3" onSubmit={event => submit(event, () => rename.mutate(), name.trim().length > 0 && name.trim() !== account.name)}>
                    <Input label={t('quotaAdmin.account.name')} value={name} onChange={event => setName(event.target.value)} required disabled={busy} />
                    <div className="flex flex-wrap justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={close}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={busy || !name.trim() || name.trim() === account.name}>{t('quotaAdmin.account.saveName')}</Button>
                    </div>
                </form>
            </Modal>
            <Modal open={dialog === 'merge'} title={t('quotaAdmin.account.merge')} onClose={close} closeLabel={t('actions.close')}>
                <form className="space-y-3" onSubmit={event => submit(event, () => merge.mutate(), Boolean(source))}>
                    <p className="text-sm text-content-secondary">{t('quotaAdmin.account.mergeHelp', { name: account.name })}</p>
                    <Select label={t('quotaAdmin.account.mergeSource')} value={source} onChange={event => setSource(event.target.value)} disabled={busy}>
                        {others.map(other => <option key={other.id} value={other.id}>{other.name}</option>)}
                    </Select>
                    <Input label={t('quotaAdmin.change.reason')} value={reason} onChange={event => setReason(event.target.value)} disabled={busy} />
                    <div className="flex flex-wrap justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={close}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={busy || !source}>{t('quotaAdmin.account.mergeConfirm')}</Button>
                    </div>
                </form>
            </Modal>
            <Modal open={dialog === 'observe'} title={t('quotaAdmin.observation.title')} onClose={close} closeLabel={t('actions.close')}>
                <form className="space-y-3" onSubmit={event => submit(event, () => observe.mutate(), parseAmount(amount) !== null && resetValid)}>
                    <p className="text-sm text-content-secondary">{t('quotaAdmin.observation.help')}</p>
                    <Select label={t('quotaAdmin.observation.window')} value={windowKey} onChange={event => setWindowKey(event.target.value)} disabled={busy}>
                        {account.windows.map(item => <option key={item.key} value={item.key}>{item.key}</option>)}
                    </Select>
                    <Select label={t('quotaAdmin.observation.mode')} value={mode} onChange={event => setMode(event.target.value as 'used' | 'remaining')} disabled={busy}>
                        <option value="used">{t('quotaAdmin.observation.used')}</option>
                        <option value="remaining">{t('quotaAdmin.observation.remaining')}</option>
                    </Select>
                    <Input
                        label={t('quotaAdmin.observation.amount', { unit: observationUnit })}
                        inputMode="decimal"
                        value={amount}
                        onChange={event => setAmount(event.target.value)}
                        required
                        disabled={busy}
                    />
                    {needsReset && (
                        <Input
                            type="datetime-local"
                            label={t('quotaAdmin.observation.resetsAt')}
                            value={resetsAt}
                            onChange={event => setResetsAt(event.target.value)}
                            required
                            disabled={busy}
                        />
                    )}
                    <Input label={t('quotaAdmin.change.reason')} value={reason} onChange={event => setReason(event.target.value)} disabled={busy} />
                    <div className="flex flex-wrap justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={close}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={busy || parseAmount(amount) === null || !resetValid}>{t('quotaAdmin.observation.save')}</Button>
                    </div>
                </form>
            </Modal>
        </article>
    );
};
