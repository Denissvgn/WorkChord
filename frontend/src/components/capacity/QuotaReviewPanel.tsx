import { useEffect, useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { planningNavigationSummaryKey } from '../../features/planningMasters/usePlanningNavigationSummary';
import { iterationService } from '../../services/iterationService';
import type { QuotaReview } from '../../types/iteration';
import type { Task } from '../../types/task';
import { formatDateTime } from '../../utils/formatDate';
import { getApiErrorMessage } from '../../utils/apiError';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';

export const QuotaReviewPanel = ({ review, tasks, iterationId, canDecide }: {
    review: QuotaReview; tasks: Task[]; iterationId: number; canDecide: boolean;
}) => {
    const { t, i18n } = useTranslation();
    const client = useQueryClient();
    const [selected, setSelected] = useState('');
    const [reason, setReason] = useState('');
    const allowed = review.allowed_task_id;
    const expiry = Date.parse(review.expires_at);
    const [expired, setExpired] = useState(() => !(expiry > Date.now()));
    useEffect(() => {
        const timer = window.setTimeout(() => {
            setExpired(true);
            void client.invalidateQueries({ queryKey: planningNavigationSummaryKey(iterationId) });
        }, Math.max(0, expiry - Date.now()));
        return () => window.clearTimeout(timer);
    }, [client, expiry, iterationId]);
    const choices = tasks.filter(task => task.iteration_id === iterationId && !review.at_risk_task_ids.includes(task.id)
        && !task.blocked_reason && !task.claimed_by && !task.agent_working && !task.effective_is_deferred
        && (task.status === 'planned' && task.agent_readiness.start_ready || task.status === 'active' && task.retained_work));
    const task = choices.find(item => item.id === Number(selected));
    // feedback-policy: mutation pending,inline - lock during submission and refetch after a stale decision.
    const save = useMutation({
        mutationFn: iterationService.reviewQuota,
        onSettled: () => client.invalidateQueries({ queryKey: planningNavigationSummaryKey(iterationId) }),
    });
    if (expired) return <p role="status">{t('quotaReview.expired')}</p>;
    return (
        <section className="space-y-2 rounded-md border border-border p-3 text-sm">
            <h4 className="font-semibold">{t('quotaReview.title')}</h4>
            <p>{t('quotaReview.hint', { at: formatDateTime(review.observed_at, i18n.language) })}</p>
            {allowed && <p role="status">{t('quotaReview.allowed', { id: allowed, until: formatDateTime(review.expires_at, i18n.language) })}</p>}
            {canDecide && <form className="flex flex-wrap items-end gap-3" onSubmit={event => {
                event.preventDefault();
                const id = allowed ?? task?.id;
                const version = review.allowed_task_version ?? task?.version;
                if (!id || !version || !reason.trim() || save.isPending || expired) return;
                save.mutate({ iterationId, data: { digest: review.digest, task_id: id, task_version: version,
                    decision: allowed ? 'hold' : 'allow', reason: reason.trim() } });
            }}>
                {!allowed && <Select label={t('quotaReview.task')} value={selected} disabled={save.isPending}
                    onChange={event => setSelected(event.target.value)} required>
                    <option value="">{t('quotaReview.choose')}</option>
                    {choices.map(item => <option key={item.id} value={item.id}>#{item.id} · {item.title}</option>)}
                </Select>}
                <Input label={t('quotaReview.reason')} value={reason} onChange={event => setReason(event.target.value)}
                    required maxLength={1000} disabled={save.isPending} />
                <Button type="submit" variant="secondary" disabled={!reason.trim() || (!allowed && !task)} isLoading={save.isPending}>
                    {t(allowed ? 'quotaReview.hold' : 'quotaReview.allow')}
                </Button>
                {save.isError && <p role="alert">{getApiErrorMessage(save.error, t('quotaReview.failed'))}</p>}
            </form>}
        </section>
    );
};
