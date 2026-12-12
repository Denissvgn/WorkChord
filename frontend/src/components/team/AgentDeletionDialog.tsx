import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService } from '../../services/teamService';
import { actorDirectoryKey } from '../../services/operatingTeamService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';

export function AgentDeletionDialog({ actor, onClose, onRemoved }: {
    actor: { id: number; name: string }; onClose: () => void; onRemoved?: () => void;
}) {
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
        mutationFn: ({ action, revision }: { action: 'archive' | 'delete'; revision: string }) =>
            action === 'archive' ? teamService.archiveAgent(actor.id, revision) : teamService.deleteAgent(actor.id, revision),
        onSuccess: plan => {
            toast.success(t(plan.action === 'archive' ? 'teamPage.deletion.archived' : 'teamPage.deletion.done', { name: plan.name }));
            onRemoved?.();
            onClose();
            void client.invalidateQueries();
        },
    });
    const plan = preview.data;
    const missingAgent = getApiErrorStatus(preview.error) === 404 || getApiErrorStatus(deletion.error) === 404;
    const reviewAgain = () => {
        deletion.reset();
        void preview.refetch();
    };
    const refreshDirectory = () => {
        onRemoved?.();
        onClose();
        void client.invalidateQueries({ queryKey: actorDirectoryKey });
        void client.invalidateQueries({ queryKey: ['agent-actor-roster'] });
    };
    return <ConfirmDialog open
        title={t(plan?.action === 'delete' ? 'teamPage.deletion.title' : plan?.action === 'archive'
            ? 'teamPage.deletion.archiveTitle' : 'teamPage.deletion.reviewTitle', { name: plan?.name ?? actor.name })}
        description={missingAgent ? <QueryErrorState message={t('teamPage.deletion.missing')}
            retryLabel={t('teamPage.deletion.refreshDirectory')} onRetry={refreshDirectory} />
            : deletion.isError ? <QueryErrorState error={deletion.error}
            message={getApiErrorMessage(deletion.error, t('teamPage.deletion.failed'))} onRetry={reviewAgain} />
            : preview.isError ? <QueryErrorState error={preview.error} onRetry={reviewAgain} />
            : !plan || preview.isFetching ? <QueryLoadingState />
            : <span className="block space-y-2">
                {plan.action === 'blocked' ? <span>{t(`teamPage.deletion.reason.${plan.protected_reason ?? 'work'}`)}</span>
                    : plan.action === 'archive' ? <>
                        <span className="block">{t('teamPage.deletion.archiveDescription')}</span>
                        <span className="block">{t('teamPage.deletion.history', { ...plan })}</span>
                    </>
                    : <><span className="block">{t('teamPage.deletion.counts', { ...plan })}</span>
                        <span className="block">{t('teamPage.deletion.receipts', { count: plan.setup_receipts })}</span></>}
            </span>}
        confirmLabel={t(plan?.action === 'archive' ? 'teamPage.deletion.archiveConfirm' : plan?.action === 'delete' ? 'teamPage.deletion.confirm' : 'teamPage.deletion.reviewAction')}
        cancelLabel={t('actions.cancel')}
        closeLabel={t('actions.close')}
        confirmDisabled={!plan || preview.isFetching || preview.isError || deletion.isError || plan.action === 'blocked'}
        pending={deletion.isPending}
        onConfirm={() => { if (plan && plan.action !== 'blocked' && !deletion.isPending) deletion.mutate({ action: plan.action, revision: plan.revision }); }}
        onCancel={() => { if (!deletion.isPending) onClose(); }}
    />;
}
