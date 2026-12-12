import { quotaModelName } from './quotaAdminModel';
import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Textarea } from '../common/Textarea';
import { Modal } from '../common/Modal';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { AgentQuotaCoverage, AgentQuotaSource, SupplierAccount } from '../../types/supplierQuota';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { useAdminView } from '../../hooks/useAdminView';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { AgentQuotaSourceFields } from './AgentQuotaSourceFields';
import { agentQuotaCoverageKey, hasApprovedQuota, quotaModeKey } from './quotaCoverageModel';

function RepairQuota({ entry, accounts, reviewExpired, reload, onClose }: {
    entry: AgentQuotaCoverage;
    accounts: SupplierAccount[];
    reviewExpired: boolean;
    reload: () => void;
    onClose: () => void;
}) {
    const { t } = useTranslation();
    const client = useQueryClient();
    const [value, setValue] = useState<AgentQuotaSource>({ account_id: entry.account_id, free_local: entry.free_local });
    const [reason, setReason] = useState('');
    const changed = value.account_id !== entry.account_id || value.free_local !== entry.free_local;
    // feedback-policy: mutation pending,inline
    const repair = useMutation({
        mutationFn: () => supplierQuotaService.repairCoverage(entry.actor_id, { ...value, reason: reason.trim(), expected_revision: entry.revision }),
        onSuccess: () => {
            void Promise.all([
                client.invalidateQueries({ queryKey: ['supplier-accounts'] }),
                client.invalidateQueries({ queryKey: ['supplier-capacity'] }),
                client.invalidateQueries({ queryKey: ['agent-actor-roster'] }),
                client.invalidateQueries({ queryKey: ['planning-navigation-summary'] }),
                client.invalidateQueries({ queryKey: ['tasks', 'needs-model'] }),
                client.invalidateQueries({ queryKey: ['tasks', 'model-choice'] }),
            ]);
            onClose();
        },
    });
    const conflict = [409, 412].includes(getApiErrorStatus(repair.error) ?? 0);
    return <Modal open onClose={onClose} closeDisabled={repair.isPending} closeLabel={t('actions.close')}
        title={t('operatingTeams.repairNamed', { name: entry.name, id: entry.actor_id })}>
        <form className="space-y-3" onSubmit={event => {
            event.preventDefault();
            if (changed && !conflict && !reviewExpired && reason.trim() && hasApprovedQuota(value, accounts)) repair.mutate();
        }}>
            <AgentQuotaSourceFields accounts={accounts} value={value} onChange={setValue} disabled={repair.isPending} />
            <Textarea label={t('operatingTeams.auditReason')} maxLength={2000} value={reason} onChange={event => setReason(event.target.value)} required disabled={repair.isPending} />
            {repair.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(repair.error, t('operatingTeams.repairFailed'))}</p>}
            {reviewExpired && <p role="alert" className="text-sm text-feedback-danger-foreground">{t('operatingTeams.quotaReviewExpired')}</p>}
            {(conflict || reviewExpired) && <Button type="button" variant="secondary" onClick={reload}>{t('operatingTeams.refreshQuota')}</Button>}
            <div className="flex justify-end gap-2">
                <Button type="button" variant="secondary" onClick={onClose} disabled={repair.isPending}>{t('actions.cancel')}</Button>
                <Button type="submit" isLoading={repair.isPending} disabled={!changed || !reason.trim() || conflict || reviewExpired || !hasApprovedQuota(value, accounts)}>{t('actions.save')}</Button>
            </div>
        </form>
    </Modal>;
}

export function AgentQuotaCoveragePanel({ actorId, accounts = [], canEdit = false }: {
    actorId?: number;
    accounts?: SupplierAccount[];
    canEdit?: boolean;
}) {
    const { t } = useTranslation();
    const { on, agentReadOnly } = useAdminView();
    const { readOnly } = useReadOnly();
    const canRead = on && !agentReadOnly;
    const mayRepair = canRead && canEdit && !readOnly;
    const [reviewed, setReviewed] = useState<AgentQuotaCoverage>();
    if (!mayRepair && reviewed) setReviewed(undefined);
    // feedback-policy: query loading,error,retry,empty
    const coverage = useQuery({ queryKey: agentQuotaCoverageKey, queryFn: supplierQuotaService.coverage, retry: protectedQueryRetry, enabled: canRead });
    if (!canRead) return null;
    const entries = coverage.isSuccess ? coverage.data.filter(entry => actorId === undefined || actorId === entry.actor_id) : [];
    const current = entries.find(entry => entry.actor_id === reviewed?.actor_id);
    return <section className="space-y-3">
        <h3 className="text-sm font-semibold">{t('operatingTeams.quotaCoverage')}</h3>
        {coverage.isPending && <QueryLoadingState />}
        {coverage.isError && <QueryErrorState error={coverage.error} fallback={t('operatingTeams.coverageFailed')} onRetry={() => void coverage.refetch()} />}
        {coverage.isSuccess && entries.length === 0 && <p className="text-sm text-content-secondary">{t('operatingTeams.noCoverage')}</p>}
        <ul className="divide-y divide-border">
            {entries.map(entry => <li key={entry.actor_id} className="space-y-1 py-2 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="font-medium">{entry.name} · #{entry.actor_id} · {t(quotaModeKey(entry.mode))}</div>
                    {mayRepair && <Button type="button" size="sm" variant="secondary" onClick={() => setReviewed(entry)}>{t('operatingTeams.repairQuota')}</Button>}
                </div>
                {entry.reason && <p className="text-feedback-warning-foreground">{t(`operatingTeams.quotaReasons.${entry.reason}`, { defaultValue: entry.reason })}</p>}
                {entry.account_id != null && <p>{t('operatingTeams.linkedAccount', { name: accounts.find(account => account.id === entry.account_id)?.name ?? `#${entry.account_id}` })}</p>}
                {(entry.free_local || entry.local_runs > 0) && <p>{t('operatingTeams.localUsage', { count: entry.local_runs, seconds: entry.local_seconds })}</p>}
                <ul className="list-disc space-y-0.5 pl-5 text-content-secondary">
                    {entry.bindings.map(binding => <li key={binding.binding_id}><span title={binding.catalog_key}>{quotaModelName(binding, t)}</span> · {t(quotaModeKey(binding.mode))}
                        {binding.reason && ` · ${t(`operatingTeams.quotaReasons.${binding.reason}`, { defaultValue: binding.reason })}`}
                    </li>)}
                </ul>
            </li>)}
        </ul>
        {reviewed && mayRepair && <RepairQuota key={reviewed.actor_id} entry={reviewed} accounts={accounts}
            reviewExpired={reviewed.revision !== current?.revision} onClose={() => setReviewed(undefined)} reload={() => {
            setReviewed(undefined);
            void coverage.refetch();
        }} />}
    </section>;
}
