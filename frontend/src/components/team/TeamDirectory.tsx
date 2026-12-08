import { useEffect, useMemo, useState, type ReactNode, type RefObject } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AlertTriangle, Bot, User } from 'lucide-react';
import { teamService } from '../../services/teamService';
import { agentService } from '../../services/agentService';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { Button } from '../common/Button';
import { ButtonLink } from '../common/ButtonLink';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { Pill, TableFrame } from '../ui';
import { NextStepEmptyState } from '../../features/firstRun/NextStepEmptyState';
import type { PillTone } from '../ui';
import { TeamProfileManager } from './TeamProfileManager';
import { useWaitingAgents } from '../../features/agentTeamSetup/useWaitingAgents';
import {
    buildDirectory, connectionLabelKey, distinctRole, indexTeamStatus, modelName, profileBeneath, rosterActorLabel,
    type AgentStatus, type DirectoryActor, type DirectoryConnection, type DirectoryRow, type RosterState,
} from './directoryModel';

const MAX_CHIPS = 3;
// The roster warning on a PM actor that still holds work:execute.
const PM_HOLDS_WORK_EXECUTE = 'pm_holds_work_execute';
/** How often connection ages are recomputed and the roster and team status are read again while the page is open. */
const CLOCK_TICK_MS = 30_000;
const connectionTone = (connection: DirectoryConnection): PillTone => {
    if (connection.basis === 'unknown') return 'yellow';
    if (connection.basis !== 'team') return 'gray';
    const { state } = connection.member;
    if (state === 'connected') return 'green';
    return state === 'disabled' || state === 'not_configured' || state === 'unknown' ? 'gray' : 'yellow';
};

/** The skills worth showing first: strengths by level, weaknesses last. */
const chipSkills = (row: DirectoryRow) => [...row.skills]
    .sort((a, b) => Number(a.is_weakness) - Number(b.is_weakness) || b.level - a.level || a.skill_name.localeCompare(b.skill_name));

/** The current time, moving on every tick so values that depend on age do not freeze at mount. */
const useNow = (tickMs: number) => {
    const [now, setNow] = useState(() => Date.now());
    useEffect(() => {
        const timer = setInterval(() => setNow(Date.now()), tickMs);
        return () => clearInterval(timer);
    }, [tickMs]);
    return now;
};

const refusedStatus = (error: unknown) => {
    const status = (error as { response?: { status?: number } } | null)?.response?.status;
    return status === 401 || status === 403;
};

export type DrawerTarget = { mode: 'add' } | { mode: 'edit'; key: string } | null;

/**
 * Everyone who can do work in one table; a row opens the drawer for that person or agent.
 * `onEmptyChange` reports when the empty state, with its own Add person button, is shown.
 */
export const TeamDirectory = ({ drawer, onDrawerChange, onEmptyChange, drawerFallbackFocusRef }: {
    drawer: DrawerTarget;
    onDrawerChange: (target: DrawerTarget) => void;
    onEmptyChange?: (empty: boolean) => void;
    /** Where focus goes when the drawer closes and the control that opened it is gone. */
    drawerFallbackFocusRef?: RefObject<HTMLElement | null>;
}) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { hasAgentKey } = useAgentAccess();
    const canReadRoster = hasAdminAccess || hasAgentKey;
    const tick = useNow(CLOCK_TICK_MS);

    // feedback-policy: query loading,error,retry,empty
    const profilesQuery = useQuery({
        queryKey: ['teamMemberProfiles'],
        queryFn: teamService.getProfiles,
    });
    // The roster needs the admin key; without it the page stays readable and the agent columns say Unknown.
    // A rejected key shows Unknown and is not taken for an expired session.
    // feedback-policy: query loading,error,retry,empty
    const rosterQuery = useQuery({
        queryKey: ['agent-actor-roster', true],
        queryFn: () => agentService.getActorRoster(true),
        enabled: canReadRoster,
        retry: false,
        // Connection is judged by when the server last saw each agent, so the roster is read again while the page is open.
        refetchInterval: query => (refusedStatus(query.state.error) ? false : CLOCK_TICK_MS),
    });
    // The team status gives the shared connection state; it needs the admin key, and without it every agent shows its last contact.
    const { status: teamStatusQuery } = useWaitingAgents(hasAdminAccess, { refetchInterval: CLOCK_TICK_MS });
    const teamStatus = teamStatusQuery.isError ? null : teamStatusQuery.data ?? null;
    const teamPending = hasAdminAccess && teamStatusQuery.isPending;
    // One clock for every connection age, in the rows and the drawer: it moves on each tick and with each roster read.
    const now = Math.max(tick, rosterQuery.dataUpdatedAt);
    // Only a successful read counts: after a failed refresh the cached roster is stale and every state is Unknown.
    // While the first team status read is under way the rows wait for it, so they do not flip from last contact to the team state.
    const rosterState: RosterState = !canReadRoster || rosterQuery.isError ? 'unavailable'
        : rosterQuery.isSuccess && !teamPending ? 'loaded' : 'loading';


    const rows = useMemo(
        () => buildDirectory(profilesQuery.data ?? [], rosterQuery.data ?? [], rosterState, now, indexTeamStatus(teamStatus)),
        [profilesQuery.data, rosterQuery.data, rosterState, now, teamStatus],
    );
    const lastContactShown = rows.some(row => row.actors.some(entry => entry.status.connection.basis === 'roster'));
    // On a managed server an agent sees only the projects its principal holds a role in; the server never grants one itself.
    const withoutProjectRole = rosterState === 'loaded'
        ? (rosterQuery.data ?? []).filter(actor => actor.project_access === false && actor.lifecycle_state !== 'disabled')
        : [];
    const drawerRow = drawer?.mode === 'edit' ? rows.find(row => row.key === drawer.key) ?? null : null;
    const isEmpty = profilesQuery.isSuccess && rows.length === 0;
    useEffect(() => {
        onEmptyChange?.(isEmpty);
        return () => onEmptyChange?.(false);
    }, [isEmpty, onEmptyChange]);

    if (profilesQuery.isLoading) return <QueryLoadingState />;
    if (profilesQuery.isError) return <QueryErrorState error={profilesQuery.error} onRetry={() => void profilesQuery.refetch()} />;

    // A row with several actors names each one by its role, or by its full identity when the role is missing or shared.
    const actorLabel = (row: DirectoryRow, entry: DirectoryActor) => {
        const role = distinctRole(row, entry);
        return role ? t(`teamPage.roles.${role}`) : rosterActorLabel(entry.actor, key => t(key));
    };

    // The role cell keeps two meanings apart: roles an agent is configured in now (a PM actor is the team's
    // current PM only when the active topology says so) and what the profile is allowed to take on.
    const roleCell = (row: DirectoryRow) => {
        const held = row.actors.flatMap(entry => (entry.role ? [{ key: entry.actor.id, entry }] : []));
        const allowed = row.allowedRoles;
        // Without a readable roster an agent's current role is not known; only what its profile allows is.
        const currentRole = row.kind !== 'person' && row.rosterState !== 'loaded'
            ? (row.rosterState === 'loading' ? t('common.loading') : t('teamPage.unknown')) : null;
        if (!held.length && !allowed.length && !currentRole) return <span className="text-content-tertiary">—</span>;
        return (
            <div className="space-y-1">
                {currentRole && <p data-testid="current-role-unknown">{currentRole}</p>}
                {held.length > 0 && (
                    <ul className="space-y-0.5" data-testid="configured-roles">
                        {held.map(({ key, entry }) => (
                            <li key={key} data-controller={entry.controller ?? undefined}>
                                {entry.controller ? t(`teamPage.controller.${entry.controller}`) : t(`teamPage.roles.${entry.role}`)}
                                {/* A PM actor that still holds work:execute, which the role may no longer hold, and how to recover. */}
                                {entry.role === 'pm' && entry.actor.warnings?.some(warning => warning.code === PM_HOLDS_WORK_EXECUTE) && (
                                    <span className="block text-xs text-feedback-warning-foreground" role="status" data-testid="pm-work-execute-warning">
                                        {t('teamPage.pmHoldsWorkExecute', { name: rosterActorLabel(entry.actor) })}
                                    </span>
                                )}
                            </li>
                        ))}
                    </ul>
                )}
                {/* The routing rule for PM agents, wherever one holds the role. */}
                {held.some(({ entry }) => entry.role === 'pm') && (
                    <p className="text-xs text-content-secondary" data-testid="pm-execution-rule">{t('teamPage.pmExecutionRule')}</p>
                )}
                {allowed.length > 0 && (
                    <p className="text-xs text-content-secondary" data-testid="allowed-roles">
                        <span className="sr-only">{t('teamPage.allowedLabel')}: </span>
                        {allowed.map(role => t(`teamPage.allowedRoles.${role}`)).join(', ')}
                    </p>
                )}
            </div>
        );
    };

    // Every model and connection cell is drawn from an AgentStatus, which is Unknown unless the roster was read.
    const modelText = (status: AgentStatus) => (
        status.model === undefined ? t('teamPage.unknown')
            : status.model ? modelName(status.model, effort => t(`modelAdministration.effort_${effort}`)) : <span className="text-content-secondary">{t('teamPage.noModel')}</span>
    );
    const connectionPill = (status: AgentStatus) => (
        <span data-connection-basis={status.connection.basis}>
            {/* A long state wraps inside its cell rather than widening the table past its frame. */}
            <Pill tone={connectionTone(status.connection)} className="whitespace-normal!">{t(connectionLabelKey(status.connection))}</Pill>
            {status.identity && (
                <span className="mt-1 block text-xs text-content-secondary" data-identity-condition={status.identity}>
                    {t(`agentTeamSetup.connectionState.identityShort.${status.identity}`)}
                </span>
            )}
        </span>
    );
    const statusCell = (row: DirectoryRow, render: (status: AgentStatus) => ReactNode) => (
        row.status === null ? <span className="text-content-tertiary">—</span>
            : row.rosterState === 'loading' ? <span className="text-content-secondary">{t('common.loading')}</span>
                : render(row.status)
    );

    return (
        <div className="space-y-3">
            {rosterState === 'unavailable' && (hasAgentKey ? (
                <div className="flex flex-wrap items-center justify-between gap-3">
                    <p className="text-sm text-content-secondary">{t('teamPage.rosterAgentKeyNote')}</p>
                    <ButtonLink variant="secondary" to="/settings?tab=access">{t('modelAdministration.removeAgentKey')}</ButtonLink>
                </div>
            ) : (
                <AdminLockedSurface surface="members" headingLevel={2} compact returnFocusTo="team-tab-members" />
            ))}
            {withoutProjectRole.length > 0 && (
                <div
                    className="space-y-2 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3 text-sm text-feedback-warning-foreground"
                    role="status"
                    data-testid="no-project-role-banner"
                >
                    <p className="flex items-center gap-2 font-medium">
                        <AlertTriangle aria-hidden="true" className="h-4 w-4 shrink-0" />
                        {t('teamPage.noProjectRole.title', { count: withoutProjectRole.length })}
                    </p>
                    <p>{t('teamPage.noProjectRole.body')}</p>
                    <p>{t('teamPage.noProjectRole.agents', { names: withoutProjectRole.map(actor => actor.display_name).join(', ') })}</p>
                    <p>{t('teamPage.noProjectRole.step')}</p>
                    <ButtonLink variant="secondary" to="/settings?tab=access">{t('teamPage.noProjectRole.openAccess')}</ButtonLink>
                </div>
            )}
            {rows.length === 0 ? (
                <NextStepEmptyState
                    title={t('teamPage.emptyTitle')}
                    description={t('emptyStates.team.membersBody')}
                    fallback={{ label: t('teamPage.addPerson'), onClick: () => onDrawerChange({ mode: 'add' }) }}
                />
            ) : (
                <TableFrame>
                    <table className="w-full text-left text-sm">
                        <caption className="sr-only">{t('teamPage.tabs.members')}</caption>
                        <thead className="text-xs text-content-secondary">
                            <tr className="border-b border-border">
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.name')}</th>
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.kind')}</th>
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.role')}</th>
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.capabilities')}</th>
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.model')}</th>
                                <th scope="col" className="px-3 py-3">{t('teamPage.columns.connection')}</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows.map(row => {
                                const chips = chipSkills(row);
                                const Icon = row.kind === 'person' ? User : Bot;
                                const beneath = profileBeneath(row);
                                return (
                                    <tr key={row.key} data-testid="team-row" className="border-b border-border align-top last:border-0">
                                        <th scope="row" className="min-w-40 px-3 py-3 font-medium [overflow-wrap:break-word]">
                                            {/* A long name wraps inside its row, so the button grows with it instead of its fixed small height; the full name is also the button's accessible name and its hover title. */}
                                            <Button type="button" variant="ghost" size="sm" className="h-auto max-w-full px-1! text-left whitespace-normal!"
                                                aria-label={t('teamPage.openProfile', { name: row.name })} title={row.name}
                                                onClick={() => onDrawerChange({ mode: 'edit', key: row.key })}>
                                                <Icon className="h-4 w-4 shrink-0 text-content-secondary" aria-hidden="true" />
                                                <span className="min-w-0">{row.name}</span>
                                            </Button>
                                            {beneath && <span className="block px-1 text-xs font-normal text-content-secondary">{t('agentTeamSetup.connect.profileName', { name: beneath })}</span>}
                                            {row.kind === 'person' && row.actors.length > 0 && (
                                                <span className="block px-1 text-xs font-normal text-content-secondary" data-testid="person-actor-note">{t('teamPage.personActorNote')}</span>
                                            )}
                                        </th>
                                        <td className="px-3 py-3">{t(`teamPage.kinds.${row.kind}`)}</td>
                                        <td className="px-3 py-3">
                                            {roleCell(row)}
                                        </td>
                                        <td className="px-3 py-3">
                                            {chips.length === 0 ? <span className="text-content-tertiary">{t('teamPage.noCapabilities')}</span> : (
                                                <div className="flex flex-wrap items-center gap-1">
                                                    {chips.slice(0, MAX_CHIPS).map(skill => (
                                                        <span key={skill.id} data-testid="capability-chip">
                                                            <Pill tone={skill.is_weakness ? 'yellow' : 'gray'}>{skill.skill_name}</Pill>
                                                        </span>
                                                    ))}
                                                    {chips.length > MAX_CHIPS && (
                                                        <details className="text-xs text-content-secondary">
                                                            <summary className="inline-flex min-h-6 cursor-pointer items-center rounded-sm px-1 underline-offset-2 hover:underline focus-visible:outline-2 focus-visible:outline-focus">
                                                                {t('teamPage.moreCapabilities', { count: chips.length - MAX_CHIPS })}{' '}
                                                                <span className="sr-only">
                                                                    {t('teamPage.hiddenCapabilities', { names: chips.slice(MAX_CHIPS).map(skill => skill.skill_name).join(', ') })}
                                                                </span>
                                                            </summary>
                                                            <ul className="mt-1 space-y-0.5" data-testid="capability-overflow">
                                                                {chips.slice(MAX_CHIPS).map(skill => (
                                                                    <li key={skill.id}>{skill.skill_name}</li>
                                                                ))}
                                                            </ul>
                                                        </details>
                                                    )}
                                                </div>
                                            )}
                                        </td>
                                        {row.actors.length > 1 && row.rosterState !== 'loading' ? (
                                            <>
                                                <td className="px-3 py-3">
                                                    <ul className="space-y-1">
                                                        {row.actors.map(entry => (
                                                            <li key={entry.actor.id} data-testid="actor-model">
                                                                <span className="text-content-secondary">{actorLabel(row, entry)} · </span>
                                                                {modelText(entry.status)}
                                                            </li>
                                                        ))}
                                                    </ul>
                                                </td>
                                                <td className="px-3 py-3">
                                                    <ul className="space-y-1">
                                                        {row.actors.map(entry => (
                                                            <li key={entry.actor.id} data-testid="actor-connection" className="flex flex-wrap items-center gap-1">
                                                                <span className="text-content-secondary">{actorLabel(row, entry)}</span>
                                                                {connectionPill(entry.status)}
                                                            </li>
                                                        ))}
                                                    </ul>
                                                </td>
                                            </>
                                        ) : (
                                            <>
                                                <td className="px-3 py-3">{statusCell(row, modelText)}</td>
                                                <td className="px-3 py-3">{statusCell(row, connectionPill)}</td>
                                            </>
                                        )}
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                </TableFrame>
            )}
            {lastContactShown && <p className="text-sm text-content-secondary" data-testid="last-contact-note">{t('teamPage.lastContactNote')}</p>}
            {drawer && (drawer.mode === 'add' || drawerRow) && (
                <TeamProfileManager
                    key={drawer.mode === 'add' ? 'add' : drawer.key}
                    row={drawerRow}
                    directory={rows}
                    onClose={() => onDrawerChange(null)}
                    onCreated={id => onDrawerChange({ mode: 'edit', key: `profile-${id}` })}
                    fallbackFocusRef={drawerFallbackFocusRef}
                />
            )}
        </div>
    );
};
