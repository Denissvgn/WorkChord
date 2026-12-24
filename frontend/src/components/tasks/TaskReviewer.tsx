import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';
import { reviewerOf, useTaskReviewer } from './useTaskReviewer';
import { QueryErrorState } from '../feedback/QueryState';

/** Who reviews submitted work: the agent with the live review assignment, or any authorized person. */
export const TaskReviewer = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    // feedback-policy: query loading,error,retry,empty
    const detail = useTaskReviewer(task);
    if (task.status !== 'resolved') return null;
    // An assignment that no longer covers the task names nobody: the review has to be assigned again.
    const { stale, name, known } = reviewerOf(task, detail.data);
    if (!known && detail.isError) {
        return <QueryErrorState error={detail.error} fallback={t('domain.reviewerLoadFailed')} onRetry={() => void detail.refetch()} />;
    }
    if (!known && detail.isLoading) return <p role="status" className="text-sm text-content-secondary">{t('common.loading')}</p>;
    return <p className="text-sm text-content-secondary">
        <span className="font-medium text-content-primary">{t('domain.reviewer')}:</span>{' '}
        {stale ? t('taskList.reviewAssignmentStale') : name ?? t('domain.reviewerAnyone')}
    </p>;
};
