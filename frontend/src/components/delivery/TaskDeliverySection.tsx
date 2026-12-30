import { useId } from 'react';
import type { ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { missingOf, openWaitsOf, reviewTimeOf } from '../../features/deliveryHistory';
import { checkWord, speaksForRunsOnly } from '../../features/deliveryProgress';
import { deliveryTimeService } from '../../services/deliveryTimeService';
import type { DeliveryTimeEntry } from '../../types/deliveryTime';
import type { Task, TaskDeliveryEvidence } from '../../types/task';
import { isStoppedState, stateOf } from '../../utils/taskState';
import { QueryErrorState } from '../feedback/QueryState';
import { durationText, localTime } from './deliveryWords';

const KNOWN_COUNTS = ['success', 'neutral', 'skipped', 'failure', 'timed_out', 'cancelled', 'stale', 'startup_failure',
    'action_required', 'other', 'running', 'replaced'];
const KNOWN_OUTCOMES = ['passed', 'failed', 'timed_out', 'cancelled'];
const KNOWN_WAITS = ['queue', 'awaiting_worker', 'awaiting_review_assignment', 'awaiting_merge', 'blocked', 'postponed',
    'closed_before_reopen', 'authorization', 'reviewer_availability', 'quota', 'failed_dependency', 'publication_hold'];
const KNOWN_MISSING_STAGES = ['first_commit', 'preparation', 'local_qualification', 'ci', 'review', 'merge', 'main_checks',
    'deployment', 'wait'];
const KNOWN_MISSING = ['not_recorded', 'not_recorded_for_revision', 'no_pull_request_link', 'revision_not_confirmed',
    'other_environment', 'unfinished', 'unknown', 'truncated', 'rate_limited'];
/** The largest finished waits named here; the read ranks them. */
const WAITS_SHOWN = 3;

const known = (values: string[], value: string | null | undefined, otherwise: string) =>
    (value && values.includes(value) ? value : otherwise);

const Row = ({ label, children }: { label: string; children: ReactNode }) => (
    <div className="grid grid-cols-[minmax(7rem,10rem)_1fr] gap-x-3 text-sm max-[520px]:grid-cols-1">
        <dt className="text-content-secondary">{label}</dt>
        <dd className="min-w-0 wrap-anywhere">{children}</dd>
    </div>
);

const External = ({ href, label, children }: { href: string; label: string; children: ReactNode }) => (
    <a className="underline underline-offset-2" href={href} target="_blank" rel="noreferrer" aria-label={label} title={label}>{children}</a>
);

/** A commit of the pull request's repository, linked where the address of the pull request says which that is. */
const Commit = ({ pull, sha, path }: { pull: string | null | undefined; sha: string | null | undefined; path: 'head' | 'merge' }) => {
    const { t } = useTranslation();
    if (!sha) return null;
    const short = sha.slice(0, 7);
    const repository = pull?.match(/^(.*)\/pull\/\d+/)?.[1];
    if (!pull || !repository) return <code className="font-mono text-xs" title={sha}>{short}</code>;
    return <External href={path === 'head' ? `${pull}/commits/${sha}` : `${repository}/commit/${sha}`}
        label={t('deliveryProgress.commitLink', { sha: short })}><code className="font-mono text-xs">{short}</code></External>;
};

const Counts = ({ counts }: { counts?: Record<string, number> | null }) => {
    const { t } = useTranslation();
    const parts = Object.entries(counts ?? {}).map(([name, count]) =>
        t(`deliveryProgress.count.${known(KNOWN_COUNTS, name, 'other')}`, { count }));
    return parts.length === 0 ? null : <span className="block text-xs text-content-secondary">{parts.join(', ')}</span>;
};

/** The state of one commit's checks, how its runs ended and when they were read. */
const Checks = ({ checks, children }: { checks: TaskDeliveryEvidence['checks'] | NonNullable<TaskDeliveryEvidence['post_merge_checks']>; children?: ReactNode }) => {
    const { t, i18n } = useTranslation();
    const word = checkWord(checks);
    const state = checks.state === 'not_read' ? 'notRead'
        : { notPassed: 'failure', running: 'pending', unfinished: 'unfinished', passed: 'success', none: 'none', unknown: 'unknown' }[word];
    const read = localTime(checks.observed_at, i18n.language);
    return <>
        {t(`deliveryProgress.state.${state}`)}{children}
        {read && <span className="text-content-secondary"> · {t('deliveryProgress.readAt', { time: read })}</span>}
        <Counts counts={checks.counts} />
    </>;
};

const Deployment = ({ task, evidence }: { task: Task; evidence: TaskDeliveryEvidence }) => {
    const { t, i18n } = useTranslation();
    const environments = evidence.deployment.environments ?? [];
    return <>
        {environments.length === 0 && t(evidence.merge.state === 'merged' ? 'deliveryProgress.noDeploymentOfMerge' : 'deliveryProgress.noDeployment')}
        {environments.length > 0 && <ul className="space-y-1">
            {environments.map(item => <li key={item.environment}>
                <span className="font-medium">{item.environment}</span>: {t(`deliveryProgress.environment.${item.status}`, { defaultValue: t('deliveryProgress.environment.unknown') })}
                <span className="text-content-secondary"> · {localTime(item.deployed_at, i18n.language)}</span>
                {task.project_id != null && item.release_id != null && <> · <Link className="underline underline-offset-2" to={`/projects/${task.project_id}/releases/${item.release_id}`}>{t('deliveryProgress.releaseLink')}</Link></>}
                {item.reason && <span className="block text-content-secondary">{t(`deliveryProgress.reason.${item.reason}`, { defaultValue: '' })}</span>}
                {item.later_not_compared && <span className="block text-content-secondary">{t('deliveryProgress.laterNotCompared')}</span>}
            </li>)}
        </ul>}
        {evidence.deployment.own_not_compared && <span className="block text-content-secondary">{t('deliveryProgress.ownNotCompared')}</span>}
    </>;
};

/** What the reports say about local checks: each with its revision, and no verdict over them. */
const LocalChecks = ({ entries, cut, submitted }: { entries: DeliveryTimeEntry[]; cut: boolean; submitted: string | null | undefined }) => {
    const { t, i18n } = useTranslation();
    const reported = entries.filter(entry => entry.stage === 'local_qualification');
    // A cut list lacks the newest entries, so it proves neither that there is no report nor that these are all.
    const notAll = cut && <span className="block text-content-secondary">{t('deliveryProgress.notAllListed')}</span>;
    if (reported.length === 0) return notAll || <>{t('deliveryProgress.noneReported')}</>;
    return <><ul className="space-y-1">
        {reported.map(entry => <li key={`${entry.source}:${entry.external_id}:${entry.revision}`}>
            {entry.source}: {t(`deliveryProgress.local.${entry.state === 'timed' ? known(KNOWN_OUTCOMES, entry.outcome, 'ended') : entry.state}`)}
            {/* Of two times that contradict each other neither is shown. */}
            {entry.finished_at && entry.code !== 'conflicting_times' && <span className="text-content-secondary"> · {localTime(entry.finished_at, i18n.language)}</span>}
            {entry.revision && <> · <code className="font-mono text-xs" title={entry.revision}>{entry.revision.slice(0, 7)}</code></>}
            {entry.revision && submitted && entry.revision !== submitted && <span className="text-content-secondary"> ({t('deliveryProgress.anotherRevision')})</span>}
        </li>)}
    </ul>{notAll}</>;
};

/**
 * One line per stage of a task's delivery, from the task's own evidence; local reports, waits and what the history
 * lacks come from the delivery time read. No figure is worked out here.
 */
export const TaskDeliverySection = ({ task }: { task: Task }) => {
    const { t, i18n } = useTranslation();
    const headingId = useId();
    const evidence = task.delivery_evidence;
    const shown = !task.is_composite && !isStoppedState(stateOf(task))
        && (task.status === 'active' || Boolean(evidence));
    // feedback-policy: query loading,error,retry,empty - the stage lines stand without it; a failed read says so with a retry.
    const times = useQuery({
        queryKey: ['delivery-time', task.id, task.version],
        queryFn: ({ signal }) => deliveryTimeService.getForTask(task.id, signal),
        enabled: shown,
    });
    if (!shown) return null;
    const submission = evidence?.submission;
    const pull = submission?.pull_request;
    const read = times.data;
    const time = (value: string | null | undefined) => {
        const text = localTime(value, i18n.language);
        return text && <span className="text-content-secondary"> · {text}</span>;
    };
    const waitName = (entry: DeliveryTimeEntry) => t(`deliveryProgress.wait.${known(KNOWN_WAITS, entry.reason, 'unknown')}`);
    const reviewedAt = read && evidence && reviewTimeOf(task, evidence, read.entries);
    const openWaits = read ? openWaitsOf(evidence, read.open_waits) : [];
    const missing = read ? missingOf(evidence, read) : [];
    return (
        <section aria-labelledby={headingId} className="flex flex-col gap-2 rounded-md border border-border p-3" data-delivery-section="">
            <h3 id={headingId} className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t('deliveryProgress.title')}</h3>
            <dl className="space-y-1.5">
                <Row label={t('deliveryProgress.stage.localChecks')}>
                    {read ? <LocalChecks entries={read.entries} cut={Boolean(read.entries_truncated)} submitted={submission?.commit_sha} /> : '…'}
                </Row>
                <Row label={t('deliveryProgress.stage.submitted')}>
                    {!submission ? t(task.status === 'active' ? 'deliveryProgress.notSubmitted' : 'deliveryProgress.noSubmittedRevision') : <>
                        <Commit pull={pull} sha={submission.commit_sha} path="head" />
                        {pull && <> · <External href={pull} label={`${t('deliveryProgress.pullRequestLink')} ${pull}`}>{t('deliveryProgress.pullRequestLink')}</External></>}
                        {time(submission.submitted_at)}
                        {!pull && <span className="block text-content-secondary">{t('deliveryProgress.noPullRequest')}</span>}
                        {pull && !submission.commit_sha && <span className="block text-content-secondary">{t('deliveryProgress.noCommit')}</span>}
                        {Boolean(evidence?.other_pull_requests) && <span className="block text-content-secondary">{t('deliveryProgress.otherPullRequests', { count: evidence!.other_pull_requests! })}</span>}
                    </>}
                </Row>
                {evidence && submission && pull && <Row label={t('deliveryProgress.stage.hostedChecks')}>
                    <Checks checks={evidence.checks}><> <Commit pull={pull} sha={submission.commit_sha} path="head" /></></Checks>
                </Row>}
                {evidence && <Row label={t('deliveryProgress.stage.review')}>
                    {t(`deliveryProgress.review.${evidence.review.state === 'approved' && evidence.merge.state === 'merged' ? 'approvedMerged'
                        : evidence.review.state === 'assigned' && !evidence.review.reviewer_name ? 'assignedUnnamed' : evidence.review.state}`,
                    { name: evidence.review.reviewer_name ?? '', defaultValue: t('deliveryProgress.review.unknown') })}
                    {time(reviewedAt)}
                </Row>}
                {evidence && submission && pull && <Row label={t('deliveryProgress.stage.merge')}>
                    {t(`deliveryProgress.merge.${evidence.merge.state}`, { branch: evidence.merge.target_branch ?? '—', defaultValue: t('deliveryProgress.merge.unknown') })}
                    {evidence.merge.state === 'merged' && <> <Commit pull={pull} sha={evidence.merge.merge_commit_sha} path="merge" /></>}
                    {time(evidence.merge.merged_at)}
                </Row>}
                {evidence?.post_merge_checks && <Row label={t('deliveryProgress.stage.afterMerge')}>
                    <Checks checks={evidence.post_merge_checks} />
                    {speaksForRunsOnly(checkWord(evidence.post_merge_checks))
                        && <span className="block text-xs text-content-secondary">{t('deliveryProgress.runsOnly')}</span>}
                </Row>}
                {evidence && submission && <Row label={t('deliveryProgress.stage.deployment')}><Deployment task={task} evidence={evidence} /></Row>}
                {evidence && <Row label={t('deliveryProgress.stage.next')}>{t(`deliveryProgress.owner.${evidence.next_owner}`)}</Row>}
                {task.blocked_reason && <Row label={t('deliveryProgress.stage.blocked')}>{task.blocked_reason}</Row>}
                {evidence?.last_activity_at && <Row label={t('deliveryProgress.stage.activity')}>{localTime(evidence.last_activity_at, i18n.language)}</Row>}
                {read && read.largest_waits.length > 0 && <Row label={t('deliveryProgress.times.largestWaits')}>
                    <ul>{read.largest_waits.slice(0, WAITS_SHOWN).map((entry, index) => <li key={index}>
                        {waitName(entry)}: {durationText(t, entry.seconds)}
                        {entry.evidence_url && <> · <External href={entry.evidence_url} label={`${waitName(entry)} ${entry.evidence_url}`}>↗</External></>}
                    </li>)}</ul>
                </Row>}
                {openWaits.length > 0 && <Row label={t('deliveryProgress.times.openWaits')}>
                    <ul>{openWaits.map((entry, index) => <li key={index}>
                        {waitName(entry)} {t('deliveryProgress.times.since', { time: localTime(entry.started_at, i18n.language) })}
                    </li>)}</ul>
                </Row>}
                {missing.length > 0 && <Row label={t('deliveryProgress.times.missing')}>
                    <ul className="text-content-secondary">{missing.map(item => <li key={`${item.stage}:${item.code}`}>
                        {t(`deliveryProgress.missingStage.${known(KNOWN_MISSING_STAGES, item.stage, 'wait')}`)}: {t(`deliveryProgress.missingCode.${known(KNOWN_MISSING, item.code, 'other')}`)}
                    </li>)}</ul>
                </Row>}
            </dl>
            {times.isError && <QueryErrorState error={times.error} message={t('deliveryProgress.times.readFailed')} onRetry={() => { void times.refetch(); }} />}
        </section>
    );
};
