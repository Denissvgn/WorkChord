import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { deliveryTimeService } from '../../services/deliveryTimeService';
import type { DeliverySpanSample, IterationDeliveryTime } from '../../types/deliveryTime';
import { QueryErrorState } from '../feedback/QueryState';
import { durationText } from './deliveryWords';

const KNOWN_WAITS = ['queue', 'awaiting_worker', 'awaiting_review_assignment', 'awaiting_merge', 'blocked', 'postponed',
    'closed_before_reopen', 'authorization', 'reviewer_availability', 'quota', 'failed_dependency', 'publication_hold'];
const WAITS_SHOWN = 3;

const Span = ({ label, sample }: { label: string; sample: DeliverySpanSample }) => {
    const { t } = useTranslation();
    return (
        <div>
            <dt className="text-content-secondary">{label}</dt>
            <dd>
                {sample.count > 0
                    ? t('deliveryProgress.times.median', { time: durationText(t, sample.median_seconds), longest: durationText(t, sample.longest_seconds), count: sample.count })
                    : t('deliveryProgress.times.noSample')}
                {sample.open > 0 && ` · ${t('deliveryProgress.times.open', { count: sample.open })}`}
                {sample.unknown > 0 && ` · ${t('deliveryProgress.times.unmeasured', { count: sample.unknown })}`}
            </dd>
        </div>
    );
};

const Figures = ({ read }: { read: IterationDeliveryTime }) => {
    const { t } = useTranslation();
    const waitName = (reason: string | null | undefined) =>
        t(`deliveryProgress.wait.${reason && KNOWN_WAITS.includes(reason) ? reason : 'unknown'}`);
    return (
        <dl className="space-y-2">
            <Span label={t('deliveryProgress.times.firstCommitToAcceptance')} sample={read.first_commit_to_acceptance} />
            <Span label={t('deliveryProgress.times.acceptanceToDeployment')} sample={read.acceptance_to_deployment} />
            <div>
                <dt className="text-content-secondary">{t('deliveryProgress.times.waits')}</dt>
                <dd>
                    {read.waits.length === 0 ? t('deliveryProgress.times.none') : <ul>
                        {read.waits.map(wait => <li key={wait.reason}>
                            {waitName(wait.reason)}: {wait.count > 0
                                ? t('deliveryProgress.times.waitRow', { time: durationText(t, wait.median_seconds), longest: durationText(t, wait.longest_seconds), count: wait.count, open: wait.open })
                                : t('deliveryProgress.times.waitOpenOnly', { open: wait.open })}
                        </li>)}
                    </ul>}
                </dd>
            </div>
            {read.largest_waits.length > 0 && <div>
                <dt className="text-content-secondary">{t('deliveryProgress.times.largestWaits')}</dt>
                <dd>
                    <ul>{read.largest_waits.slice(0, WAITS_SHOWN).map((entry, index) => <li key={index}>
                        {t('deliveryProgress.times.task', { id: entry.task_id })}: {waitName(entry.reason)}, {durationText(t, entry.seconds)}
                    </li>)}</ul>
                </dd>
            </div>}
        </dl>
    );
};

/** The delivery times of an iteration, closed until asked for; the server computes every figure. */
export const DeliveryTimesBlock = ({ iterationId }: { iterationId: number }) => {
    const { t } = useTranslation();
    const [open, setOpen] = useState(false);
    // feedback-policy: query loading,error,retry,empty - read only when opened; a failure shows its retry in the block.
    const times = useQuery({
        queryKey: ['delivery-time', 'iteration', iterationId],
        queryFn: ({ signal }) => deliveryTimeService.getForIteration(iterationId, signal),
        enabled: open && iterationId > 0,
    });
    if (iterationId <= 0) return null;
    return (
        <details className="mb-2 rounded-md border border-border bg-surface-card px-3 py-2 text-sm" onToggle={event => setOpen(event.currentTarget.open)}>
            <summary className="cursor-pointer text-content-secondary">{t('deliveryProgress.times.title')}</summary>
            <div className="mt-2">
                {times.isError
                    ? <QueryErrorState error={times.error} message={t('deliveryProgress.times.readFailed')} onRetry={() => { void times.refetch(); }} />
                    : times.data ? <Figures read={times.data} /> : <p role="status">{t('common.loading')}</p>}
            </div>
        </details>
    );
};
