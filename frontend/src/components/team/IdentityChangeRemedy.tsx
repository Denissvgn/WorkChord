import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { teamStatusOptions, useTeamTargets } from '../../features/agentTeamSetup/teamQueries';
import { agentService } from '../../services/agentService';
import { stepUpRequestFrom } from '../../services/stepUp';
import { useRequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { useRefocusAfterRefusal } from '../../features/agentTeamSetup/useRefocusAfterRefusal';
import { Button } from '../common/Button';
import { RequestFailureText } from './RequestFailureText';
import { toAgentAuditRationale } from '../../utils/modelRouting';

const P = 'agentTeamSetup.runtimeIdentity.remedy';

const commandId = (prefix: string): string => (
    typeof crypto !== 'undefined' && 'randomUUID' in crypto ? `${prefix}-${crypto.randomUUID()}` : `${prefix}-${Date.now().toString(36)}`
);

/**
 * The remedy for an agent whose runtime identity changed: both identities, and for an operator the acknowledgement
 * that settles the change. The server keeps the change until an operator acknowledges it with the identities it
 * shows, so the command sends exactly those; nothing the runtime sends settles it.
 */
export const IdentityChangeRemedy = ({ actorId }: { actorId: number }) => {
    const { t } = useTranslation();
    const describe = useRequestFailure();
    const { hasAdminAccess } = useAdminAccess();
    const targets = useTeamTargets(hasAdminAccess);
    const topologyKey = targets.data?.find(team => team.members?.some(member => member.actor_id === actorId))?.topology_key;
    // feedback-policy: query loading,error,retry,empty - nothing is shown until the status is read; the drawer states the connection.
    // The same read as the directory and Connect.
    const status = useQuery({
        ...teamStatusOptions(topologyKey),
        enabled: hasAdminAccess && !targets.isPending,
    });
    const queryClient = useQueryClient();
    const [settled, setSettled] = useState(false);
    const member = hasAdminAccess && status.isSuccess ? status.data.members.find(item => item.actor_id === actorId) : undefined;
    const identity = member?.runtime_identity;
    // feedback-policy: mutation pending,inline
    const settle = useMutation({
        mutationFn: ({ actorKey, previous, acknowledged }: { actorKey: string; previous: string; acknowledged: string | null }) =>
            agentService.acknowledgeRuntimeIdentityChange(
                actorKey,
                { topologyKey: status.data?.topology_key ?? null, previousInstanceId: previous, acknowledgedInstanceId: acknowledged },
                { idempotencyKey: commandId('identity-change'), rationale: toAgentAuditRationale(t(`${P}.rationale`)), correlationId: commandId('agent-team-ui') },
            ),
        onSuccess: () => setSettled(true),
        onError: () => refocus.refuse(),
        // Settled or refused, the status is read again: a refusal means the change on record is not the one shown.
        onSettled: () => queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] }),
    });
    const refocus = useRefocusAfterRefusal(settle.isPending);
    const failure = settle.isError ? describe(settle.error, true) : null;
    if (settled && identity?.state !== 'changed') {
        return <p role="status" className="text-sm" data-identity-change-settled>{t(`${P}.settled`)}</p>;
    }
    if (!member || identity?.state !== 'changed' || !identity.previous_instance_id) return null;
    const previous = identity.previous_instance_id;
    const acknowledged = identity.acknowledged_instance_id;
    return (
        <section aria-labelledby={`identity-change-${actorId}`} className="space-y-2 rounded-md border border-border p-3 text-sm" data-identity-change-remedy>
            <h4 id={`identity-change-${actorId}`} className="font-semibold text-content-primary">{t(`${P}.title`)}</h4>
            <p className="text-content-secondary">{t(`${P}.explain`)}</p>
            <p className="break-all">{t(`${P}.previous`, { id: previous })}</p>
            <p className="break-all">{acknowledged ? t(`${P}.now`, { id: acknowledged }) : t(`${P}.nowWithoutIdentity`)}</p>
            {status.data?.can_mutate
                ? <Button size="sm" variant="secondary" disabled={settle.isPending}
                    onClick={() => { refocus.remember(); settle.mutate({ actorKey: member.actor_key, previous, acknowledged }); }}>
                    {settle.isPending ? t(`${P}.acknowledging`) : t(`${P}.acknowledge`)}
                </Button>
                : <p className="text-content-secondary">{t(`${P}.operatorOnly`)}</p>}
            {failure && <div role="alert" className="space-y-1 text-feedback-danger-foreground">
                {/* A confirmation the person set aside is not a mismatch: the identities need no second look. */}
                {stepUpRequestFrom(settle.error)
                    ? <p>{t(`${P}.notConfirmed`)}</p>
                    : <>
                        <RequestFailureText lead={t(`${P}.failed`)} failure={failure} />
                        {/* Without an answer the new read may have failed too, so it is not said to have happened. */}
                        {!failure.unknownOutcome && <p>{t(`${P}.reread`)}</p>}
                    </>}
            </div>}
        </section>
    );
};
