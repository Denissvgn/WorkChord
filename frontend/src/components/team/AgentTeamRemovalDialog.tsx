import { useMutation, useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { QueryLoadingState } from '../feedback/QueryState';
import { RequestErrorState } from './RequestFailureText';

export function AgentTeamRemovalDialog({ teamKey, onClose, onRemoved }: {
    teamKey: string;
    onClose: () => void;
    onRemoved: () => void;
}) {
    const { t } = useTranslation();
    const prefix = 'agentTeamSetup.removal';
    // feedback-policy: query loading,error,retry,empty - a team with zero agents can still be removed.
    const preview = useQuery({
        queryKey: ['agent-team-setup', 'removal', teamKey],
        queryFn: () => agentService.previewAgentTeamRemoval(teamKey),
        gcTime: 0,
        refetchOnWindowFocus: false,
        retry: false,
    });
    // feedback-policy: mutation pending,inline - a stale confirmation needs a fresh review.
    const removal = useMutation({
        mutationFn: (revision: string) => agentService.removeAgentTeam(teamKey, revision),
        onSuccess: onRemoved,
    });
    const plan = preview.data;
    const error = removal.error ?? preview.error;
    const reviewAgain = () => {
        removal.reset();
        void preview.refetch();
    };

    return (
        <ConfirmDialog
            open
            title={t(`${prefix}.title`, { team: teamKey })}
            description={error ? (
                <RequestErrorState error={error} lead={removal.error ? t(`${prefix}.failed`) : undefined} write={Boolean(removal.error)} onRetry={reviewAgain} />
            ) : !plan || preview.isFetching ? (
                <QueryLoadingState />
            ) : (
                <div className="space-y-3">
                    <p>{t(`${prefix}.effect`)}</p>
                    <p>{t(`${prefix}.agentCount`, { count: plan.agents.length })}</p>
                    {plan.agents.length > 0 && (
                        <ul className="max-h-40 list-disc space-y-1 overflow-y-auto pl-5">
                            {plan.agents.map(agent => (
                                <li key={agent.actor_id} className="wrap-break-word">
                                    {agent.display_name === agent.actor_name
                                        ? agent.actor_name
                                        : `${agent.display_name} (${agent.actor_name})`}
                                </li>
                            ))}
                        </ul>
                    )}
                    <dl className="grid gap-1">
                        {(['assignments', 'runs', 'claims'] as const).map(field => (
                            <div key={field} className="flex items-baseline justify-between gap-3">
                                <dt>{t(`${prefix}.${field}`)}</dt>
                                <dd className="font-semibold tabular-nums">{plan[field]}</dd>
                            </div>
                        ))}
                    </dl>
                </div>
            )}
            confirmLabel={t(`${prefix}.confirm`)}
            cancelLabel={t('actions.cancel')}
            closeLabel={t('actions.close')}
            pending={removal.isPending}
            confirmDisabled={!plan || preview.isFetching || Boolean(error)}
            onConfirm={() => { if (plan && !removal.isPending) removal.mutate(plan.revision); }}
            onCancel={() => { if (!removal.isPending) onClose(); }}
        />
    );
}
