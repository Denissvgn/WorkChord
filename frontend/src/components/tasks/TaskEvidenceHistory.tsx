import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import type { Task, TaskBrief, TaskProgressHistoryEntry } from '../../types/task';
import { formatDateTime } from '../../utils/formatDate';
import { safeExternalHref } from '../../utils/safeUrl';
import { QueryErrorState } from '../feedback/QueryState';

const loadHistory = async (taskId: number) => {
    const records: TaskProgressHistoryEntry[] = [];
    let cursor = 0;
    for (;;) {
        const page = await taskService.progressHistory(taskId, cursor);
        records.push(...page.items);
        if (!page.has_more) return records;
        if (page.next_after_id === null || page.next_after_id <= cursor) throw new Error('Invalid progress history cursor');
        cursor = page.next_after_id;
    }
};

const loadBriefHistory = async (taskId: number) => {
    const revisions = new Map<number, TaskBrief>();
    let cursor = 0;
    for (;;) {
        const page = await taskService.briefHistory(taskId, cursor);
        page.items.forEach(item => revisions.set(item.revision, item.payload));
        if (!page.has_more) return revisions;
        if (page.next_after_id === null || page.next_after_id <= cursor) throw new Error('Invalid brief history cursor');
        cursor = page.next_after_id;
    }
};

export const TaskEvidenceHistory = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    // feedback-policy: query loading,error,retry,empty
    const history = useQuery({ queryKey: ['taskProgressHistory', task.id, task.version], queryFn: () => loadHistory(task.id) });
    // feedback-policy: query loading,error,retry,empty
    const briefs = useQuery({ queryKey: ['taskBriefHistory', task.id, task.version], queryFn: () => loadBriefHistory(task.id) });
    if (history.isLoading || briefs.isLoading) return <p role="status">{t('common.loading')}</p>;
    if (history.isError) return <QueryErrorState error={history.error} fallback={t('domain.evidenceHistoryFailed')} onRetry={() => void history.refetch()} />;
    const records = [...(history.data ?? [])].reverse();
    const criteriaFor = (record?: TaskProgressHistoryEntry) => record
        ? briefs.data?.get(record.brief_revision)?.acceptance_criteria ?? (record.brief_revision === task.brief_revision ? task.brief?.acceptance_criteria : undefined)
        : task.brief?.acceptance_criteria;
    const unknownCriteria = (record?: TaskProgressHistoryEntry) => {
        const criteria = criteriaFor(record);
        if (!criteria) return <p>{t('domain.evidenceSnapshotUnknown')}</p>;
        return <ul>{criteria.filter(criterion => !record?.payload.criteria.some(item => item.criterion_id === criterion.id && item.criterion_revision === criterion.revision))
            .map(criterion => <li key={`${criterion.id}:${criterion.revision}`} className="py-1">
                {criterion.id} · {t('domain.evidenceCriterionRevision', { revision: criterion.revision })} · {t('domain.evidenceUnknown')}
                <p>{criterion.text || t('domain.evidenceWordingUnknown')}</p>
            </li>)}</ul>;
    };
    const currentMissing = task.brief?.acceptance_criteria.filter(criterion => !records.some(record =>
        record.brief_revision === task.brief_revision && record.artifact_revision === task.artifact_revision
        && record.payload.criteria.some(item => item.criterion_id === criterion.id && item.criterion_revision === criterion.revision)));
    return <section className="space-y-2 break-words text-sm" aria-label={t('domain.evidenceHistory')}>
        <h4 className="font-medium text-content-primary">{t('domain.evidenceHistory')}</h4>
        {briefs.isError && <QueryErrorState error={briefs.error} fallback={t('domain.evidenceSnapshotUnknown')} onRetry={() => void briefs.refetch()} />}
        {records.length === 0 && <p>{t('domain.evidenceUnknown')}</p>}
        {records.length === 0 && unknownCriteria()}
        {records.length > 0 && currentMissing && currentMissing.length > 0 && <div>
            <p>{t('domain.evidenceCurrentCriterionMissing')}</p>
            <ul>{currentMissing.map(criterion => <li key={`${criterion.id}:${criterion.revision}`} className="py-1">
                {criterion.id} · {t('domain.evidenceCriterionRevision', { revision: criterion.revision })} · {t('domain.evidenceUnknown')}
                <p>{criterion.text || t('domain.evidenceWordingUnknown')}</p>
            </li>)}</ul>
        </div>}
        {records.map(record => <article key={record.id} className="space-y-1 border-t border-border pt-2">
            <p>{t('domain.evidenceTaskVersion', { version: record.task_version })} · {t('domain.evidenceRevisions', { brief: record.brief_revision, artifact: record.artifact_revision })} · {formatDateTime(record.created_at)}</p>
            <p>{t('domain.evidenceOwner', { owner: record.principal_id ?? t('domain.evidenceUnknownValue') })}</p>
            {record.payload.candidate ? <div>
                <p>{t('domain.evidenceCandidateBinding', { assignment: record.payload.candidate.assignment_id, run: record.payload.candidate.run_id })}</p>
                {[record.payload.candidate.commit_url, ...record.payload.candidate.commit_urls, record.payload.candidate.pr_url, record.payload.candidate.base_commit_url].filter((value): value is string => Boolean(value)).map((value, index) => {
                    const href = safeExternalHref(value);
                    return <p key={`${index}:${value}`}>{href ? <a href={href} target="_blank" rel="noreferrer" className="underline">{value}</a> : value}</p>;
                })}
                {!record.payload.candidate.commit_url && record.payload.candidate.commit_urls.length === 0 && <p>{t('domain.evidenceCandidateUnknown')}</p>}
            </div> : <p>{t('domain.evidenceCandidateUnknown')}</p>}
            <ul>{record.payload.criteria.map(item => {
                const current = record.brief_revision === task.brief_revision && record.artifact_revision === task.artifact_revision
                    && task.brief?.acceptance_criteria.some(criterion => criterion.id === item.criterion_id && criterion.revision === item.criterion_revision);
                return <li key={`${item.criterion_id}:${item.criterion_revision}`} className="py-1">
                    <p>{item.criterion_id} · {t('domain.evidenceCriterionRevision', { revision: item.criterion_revision })} · {current ? t('domain.evidenceCurrentRevision') : t('domain.evidenceSuperseded')} · {t(`domain.evidenceState.${item.state}`)}</p>
                    <p>{record.criterion_texts?.find(criterion => criterion.criterion_id === item.criterion_id && criterion.criterion_revision === item.criterion_revision)?.text || criteriaFor(record)?.find(criterion => criterion.id === item.criterion_id && criterion.revision === item.criterion_revision)?.text || t('domain.evidenceWordingUnknown')}</p>
                    <p className="whitespace-pre-wrap">{item.evidence || t('domain.evidenceUnknown')}</p>
                </li>;
            })}</ul>
            {unknownCriteria(record)}
            {record.payload.artifacts.length > 0 && <ul>{record.payload.artifacts.map((artifact, index) => {
                const href = safeExternalHref(artifact);
                return <li key={`${index}:${artifact}`}>{href ? <a href={href} target="_blank" rel="noreferrer" className="underline">{artifact}</a> : artifact}</li>;
            })}</ul>}
        </article>)}
    </section>;
};
