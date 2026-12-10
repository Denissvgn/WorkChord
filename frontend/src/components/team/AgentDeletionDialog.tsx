import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';

export function AgentDeletionDialog({ actor, onClose }: { actor: { id: number; name: string }; onClose: () => void }) {
    const { t } = useTranslation();
    const client = useQueryClient();
    const toast = useToast();
    // feedback-policy: query loading,error,retry,empty
    const preview = useQuery({
        queryKey: ['agent-deletion', actor.id],
        queryFn: () => teamService.previewAgentDeletion(actor.id),
        gcTime: 0,
        retry: false,
        refetchOnWindowFocus: false,
    });
    // feedback-policy: mutation pending,inline,toast
    const deletion = useMutation({
        mutationFn: (revision: string) => teamService.deleteAgent(actor.id, revision),
        onSuccess: plan => {
            toast.success(t('teamPage.deletion.done', { name: plan.name }));
            onClose();
            void client.invalidateQueries();
        },
    });
    const plan = preview.data;
    const reviewAgain = () => {
        deletion.reset();
        void preview.refetch();
    };
    return <ConfirmDialog open
        title={t('teamPage.deletion.title', { name: plan?.name ?? actor.name })}
        description={deletion.isError ? <QueryErrorState error={deletion.error}
            message={getApiErrorMessage(deletion.error, t('teamPage.deletion.failed'))} onRetry={reviewAgain} />
            : preview.isError ? <QueryErrorState error={preview.error} onRetry={reviewAgain} />
            : !plan || preview.isFetching ? <QueryLoadingState />
            : <span className="block space-y-2">
                {plan.blockers.length ? <span>{t('teamPage.deletion.blocked', { reasons: plan.blockers.join(', ') })}</span>
                    : <><span className="block">{t('teamPage.deletion.counts', { ...plan })}</span>
                        <span className="block">{t('teamPage.deletion.receipts', { count: plan.setup_receipts })}</span></>}
            </span>}
        confirmLabel={t('teamPage.deletion.confirm')}
        cancelLabel={t('actions.cancel')}
        closeLabel={t('actions.close')}
        confirmDisabled={!plan || preview.isFetching || preview.isError || deletion.isError || plan.blockers.length > 0}
        pending={deletion.isPending}
        onConfirm={() => { if (plan && !deletion.isPending) deletion.mutate(plan.revision); }}
        onCancel={() => { if (!deletion.isPending) onClose(); }}
    />;
}
