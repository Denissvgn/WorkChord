import { useState } from 'react';
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import type { SupplierAccount, SupplierActorSummary } from '../../types/supplierQuota';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { formatDateTime } from '../../utils/formatDate';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';
import { Pill } from '../ui/Pill';
import { TeamRecordLink } from './TeamRecordLink';
import { actorIdentityLabel } from './directoryModel';
import { invalidateSupplierAssignments, quotaModelName, sessionLimited, supplierAccountLabel, supplierCapacityKey } from './quotaAdminModel';
import { QuotaReading } from '../capacity/QuotaReading';

type ActorName = Pick<SupplierActorSummary, 'id' | 'name' | 'display_name'>;
type Action = { kind: 'link' } | { kind: 'move' | 'unlink' | 'confirm'; actor: ActorName };
type Assignment = { actor: ActorName; from: SupplierAccount | null; to: SupplierAccount | null };
const prefix = 'quotaAdmin.binding';
const actorLabel = (actor: ActorName) => actorIdentityLabel({ displayName: actor.display_name, actorName: actor.name });

function AssignmentDialog({ account, accounts, action, onClose }: {
    account: SupplierAccount;
    accounts: SupplierAccount[];
    action: Action;
    onClose: () => void;
}) {
    const { t } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const [openedAccount] = useState(account);
    const [selection, setSelection] = useState<Assignment | null>(null);
    // feedback-policy: query loading,error,retry,empty
    const roster = useQuery({
        queryKey: ['agent-actor-roster', false],
        queryFn: () => agentService.getActorRoster(),
        enabled: action.kind === 'link',
        retry: protectedQueryRetry,
    });
    const candidates = (roster.data ?? []).filter(actor => actor.enabled && !account.actors.some(member => member.id === actor.id));
    const otherAccounts = accounts.filter(candidate => candidate.state === 'active' && candidate.id !== account.id);
    const ownerOf = (actorId: number) => accounts.find(candidate => candidate.actors.some(actor => actor.id === actorId)) ?? null;

    const assignment = action.kind === 'confirm' || action.kind === 'unlink'
        ? { actor: action.actor, from: openedAccount, to: action.kind === 'confirm' ? openedAccount : null }
        : selection;
    const from = assignment?.from;
    const to = assignment?.to;
    const changesAccount = from?.id !== to?.id;
    const submitAction = from && to && changesAccount ? 'move' : action.kind;
    const removesAllocation = changesAccount && from?.cost_limits?.allocations.some(item => item.actor_id === assignment?.actor.id);

    // feedback-policy: mutation pending,inline,toast
    const save = useMutation({
        mutationFn: ({ actor, from, to }: Assignment) => to
            ? supplierQuotaService.linkActor(to.id, actor.id, from?.id ?? null, to.revision)
            : supplierQuotaService.unlinkActor(openedAccount.id, actor.id, openedAccount.revision),
        onSuccess: async () => {
            await invalidateSupplierAssignments(queryClient);
            toast.success(t(`${prefix}.saved.${submitAction}`));
            onClose();
        },
        onError: error => {
            if (getApiErrorStatus(error) === 409) {
                toast.error(t(`${prefix}.conflict`));
                onClose();
            }
            void invalidateSupplierAssignments(queryClient);
        },
    });
    const canSubmit = assignment !== null && !save.isPending && (action.kind !== 'link' || !roster.isError);

    const chooseActor = (value: string) => {
        const actor = candidates.find(item => item.id === Number(value));
        setSelection(actor ? { actor, from: ownerOf(actor.id), to: account } : null);
    };
    const chooseAccount = (actor: ActorName, value: string) => {
        const target = otherAccounts.find(item => item.id === Number(value));
        setSelection(target ? { actor, from: account, to: target } : null);
    };

    return (
        <Modal open title={t(`${prefix}.action.${action.kind}`)} onClose={onClose} closeLabel={t('actions.close')} closeDisabled={save.isPending}>
            <form className="space-y-4" onSubmit={event => {
                event.preventDefault();
                if (assignment && canSubmit) save.mutate(assignment);
            }}>
                {action.kind === 'link' && (roster.isPending ? (
                    <QueryLoadingState message={t(`${prefix}.loadingAgents`)} />
                ) : roster.isError ? (
                    <QueryErrorState error={roster.error} message={t(`${prefix}.agentsFailed`)} onRetry={() => void roster.refetch()} headingLevel={3} />
                ) : candidates.length === 0 ? (
                    <p className="text-sm text-content-secondary">{t(`${prefix}.noAgents`)}</p>
                ) : (
                    <Select label={t(`${prefix}.agent`)} value={selection?.actor.id ?? ''} disabled={save.isPending}
                        onChange={event => chooseActor(event.target.value)}>
                        <option value="">{t(`${prefix}.chooseAgent`)}</option>
                        {candidates.map(actor => <option key={actor.id} value={actor.id}>
                            {actorLabel(actor)} · {ownerOf(actor.id)?.name ?? t(`${prefix}.unassigned`)}
                        </option>)}
                    </Select>
                ))}
                {action.kind === 'move' && (
                    <Select label={t(`${prefix}.account`)} value={selection?.to?.id ?? ''} disabled={save.isPending}
                        onChange={event => chooseAccount(action.actor, event.target.value)}>
                        <option value="">{t(`${prefix}.chooseAccount`)}</option>
                        {otherAccounts.map(item => <option key={item.id} value={item.id}>{supplierAccountLabel(item)}</option>)}
                    </Select>
                )}
                {assignment && <p className="wrap-break-word text-sm text-content-primary">
                    {t(`${prefix}.summary.${submitAction}`, {
                        agent: actorLabel(assignment.actor), from: from?.name, to: to?.name,
                    })}
                </p>}
                {removesAllocation && <p className="text-sm text-content-secondary">{t(`${prefix}.removesAllocation`)}</p>}
                {changesAccount && to?.kind === 'api' && <p className="text-sm text-content-secondary">{t(`${prefix}.needsAllocation`)}</p>}
                {save.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">
                    {getApiErrorMessage(save.error, t(`${prefix}.failed`))}
                </p>}
                <div className="flex flex-wrap justify-end gap-2">
                    <Button type="button" variant="ghost" onClick={onClose} disabled={save.isPending}>{t('actions.cancel')}</Button>
                    <Button type="submit" disabled={!canSubmit}>
                        {t(save.isPending ? `${prefix}.saving` : `${prefix}.action.${submitAction}`)}
                    </Button>
                </div>
            </form>
        </Modal>
    );
}

export function QuotaAccountAgents({ account, accounts, canEdit, now }: {
    account: SupplierAccount;
    accounts: SupplierAccount[];
    canEdit: boolean;
    now: number;
}) {
    const { t, i18n } = useTranslation();
    const [action, setAction] = useState<Action | null>(null);
    const active = account.state === 'active';
    const canMove = canEdit && accounts.some(other => other.id !== account.id && other.state === 'active');
    const flagged = Object.entries(account.flagged_runs ?? {}).filter(([, count]) => count > 0);
    // The same answer as the model weights below, which says when it cannot be read.
    // feedback-policy: query loading,error,retry,empty - without an answer a row shows no reading.
    const capacity = useQuery({
        queryKey: supplierCapacityKey(account),
        queryFn: () => supplierQuotaService.capacity(account.id),
        retry: protectedQueryRetry,
        placeholderData: keepPreviousData,
        enabled: account.actors.length > 0,
    });
    // A session limit is this agent's own, so it says here what waits; the account's windows are above.
    const reading = (actor: ActorName) => {
        const agent = capacity.data && !capacity.isPlaceholderData
            ? capacity.data.agents.find(item => item.actor_id === actor.id) : undefined;
        if (!agent) return null;
        const model = agent.catalog_key ? quotaModelName({ ...agent, catalog_key: agent.catalog_key }, t) : null;
        return <div className="w-full">
            <QuotaReading observation={agent.observation} receivedAt={capacity.dataUpdatedAt}
                subject={[actorLabel(actor), model].filter(Boolean).join(' · ')} onQuotas
                compact={agent.observation?.state !== 'paused'} />
        </div>;
    };
    return (
        <section aria-label={t('quotaAdmin.agents.title')} className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.agents.title')}</h4>
                {canEdit && active && (
                    <Button type="button" variant="secondary" size="sm" onClick={() => setAction({ kind: 'link' })}>
                        {t(`${prefix}.action.link`)}
                    </Button>
                )}
            </div>
            {account.actors.length === 0 ? <p className="text-sm text-content-secondary">{t('quotaAdmin.agents.none')}</p> : (
                <ul className="divide-y divide-border text-sm">
                    {account.actors.map(actor => (
                        <li key={actor.id} className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 py-1.5">
                            <div className="flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1">
                                <TeamRecordLink target={{ tab: 'members', actorId: actor.id }}>{actorLabel(actor)}</TeamRecordLink>
                                <span className="text-content-secondary">{t(`${prefix}.source.${actor.assignment_source ?? 'unknown'}`)}</span>
                                {!actor.enabled && <Pill tone="gray">{t('quotaAdmin.account.disabled')}</Pill>}
                                {sessionLimited(actor.session_limited_until, now) && (
                                    <Pill tone="yellow">{t('quotaAdmin.agents.sessionLimitedUntil', { at: formatDateTime(actor.session_limited_until, i18n.language) })}</Pill>
                                )}
                            </div>
                            {reading(actor)}
                            {canEdit && <div className="flex flex-wrap gap-1">
                                {active && actor.assignment_source !== 'admin' && (
                                    <Button type="button" variant="ghost" size="sm" onClick={() => setAction({ kind: 'confirm', actor })}>
                                        {t(`${prefix}.action.confirm`)}
                                    </Button>
                                )}
                                {canMove && (
                                    <Button type="button" variant="ghost" size="sm" onClick={() => setAction({ kind: 'move', actor })}>
                                        {t(`${prefix}.rowMove`)}
                                    </Button>
                                )}
                                <Button type="button" variant="ghost" size="sm" onClick={() => setAction({ kind: 'unlink', actor })}>
                                    {t(`${prefix}.rowUnlink`)}
                                </Button>
                            </div>}
                        </li>
                    ))}
                </ul>
            )}
            {flagged.length > 0 && <p className="text-sm text-content-secondary">{flagged.map(([flag, count]) => t('quotaAdmin.agents.flagged', { count, flag: t(`quotaAdmin.flag.${flag}`, { defaultValue: flag }) })).join(' · ')}</p>}
            {canEdit && action && <AssignmentDialog account={account} accounts={accounts} action={action} onClose={() => setAction(null)} />}
        </section>
    );
}
