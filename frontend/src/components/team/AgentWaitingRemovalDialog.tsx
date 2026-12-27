import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import type { AgentTeamMemberSpec } from '../../types/agent';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { Button } from '../common/Button';
import { QueryLoadingState } from '../feedback/QueryState';
import { RequestErrorState } from './RequestFailureText';
import { AgentTeamRemovalDialog } from './AgentTeamRemovalDialog';
import { TeamRecordLink } from './TeamRecordLink';

const P = 'agentTeamSetup.teamManagement';

export function AgentWaitingRemovalDialog({ teamKey, teamName, actor, onClose, onRemoved, onTeamRemoved }: {
    teamKey: string;
    teamName: string;
    actor: AgentTeamMemberSpec;
    onClose: () => void;
    onRemoved: () => void;
    onTeamRemoved?: () => void;
}) {
    const { t } = useTranslation();
    const client = useQueryClient();
    const [wholeTeam, setWholeTeam] = useState(false);
    // feedback-policy: query loading,error,retry,empty - a missing member returns a refusal.
    const preview = useQuery({
        queryKey: ['agent-team-setup', 'waiting-removal', teamKey, actor.actor_key],
        queryFn: () => agentService.previewWaitingAgentRemoval(teamKey, actor.actor_key),
        retry: false, gcTime: 0, refetchOnWindowFocus: false,
    });
    const refresh = () => client.invalidateQueries({
            predicate: ({ queryKey }) => queryKey[0] === 'agent-actor-roster' ||
                (queryKey[0] === 'agent-team-setup' && queryKey[1] !== 'waiting-removal' && queryKey[1] !== 'removal'),
    });
    // feedback-policy: mutation pending,inline - a stale preview can be refreshed from the dialog.
    const removal = useMutation({
        mutationFn: (revision: string) => agentService.removeWaitingAgent(teamKey, actor.actor_key, revision),
        onSuccess: async () => { await refresh(); onRemoved(); },
    });
    const plan = preview.data;
    const error = removal.error ?? preview.error;
    const retry = () => { removal.reset(); void preview.refetch(); };

    if (wholeTeam) return <AgentTeamRemovalDialog teamKey={teamKey} onClose={() => setWholeTeam(false)}
        onRemoved={() => { onClose(); onTeamRemoved?.(); void refresh(); }} />;

    return <ConfirmDialog
        open
        title={t(`${P}.removeTitle`, { name: actor.display_name, team: teamName })}
        description={error
            ? <RequestErrorState error={error} lead={removal.error ? t(`${P}.removeFailed`) : undefined} write={Boolean(removal.error)} onRetry={retry} />
            : !plan || preview.isFetching ? <QueryLoadingState /> : (
                <div className="space-y-3">
                    <p>{t(`${P}.removal.${plan.blocker ?? 'ready'}`)}</p>
                    {plan.blocker === 'primary_pm' && (
                        <Button variant="secondary" onClick={() => setWholeTeam(true)}>{t('agentTeamSetup.removal.action')}</Button>
                    )}
                    {(plan.blocker === 'minimum_workers' || plan.blocker === 'project_owner' || plan.blocker === 'primary_pm') && (
                        <TeamRecordLink target={{ tab: 'teams', team: teamKey }} guard={next => { onClose(); next(); }}>{t(`${P}.settings`)}</TeamRecordLink>
                    )}
                </div>
            )}
        confirmLabel={t(`${P}.removeAgent`)}
        cancelLabel={t('actions.cancel')}
        closeLabel={t('actions.close')}
        pending={removal.isPending}
        confirmDisabled={!plan || Boolean(plan.blocker || error) || preview.isFetching}
        onConfirm={() => { if (plan && !plan.blocker && !error && !preview.isFetching && !removal.isPending) removal.mutate(plan.revision); }}
        onCancel={onClose}
    />;
}
