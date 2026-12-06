import { useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { iterationService } from '../../services/iterationService';
import type { QuotaUtilization } from '../../types/quota';
import { getApiErrorMessage } from '../../utils/apiError';
import { formatDecimal } from '../../utils/workNumbers';
import { refreshCapacity } from './capacityMutations';
import { effectAtTarget, PLANNED_SHARE_WARNING_PERCENT, quotaNumber } from './quotaPlanning';

/**
 * The iteration's target for one supplier model, with its effect shown before anything is saved.
 * The effect is the server's own arithmetic on the figures it returned (available hours scale with the target);
 * the saved target then applies to every schedule preview and run.
 */
export const QuotaTargetEditor = ({ iterationId, item, onClose }: {
    iterationId: number; item: QuotaUtilization; onClose: () => void;
}) => {
    const { t, i18n } = useTranslation();
    const client = useQueryClient();
    const locale = i18n.resolvedLanguage ?? i18n.language;
    const stored = quotaNumber(item.target_percent) ?? 100;
    const [draft, setDraft] = useState(String(stored));
    const value = draft.trim() === '' ? null : Number(draft);
    const valid = value !== null && Number.isFinite(value) && value > 0 && value <= 100;
    const effect = valid ? effectAtTarget(item, value) : null;
    const hours = (amount: number) => formatDecimal(amount, locale, 1) ?? '0';
    // feedback-policy: mutation pending,inline
    const save = useMutation({
        mutationFn: (target: number | null) => iterationService.setModelTarget(iterationId, item.catalog_key, {
            target_utilization_percent: target,
            account_id: item.account_id,
            ...(item.target_revision ? { expected_revision: item.target_revision } : {}),
        }),
        onSuccess: async () => {
            await refreshCapacity(client);
            onClose();
        },
    });
    const submit = (event: FormEvent) => {
        event.preventDefault();
        if (valid) save.mutate(value);
    };
    const unchanged = valid && value === stored && item.target_source === 'iteration';
    return (
        <form onSubmit={submit} className="space-y-3 rounded-md border border-border bg-surface-muted p-3"
            aria-label={t('capacity.quota.editTitle', { model: item.catalog_key })}>
            <div className="flex flex-wrap items-end gap-3">
                <div className="w-32">
                    <Input label={t('capacity.quota.targetLabel')} type="number" inputMode="decimal" min={1} max={100} step="any"
                        value={draft} onChange={event => setDraft(event.target.value)}
                        error={draft !== '' && !valid ? t('capacity.quota.targetInvalid') : undefined}
                        aria-describedby={`quota-target-help-${item.account_id}-${item.catalog_entry_id}`} />
                </div>
                <p id={`quota-target-help-${item.account_id}-${item.catalog_entry_id}`} className="min-w-0 flex-1 text-xs text-content-secondary">
                    {t('capacity.quota.targetHelp', { model: item.catalog_key, supplier: item.account_name, fill: formatDecimal(quotaNumber(item.utilization_percent), locale, 0) })}
                </p>
            </div>
            <div role="status" className="space-y-1 text-sm" data-testid="quota-target-preview">
                {effect ? <>
                    <p>{t('capacity.quota.previewAvailable', {
                        target: formatDecimal(value, locale, 1), available: hours(effect.availableHours), capacity: hours(effect.capacityHours) })}</p>
                    {effect.overHours > 0
                        ? <p className="text-feedback-danger-foreground">{t('capacity.quota.previewOver', { planned: hours(effect.plannedHours), over: hours(effect.overHours) })}</p>
                        : <p className="text-feedback-success-foreground">{t('capacity.quota.previewFits', { planned: hours(effect.plannedHours), free: hours(effect.availableHours - effect.plannedHours) })}</p>}
                    {effect.warnsShare && effect.plannedShareOfProjected !== null
                        && <p className="text-feedback-warning-foreground">{t('capacity.quota.previewShareWarning', {
                            share: hours(effect.plannedShareOfProjected), limit: PLANNED_SHARE_WARNING_PERCENT })}</p>}
                    <p className="text-xs text-content-secondary">{t('capacity.quota.previewNote')}</p>
                </> : <p className="text-content-secondary">{valid ? t('capacity.quota.previewUnknown') : t('capacity.quota.previewInvalid')}</p>}
            </div>
            {save.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(save.error, t('capacity.quota.saveFailed'))}</p>}
            <div className="flex flex-wrap gap-2">
                <Button type="submit" disabled={!valid || unchanged || save.isPending} isLoading={save.isPending}>{t('capacity.quota.save')}</Button>
                {item.target_source === 'iteration' && <Button variant="secondary" disabled={save.isPending} onClick={() => save.mutate(null)}>{t('capacity.quota.useDefault')}</Button>}
                <Button variant="ghost" disabled={save.isPending} onClick={onClose}>{t('actions.cancel')}</Button>
            </div>
        </form>
    );
};
