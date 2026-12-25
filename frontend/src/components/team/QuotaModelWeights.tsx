import { QuotaReading } from '../capacity/QuotaReading';
import { TeamRecordLink } from './TeamRecordLink';
import { useState } from 'react';
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { getApiErrorMessage } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import type { SupplierAccount, SupplierCapacity } from '../../types/supplierQuota';
import { formatQuotaAmount, parseAmount, quotaModelName, supplierCapacityKey, toNumber } from './quotaAdminModel';

/**
 * The consumption weight of each model on an account: the weight in use with its source and sample count,
 * the measured suggestion, and for an admin the person override that wins until it is cleared.
 */
export const QuotaModelWeights = ({ account, canEdit }: { account: SupplierAccount; canEdit: boolean }) => {
    const { t, i18n } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const [drafts, setDrafts] = useState<Record<string, string>>({});
    const unit = account.quota_unit === 'cost' ? (account.currency ?? '') : '%';

    // feedback-policy: query loading,error,retry,empty
    const capacity = useQuery({
        queryKey: supplierCapacityKey(account),
        queryFn: () => supplierQuotaService.capacity(account.id),
        retry: protectedQueryRetry,
        placeholderData: keepPreviousData,
    });

    // feedback-policy: mutation pending,toast
    const save = useMutation({
        mutationFn: ({ model, weight }: { model: SupplierCapacity; weight: number | null }) => supplierQuotaService.setModelWeight(
            account.id, model.catalog_key as string, weight, model.weight?.revision,
        ),
        onSuccess: (_data, { model }) => {
            toast.success(t('quotaAdmin.weights.saved'));
            setDrafts(current => Object.fromEntries(Object.entries(current).filter(([key]) => key !== model.catalog_key)));
            void queryClient.invalidateQueries({ queryKey: ['supplier-capacity', account.id] });
        },
        onError: error => {
            toast.error(getApiErrorMessage(error, t('quotaAdmin.weights.saveFailed')));
            void queryClient.invalidateQueries({ queryKey: ['supplier-capacity', account.id] });
        },
    });

    if (capacity.isPending) return <QueryLoadingState message={t('quotaAdmin.weights.loading')} />;
    if (capacity.isError) {
        return <QueryErrorState error={capacity.error} message={t('quotaAdmin.weights.loadFailed')} onRetry={() => void capacity.refetch()} headingLevel={3} />;
    }
    const models = capacity.data.models.filter(model => model.catalog_key);
    const amount = (value: number | null) => (value === null ? t('quotaAdmin.unknown') : `${new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 6 }).format(value)} ${unit}${t('quotaAdmin.weights.perHour')}`);

    return (
        <section aria-label={t('quotaAdmin.weights.title')} className="space-y-2">
            <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.weights.title')}</h4>
            {models.length === 0 ? (
                <p className="text-sm text-content-secondary">{t('quotaAdmin.weights.empty')}</p>
            ) : (
                <ul className="space-y-2">
                    {models.map(model => {
                        const key = model.catalog_key as string;
                        const label = quotaModelName({ ...model, catalog_key: key }, t);
                        const weight = model.weight;
                        const inUse = toNumber(weight?.weight_per_hour);
                        const learning = weight?.subscription_learning;
                        const lower = toNumber(learning?.lower_per_hour);
                        const upper = toNumber(learning?.upper_per_hour);
                        const draft = drafts[key];
                        const parsed = draft === undefined ? null : parseAmount(draft);
                        const hours = toNumber(model.available_hours);
                        return (
                            <li key={key} className="space-y-1 rounded-md border border-border p-2 text-sm" data-testid={`quota-weight-${key}`}>
                                <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                                    <TeamRecordLink target={{ tab: 'models', catalogKey: key }}><span title={key}>{label}</span></TeamRecordLink>
                                    <span data-testid={`quota-weight-value-${key}`}>
                                        {inUse === null
                                            ? t('quotaAdmin.weights.learning')
                                            : t('quotaAdmin.weights.inUse', { weight: amount(inUse), source: t(`quotaAdmin.weights.source.${weight?.source ?? 'measured'}`) })}
                                    </span>
                                </div>
                                <p className="text-content-secondary">
                                    {t('quotaAdmin.weights.samples', { count: weight?.sample_count ?? 0, required: weight?.samples_required ?? 3 })}
                                    {toNumber(weight?.suggested_weight_per_hour) !== null && ` · ${t('quotaAdmin.weights.suggested', { weight: amount(toNumber(weight?.suggested_weight_per_hour)) })}`}
                                    {hours !== null && ` · ${t('quotaAdmin.weights.hoursLeft', { hours: new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1 }).format(hours) })}`}
                                    {model.available_units != null && toNumber(model.available_units) !== null && ` · ${t('quotaAdmin.weights.unitsLeft', { units: formatQuotaAmount(toNumber(model.available_units), account.quota_unit, account.currency, i18n.language) })}`}
                                </p>
                                {learning && (
                                    <p className="text-content-secondary">
                                        {t(`quotaAdmin.weights.confidence.${learning.confidence}`)}
                                        {lower !== null && upper !== null && ' ' + t('quotaAdmin.weights.bounds', {
                                            lower: amount(lower), upper: amount(upper),
                                            hours: new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 2 }).format(Number(learning.active_hours)),
                                            flat: learning.censored_count,
                                        })}
                                    </p>
                                )}
                                {!capacity.isPlaceholderData && <QuotaReading observation={model.observation} receivedAt={capacity.dataUpdatedAt}
                                    subject={`${account.name} · ${label}`} compact onQuotas />}
                                {model.status !== 'available' && model.reason && !(learning && model.reason === 'weight_learning') && <p className="text-content-secondary">{t(`quotaAdmin.capacityReason.${model.reason}`, { defaultValue: model.reason })}</p>}
                                {canEdit && (
                                    <div className="flex flex-wrap items-end gap-2">
                                        <div className="min-w-32 flex-1">
                                            <Input
                                                label={t('quotaAdmin.weights.personFor', { model: label })}
                                                inputMode="decimal"
                                                value={draft ?? ''}
                                                onChange={event => setDrafts(current => ({ ...current, [key]: event.target.value }))}
                                            />
                                        </div>
                                        <Button type="button" variant="secondary" disabled={parsed === null || parsed <= 0 || save.isPending} onClick={() => parsed && save.mutate({ model, weight: parsed })}>
                                            {t('quotaAdmin.weights.override')}
                                        </Button>
                                        {weight?.source === 'person' && (
                                            <Button type="button" variant="ghost" disabled={save.isPending} onClick={() => save.mutate({ model, weight: null })}>
                                                {t('quotaAdmin.weights.clear')}
                                            </Button>
                                        )}
                                    </div>
                                )}
                            </li>
                        );
                    })}
                </ul>
            )}
        </section>
    );
};
