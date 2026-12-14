import { useEffect, useId, useState, type ReactNode, type RefObject } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { AlertTriangle, Bot, User } from 'lucide-react';
import { teamService } from '../../services/teamService';
import { agentService } from '../../services/agentService';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { useIdentity } from '../../features/identity/identityContext';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { Button } from '../common/Button';
import { ButtonLink } from '../common/ButtonLink';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { Pill, TableFrame } from '../ui';
import { NextStepEmptyState } from '../../features/firstRun/NextStepEmptyState';
import { useReadOnly } from '../../features/identity/useReadOnly';
import type { PillTone } from '../ui';
import { AgentDeletionDialog } from './AgentDeletionDialog';
import { TeamCleanupDialog } from './TeamCleanupDialog';
import { TeamProfileManager } from './TeamProfileManager';
import { refusedRead } from '../../features/agentTeamSetup/teamQueries';
import { useDirectoryTeams } from './useDirectoryTeams';
import './teamDirectory.css';
import {
    actorName, actorShortLabel, buildDirectory, connectionKey, connectionLabelKey, heldRoles, modelKey, modelName, profileBeneath, singleAgent,
    rosterActorLabel, sameForAllActors,
    type AgentStatus, type DirectoryActor, type DirectoryConnection, type DirectoryRow, type RosterState,
} from './directoryModel';

const MAX_CHIPS = 3;
// The roster warning on a PM actor that still holds work:execute.
const PM_HOLDS_WORK_EXECUTE = 'pm_holds_work_execute';
/** How often connection ages are recomputed and the roster and team status are read again while the page is open. */
const CLOCK_TICK_MS = 30_000;
const connectionTone = (connection: DirectoryConnection): PillTone => {
    if (connection.basis !== 'team') return 'gray';
    const { state } = connection.member;
    if (state === 'connected') return 'green';
    return ['disabled', 'not_configured', 'unknown', 'awaiting_acknowledgement', 'awaiting_observation'].includes(state) ? 'gray' : 'yellow';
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
    const readOnlyReason = useReadOnly().reason;
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { hasAgentKey } = useAgentAccess();
    const identity = useIdentity()?.identity;
    // A signed-in person's session (or an agent's read-only admin session) is the credential and a stored key is not sent
    // beside it, so the key admits a roster read only when no one is signed in.
    const sessionIsCredential = identity?.principal?.kind === 'human' || Boolean(identity?.agent_admin_session);
    const canReadRoster = hasAdminAccess || (hasAgentKey && !sessionIsCredential);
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
        queryKey: ['agent-actor-roster', true, 'directory'],
        queryFn: () => agentService.getActorRoster(true, true),
        enabled: canReadRoster,
        retry: false,
        // Connection is judged by when the server last saw each agent, so the roster is read again while the page is open.
        refetchInterval: query => (refusedRead(query.state.error) ? false : CLOCK_TICK_MS),
    });
    const { index, pending: teamPending } = useDirectoryTeams(hasAdminAccess, !readOnlyReason, CLOCK_TICK_MS);
    // One clock for every connection age, in the rows and the drawer: it moves on each tick and with each roster read.
    const now = Math.max(tick, rosterQuery.dataUpdatedAt);
    // Only a successful read counts: after a failed refresh the cached roster is stale and every state is Unknown.
    // While the first team status read is under way the rows wait for it, so they do not flip from last contact to the team state.
    const rosterState: RosterState = !canReadRoster || rosterQuery.isError ? 'unavailable'
        : rosterQuery.isSuccess && !teamPending ? 'loaded' : 'loading';


    const [showDisabled, setShowDisabled] = useState(false);
    const [deleteTarget, setDeleteTarget] = useState<{ id: number; name: string } | null>(null);
    const [cleanupOpen, setCleanupOpen] = useState(false);
    const roster = canReadRoster && !refusedRead(rosterQuery.error) ? rosterQuery.data ?? [] : [];
    const directory = buildDirectory(profilesQuery.data ?? [], roster, rosterState, now, index);
    const currentRows = directory.filter(row => row.profile || row.actors.some(({ actor }) =>
        actor.enabled || actor.lifecycle_state === 'onboarding' || actor.queued_assignments || actor.accepted_assignments || actor.running_runs));
    const rows = showDisabled ? directory : currentRows;
    const canReviewCleanup = hasAdminAccess && !readOnlyReason && rosterState === 'loaded';
    const lastContactShown = rows.some(row => row.actors.some(entry => entry.status.connection.basis === 'roster'));
    // On a managed server an agent sees only the projects its principal holds a role in; the server never grants one itself.
    const withoutProjectRole = rosterState === 'loaded'
        ? directory.flatMap(row => row.actors.filter(({ actor }) => actor.project_access === false && actor.lifecycle_state !== 'disabled'))
        : [];
    const [accessOpen, setAccessOpen] = useState(false);
    const accessListId = useId();
    const drawerRow = drawer?.mode === 'edit' ? directory.find(row => row.key === drawer.key || (canReadRoster && rosterQuery.isSuccess && row.actors.some(entry => `actor-${entry.actor.id}` === drawer.key))) ?? null : null;
    const pickedActor = drawer?.mode === 'edit' && drawerRow?.actors.find(entry => drawer.key === `actor-${entry.actor.id}`);
    const isEmpty = profilesQuery.isSuccess && rows.length === 0;
    useEffect(() => {
        onEmptyChange?.(isEmpty);
        return () => onEmptyChange?.(false);
    }, [isEmpty, onEmptyChange]);

    if (profilesQuery.isLoading) return <QueryLoadingState />;
    if (profilesQuery.isError) return <QueryErrorState error={profilesQuery.error} onRetry={() => void profilesQuery.refetch()} />;

    // A row with several actors names each one briefly: by its role, or by its own name when the role is shared.
    // The full identity is the label's hover title, and the drawer shows it in full.
    const fullLabel = (entry: DirectoryActor) => rosterActorLabel(entry.actor, key => t(key));
    const actorLabel = (row: DirectoryRow, entry: DirectoryActor) => {
        const short = actorShortLabel(row, entry);
        return 'role' in short ? t(`teamPage.roles.${short.role}`) : short.name;
    };
    // A value several actors share is shown once with how many hold it; the count names those actors in its title and to a screen reader.
    const actorCount = (entries: DirectoryActor[]) => {
        if (entries.length < 2) return null;
        const names = t('teamPage.actorNames', { names: entries.map(fullLabel).join(', ') });
        return (
            <>
                {' '}
                <span className="whitespace-nowrap text-content-secondary" title={names} data-testid="actor-count">{t('teamPage.actorCount', { count: entries.length })}</span>
                <span className="sr-only"> ({names})</span>
            </>
        );
    };

    // The role cell keeps two meanings apart: roles an agent is configured in now (a PM actor is the team's
    // current PM only when the active topology says so) and what the profile is allowed to take on.
    // Each held role is listed once, with a count when several actors of the row hold it.
    const roleCell = (row: DirectoryRow) => {
        const held = heldRoles(row);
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
                        {held.map(({ role, controller, entries }) => (
                            <li key={`${role}-${controller ?? ''}`} data-controller={controller ?? undefined}>
                                {controller === 'current' ? entries.map(({ actor, teamName }) => (
                                    <div key={actor.id}>
                                        <strong className="font-semibold text-content-primary">
                                            {t('teamPage.controller.current')}
                                            <span className="sr-only"> ({t('teamPage.projectManager')})</span>
                                        </strong>
                                        {row.actors.length > 1 && <span className="block">{rosterActorLabel(actor)}</span>}
                                        {teamName && <span className="block text-content-secondary">{teamName}</span>}
                                    </div>
                                )) : <>
                                    {controller ? t(`teamPage.controller.${controller}`) : t(`teamPage.roles.${role}`)}
                                    {actorCount(entries)}
                                </>}
                                {/* A PM actor that still holds work:execute, which the role may no longer hold, and how to recover. */}
                                {role === 'pm' && entries.filter(entry => entry.actor.warnings?.some(warning => warning.code === PM_HOLDS_WORK_EXECUTE)).map(entry => (
                                    <span key={entry.actor.id} className="block text-xs text-feedback-warning-foreground" role="status" data-testid="pm-work-execute-warning">
                                        {t('teamPage.pmHoldsWorkExecute', { name: rosterActorLabel(entry.actor) })}
                                    </span>
                                ))}
                            </li>
                        ))}
                    </ul>
                )}
                {allowed.length > 0 && (
                    <p className="text-xs text-content-secondary" data-testid="allowed-roles">
                        <span className="sr-only">{t('teamPage.allowedLabel')}: </span>
                        {allowed.map(role => role === 'pm' && held.some(group => group.role === 'pm')
                            ? t('teamPage.pmSummary') : t(`teamPage.allowedRoles.${role}`)).join(', ')}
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
            <Pill tone={connectionTone(status.connection)} className="whitespace-normal!">
                {t(status.connection.basis === 'team' && status.connection.member.state === 'awaiting_acknowledgement'
                    ? 'teamPage.awaitingAcknowledgement' : connectionLabelKey(status.connection))}
            </Pill>
            {status.identity && (
                <span className="mt-1 block text-xs text-feedback-warning-foreground" data-identity-condition={status.identity}>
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
    // A row with several actors shows a value they all share once, with a count; only values that differ are listed per actor, by a short label.
    const actorsCell = (row: DirectoryRow, key: (status: AgentStatus) => string, render: (status: AgentStatus) => ReactNode, kind: 'model' | 'connection', separator = '') => (
        sameForAllActors(row, key) ? (
            <p data-testid={`shared-${kind}`} className={kind === 'connection' ? 'flex flex-wrap items-center gap-1' : undefined}>
                {render(row.actors[0].status)}
                {actorCount(row.actors)}
            </p>
        ) : (
            <ul className="space-y-1">
                {row.actors.map(entry => (
                    <li key={entry.actor.id} data-testid={`actor-${kind}`} className={kind === 'connection' ? 'flex flex-wrap items-center gap-1' : undefined}>
                        <span className="text-content-secondary" title={fullLabel(entry)}>{actorLabel(row, entry)}{separator}</span>
                        {render(entry.status)}
                    </li>
                ))}
            </ul>
        )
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
            <div className="flex flex-wrap items-center gap-3">
                <div className="mr-auto">
                    <h2 className="font-semibold">{t('teamPage.workspaceMembers')}</h2>
                    <p className="text-sm text-content-secondary">{t('teamPage.workspaceScope')}</p>
                </div>
                {directory.length > currentRows.length && (
                    <label className="mr-auto flex items-center gap-2 text-sm text-content-secondary">
                        <input type="checkbox" checked={showDisabled} onChange={event => setShowDisabled(event.target.checked)} />
                        {t('teamPage.showDisabledAgents', { count: directory.length - currentRows.length })}
                    </label>
                )}
            </div>
            {deleteTarget && <AgentDeletionDialog key={deleteTarget.id} actor={deleteTarget} onClose={() => setDeleteTarget(null)} />}
            {cleanupOpen && <TeamCleanupDialog onClose={() => setCleanupOpen(false)} />}
            {withoutProjectRole.length > 0 && (
                <div
                    className="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-md border border-border bg-surface-muted px-3 py-2 text-sm"
                    data-testid="no-project-role-banner"
                >
                    <p role="status" className="mr-auto flex items-center gap-2">
                        <AlertTriangle aria-hidden="true" className="h-4 w-4 shrink-0 text-feedback-warning-foreground" />
                        <span><strong className="font-semibold">{t('teamPage.noProjectRole.title', { count: withoutProjectRole.length })}</strong>
                            {' '}<span className="text-content-secondary">{t('teamPage.noProjectRole.body', { count: withoutProjectRole.length })}</span></span>
                    </p>
                    <Button variant="plain" className="min-h-8 font-medium text-content-primary underline underline-offset-2 pointer-coarse:min-h-11"
                        aria-expanded={accessOpen} aria-controls={accessListId} onClick={() => setAccessOpen(!accessOpen)}>
                        {t(accessOpen ? 'teamPage.noProjectRole.hide' : 'teamPage.noProjectRole.view')}
                    </Button>
                    <ButtonLink size="sm" variant="secondary" to="/settings?tab=access">{t('teamPage.noProjectRole.openAccess')}</ButtonLink>
                    <div id={accessListId} hidden={!accessOpen} className="w-full border-t border-border pt-2">
                        <ul className="list-inside list-disc wrap-anywhere">
                            {withoutProjectRole.map(entry => <li key={entry.actor.id}>{fullLabel(entry)}</li>)}
                        </ul>
                        <p className="mt-2 text-content-secondary">{t('teamPage.noProjectRole.step')}</p>
                    </div>
                </div>
            )}
            {rows.length === 0 ? (
                <NextStepEmptyState
                    title={t('teamPage.emptyTitle')}
                    description={t('emptyStates.team.membersBody')}
                    fallback={{ label: t('teamPage.addPerson'), onClick: () => onDrawerChange({ mode: 'add' }) }}
                    disabledReason={readOnlyReason}
                />
            ) : (
                <TableFrame className="team-directory">
                    <table className="w-full table-fixed text-left text-sm wrap-anywhere">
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
                                const single = singleAgent(row);
                                return (
                                    <tr key={row.key} data-testid="team-row" data-primary={row.primaryTeam !== undefined || undefined} className="border-b border-border align-top last:border-0">
                                        <th scope="row" className="px-3 py-3 font-medium">
                                            {/* A long name wraps inside its row, so the button grows with it instead of its fixed small height; the full name is also the button's accessible name and its hover title. */}
                                            <Button type="button" variant="plain" className="inline-flex max-w-full items-start gap-2 text-left font-semibold hover:underline pointer-coarse:min-h-11"
                                                aria-label={t('teamPage.openProfile', { name: row.name })} title={row.name}
                                                onClick={() => onDrawerChange({ mode: 'edit', key: row.key })}>
                                                <Icon className="mt-0.5 h-4 w-4 shrink-0 text-content-secondary" aria-hidden="true" />
                                                <span className="min-w-0">{single ? actorName(single) : row.name}</span>
                                            </Button>
                                            {single && single.name !== actorName(single) && (
                                                <span aria-hidden={row.name !== actorName(single)} className="block pl-6 text-xs font-normal text-content-secondary">{single.name}</span>
                                            )}
                                            {canReviewCleanup && !row.profile && row.actors.filter(({ actor }) =>
                                                actor.profile_id == null && !actor.enabled && actor.lifecycle_state === 'disabled'
                                            ).map(({ actor }) => (
                                                <Button key={actor.id} type="button" variant="ghost" size="sm"
                                                    aria-label={t('teamPage.deletion.namedAction', { name: actor.name })}
                                                    onClick={() => setDeleteTarget({ id: actor.id, name: actor.name })}>
                                                    {t('teamPage.deletion.action')}
                                                </Button>
                                            ))}
                                            {beneath && <span className="block pl-6 text-xs font-normal text-content-secondary">{t('agentTeamSetup.connect.profileName', { name: beneath })}</span>}
                                            {row.kind === 'person' && row.actors.length > 0 && (
                                                <span className="block px-1 text-xs font-normal text-content-secondary" data-testid="person-actor-note">{t('teamPage.personActorNote')}</span>
                                            )}
                                        </th>
                                        <td data-label={t('teamPage.columns.kind')} className="px-3 py-3">{t(`teamPage.kinds.${row.kind}`)}</td>
                                        <td data-label={t('teamPage.columns.role')} className="px-3 py-3">
                                            {roleCell(row)}
                                        </td>
                                        <td data-label={t('teamPage.columns.capabilities')} className="px-3 py-3">
                                            {chips.length === 0 ? <span className="text-content-tertiary">{t('teamPage.noCapabilities')}</span> : (
                                                <div className="flex flex-wrap items-center gap-1">
                                                    {chips.slice(0, MAX_CHIPS).map(skill => (
                                                        <span key={skill.id} className="min-w-0" data-testid="capability-chip">
                                                            <Pill className="whitespace-normal!" tone={skill.is_weakness ? 'yellow' : 'gray'}>{skill.skill_name}</Pill>
                                                        </span>
                                                    ))}
                                                    {chips.length > MAX_CHIPS && (
                                                        <details className="text-xs text-content-secondary">
                                                            <summary className="inline-flex min-h-6 pointer-coarse:min-h-11 cursor-pointer items-center rounded-sm px-1 underline-offset-2 hover:underline focus-visible:outline-2 focus-visible:outline-focus">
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
                                                <td data-label={t('teamPage.columns.model')} className="px-3 py-3">{actorsCell(row, modelKey, modelText, 'model', ' · ')}</td>
                                                <td data-label={t('teamPage.columns.connection')} className="px-3 py-3">{actorsCell(row, connectionKey, connectionPill, 'connection')}</td>
                                            </>
                                        ) : (
                                            <>
                                                <td data-label={t('teamPage.columns.model')} className="px-3 py-3">{statusCell(row, modelText)}</td>
                                                <td data-label={t('teamPage.columns.connection')} className="px-3 py-3">{statusCell(row, connectionPill)}</td>
                                            </>
                                        )}
                                    </tr>
                                );
                            })}
                        </tbody>
                    </table>
                </TableFrame>
            )}
            {drawer?.mode === 'edit' && !drawerRow && rosterState !== 'loading' && <p role="status">{t('teamPage.recordUnavailable')}</p>}
            {lastContactShown && <p className="text-sm text-content-secondary" data-testid="last-contact-note">{t('teamPage.lastContactNote')}</p>}
            {canReviewCleanup && (
                <div className="flex justify-end">
                    <Button type="button" variant="secondary" onClick={() => setCleanupOpen(true)}>{t('teamPage.cleanup.action')}</Button>
                </div>
            )}
            {drawer && (drawer.mode === 'add' || drawerRow) && (
                <TeamProfileManager
                    key={drawer.mode === 'add' ? 'add' : drawer.key}
                    row={pickedActor && drawerRow ? {
                        ...drawerRow,
                        name: drawerRow.kind === 'person' ? drawerRow.name : rosterActorLabel(pickedActor.actor),
                        actors: [pickedActor], status: pickedActor.status,
                    } : drawerRow}
                    directory={rows}
                    onClose={() => onDrawerChange(null)}
                    onCreated={id => onDrawerChange({ mode: 'edit', key: `profile-${id}` })}
                    fallbackFocusRef={drawerFallbackFocusRef}
                />
            )}
        </div>
    );
};
