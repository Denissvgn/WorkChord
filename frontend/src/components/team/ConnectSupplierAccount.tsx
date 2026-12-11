import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import type { SupplierAccount } from '../../types/supplierQuota';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { TeamRecordLink } from './TeamRecordLink';
import { invalidateSupplierAssignments, supplierAccountLabel } from './quotaAdminModel';

const prefix = 'quotaAdmin.binding';

/** Supplier assignment follows creation of the actor, so this save can be retried on its own. */
export function ConnectSupplierAccount({ actorId, provider }: { actorId: number; provider?: string }) {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const [selected, setSelected] = useState<SupplierAccount | null>(null);
    // feedback-policy: query loading,error,retry,empty
    const accounts = useQuery({
        queryKey: ['supplier-accounts'],
        queryFn: supplierQuotaService.list,
        retry: protectedQueryRetry,
    });
    const current = accounts.data?.find(account => account.actors.some(actor => actor.id === actorId));
    const source = current?.actors.find(actor => actor.id === actorId)?.assignment_source ?? 'unknown';
    const options = (accounts.data ?? []).filter(account => account.state === 'active');
    const matchesProvider = (account: SupplierAccount) => account.provider.toLowerCase() === provider?.toLowerCase();
    options.sort((a, b) => Number(matchesProvider(b)) - Number(matchesProvider(a)));
    // feedback-policy: mutation pending,inline
    const save = useMutation({
        mutationFn: (account: SupplierAccount) => supplierQuotaService.linkActor(account.id, actorId, null, account.revision),
        onSuccess: async () => {
            setSelected(null);
            await invalidateSupplierAssignments(queryClient);
        },
        onError: error => {
            if (getApiErrorStatus(error) === 409) setSelected(null);
            void invalidateSupplierAssignments(queryClient);
        },
    });

    return (
        <section aria-label={t(`${prefix}.account`)} className="space-y-2 border-t border-border pt-3">
            {accounts.isPending ? <QueryLoadingState message={t('quotaAdmin.loading')} />
                : accounts.isError ? <QueryErrorState error={accounts.error} message={t('quotaAdmin.loadFailed')}
                    onRetry={() => void accounts.refetch()} headingLevel={3} />
                    : current ? (
                        <div className="space-y-1 text-sm">
                            <h4 className="font-semibold">{t(`${prefix}.account`)}</h4>
                            <p role="status"><TeamRecordLink target={{ tab: 'quotas', accountId: current.id }}>
                                {current.name}
                            </TeamRecordLink>{' · '}{t(`${prefix}.source.${source}`)}</p>
                            {current.kind === 'api' && !current.cost_limits?.allocations.some(item => item.actor_id === actorId) && (
                                <p className="text-content-secondary">{t('quotaAdmin.limits.noAllocation')}</p>
                            )}
                        </div>
                    ) : options.length === 0 ? (
                        <p className="text-sm text-content-secondary">
                            {t(`${prefix}.noAccounts`)}{' '}
                            <TeamRecordLink target={{ tab: 'quotas' }}>{t(`${prefix}.openQuotas`)}</TeamRecordLink>
                        </p>
                    ) : (
                        <div className="flex flex-wrap items-end gap-2">
                            <div className="min-w-0 flex-1 basis-52">
                                <Select label={t(`${prefix}.account`)} value={selected?.id ?? ''} disabled={save.isPending}
                                    onChange={event => {
                                        setSelected(options.find(account => account.id === Number(event.target.value)) ?? null);
                                        save.reset();
                                    }}>
                                    <option value="">{t(`${prefix}.assignLater`)}</option>
                                    {options.map(account => <option key={account.id} value={account.id}>
                                        {supplierAccountLabel(account)}
                                    </option>)}
                                </Select>
                            </div>
                            <Button type="button" variant="secondary" disabled={!selected || save.isPending}
                                onClick={() => { if (selected) save.mutate(selected); }}>
                                {t(save.isPending ? `${prefix}.saving` : `${prefix}.assign`)}
                            </Button>
                        </div>
                    )}
            {save.isError && !current && <p role="alert" className="text-sm text-feedback-danger-foreground">
                {getApiErrorStatus(save.error) === 409 ? t(`${prefix}.connectConflict`) : getApiErrorMessage(save.error, t(`${prefix}.failed`))}
            </p>}
        </section>
    );
}
