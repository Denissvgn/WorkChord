import { AlertTriangle } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { QueryErrorState } from '../feedback/QueryState';

export interface TriageViewStatus {
    message: string;
    isError: boolean;
}

/** Under the page title: that the filters differ from what is saved, and what the last save or delete did. */
export const TriageViewMeta = ({ modified, help, status }: {
    modified: boolean;
    /** What the difference means for this session; null when there is nothing to add. */
    help: string | null;
    status: TriageViewStatus | null;
}) => {
    const { t } = useTranslation();
    return (
        <>
            {modified && (
                <p role="status" className="tasks-view-state">
                    <span className="font-medium text-feedback-warning-foreground">{t('teamwork.modifiedView')}</span>
                    {help && <>{' · '}{help}</>}
                </p>
            )}
            {status && (status.isError
                ? <p role="alert" className="tasks-view-state is-error">{status.message}</p>
                : <p role="status" className="tasks-view-state">{status.message}</p>)}
        </>
    );
};

/** What the page says about the view its link names, and what that view holds that the page cannot show. */
export const TriageViewNotices = ({ loading, unavailable, failed, partial, onRetry }: {
    loading: boolean;
    unavailable: boolean;
    failed: boolean;
    partial: string | null;
    onRetry: () => void;
}) => {
    const { t } = useTranslation();
    return (
        <>
            {loading && <p role="status" className="tasks-view-notice">{t('tasks.loadingSavedView')}</p>}
            {unavailable && (
                <div role="status" className="tasks-view-notice is-warning">
                    <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
                    <span className="min-w-0 flex-1">
                        <strong className="font-medium">{t('tasks.savedViewUnavailable')}</strong>
                        {' · '}
                        <span>{t('triageViews.unavailableBody')}</span>
                    </span>
                </div>
            )}
            {failed && (
                <QueryErrorState
                    headingLevel={2}
                    title={t('tasks.savedViewsLoadFailed')}
                    message={t('triageViews.loadFailedBody')}
                    onRetry={onRetry}
                />
            )}
            {partial && <p role="status" className="text-sm text-content-secondary">{partial}</p>}
        </>
    );
};
