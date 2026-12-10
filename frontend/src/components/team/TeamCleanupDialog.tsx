import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';

export function TeamCleanupDialog({ onClose }: { onClose: () => void }) {
    const { t } = useTranslation();
    const toast = useToast();
    const client = useQueryClient();
    // feedback-policy: query loading,error,retry,empty
    const preview = useQuery({
        queryKey: ['team-cleanup-preview'],
        queryFn: teamService.previewCleanup,
        gcTime: 0,
        refetchOnWindowFocus: false,
        retry: false,
    });
    // feedback-policy: mutation pending,inline,toast
    const cleanup = useMutation({
        mutationFn: teamService.cleanDirectory,
        onSuccess: () => {
            toast.success(t('teamPage.cleanup.done'));
            onClose();
            void client.invalidateQueries();
        },
    });
    const plan = preview.data;
    const reviewAgain = () => {
        cleanup.reset();
        void preview.refetch();
    };
    return (
        <ConfirmDialog
            open
            title={t('teamPage.cleanup.title')}
            description={
                cleanup.isError ? <QueryErrorState error={cleanup.error}
                    message={getApiErrorMessage(cleanup.error, t('teamPage.cleanup.failed'))} onRetry={reviewAgain} />
                : preview.isError ? <QueryErrorState error={preview.error} onRetry={reviewAgain} />
                : !plan || preview.isFetching ? <QueryLoadingState />
                : <span className="block space-y-2">
                    <span className="block">{t('teamPage.cleanup.counts', { ...plan })}</span>
                    <span className="block">{t('teamPage.cleanup.work', { ...plan })}</span>
                </span>
            }
            confirmLabel={t('teamPage.cleanup.confirm')}
            cancelLabel={t('actions.cancel')}
            closeLabel={t('actions.close')}
            pending={cleanup.isPending}
            confirmDisabled={!plan || preview.isFetching || preview.isError || cleanup.isError || !(plan.agents || plan.profiles)}
            onConfirm={() => { if (plan && !cleanup.isPending) cleanup.mutate(plan.revision); }}
            onCancel={() => { if (!cleanup.isPending) onClose(); }}
        />
    );
}
