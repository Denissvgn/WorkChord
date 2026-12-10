import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService, type BindingCleanupPreview, type ModelCleanupPreview } from '../../services/teamService';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';

type Preview = ModelCleanupPreview | BindingCleanupPreview;

export function ModelCleanupDialog({ kind, onClose }: { kind: 'models' | 'bindings'; onClose: () => void }) {
    const forBindings = kind === 'bindings';
    const labels = forBindings ? 'modelAdministration.bindingCleanup' : 'modelAdministration.cleanup';
    const { t } = useTranslation();
    const client = useQueryClient();
    const toast = useToast();
    // feedback-policy: query loading,error,retry,empty
    const preview = useQuery<Preview>({
        queryKey: ['model-cleanup-preview', kind],
        queryFn: forBindings ? teamService.previewBindingCleanup : teamService.previewModelCleanup,
        gcTime: 0, retry: false, refetchOnWindowFocus: false,
    });
    // feedback-policy: mutation pending,inline,toast
    const cleanup = useMutation<Preview, Error, string>({
        mutationFn: forBindings ? teamService.cleanBindings : teamService.cleanModels,
        onSuccess: () => {
            toast.success(t(`${labels}.done`));
            onClose();
            void client.invalidateQueries();
        },
    });
    const plan = preview.data;
    const blocked = plan && ('agents' in plan ? plan.live_work : plan.blockers.length > 0);
    const count = plan && ('agents' in plan ? plan.bindings : plan.disabled.length + plan.duplicates.length);
    const retry = () => { cleanup.reset(); void preview.refetch(); };
    let description;
    if (preview.isError || cleanup.isError) {
        description = <QueryErrorState error={cleanup.error ?? preview.error} onRetry={retry} />;
    } else if (!plan || preview.isFetching) {
        description = <QueryLoadingState />;
    } else if (!count) {
        description = t(`${labels}.empty`);
    } else if ('agents' in plan) {
        description = <div className="max-h-[50vh] space-y-3 overflow-y-auto break-words">
            <p>{t('modelAdministration.bindingCleanup.impact', { count: plan.bindings })}</p>
            {plan.hidden_by_catalog > 0 && <p>{t('modelAdministration.bindingCleanup.hidden', { count: plan.hidden_by_catalog })}</p>}
            <details>
                <summary className="cursor-pointer font-medium">{t('modelAdministration.bindingCleanup.agents', { count: plan.agents.length })}</summary>
                <ul className="mt-1 list-disc pl-5">{plan.agents.map(agent =>
                    <li key={agent.id}>{agent.name} ({agent.bindings})</li>)}</ul>
            </details>
            {plan.live_work && <p role="alert">{t('modelAdministration.bindingCleanup.busy')}</p>}
        </div>;
    } else {
        description = <div className="max-h-[50vh] space-y-3 overflow-y-auto break-words">
            <p>{t('modelAdministration.cleanup.impact', { bindings: plan.bindings, remaining: plan.remaining })}</p>
            {plan.disabled.length > 0 && <details>
                <summary className="cursor-pointer font-medium">{t('modelAdministration.cleanup.disabled')} ({plan.disabled.length})</summary>
                <ul className="mt-1 list-disc pl-5">{plan.disabled.map(key => <li key={key}>{key}</li>)}</ul>
            </details>}
            {plan.duplicates.length > 0 && <details>
                <summary className="cursor-pointer font-medium">{t('modelAdministration.cleanup.duplicates')} ({plan.duplicates.length})</summary>
                <ul className="mt-1 list-disc space-y-1 pl-5">{plan.duplicates.map(pair =>
                    <li key={pair.remove}>{pair.remove}<span className="block text-content-secondary">{t('modelAdministration.cleanup.keep', { key: pair.keep })}</span></li>)}</ul>
            </details>}
            {plan.blockers.length > 0 && <ul role="alert" className="list-disc pl-5 text-feedback-warning-foreground">
                {plan.blockers.map(reason => <li key={reason}>{reason}</li>)}
            </ul>}
        </div>;
    }
    return <ConfirmDialog open title={t(`${labels}.title`)} description={description}
        confirmLabel={t(`${labels}.confirm`)} cancelLabel={t('actions.cancel')} closeLabel={t('actions.close')}
        confirmDisabled={!count || !!blocked || preview.isFetching || preview.isError || cleanup.isError}
        pending={cleanup.isPending}
        onConfirm={() => { if (plan && !cleanup.isPending) cleanup.mutate(plan.revision); }}
        onCancel={() => { if (!cleanup.isPending) onClose(); }} />;
}
