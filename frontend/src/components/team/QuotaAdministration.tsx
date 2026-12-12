import { useState, type FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';
import { InlineEmptyState } from '../ui';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import type { SupplierAccountKind } from '../../types/supplierQuota';
import { AgentQuotaCoveragePanel } from './AgentQuotaCoveragePanel';
import { QuotaAccountPanel } from './QuotaAccountPanel';
import { TeamRecordLink } from './TeamRecordLink';
import { QUOTA_POLL_MS, parseAmount } from './quotaAdminModel';

interface CreateForm {
    name: string;
    provider: string;
    kind: SupplierAccountKind;
    harness: string;
    currency: string;
    monthLimit: string;
}

const EMPTY_FORM: CreateForm = { name: '', provider: '', kind: 'api', harness: '', currency: 'USD', monthLimit: '' };

const formReady = (form: CreateForm) => {
    if (!form.name.trim() || !/^[a-z0-9][a-z0-9._-]*$/.test(form.provider.trim())) return false;
    if (form.kind === 'api') return /^[A-Z]{3}$/.test(form.currency.trim()) && (parseAmount(form.monthLimit) ?? 0) > 0;
    return /^[a-z0-9][a-z0-9._-]{0,39}$/.test(form.harness.trim());
};

/**
 * The Quotas section of Team: every supplier account with what is left of each window and how old that
 * reading is, the limits and agent shares of API accounts, the weight of each model, and the ledger. Everyone
 * the server lets read quota sees the state; only a person with admin authority gets the editing controls.
 * The list is read again every 30 seconds while the page is visible, so a usage report shows without a reload.
 */
export const QuotaAdministration = ({ accountId, actorId }: { accountId?: number; actorId?: number }) => {
    const { t } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const { hasAdminAccess } = useAdminAccess();
    const agentReadOnly = useAgentAdminSession() !== null;
    const canEdit = hasAdminAccess && !agentReadOnly;
    const [creating, setCreating] = useState(false);
    const [form, setForm] = useState<CreateForm>(EMPTY_FORM);
    const [showDisabled, setShowDisabled] = useState(false);

    // feedback-policy: query loading,error,retry,empty
    const accounts = useQuery({
        queryKey: ['supplier-accounts'],
        queryFn: supplierQuotaService.list,
        retry: protectedQueryRetry,
        refetchInterval: QUOTA_POLL_MS,
        refetchIntervalInBackground: false,
    });

    // feedback-policy: mutation pending,toast
    const create = useMutation({
        mutationFn: () => supplierQuotaService.create({
            name: form.name.trim(),
            provider: form.provider.trim(),
            kind: form.kind,
            ...(form.kind === 'api'
                ? { currency: form.currency.trim(), month_limit: parseAmount(form.monthLimit) as number }
                : { harness: form.harness.trim() }),
        }),
        onSuccess: () => {
            toast.success(t('quotaAdmin.create.saved'));
            setCreating(false);
            setForm(EMPTY_FORM);
            void queryClient.invalidateQueries({ queryKey: ['supplier-accounts'] });
        },
        onError: error => toast.error(getApiErrorMessage(error, t('quotaAdmin.create.failed'))),
    });

    const status = accounts.isError ? getApiErrorStatus(accounts.error) : undefined;
    if (status === 401 || status === 403) return <AdminLockedSurface surface="quotas" returnFocusTo="team-tab-quotas" unlockVariant="primary" />;
    if (accounts.isPending) return <QueryLoadingState message={t('quotaAdmin.loading')} />;
    if (accounts.isError) {
        return <QueryErrorState error={accounts.error} message={t('quotaAdmin.loadFailed')} onRetry={() => void accounts.refetch()} headingLevel={3} />;
    }

    const all = accounts.data;
    const targeted = accountId !== undefined || actorId !== undefined;
    const visible = all.filter(account => targeted
        ? (accountId === undefined || account.id === accountId) && (actorId === undefined || account.actors.some(actor => actor.id === actorId))
        : showDisabled || account.state === 'active');
    if (targeted && !visible.length && !(hasAdminAccess && actorId !== undefined && accountId === undefined)) return <div className="space-y-2 text-sm">
        <p role="status">{t('teamPage.quotaUnavailable')}</p>
        <TeamRecordLink target={{ tab: 'quotas' }}>{t('quotaAdmin.binding.openQuotas')}</TeamRecordLink>
    </div>;
    const hiddenCount = all.length - all.filter(account => account.state === 'active').length;
    const set = (patch: Partial<CreateForm>) => setForm(current => ({ ...current, ...patch }));
    const submit = (event: FormEvent) => {
        event.preventDefault();
        if (formReady(form) && !create.isPending) create.mutate();
    };

    return (
        <div className="space-y-3" data-testid="quota-administration">
            <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="min-w-0 basis-full text-sm text-content-secondary sm:flex-1 sm:basis-0">{t(canEdit ? 'quotaAdmin.purposeAdmin' : 'quotaAdmin.purposeReader')}</p>
                {canEdit && <Button type="button" onClick={() => setCreating(true)}>{t('quotaAdmin.create.open')}</Button>}
            </div>
            {hasAdminAccess && (accountId === undefined || actorId !== undefined) && <AgentQuotaCoveragePanel actorId={actorId} accounts={all} canEdit={canEdit} />}
            {!canEdit && <AdminLockedSurface surface="quotas" compact returnFocusTo="team-tab-quotas" extra={<p>{t('quotaAdmin.readOnly')}</p>} />}
            {!targeted && hiddenCount > 0 && (
                <Button type="button" variant="ghost" aria-pressed={showDisabled} onClick={() => setShowDisabled(value => !value)}>
                    {t(showDisabled ? 'quotaAdmin.hideDisabled' : 'quotaAdmin.showDisabled', { count: hiddenCount })}
                </Button>
            )}
            {visible.length === 0 ? (
                <InlineEmptyState title={t('quotaAdmin.empty.title')} description={t(canEdit ? 'quotaAdmin.empty.admin' : 'quotaAdmin.empty.reader')} />
            ) : (
                <div className="space-y-3">
                    {visible.map(account => (
                        <QuotaAccountPanel
                            key={`${account.id}-${actorId ?? 'all'}`}
                            actorId={actorId}
                            account={account}
                            accounts={all}
                            canEdit={canEdit}
                            now={accounts.dataUpdatedAt}
                        />
                    ))}
                </div>
            )}
            <Modal open={creating} title={t('quotaAdmin.create.title')} onClose={() => setCreating(false)} closeLabel={t('actions.close')}>
                <form className="space-y-3" onSubmit={submit}>
                    <Input label={t('quotaAdmin.create.name')} value={form.name} onChange={event => set({ name: event.target.value })} required disabled={create.isPending} />
                    <Input label={t('quotaAdmin.create.provider')} value={form.provider} onChange={event => set({ provider: event.target.value })} required disabled={create.isPending} />
                    <Select label={t('quotaAdmin.create.kind')} value={form.kind} onChange={event => set({ kind: event.target.value as SupplierAccountKind })} disabled={create.isPending}>
                        <option value="api">{t('quotaAdmin.kind.api')}</option>
                        <option value="subscription">{t('quotaAdmin.kind.subscription')}</option>
                    </Select>
                    {form.kind === 'api' ? (
                        <>
                            <Input label={t('quotaAdmin.create.currency')} value={form.currency} onChange={event => set({ currency: event.target.value.toUpperCase() })} required disabled={create.isPending} />
                            <Input label={t('quotaAdmin.create.monthLimit')} inputMode="decimal" value={form.monthLimit} onChange={event => set({ monthLimit: event.target.value })} required disabled={create.isPending} />
                        </>
                    ) : (
                        <Input label={t('quotaAdmin.create.harness')} value={form.harness} onChange={event => set({ harness: event.target.value })} required disabled={create.isPending} />
                    )}
                    <div className="flex flex-wrap justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={() => setCreating(false)}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={!formReady(form) || create.isPending}>{t('quotaAdmin.create.save')}</Button>
                    </div>
                </form>
            </Modal>
        </div>
    );
};
