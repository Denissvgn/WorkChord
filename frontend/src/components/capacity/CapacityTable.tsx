import { quotaModelName } from '../team/quotaAdminModel';
import { TeamRecordLink } from '../team/TeamRecordLink';
import { Fragment } from 'react';
import { Bot, User } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useQuery, useQueryClient, type UseQueryResult } from '@tanstack/react-query';
import type { MemberWorkload, TeamMember } from '../../types/team';
import { Button } from '../common/Button';
import { OverflowMenu } from '../ui/OverflowMenu';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { teamService } from '../../services/teamService';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { getApiErrorStatus } from '../../utils/apiError';
import { localIsoDate } from '../team/modelCardsModel';
import { QuotaReading } from './QuotaReading';
import { formatDate } from '../../utils/formatDate';
import { formatDecimal } from '../../utils/workNumbers';
import type { QuotaUtilization } from '../../types/quota';
import { QuotaTargetEditor } from './QuotaTargetEditor';
import { currentEffect, quotaKey, quotaNumber } from './quotaPlanning';

/** How often an agent row reads again: a session limit that starts reaches an open page only so. */
const AGENT_READING_MS = 120_000;

/**
 * The reading this agent's own dispatch is judged by, which its session limit can hold while the account's
 * reading is current. Shown only when the answer is about the same account and model as the row.
 */
const AgentReading = ({ profileId, planned, name }: { profileId: number; planned: QuotaUtilization; name: string }) => {
    const { t } = useTranslation();
    const today = localIsoDate();
    const account = planned.observation;
    const client = useQueryClient();
    const key = ['profile-capacity', profileId, today, today, account?.state, account?.observed_at, account?.revision];
    // Read again when the plan's answer shows another account reading, and slowly while the page is seen.
    // feedback-policy: query loading,error,retry,empty - an answer about another model reads as not known.
    const capacity = useQuery({
        queryKey: key,
        queryFn: () => teamService.getProfileCapacity(profileId, today, today),
        // Only the first read is retried at once: a later one waits for its turn, so a failing server is not asked faster.
        retry: (count, error) => {
            const state = client.getQueryState(key);
            return !state?.dataUpdateCount && !state?.errorUpdateCount && protectedQueryRetry(count, error);
        },
        // Not for an agent that the answer names no supplier account for, nor after a refused read.
        refetchInterval: ({ state }) => {
            const status = getApiErrorStatus(state.error);
            if (status === 401 || status === 403 || state.data && !state.data.supplier_quota?.account_id) return false;
            return AGENT_READING_MS;
        },
        refetchIntervalInBackground: false,
    });
    if (capacity.isPending) return <QueryLoadingState />;
    if (capacity.isError && !capacity.data) return <QueryErrorState error={capacity.error} onRetry={() => void capacity.refetch()} />;
    const quota = capacity.data?.supplier_quota;
    const same = quota && quota.account_id === planned.account_id && quota.catalog_key === planned.catalog_key;
    return <QuotaReading observation={same ? quota.observation : null} receivedAt={capacity.dataUpdatedAt}
        accountId={planned.account_id} subject={`${name} · ${quotaModelName(planned, t)}`} brief />;
};

/** The supplier model's quota that an agent row plans by, in place of days of availability. */
const QuotaHours = ({ item }: { item: QuotaUtilization }) => {
    const { t, i18n } = useTranslation();
    const locale = i18n.resolvedLanguage ?? i18n.language;
    const hours = (value: number | null) => formatDecimal(value, locale, 1) ?? '0';
    const effect = currentEffect(item);
    if (!effect) {
        return <span className="text-content-secondary">{t('capacity.quota.unknown', { reason: t(`capacity.quota.reason.${item.reason ?? 'unknown'}`, { defaultValue: t('capacity.quota.reason.unknown') }) })}</span>;
    }
    return <div className="space-y-0.5">
        <p>{t('capacity.quota.availableHours', { hours: hours(effect.availableHours) })}</p>
        <p className={effect.overHours > 0 ? 'text-feedback-danger-foreground' : 'text-content-secondary'}>
            {t('capacity.quota.plannedHours', { hours: hours(effect.plannedHours) })}
            {effect.overHours > 0 && <>{' · '}{t('teamCapacity.hoursOver', { hours: hours(effect.overHours) })}</>}
        </p>
        <p className="text-xs text-content-secondary">
            {t('capacity.quota.share', { capacity: hours(effect.capacityHours), fill: hours(quotaNumber(item.utilization_percent)) })}
            {item.team_member_ids.length > 1 && <>{' · '}{t('capacity.quota.pooled', { count: item.team_member_ids.length })}</>}
        </p>
    </div>;
};

export const CapacityTable = ({ members, workloads, onEdit, onTimeOff, onRemove, removing, iterationId, quota, editingTarget, onEditTarget, readOnlyReason }: {
    members: TeamMember[]; workloads: UseQueryResult<MemberWorkload>[];
    onEdit: (member: TeamMember) => void; onTimeOff: (id: number) => void;
    onRemove: (member: TeamMember) => void; removing: boolean;
    iterationId?: number;
    /** Agent rows that plan by supplier quota, by capacity row id. People and day-based agent rows are not in it. */
    quota?: Map<number, QuotaUtilization>;
    /** The supplier model whose target is open for editing (see ``quotaKey``). */
    editingTarget?: string | null;
    onEditTarget?: (key: string | null) => void;
    /** Why a row cannot be edited, given time off or removed (a read-only session); each row action says it. */
    readOnlyReason?: string | null;
}) => {
    const { t, i18n } = useTranslation();
    return <table className="w-full table-fixed text-left text-sm">
        <caption className="sr-only">{t('teamPage.iterationCapacity')}</caption>
        <thead className="text-xs text-content-secondary">
            <tr className="border-b border-border">
                <th scope="col" className="w-1/4 px-2 py-3">{t('capacity.member')}</th>
                <th scope="col" className="w-1/6 px-2 py-3">{t('capacity.availability')}</th>
                <th scope="col" className="w-1/5 px-2 py-3">{t('capacity.hours')}</th>
                <th scope="col" className="px-2 py-3">{t('capacity.timeOff')}</th>
                <th scope="col" className="w-14 px-2 py-3"><span className="sr-only">{t('actions.moreActions')}</span></th>
            </tr>
        </thead>
        <tbody>
            {members.map((member, index) => {
                const query = workloads[index];
                const agent = member.profile?.profile_kind === 'agent';
                const Icon = agent ? Bot : User;
                const planned = quota?.get(member.id);
                const editing = planned !== undefined && editingTarget === quotaKey(planned)
                    && Math.min(...planned.team_member_ids) === member.id;
                const read = planned !== undefined && Boolean(member.profile_id);
                return <Fragment key={member.id}><tr className={read ? 'align-top' : 'border-b border-border align-top'}>
                    <th scope="row" className="wrap-break-word px-2 py-4 font-medium">
                        <span className="flex items-start gap-2">
                            <Icon className="mt-0.5 h-4 w-4 shrink-0 text-content-secondary" aria-label={t(agent ? 'capacity.agent' : 'capacity.person')} />
                            <span>
                                {member.profile_id ? <TeamRecordLink target={{ tab: 'members', profileId: member.profile_id }}>{member.profile?.display_name ?? member.name}</TeamRecordLink> : member.name}
                                {planned && <span className="block text-xs font-normal text-content-secondary"><span title={planned.catalog_key}>{quotaModelName(planned, t)}</span> · {planned.account_name}</span>}
                            </span>
                        </span>
                    </th>
                    <td className="px-2 py-4 tabular-nums">
                        {planned ? <>
                            <span className="block">{t('capacity.quota.target', { percent: formatDecimal(quotaNumber(planned.target_percent), i18n.language, 1) })}</span>
                            {onEditTarget && iterationId !== undefined && <Button size="sm" variant="ghost" className="mt-1"
                                aria-expanded={editing} aria-label={t('capacity.quota.editTarget', { model: quotaModelName(planned, t) })}
                                onClick={() => onEditTarget(editing ? null : quotaKey(planned))}>{t('capacity.quota.edit')}</Button>}
                        </> : <>{member.availability_percent}%</>}
                        {Boolean(member.active_adjustments?.length) && <ul aria-label={t('capacity.adjustmentsLabel', { name: member.profile?.display_name ?? member.name })}
                            className="mt-1 space-y-0.5 text-xs text-content-secondary">
                            {member.active_adjustments?.map(adjustment => <li key={adjustment.id ?? `${adjustment.start_date}:${adjustment.end_date}`}>
                                {t('capacity.adjustment', {
                                    percent: formatDecimal(adjustment.availability_percent, i18n.language, 2),
                                    dates: adjustment.start_date === adjustment.end_date
                                        ? formatDate(adjustment.start_date, i18n.language)
                                        : `${formatDate(adjustment.start_date, i18n.language)} – ${formatDate(adjustment.end_date, i18n.language)}`,
                                })}
                            </li>)}
                        </ul>}
                    </td>
                    <td className="px-2 py-4 tabular-nums">
                        {planned ? <QuotaHours item={planned} /> : query?.isError ? <QueryErrorState error={query.error} onRetry={() => void query.refetch()} />
                            : query?.data?.capacity_hours !== undefined && query.data.allocated_hours !== undefined ? <>
                                {t('teamCapacity.hoursOf', { planned: formatDecimal(query.data.allocated_hours, i18n.language, 2), capacity: formatDecimal(query.data.capacity_hours, i18n.language, 2) })}
                                {query.data.allocated_hours > query.data.capacity_hours && <span className="text-feedback-danger-foreground">{' · '}{t('teamCapacity.hoursOver', { hours: formatDecimal(query.data.allocated_hours - query.data.capacity_hours, i18n.language, 2) })}</span>}
                            </>
                                : query?.data?.capacity_hours !== undefined ? t('capacity.hourValue', { hours: formatDecimal(query.data.capacity_hours, i18n.language, 2) })
                                : <span className="text-content-secondary">{query?.isLoading ? t('common.loading') : t('teamCapacity.capacityUnknown')}</span>}
                    </td>
                    <td className="px-2 py-4 text-content-secondary">
                        {member.vacations.length ? <ul className="space-y-1">
                            {member.vacations.map(vacation => <li key={vacation.id}>{formatDate(vacation.start_date, i18n.language)} – {formatDate(vacation.end_date, i18n.language)}</li>)}
                        </ul> : t('capacity.noTimeOff')}
                    </td>
                    <td className="px-2 py-3">
                        <OverflowMenu label={t('capacity.memberActions', { name: member.name })} items={[
                            { label: t('actions.edit'), onSelect: () => onEdit(member), disabledReason: readOnlyReason },
                            { label: t('capacity.timeOff'), onSelect: () => onTimeOff(member.id), disabledReason: readOnlyReason },
                            { label: t('capacity.remove'), tone: 'danger', disabled: removing, onSelect: () => onRemove(member), disabledReason: readOnlyReason },
                        ]} />
                    </td>
                </tr>
                {read && planned && member.profile_id && <tr className="border-b border-border">
                    <td colSpan={5} className="px-2 pb-3">
                        <AgentReading profileId={member.profile_id} planned={planned} name={member.profile?.display_name ?? member.name} />
                    </td>
                </tr>}
                {editing && planned && iterationId !== undefined && <tr className="border-b border-border">
                    <td colSpan={5} className="px-2 py-3">
                        <QuotaTargetEditor iterationId={iterationId} item={planned} accountItems={[...new Set(quota?.values())]} onClose={() => onEditTarget?.(null)} />
                    </td>
                </tr>}</Fragment>;
            })}
        </tbody>
    </table>;
};
