import { AgentQuotaCoveragePanel } from './AgentQuotaCoveragePanel';
import { useCallback, useEffect, useRef, useState, type RefObject } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Plus, Trash2 } from 'lucide-react';
import { teamService } from '../../services/teamService';
import { agentService } from '../../services/agentService';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { getApiErrorMessage } from '../../utils/apiError';
import { formatDateTime } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { DisabledReason } from '../common/DisabledReason';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { Input } from '../common/Input';
import { useConfirmDialog } from '../common/useConfirmDialog';
import { QueryErrorState } from '../feedback/QueryState';
import { SlideOverDrawer } from '../ui';
import { PersonCapacity } from '../tasks/PersonCapacity';
import { DraftDismissalDialog } from '../tasks/DraftDismissalDialog';
import { formatQuotaAmount, toNumber } from './quotaAdminModel';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import type { SupplierAccount } from '../../types/supplierQuota';
import { TeamRecordLink } from './TeamRecordLink';
import { useDraftDismissal } from '../tasks/useDraftDismissal';
import { usePlanningObservation } from '../../features/usePlanningObservation';
import { planningInputService, type ObservedPlanningInput } from '../../services/planningInputService';
import type {
    TeamMemberAssignmentMode,
    TeamMemberProfile,
    TeamMemberProfileCreate,
    TeamMemberProfileKind,
    TeamMemberProfileSkill,
    TeamMemberProfileSkillCreate,
    TeamMemberProfileUpdate,
} from '../../types/team';
import { feedbackMessage } from '../../features/mutationFeedback';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { UNKNOWN_STATUS, actorIdentityLabel, actorName, connectionLabelKey, modelName, profileBeneath, rosterActorLabel, rowProfileName, statusKnown, type AgentStatus, type DirectoryActor, type DirectoryRow } from './directoryModel';
import { useWaitingAgents } from '../../features/agentTeamSetup/useWaitingAgents';
import { useTeamTargets, teamLabel } from '../../features/agentTeamSetup/teamQueries';
import { ConnectionSteps } from './ConnectionSteps';
import { ASSIGNMENT_MODES_FOR_ROLE } from './roleAssignmentModes';
import { MemberConnectionSummary } from './ConnectionState';
import { IdentityChangeRemedy } from './IdentityChangeRemedy';
import { PMHarnessPanel } from './PMHarnessPanel';
import type { AgentActorRosterItem, AgentTeamMemberSpec } from '../../types/agent';
import { ProfileMergeDialog } from './ProfileMergeDialog';

import { Select } from '../../components/common/Select';
const PROFILE_KINDS: TeamMemberProfileKind[] = ['human', 'agent', 'hybrid'];

const ASSIGNMENT_MODES: TeamMemberAssignmentMode[] = [
    'ownership',
    'execution',
    'verification',
    'design_handoff',
];

const emptyProfileForm: TeamMemberProfileCreate = {
    seed_key: '',
    display_name: '',
    email: '',
    headline: '',
    summary: '',
    notes: '',
    automation_enabled: true,
    profile_kind: 'human',
    assignment_modes: [],
};

const emptySkillForm: TeamMemberProfileSkillCreate = {
    skill_key: '',
    skill_name: '',
    category: '',
    level: 3,
    interest: 3,
    is_weakness: false,
    keywords_json: [],
    notes: '',
};

const skillKeyFromName = (value: string) => value
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9+#.:-]+/g, '-')
    .replace(/^-+|-+$/g, '');

const optionalText = (value?: string | null) => {
    const text = value?.trim();
    return text || null;
};

const formFromProfile = (profile: TeamMemberProfile): TeamMemberProfileCreate => ({
    seed_key: profile.seed_key || '',
    display_name: profile.display_name,
    email: profile.email || '',
    headline: profile.headline || '',
    summary: profile.summary || '',
    notes: profile.notes || '',
    automation_enabled: profile.automation_enabled,
    profile_kind: profile.profile_kind,
    assignment_modes: [...profile.assignment_modes],
});

interface TeamProfileManagerProps {
    /** The person or agent to edit; absent when a person is being added. */
    row: DirectoryRow | null;
    onClose: () => void;
    /** Called with the profile's id once a person has been added or an agent's profile has been created. */
    onCreated: (profileId: number) => void;
    /** Where focus goes on close when the control that opened the drawer is gone. */
    fallbackFocusRef?: RefObject<HTMLElement | null>;
    /** Every row of the directory, so an agent without a profile can be offered the profiles it may share. */
    directory?: DirectoryRow[];
}

type ObservedProfile = ObservedPlanningInput<TeamMemberProfile>;
type ProfileContext = ReturnType<typeof usePlanningObservation<TeamMemberProfile>>;

/** The profile as it was observed: the editable values and the revisions they were read at stay together. */
interface FormBase {
    fields: TeamMemberProfileCreate;
    revisions: Record<number, number>;
}

const sameFields = (a: TeamMemberProfileCreate, b: TeamMemberProfileCreate) => JSON.stringify(a) === JSON.stringify(b);

const useInvalidateTeam = () => {
    const queryClient = useQueryClient();
    return () => Promise.all([
        queryClient.invalidateQueries({ queryKey: ['teamMemberProfiles'] }),
        queryClient.invalidateQueries({ queryKey: ['actor-directory'] }),
        queryClient.invalidateQueries({ queryKey: ['operating-teams', 'transition'] }),
        queryClient.invalidateQueries({ queryKey: ['team'] }),
        queryClient.invalidateQueries({ queryKey: ['assigneeRecommendations'] }),
        queryClient.invalidateQueries({ queryKey: ['agent-actor-roster'] }),
    ]);
};

/** The read-only model and connection of an agent, with the one sentence on when it receives work. */
const AgentSection = ({ row, guard }: { row: DirectoryRow; guard?: ReturnType<typeof useDraftDismissal>['request'] }) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly } = useReadOnly();
    // Actor details (last seen, eligible models) come from the same roster read, so they are shown only when its status is known.
    const readable = statusKnown(row.status) && row.actors.length > 0;
    // feedback-policy: query loading,error,empty - the quota link also opens the owning view to retry a restricted or failed read.
    const accounts = useQuery({ queryKey: ['supplier-accounts'], queryFn: supplierQuotaService.list,
        enabled: readable && hasAdminAccess, retry: false });
    const [viewingQuota, setViewingQuota] = useState<number>();
    const quotaFor = (id: number) => hasAdminAccess && accounts.isSuccess ? accounts.data.find(account => account.actors.some(actor => actor.id === id)) : undefined;
    return (
        <section aria-labelledby="team-drawer-agent" className="space-y-2">
            <h3 id="team-drawer-agent" tabIndex={-1} className="text-sm font-semibold text-content-primary">{t('teamProfiles.modelBinding')}</h3>
            <p className="text-sm text-content-secondary">{t('teamProfiles.agentDispatchNote')}</p>
            {!readable && (
                <StatusList status={row.status ?? UNKNOWN_STATUS} />
            )}
            {readable && row.actors.length === 1 && <p className="text-sm font-medium">{rosterActorLabel(row.actors[0].actor, key => t(key))}</p>}
            {readable && row.actors.length === 1 && <ActorBinding account={quotaFor(row.actors[0].actor.id)} guard={guard} entry={row.actors[0]} />}
            {readable && row.actors.length > 1 && row.actors.map(entry => {
                const label = rosterActorLabel(entry.actor, key => t(key));
                return (
                    <div key={entry.actor.id} role="group" aria-label={label} className="space-y-1 border-t border-border pt-2">
                        <p className="text-sm font-medium text-content-primary"><TeamRecordLink guard={guard} target={{ tab: 'members', actorId: entry.actor.id }}>{label}</TeamRecordLink></p>
                        <ActorBinding account={quotaFor(entry.actor.id)} guard={guard} entry={entry} />
                    </div>
                );
            })}
            {readable && hasAdminAccess && row.actors.map(({ actor }) => (
                <div key={actor.id} className="pt-1">
                    <Button type="button" variant="secondary" size="sm" aria-expanded={viewingQuota === actor.id}
                        onClick={() => setViewingQuota(viewingQuota === actor.id ? undefined : actor.id)}>
                        {t('operatingTeams.viewNamedQuota', { name: actor.display_name, id: actor.id })}
                    </Button>
                    {viewingQuota === actor.id && <AgentQuotaCoveragePanel actorId={actor.id} accounts={accounts.data ?? []} canEdit={accounts.isSuccess && !readOnly} />}
                </div>
            ))}
            {row.rosterState === 'unavailable' && <AdminLockedSurface surface="memberConnection" headingLevel={4} compact returnFocusTo="team-drawer-agent" />}
            {hasAdminAccess && row.profile?.automation_enabled && row.kind !== 'person' &&
                <TeamRecordLink guard={guard} target={{ tab: 'connect', profileId: row.profile.id }}>{t('teamPage.connectAnother')}</TeamRecordLink>}
            {hasAdminAccess && <MemberTeamConnections row={row} accountName={id => quotaFor(id)?.name} />}
        </section>
    );
};

function MemberTeamConnections({ row, accountName }: { row: DirectoryRow; accountName: (id: number) => string | undefined }) {
    const targets = useTeamTargets(true);
    const teams = targets.data?.filter(team => team.members?.some(member => row.actors.some(entry => entry.actor.id === member.actor_id))) ?? [];
    if (!teams.length) return <WaitingConnection row={row} accountName={accountName} />;
    return teams.map(team => <WaitingConnection key={team.topology_key} row={row} accountName={accountName}
        topologyKey={team.topology_key} name={teamLabel(team, targets.data ?? [])} />);
}

/**
 * The connection steps of an agent that still waits for its runtime's acknowledgement. They come from the
 * team status, not from the Connect page, so they stay reachable after Connect was left.
 */
const WaitingConnection = ({ row, topologyKey, name, accountName }: {
    row: DirectoryRow; topologyKey?: string; name?: string; accountName: (id: number) => string | undefined;
}) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { status, manifest, waiting } = useWaitingAgents(hasAdminAccess, { topologyKey });
    // The actor the operator chose, or whose check was asked for, stays shown by its id: a status refresh never moves the
    // open steps to a sibling, and a check that finds it connected takes it out of the waiting list without closing them.
    const [chosen, setChosen] = useState<{ actorId: number; member: AgentTeamMemberSpec } | null>(null);
    // Waiting actors are matched to this row's roster actors by actor id, never by name: actors of one profile can share a name.
    const choices = waiting.flatMap(item => {
        const entry = row.actors.find(actor => actor.actor.id === item.memberStatus.actor_id);
        return entry ? [{ entry, member: item.member }] : [];
    });
    const kept = chosen && row.actors.some(actor => actor.actor.id === chosen.actorId) ? chosen : null;
    const open = kept
        ? { actorId: kept.actorId, member: choices.find(choice => choice.entry.actor.id === kept.actorId)?.member ?? kept.member }
        : choices.length === 1 ? { actorId: choices[0].entry.actor.id, member: choices[0].member } : null;
    if (!manifest) return null;
    const openEntry = open ? row.actors.find(actor => actor.actor.id === open.actorId) : undefined;
    // An open actor that is no longer waiting (its check found it connected) stays in the selector beside the actors that still wait.
    const options = open && openEntry && !choices.some(choice => choice.entry.actor.id === open.actorId)
        ? [...choices, { entry: openEntry, member: open.member }].sort((a, b) => row.actors.indexOf(a.entry) - row.actors.indexOf(b.entry)) : choices;
    const memberStatus = open && !status.isError ? status.data?.members.find(item => item.actor_id === open.actorId) : undefined;
    const label = (actor: AgentActorRosterItem) => rosterActorLabel(actor, key => t(key));
    return <>
        {(choices.length > 0 || kept) && <section aria-label={name ?? t('agentTeamSetup.connect.resumeHeadingPage')} className="space-y-3 border-t border-border pt-4">
            <h3 className="text-sm font-semibold text-content-primary">
                {open
                    ? t('agentTeamSetup.connect.resumeHeading', { actor: actorIdentityLabel({ displayName: openEntry?.actor.display_name || open.member.display_name, actorName: open.member.actor_name }) })
                    : t('agentTeamSetup.connect.resumeHeadingPage')}
            </h3>
            <p className="text-sm text-content-secondary">{t('agentTeamSetup.connect.resumeStatus')}</p>
            {options.length > 1 && (
                <div role="group" aria-label={t('agentTeamSetup.connect.drawerChoose')} className="flex flex-wrap gap-2">
                    {options.map(choice => (
                        <Button key={choice.entry.actor.id} size="sm" variant={open?.actorId === choice.entry.actor.id ? 'primary' : 'secondary'}
                            aria-pressed={open?.actorId === choice.entry.actor.id}
                            onClick={() => setChosen({ actorId: choice.entry.actor.id, member: choice.member })}>
                            {label(choice.entry.actor)}
                        </Button>
                    ))}
                </div>
            )}
            {options.length > 1 && !open && <p className="text-sm text-content-secondary">{t('agentTeamSetup.connect.drawerChooseHint')}</p>}
            {open && (
                <div key={open.actorId} className="space-y-3">
                    {topologyKey && <TeamRecordLink target={{ tab: 'connect', team: topologyKey, actor: open.member.actor_key }}>
                        {t('teamPage.connectAgent')}
                    </TeamRecordLink>}
                    <ConnectionSteps manifest={manifest} member={open.member} memberStatus={memberStatus}
                        checking={status.isFetching} checkedAt={Math.max(status.dataUpdatedAt, status.errorUpdatedAt) || undefined} checkFailed={status.isError}
                        onCheck={() => { setChosen({ actorId: open.actorId, member: open.member }); void status.refetch(); }} />
                </div>
            )}
        </section>}
        {!status.isError && row.actors.flatMap(entry => {
            const member = status.data?.members.find(item => item.actor_id === entry.actor.id && typeof item.primary_pm === 'boolean');
            return member ? [<PMHarnessPanel key={entry.actor.id} actorId={entry.actor.id}
                actorName={label(entry.actor)} server={manifest.server_url} accountName={accountName(entry.actor.id)} />] : [];
        })}
    </>;
};

/**
 * A connection and a model as the status says: the shared team state with what remains to do, or last contact
 * and its time basis where the team status does not cover the agent; Unknown when the roster could not be read.
 */
const StatusList = ({ status, lastSeenAt }: { status: AgentStatus; lastSeenAt?: string | null }) => {
    const { t, i18n } = useTranslation();
    const { connection } = status;
    return (
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
            <dt className="text-content-secondary">{t('teamPage.columns.connection')}</dt>
            <dd data-connection-basis={connection.basis}>
                {/* A resumable member's next step and identity condition are stated once, with its connection steps below. */}
                {connection.basis === 'team' && !connection.member.resumable
                    ? <MemberConnectionSummary connection={connection.member} /> : t(connectionLabelKey(connection))}
                {connection.basis === 'roster' && <span className="block text-xs text-content-secondary">{t('teamPage.lastContactNote')}</span>}
            </dd>
            {lastSeenAt && statusKnown(status) && (
                <>
                    <dt className="text-content-secondary">{t('teamProfiles.lastSeen')}</dt>
                    <dd>{formatDateTime(lastSeenAt, i18n.language)}</dd>
                </>
            )}
            <dt className="text-content-secondary">{t('teamPage.columns.model')}</dt>
            <dd>{status.model === undefined ? t('teamPage.unknown') : status.model ? modelName(status.model, effort => t(`modelAdministration.effort_${effort}`)) : t('teamPage.noModel')}</dd>
        </dl>
    );
};

/** One actor's connection, when it was last seen, its default model and every model it may use. */
const ActorBinding = ({ entry, guard, account }: { account?: SupplierAccount; entry: DirectoryActor; guard?: ReturnType<typeof useDraftDismissal>['request'] }) => {
    const { t, i18n } = useTranslation();
    const allocation = account?.cost_limits?.allocations.find(item => item.actor_id === entry.actor.id);
    const remaining = formatQuotaAmount(toNumber(allocation?.remaining), account?.quota_unit, account?.currency, i18n.language);
    const bindings = statusKnown(entry.status) ? entry.actor.eligible_model_bindings : [];
    return (
        <>
            {entry.role && <p className="text-sm">
                {t('teamPage.columns.role')} · {entry.controller ? t(`teamPage.controller.${entry.controller}`) : t(`teamPage.roles.${entry.role}`)}
                {entry.teamName && ` · ${entry.teamName}`}
            </p>}
            {entry.role === 'pm' && <p className="text-sm text-content-secondary" data-testid="pm-execution-rule">{t('teamPage.pmExecutionRule')}</p>}
            <StatusList status={entry.status} lastSeenAt={entry.actor.last_seen_at} />
            <TeamRecordLink guard={guard} target={{ tab: 'quotas', actorId: entry.actor.id, accountId: account?.id }}>{account?.name ?? t('teamPage.actorQuota')}{account?.kind === 'api' && account.state === 'active' && ` · ${t('quotaAdmin.limits.setAllocation')}`}</TeamRecordLink>
            {remaining !== null && <p className="text-sm">{t('quotaAdmin.limits.remaining')} · {remaining}</p>}
            {allocation?.limit_reached && <p className="text-sm text-feedback-warning-foreground">{t('quotaAdmin.limits.allocationReached')}</p>}
            <IdentityChangeRemedy actorId={entry.actor.id} />
            <details className="text-sm">
                <summary className="cursor-pointer">{t('taskRouting.workload')}</summary>
                <p>{t('agentTeamSetup.queueEvidence', { queued: entry.actor.queued_assignments,
                    accepted: entry.actor.accepted_assignments, running: entry.actor.running_runs })}</p>
            </details>
            {bindings.length > 0 && (
                <ul className="space-y-1 text-sm" aria-label={t('teamProfiles.modelBinding')}>
                    {bindings.map(binding => (
                        <li key={binding.id} className="flex flex-wrap items-center gap-2">
                            <TeamRecordLink guard={guard} target={{ tab: 'models', bindingId: binding.id }}>{binding.model_catalog ? modelName(binding, effort => t(`modelAdministration.effort_${effort}`)) : binding.model_catalog_key}</TeamRecordLink>
                            {binding.model_catalog && <span className="text-content-secondary">{binding.model_catalog.provider}</span>}
                            {binding.is_default && <span className="text-content-secondary">· {t('teamProfiles.defaultModel')}</span>}
                        </li>
                    ))}
                </ul>
            )}
        </>
    );
};

/**
 * The drawer for one person or agent: profile, capabilities, default availability and, for an agent, its model.
 * A row without a profile (an agent that has not been given one) is handled apart, so this drawer never
 * offers to create an unrelated person for it.
 */
export const TeamProfileManager = ({ row, ...drawer }: TeamProfileManagerProps) => {
    if (row === null) return <ProfileDrawer row={null} initial={null} {...drawer} />;
    if (row.profile === null) return <AgentWithoutProfileDrawer row={row} {...drawer} />;
    return <ObservedProfileDrawer row={row} profileId={row.profile.id} {...drawer} />;
};

/** Reads the profile first, so the form and the revisions it will be saved at come from the same observation. */
const ObservedProfileDrawer = ({ row, profileId, onClose, onCreated, fallbackFocusRef }: TeamProfileManagerProps & { row: DirectoryRow; profileId: number }) => {
    const { t } = useTranslation();
    const [initial, setInitial] = useState<ObservedProfile | null>(null);
    const [failure, setFailure] = useState<unknown>(null);

    const load = useCallback(() => {
        setFailure(null);
        planningInputService.readInitial<TeamMemberProfile>('profile', profileId).then(
            observed => setInitial(observed),
            cause => setFailure(cause),
        );
    }, [profileId]);

    useEffect(() => { queueMicrotask(load); }, [load]);

    if (initial) {
        return <ProfileDrawer row={row} initial={initial} onClose={onClose} onCreated={onCreated} fallbackFocusRef={fallbackFocusRef} />;
    }
    return (
        <SlideOverDrawer open onClose={onClose} title={row.name} subtitle={[t(`teamPage.kinds.${row.kind}`), profileBeneath(row) && t('agentTeamSetup.connect.profileName', { name: profileBeneath(row) })].filter(Boolean).join(' · ')} fallbackFocusRef={fallbackFocusRef}>
            <div className="space-y-6 p-5">
                {failure === null
                    ? <p role="status" className="text-sm text-content-secondary">{t('common.loading')}</p>
                    : <QueryErrorState error={failure} onRetry={load} />}
                {row.kind !== 'person' && <AgentSection row={row} />}
            </div>
        </SlideOverDrawer>
    );
};

/**
 * The profiles an agent without one can be linked to: those routing can give it work through. That is an agent or
 * hybrid profile with automation on and every assignment mode of the agent's role; when the role has no known
 * modes, any mode at all. A person's profile is never offered, even when another agent already uses it.
 */
const reusableProfiles = (directory: DirectoryRow[], modes: readonly TeamMemberAssignmentMode[] | undefined) => directory
    .filter((entry): entry is DirectoryRow & { profile: TeamMemberProfile } => entry.profile !== null
        && (entry.profile.profile_kind === 'agent' || entry.profile.profile_kind === 'hybrid')
        && entry.profile.automation_enabled
        && (modes ? modes.every(mode => entry.profile?.assignment_modes.includes(mode)) : entry.profile.assignment_modes.length > 0))
    .sort((a, b) => rowProfileName(a).localeCompare(rowProfileName(b)) || a.profile.id - b.profile.id);

/** The choice for an agent without a profile: an existing profile by id, or a new profile created for it. */
type ProfileChoice = { kind: 'existing'; profileId: number } | { kind: 'new' };

/**
 * An agent that has no profile yet: say so, and offer the reusable profiles it can share as well as a new
 * profile of its own. Before saving, the drawer names the exact agent and profile and says which agents
 * already use that profile; their links are never changed.
 */
const AgentWithoutProfileDrawer = ({ row, directory = [], onClose, onCreated, fallbackFocusRef }: TeamProfileManagerProps & { row: DirectoryRow }) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const invalidate = useInvalidateTeam();
    const [error, setError] = useState<string | null>(null);
    // If linking fails after the profile exists, a retry links it instead of creating a second one.
    const [createdProfile, setCreatedProfile] = useState<{ id: number; name: string } | null>(null);
    const createdProfileId = createdProfile?.id ?? null;
    const actor: AgentActorRosterItem | null = row.actors[0]?.actor ?? null;
    const roleModes = actor ? ASSIGNMENT_MODES_FOR_ROLE[actor.role] : undefined;
    const reusable = reusableProfiles(directory, roleModes);
    const [picked, setPicked] = useState<ProfileChoice | null>(null);
    // With nothing to reuse, creating a profile is the only path. A profile created by an earlier attempt holds the choice.
    const choice: ProfileChoice | null = createdProfileId !== null || reusable.length === 0 ? { kind: 'new' } : picked;
    const chosenRow = choice?.kind === 'existing' ? reusable.find(entry => entry.profile.id === choice.profileId) ?? null : null;
    const actorLabel = actor ? rosterActorLabel(actor, key => t(key)) : row.name;
    const newProfileName = actor ? actorName(actor).trim() : rowProfileName(row);

    // A picked profile, or a created profile that is not linked yet, is not dropped silently on Close or Escape.
    const guard = useDraftDismissal(onClose);
    const { setDirty } = guard;
    const [linked, setLinked] = useState(false);
    const unsaved = !linked && ((reusable.length > 0 && picked !== null) || createdProfileId !== null);
    useEffect(() => { setDirty(unsaved); }, [setDirty, unsaved]);

    // Why a save stopped, and what it left behind: nothing, or the profile an earlier attempt created and could not link.
    const stopped = (reason: string, { cause, next }: { cause?: unknown; next?: string } = {}) => new LinkStoppedError([
        reason,
        createdProfile ? t('teamProfiles.createdProfileUnlinked', { profile: createdProfile.name }) : t('teamProfiles.nothingChanged'),
        next ?? '',
        cause === undefined ? '' : getApiErrorMessage(cause, ''),
    ].filter(Boolean).join(' '));

    // Pending shows on the save button and locks the choice; every failure, including a stop before anything
    // changed, is stated inline above the drawer content.
    // feedback-policy: mutation pending,inline
    const linkMutation = useMutation({
        mutationFn: async (target: ProfileChoice) => {
            if (!actor) throw new Error('Agent not found');
            // The roster is read again first: an agent that was linked or removed meanwhile is left as it is.
            let roster: AgentActorRosterItem[];
            try {
                roster = await agentService.getActorRoster(true, true);
            } catch (cause) {
                throw stopped(t('teamProfiles.linkCheckFailed'), { cause });
            }
            const current = roster.find(item => item.id === actor.id);
            if (!current) throw stopped(t('teamProfiles.linkActorGone', { agent: actorLabel }));
            const intended = target.kind === 'existing' ? target.profileId : createdProfileId;
            if (current.profile_id != null) {
                if (current.profile_id === intended) return current.profile_id;
                throw stopped(t('teamProfiles.linkConflict', { agent: actorLabel }), { next: t('teamProfiles.linkConflictNext') });
            }
            if (target.kind === 'existing') {
                try {
                    await agentService.linkActorProfile(actor.id, target.profileId);
                } catch (cause) {
                    throw stopped(t('teamProfiles.failedLinkExisting'), { cause });
                }
                return target.profileId;
            }
            let profileId = createdProfileId;
            if (profileId === null) {
                const profile = await teamService.createProfile({
                    ...emptyProfileForm,
                    seed_key: null,
                    display_name: newProfileName,
                    email: null,
                    headline: null,
                    summary: null,
                    notes: null,
                    profile_kind: 'agent',
                    assignment_modes: roleModes ? [...roleModes] : [],
                });
                profileId = profile.id;
                setCreatedProfile({ id: profile.id, name: profile.display_name });
            }
            try {
                await agentService.linkActorProfile(actor.id, profileId);
            } catch (cause) {
                throw new LinkProfileError(cause);
            }
            return profileId;
        },
        onSuccess: async profileId => {
            // The agent is linked, so moving on to its profile leaves nothing unsaved behind.
            setDirty(false);
            setLinked(true);
            await invalidate();
            onCreated(profileId);
        },
        onError: err => setError(err instanceof LinkProfileError
            ? `${t('teamProfiles.failedLinkProfile')} ${getApiErrorMessage(err.cause, '')}`.trim()
            : err instanceof LinkStoppedError ? err.message : getApiErrorMessage(err, t('teamProfiles.failedSaveProfile'))),
    });

    // The agents that already use a profile, named the same way as everywhere else on the Team page.
    const usersOf = (entry: DirectoryRow) => entry.actors.map(other => rosterActorLabel(other.actor, key => t(key))).join('; ');
    const choiceBusy = linkMutation.isPending || createdProfileId !== null;
    const pick = (next: ProfileChoice | null) => { setError(null); setPicked(next); };
    // An existing profile that left the directory since it was picked can no longer be described, so it cannot be saved.
    const ready = choice !== null && (choice.kind === 'new' || chosenRow !== null);

    return (
        <>
        <SlideOverDrawer open onClose={guard.requestClose} title={row.name} subtitle={[t(`teamPage.kinds.${row.kind}`), profileBeneath(row) && t('agentTeamSetup.connect.profileName', { name: profileBeneath(row) })].filter(Boolean).join(' · ')} fallbackFocusRef={fallbackFocusRef}
            footer={<div className="flex justify-end"><Button type="button" variant="ghost" onClick={guard.requestClose}>{t('actions.close')}</Button></div>}>
            <div className="space-y-6 p-5">
                {error && <div className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground" role="alert">{error}</div>}
                <AgentSection row={row} guard={guard.request} />
                <section aria-labelledby="team-drawer-no-profile" className="space-y-3">
                    <h3 id="team-drawer-no-profile" tabIndex={-1} className="text-sm font-semibold text-content-primary">{t('teamProfiles.profile')}</h3>
                    <p className="text-sm text-content-secondary">{t('teamProfiles.noProfileYet')}</p>
                    {!hasAdminAccess && <AdminLockedSurface surface="profileLink" headingLevel={4} compact returnFocusTo="team-drawer-no-profile" />}
                    {reusable.length > 0 && (
                        <fieldset className="space-y-2 rounded-md border border-border-subtle p-3" disabled={choiceBusy || !hasAdminAccess || !actor}>
                            <legend className="px-1 text-sm font-medium text-content-primary">{t('teamProfiles.chooseProfileFor', { agent: actorLabel })}</legend>
                            {reusable.map(entry => (
                                <div key={entry.profile.id} className="text-sm">
                                    <label className="flex items-center gap-2 font-medium text-content-primary">
                                        <input type="radio" name="team-drawer-profile-choice" className="h-4 w-4 border-border-strong text-action focus:ring-focus"
                                            aria-describedby={`team-drawer-profile-${entry.profile.id}-users`}
                                            checked={choice?.kind === 'existing' && choice.profileId === entry.profile.id}
                                            onChange={() => pick({ kind: 'existing', profileId: entry.profile.id })} />
                                        {rowProfileName(entry)}
                                    </label>
                                    <p id={`team-drawer-profile-${entry.profile.id}-users`} className="pl-6 text-content-secondary">
                                        {entry.actors.length > 0 ? t('teamProfiles.profileUsedBy', { agents: usersOf(entry) }) : t('teamProfiles.profileUnused')}
                                    </p>
                                </div>
                            ))}
                            <div className="border-t border-border pt-2 text-sm">
                                <label className="flex items-center gap-2 font-medium text-content-primary">
                                    <input type="radio" name="team-drawer-profile-choice" className="h-4 w-4 border-border-strong text-action focus:ring-focus"
                                        aria-describedby="team-drawer-profile-new-hint"
                                        checked={choice?.kind === 'new'} onChange={() => pick({ kind: 'new' })} />
                                    {t('teamProfiles.newProfileOption')}
                                </label>
                                <p id="team-drawer-profile-new-hint" className="pl-6 text-content-secondary">{t('teamProfiles.newProfileOptionHint', { name: newProfileName })}</p>
                            </div>
                        </fieldset>
                    )}
                    {ready && actor && (
                        <div className="space-y-2 rounded-md border border-border-subtle p-3" role="group" aria-label={t('teamProfiles.linkReview')}>
                            <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
                                <dt className="text-content-secondary">{t('teamProfiles.linkReviewAgent')}</dt>
                                <dd className="text-content-primary">{actorLabel}</dd>
                                <dt className="text-content-secondary">{t('teamProfiles.linkReviewProfile')}</dt>
                                <dd className="text-content-primary">
                                    {chosenRow ? rowProfileName(chosenRow) : t('teamProfiles.linkReviewNewProfile', { name: newProfileName })}
                                </dd>
                            </dl>
                            <p className="text-sm text-content-secondary">
                                {chosenRow === null ? t('teamProfiles.linkEffectNew', { agent: actorLabel, name: newProfileName })
                                    : chosenRow.actors.length > 0 ? t('teamProfiles.linkEffectShared', { agent: actorLabel, profile: rowProfileName(chosenRow), agents: usersOf(chosenRow) })
                                        : t('teamProfiles.linkEffectUnused', { agent: actorLabel, profile: rowProfileName(chosenRow) })}
                            </p>
                            {chosenRow?.profile.profile_kind === 'hybrid' && (
                                <p className="text-sm text-content-secondary">{t('teamProfiles.linkEffectHybrid', { agent: actorLabel, profile: rowProfileName(chosenRow) })}</p>
                            )}
                            {chosenRow && !roleModes && <p className="text-sm text-content-secondary">{t('teamProfiles.linkRoutingUnconfirmed')}</p>}
                            <p className="text-sm text-content-secondary">{t('teamProfiles.linkEffectNothingRemoved', { agent: actorLabel })}</p>
                        </div>
                    )}
                    <div className="flex flex-wrap gap-2">
                        <Button type="button" variant="secondary" disabled={!hasAdminAccess || !actor || !ready} isLoading={linkMutation.isPending}
                            onClick={() => { if (!choice) return; setError(null); linkMutation.mutate(choice); }}>
                            {choice?.kind !== 'existing' && <Plus className="h-4 w-4" aria-hidden="true" />}
                            {choice?.kind === 'existing' ? t('teamProfiles.linkExistingProfile') : t('teamProfiles.createLinkProfile')}
                        </Button>
                        {reusable.length > 0 && picked !== null && !choiceBusy && (
                            <Button type="button" variant="ghost" onClick={() => pick(null)}>{t('teamProfiles.clearProfileChoice')}</Button>
                        )}
                    </div>
                </section>
            </div>
        </SlideOverDrawer>
        <DraftDismissalDialog guard={guard} title={t('teamProfiles.unsavedTitle')} />
        </>
    );
};

class LinkProfileError extends Error {
    constructor(cause: unknown) { super('Linking the profile failed', { cause }); }
}

/** Linking stopped before the agent was linked; the message says why and what, if anything, was left behind. */
class LinkStoppedError extends Error {}

interface ProfileDrawerProps {
    row: DirectoryRow | null;
    /** The observation the form is filled from; absent when a person is being added. */
    initial: ObservedProfile | null;
    onClose: () => void;
    onCreated: (profileId: number) => void;
    fallbackFocusRef?: RefObject<HTMLElement | null>;
}

const ProfileDrawer = ({ row, initial, onClose, onCreated, fallbackFocusRef }: ProfileDrawerProps) => {
    const { t } = useTranslation();
    const profileId = initial?.resource.id ?? null;
    const [profileForm, setProfileForm] = useState<TeamMemberProfileCreate>(
        () => (initial ? formFromProfile(initial.resource) : emptyProfileForm),
    );
    const [base, setBase] = useState<FormBase | null>(
        () => (initial ? { fields: formFromProfile(initial.resource), revisions: initial.expected_revisions } : null),
    );
    const [skillForm, setSkillForm] = useState<TeamMemberProfileSkillCreate>(emptySkillForm);
    const [editingSkillId, setEditingSkillId] = useState<number | null>(null);
    const [skillFormOpen, setSkillFormOpen] = useState(false);
    const skillEditButtons = useRef(new Map<number, HTMLButtonElement>());
    const addSkillButton = useRef<HTMLButtonElement>(null);
    const focusAddSkillOnOpen = useRef(false);
    const [skillSaved, setSkillSaved] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);
    const { requestConfirmation, confirmationDialog } = useConfirmDialog();
    const context: ProfileContext = usePlanningObservation<TeamMemberProfile>();
    const current = context.observation ?? initial;
    const guard = useDraftDismissal(onClose);
    const { setDirty } = guard;

    const skills: TeamMemberProfileSkill[] = current?.resource.skills ?? [];
    const agent = row ? row.kind !== 'person' : false;
    const { hasAdminAccess } = useAdminAccess();
    // A read-only session reads the profile; saving, deleting and changing capabilities are off with the reason.
    const readOnly = useReadOnly();
    const [mergeOpen, setMergeOpen] = useState(false);
    const [mergedNotice, setMergedNotice] = useState<string | null>(null);
    const saving = context.loading;

    // Only what no save has stored counts: the profile fields against what was observed, and a capability
    // form that is open with values not yet saved. Capabilities and the calendar save on their own.
    const editedSkill = editingSkillId !== null ? skills.find(skill => skill.id === editingSkillId) : undefined;
    const skillBaseline: TeamMemberProfileSkillCreate = editedSkill ? {
        skill_key: editedSkill.skill_key, skill_name: editedSkill.skill_name, category: editedSkill.category || '',
        level: editedSkill.level, interest: editedSkill.interest, is_weakness: editedSkill.is_weakness,
        keywords_json: editedSkill.keywords_json || [], notes: editedSkill.notes || '',
    } : emptySkillForm;
    const profileEdited = !sameFields(profileForm, base?.fields ?? emptyProfileForm);
    const skillEdited = skillFormOpen && JSON.stringify(skillForm) !== JSON.stringify(skillBaseline);
    const unsaved = profileEdited || skillEdited;
    useEffect(() => { setDirty(unsaved); }, [setDirty, unsaved]);

    /**
     * Reads the profile again. After a save the form shows what was stored. After a capability change
     * the saved revisions move on only if nobody else changed the profile fields in the meantime, so a
     * later save of an out-of-date form is still refused. Keeping a draft is the explicit way to move on.
     */
    const refresh = async (id: number, mode: 'saved' | 'capability' | 'keepDraft') => {
        const fresh = await context.read('profile', id, true);
        if (!fresh) return;
        const fields = formFromProfile(fresh.resource);
        if (mode === 'saved') {
            setProfileForm(fields);
            setBase({ fields, revisions: fresh.expected_revisions });
        } else if (mode === 'keepDraft') {
            setBase({ fields, revisions: fresh.expected_revisions });
        } else {
            setBase(previous => (previous && sameFields(previous.fields, fields) ? { fields, revisions: fresh.expected_revisions } : previous));
        }
    };

    const invalidate = useInvalidateTeam();

    const createProfileMutation = useMutation({
        mutationFn: (data: TeamMemberProfileCreate) => teamService.createProfile(data),
        meta: { success: data => feedbackMessage(t, 'created', 'profile', (data as { display_name?: string }).display_name) } satisfies MutationFeedbackMeta,
        onSuccess: async profile => {
            await invalidate();
            // The profile is stored, so moving on to it is not leaving a draft behind.
            setDirty(false);
            onCreated(profile.id);
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedSaveProfile'))),
    });

    const updateProfileMutation = useMutation({
        mutationFn: ({ id, data }: { id: number; data: TeamMemberProfileUpdate; saved: TeamMemberProfileCreate }) => teamService.updateProfile(id, data, base!.revisions),
        meta: { success: data => feedbackMessage(t, 'saved', 'profile', (data as { display_name?: string }).display_name) } satisfies MutationFeedbackMeta,
        onSuccess: async (_data, variables) => {
            // What was saved is the new baseline at once, so the form is not "unsaved" while the re-read runs or if it fails.
            setBase(previous => (previous ? { ...previous, fields: variables.saved } : previous));
            await invalidate();
            void refresh(variables.id, 'saved');
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedSaveProfile'))),
    });

    const deleteProfileMutation = useMutation({
        mutationFn: ({ id, revisions }: { id: number; revisions: Record<number, number> }) => teamService.deleteProfile(id, revisions),
        meta: { success: () => feedbackMessage(t, 'deleted', 'profile', row ? rowProfileName(row) : undefined) } satisfies MutationFeedbackMeta,
        onSuccess: async () => {
            await invalidate();
            guard.complete();
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedDeleteProfile'))),
    });

    const closeSkillForm = () => {
        const returnTo = editingSkillId;
        setSkillForm(emptySkillForm);
        setEditingSkillId(null);
        setSkillFormOpen(false);
        // Hand focus back to the capability whose edit form was open, or to Add capability after adding one,
        // so keyboard users stay on the intended control.
        if (returnTo !== null) skillEditButtons.current.get(returnTo)?.focus();
        else focusAddSkillOnOpen.current = true;
    };

    useEffect(() => {
        if (skillFormOpen || !focusAddSkillOnOpen.current) return;
        focusAddSkillOnOpen.current = false;
        addSkillButton.current?.focus();
    }, [skillFormOpen]);

    const createSkillMutation = useMutation({
        mutationFn: ({ id, data }: { id: number; data: TeamMemberProfileSkillCreate }) => teamService.createProfileSkill(id, data, current!.expected_revisions),
        onSuccess: async (_data, variables) => {
            await invalidate();
            void refresh(variables.id, 'capability');
            setSkillSaved(t('teamProfiles.capabilitySaved'));
            closeSkillForm();
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedSaveSkill'))),
    });

    const updateSkillMutation = useMutation({
        mutationFn: ({ id, skillId, data }: { id: number; skillId: number; data: TeamMemberProfileSkillCreate }) => teamService.updateProfileSkill(id, skillId, data, current!.expected_revisions),
        onSuccess: async (_data, variables) => {
            await invalidate();
            void refresh(variables.id, 'capability');
            setSkillSaved(t('teamProfiles.capabilitySaved'));
            closeSkillForm();
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedSaveSkill'))),
    });

    const deleteSkillMutation = useMutation({
        mutationFn: ({ id, skillId, revisions }: { id: number; skillId: number; revisions: Record<number, number> }) => teamService.deleteProfileSkill(id, skillId, revisions),
        onSuccess: async (_data, variables) => {
            await invalidate();
            void refresh(variables.id, 'capability');
            setSkillSaved(t('teamProfiles.capabilityDeleted'));
        },
        onError: err => setError(getApiErrorMessage(err, t('teamProfiles.failedDeleteSkill'))),
    });

    const submitProfile = (event: React.FormEvent) => {
        event.preventDefault();
        setError(null);
        const data: TeamMemberProfileCreate = {
            ...profileForm,
            seed_key: optionalText(profileForm.seed_key),
            display_name: profileForm.display_name.trim(),
            email: optionalText(profileForm.email),
            headline: optionalText(profileForm.headline),
            summary: optionalText(profileForm.summary),
            notes: optionalText(profileForm.notes),
        };
        if (profileId !== null) {
            if (!base || context.loading) return;
            const updateData: TeamMemberProfileUpdate = {
                display_name: data.display_name,
                email: data.email,
                headline: data.headline,
                summary: data.summary,
                notes: data.notes,
                automation_enabled: data.automation_enabled,
                profile_kind: data.profile_kind,
                assignment_modes: data.assignment_modes,
            };
            updateProfileMutation.mutate({ id: profileId, data: updateData, saved: profileForm });
        } else {
            createProfileMutation.mutate(data);
        }
    };

    const toggleAssignmentMode = (mode: TeamMemberAssignmentMode, checked: boolean) => {
        setProfileForm(current => ({
            ...current,
            assignment_modes: checked
                ? current.assignment_modes.includes(mode) ? current.assignment_modes : [...current.assignment_modes, mode]
                : current.assignment_modes.filter(item => item !== mode),
        }));
    };

    const submitSkill = (event: React.FormEvent) => {
        event.preventDefault();
        if (profileId === null || !current || context.loading) return;
        setError(null);
        setSkillSaved(null);
        const skillName = skillForm.skill_name.trim();
        const data = {
            ...skillForm,
            skill_name: skillName,
            skill_key: skillForm.skill_key.trim() || skillKeyFromName(skillName),
            category: optionalText(skillForm.category),
            keywords_json: skillForm.keywords_json,
            notes: optionalText(skillForm.notes),
        };
        if (editingSkillId) updateSkillMutation.mutate({ id: profileId, skillId: editingSkillId, data });
        else createSkillMutation.mutate({ id: profileId, data });
    };

    const editSkill = (skill: TeamMemberProfileSkill) => {
        setSkillSaved(null);
        setEditingSkillId(skill.id);
        setSkillFormOpen(true);
        setSkillForm({
            skill_key: skill.skill_key,
            skill_name: skill.skill_name,
            category: skill.category || '',
            level: skill.level,
            interest: skill.interest,
            is_weakness: skill.is_weakness,
            keywords_json: skill.keywords_json || [],
            notes: skill.notes || '',
        });
    };

    const confirmProfileDelete = async () => {
        if (profileId === null) return;
        try {
            const observed = await planningInputService.readInitial<TeamMemberProfile>('profile', profileId);
            requestConfirmation({ title: t('actions.delete'), description: t('teamProfiles.deleteProfileConfirm', { name: observed.resource.display_name }),
                confirmLabel: t('actions.delete'), cancelLabel: t('actions.cancel'), closeLabel: t('actions.close'),
                onConfirm: () => deleteProfileMutation.mutateAsync({ id: profileId, revisions: observed.expected_revisions }) });
        } catch (cause) { setError(getApiErrorMessage(cause, t('teamProfiles.failedDeleteProfile'))); }
    };

    const confirmSkillDelete = async (skill: TeamMemberProfileSkill) => {
        if (profileId === null) return;
        setSkillSaved(null);
        try {
            const observed = await planningInputService.readInitial<TeamMemberProfile>('profile', profileId);
            const current = observed.resource.skills.find(item => item.id === skill.id);
            if (!current) return;
            requestConfirmation({ title: t('actions.delete'), description: current.skill_name,
                confirmLabel: t('actions.delete'), cancelLabel: t('actions.cancel'), closeLabel: t('actions.close'),
                onConfirm: () => deleteSkillMutation.mutateAsync({ id: profileId, skillId: skill.id, revisions: observed.expected_revisions }) });
        } catch (cause) { setError(getApiErrorMessage(cause, t('teamProfiles.failedDeleteSkill'))); }
    };

    const summaryLine = (skill: TeamMemberProfileSkill) => {
        const summary = t('teamProfiles.skillSummary', { category: skill.category || t('teamProfiles.uncategorized'), level: skill.level, interest: skill.interest });
        return skill.is_weakness ? t('teamProfiles.skillSummaryWeakness', { summary }) : summary;
    };

    const formId = 'team-profile-form';
    const newCopy = `teamProfiles.newProfile.${profileForm.profile_kind}`;
    const title = row ? row.name : t(`${newCopy}.title`);

    return (
        <>
        <SlideOverDrawer
            open
            onClose={guard.requestClose}
            fallbackFocusRef={fallbackFocusRef}
            title={title}
            subtitle={row ? [t(`teamPage.kinds.${row.kind}`), profileBeneath(row) && t('agentTeamSetup.connect.profileName', { name: profileBeneath(row) })].filter(Boolean).join(' · ') : t(`${newCopy}.subtitle`)}
            footer={(
                <div className="space-y-2">
                    {profileId !== null && <p id="team-drawer-footer-scope" className="text-xs text-content-tertiary">{t('teamProfiles.footerScope')}</p>}
                    <div className="flex justify-between gap-2">
                        {profileId !== null ? (
                            <DisabledControl reason={readOnly.reason}>
                                {props => <Button {...props} type="button" variant="ghost" className="text-feedback-danger-foreground" onClick={() => void confirmProfileDelete()}>
                                    <Trash2 className="h-4 w-4" aria-hidden="true" />
                                    {t('actions.delete')}
                                </Button>}
                            </DisabledControl>
                        ) : <span />}
                        <div className="flex gap-2">
                            <Button type="button" variant="ghost" aria-describedby={profileId !== null ? 'team-drawer-footer-scope' : undefined} onClick={guard.requestClose}>{t('actions.cancel')}</Button>
                            <DisabledControl reason={readOnly.reason} disabled={saving}>
                                {props => <Button {...props} type="submit" form={formId}
                                    isLoading={createProfileMutation.isPending || updateProfileMutation.isPending}>
                                    {profileId !== null ? t('teamProfiles.save') : t(`${newCopy}.action`)}
                                </Button>}
                            </DisabledControl>
                        </div>
                    </div>
                </div>
            )}
        >
            <div className="space-y-6 p-5">
                {context.loading && <p role="status" className="text-sm text-content-secondary">{t('common.loading')}</p>}
                {Boolean(context.error) && (
                    <QueryErrorState error={context.error} onRetry={() => { if (profileId !== null) void context.read('profile', profileId, true); }} />
                )}
                {error && (
                    <div className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground" role="alert">
                        {error}
                        {profileId !== null && (
                            <Button type="button" size="sm" variant="secondary" onClick={() => { void refresh(profileId, 'keepDraft'); }}>
                                {t('taskEditor.keepDraftWithCurrentVersion')}
                            </Button>
                        )}
                    </div>
                )}

                <DisabledReason reason={readOnly.reason} />
                {agent && row && <AgentSection row={row} guard={guard.request} />}

                <form id={formId} onSubmit={submitProfile} className="space-y-3" aria-label={t('teamProfiles.profile')}>
                    <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="m-0 min-w-0 space-y-3 border-0 p-0">
                    <h3 className="text-sm font-semibold text-content-primary">{t('teamProfiles.profile')}</h3>
                    {profileId !== null && <p className="-mt-2 text-xs text-content-tertiary">{t('teamProfiles.profileSavesWithFooter')}</p>}
                    <Input
                        id="profile-seed-key"
                        aria-describedby="profile-seed-key-help"
                        label={t('teamProfiles.seedKey')}
                        value={profileForm.seed_key || ''}
                        onChange={event => setProfileForm({ ...profileForm, seed_key: event.target.value })}
                        placeholder={t('teamProfiles.seedKeyPlaceholder')}
                        readOnly={profileId !== null}
                    />
                    <p id="profile-seed-key-help" className="-mt-2 text-xs text-content-tertiary">
                        {profileId !== null ? t('teamProfiles.seedKeyImmutableHelp') : t('teamProfiles.seedKeyHelp')}
                    </p>
                    <Input label={t('teamProfiles.displayName')} value={profileForm.display_name} onChange={event => setProfileForm({ ...profileForm, display_name: event.target.value })} required />
                    <Input label={t('teamProfiles.email')} type="email" value={profileForm.email || ''} onChange={event => setProfileForm({ ...profileForm, email: event.target.value })} />
                    <Input label={t('teamProfiles.headline')} value={profileForm.headline || ''} onChange={event => setProfileForm({ ...profileForm, headline: event.target.value })} placeholder={t('teamProfiles.headlinePlaceholder')} />
                    <textarea
                        aria-label={t('teamProfiles.summaryPlaceholder')}
                        value={profileForm.summary || ''}
                        onChange={event => setProfileForm({ ...profileForm, summary: event.target.value })}
                        placeholder={t('teamProfiles.summaryPlaceholder')}
                        className="min-h-[80px] w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus"
                    />
                    <div className="field">
                        <label htmlFor="profile-kind" className="field-lbl">{t('teamProfiles.profileKind')}</label>
                        <Select
                            id="profile-kind"
                            className="input"
                            aria-describedby={profileId === null ? 'profile-kind-help' : undefined}
                            value={profileForm.profile_kind}
                            onChange={event => setProfileForm({ ...profileForm, profile_kind: event.target.value as TeamMemberProfileKind })}
                        >
                            {PROFILE_KINDS.map(kind => <option key={kind} value={kind}>{t(`teamProfiles.profileKinds.${kind}`)}</option>)}
                        </Select>
                        {profileId === null && (
                            <>
                                <p id="profile-kind-help" className="mt-1 text-xs text-content-tertiary">{t(`${newCopy}.guidance`)}</p>
                                <p role="status" className="sr-only">{title}</p>
                            </>
                        )}
                    </div>
                    <fieldset className="rounded-md border border-border-subtle p-3">
                        <legend className="px-1 text-sm font-medium text-content-primary">{t('teamProfiles.assignmentModes')}</legend>
                        <div className="mt-1 grid gap-2 sm:grid-cols-2">
                            {ASSIGNMENT_MODES.map(mode => (
                                <label key={mode} className="flex items-center gap-2 text-sm text-content-primary">
                                    <input
                                        type="checkbox"
                                        checked={profileForm.assignment_modes.includes(mode)}
                                        onChange={event => toggleAssignmentMode(mode, event.target.checked)}
                                        className="h-4 w-4 rounded border-border-strong text-action focus:ring-focus"
                                    />
                                    {t(`teamProfiles.assignmentModeOptions.${mode}`)}
                                </label>
                            ))}
                        </div>
                    </fieldset>
                    <div>
                        <label className="flex items-center gap-2 text-sm text-content-primary">
                            <input
                                type="checkbox"
                                aria-describedby="profile-automation-help"
                                checked={profileForm.automation_enabled}
                                onChange={event => setProfileForm({ ...profileForm, automation_enabled: event.target.checked })}
                                className="h-4 w-4 rounded border-border-strong text-action focus:ring-focus"
                            />
                            {t('teamProfiles.useForRecommendations')}
                        </label>
                        <p id="profile-automation-help" className="mt-1 text-xs text-content-tertiary">{t('teamProfiles.automationEligibilityHelp')}</p>
                    </div>
                    </fieldset>
                </form>

                {profileId !== null && (
                    <section aria-labelledby="team-drawer-capabilities" className="space-y-3">
                        <div className="flex items-center justify-between gap-2">
                            <h3 id="team-drawer-capabilities" className="text-sm font-semibold text-content-primary">{t('teamProfiles.capabilities')}</h3>
                            {!skillFormOpen && (
                                <DisabledControl reason={readOnly.reason}>
                                    {props => <Button {...props} type="button" size="sm" variant="secondary" ref={addSkillButton} onClick={() => { setSkillSaved(null); setSkillFormOpen(true); }}>
                                        <Plus className="h-4 w-4" aria-hidden="true" />
                                        {t('teamProfiles.addSkill')}
                                    </Button>}
                                </DisabledControl>
                            )}
                        </div>
                        <p className="-mt-1 text-xs text-content-tertiary">{t('teamProfiles.capabilitiesSaveImmediately')}</p>
                        {skillSaved && <p role="status" className="text-sm text-content-secondary">{skillSaved}</p>}
                        {skillFormOpen && (
                            <form onSubmit={submitSkill} className="space-y-2 rounded-md border border-border-subtle bg-surface-muted p-3" aria-label={t('teamProfiles.capabilities')}>
                                <Input label={t('teamProfiles.skill')} value={skillForm.skill_name} onChange={event => setSkillForm({ ...skillForm, skill_name: event.target.value })} placeholder={t('teamProfiles.skillPlaceholder')} required />
                                <div className="grid grid-cols-2 gap-2">
                                    <Input label={t('teamProfiles.category')} value={skillForm.category || ''} onChange={event => setSkillForm({ ...skillForm, category: event.target.value })} placeholder={t('teamProfiles.categoryPlaceholder')} />
                                    <Input label={t('teamProfiles.key')} value={skillForm.skill_key} onChange={event => setSkillForm({ ...skillForm, skill_key: event.target.value })} placeholder={t('teamProfiles.keyPlaceholder')} />
                                </div>
                                <div className="grid grid-cols-2 gap-2">
                                    <Input type="number" min="1" max="5" label={t('teamProfiles.level')} value={skillForm.level} onChange={event => setSkillForm({ ...skillForm, level: Number(event.target.value) })} />
                                    <Input type="number" min="1" max="5" label={t('teamProfiles.interest')} value={skillForm.interest} onChange={event => setSkillForm({ ...skillForm, interest: Number(event.target.value) })} />
                                </div>
                                <Input
                                    label={t('teamProfiles.keywords')}
                                    value={(skillForm.keywords_json || []).join(', ')}
                                    onChange={event => setSkillForm({ ...skillForm, keywords_json: event.target.value.split(',').map(item => item.trim()).filter(Boolean) })}
                                    placeholder={t('teamProfiles.keywordsPlaceholder')}
                                />
                                <label className="flex items-center gap-2 text-sm text-content-primary">
                                    <input
                                        type="checkbox"
                                        checked={skillForm.is_weakness}
                                        onChange={event => setSkillForm({ ...skillForm, is_weakness: event.target.checked })}
                                        className="h-4 w-4 rounded border-border-strong text-feedback-warning focus:ring-focus"
                                    />
                                    {t('teamProfiles.markAsWeakness')}
                                </label>
                                <div className="flex gap-2">
                                    <Button type="button" size="sm" variant="ghost" onClick={closeSkillForm}>{t('actions.cancel')}</Button>
                                    <Button type="submit" size="sm" disabled={context.loading}
                                        isLoading={createSkillMutation.isPending || updateSkillMutation.isPending}>
                                        {editingSkillId ? t('teamProfiles.saveSkill') : t('teamProfiles.addSkill')}
                                    </Button>
                                </div>
                            </form>
                        )}
                        <ul className="space-y-2">
                            {skills.map(skill => (
                                <li key={skill.id} className="flex items-center justify-between rounded-md border border-border-subtle px-3 py-2">
                                    <div>
                                        <div className="text-sm font-medium text-content-primary">{skill.skill_name}</div>
                                        <div className="text-xs text-content-secondary">{summaryLine(skill)}</div>
                                    </div>
                                    <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="m-0 flex min-w-0 gap-1 border-0 p-0">
                                        <Button type="button" size="sm" variant="ghost" aria-label={`${t('actions.edit')} ${skill.skill_name}`}
                                            ref={node => { if (node) skillEditButtons.current.set(skill.id, node); else skillEditButtons.current.delete(skill.id); }}
                                            onClick={() => editSkill(skill)}>{t('actions.edit')}</Button>
                                        <Button type="button" size="sm" variant="ghost" className="text-feedback-danger-foreground"
                                            aria-label={`${t('actions.delete')} ${skill.skill_name}`} onClick={() => void confirmSkillDelete(skill)}>
                                            <Trash2 className="h-4 w-4" aria-hidden="true" />
                                        </Button>
                                    </fieldset>
                                </li>
                            ))}
                            {skills.length === 0 && <li className="text-sm text-content-tertiary">{t('teamProfiles.noSkills')}</li>}
                        </ul>
                    </section>
                )}

                {profileId !== null && (
                    <div className="space-y-2">
                        <p className="text-xs text-content-tertiary">{t('teamProfiles.calendarSavesImmediately')}</p>
                        <PersonCapacity profileId={profileId} manage label={t('teamProfiles.defaultAvailability')} subject={row?.kind === 'agent' ? 'agent' : 'person'} />
                    </div>
                )}
                {profileId !== null && current && (
                    <section aria-labelledby="team-drawer-merge" className="space-y-2 border-t border-border pt-4">
                        <h3 id="team-drawer-merge" className="text-sm font-semibold text-content-primary">{t('teamProfiles.merge.sectionHeading')}</h3>
                        <p className="text-xs text-content-tertiary">{t('teamProfiles.merge.sectionHelp')}</p>
                        {mergedNotice && <p role="status" className="text-sm text-content-secondary">{mergedNotice}</p>}
                        {hasAdminAccess
                            ? <Button type="button" size="sm" variant="secondary" onClick={() => { setMergedNotice(null); setMergeOpen(true); }}>{t('teamProfiles.merge.open')}</Button>
                            : <p className="text-sm text-content-secondary">{t('teamProfiles.merge.operatorOnly')}</p>}
                        <ProfileMergeDialog open={mergeOpen} survivor={{ id: profileId, name: current.resource.display_name }}
                            onClose={() => setMergeOpen(false)}
                            onMerged={result => {
                                setMergeOpen(false);
                                setMergedNotice(t('teamProfiles.merge.merged', { source: result.preview.source_name }));
                                void invalidate();
                                void refresh(profileId, 'capability');
                            }} />
                    </section>
                )}
                {confirmationDialog}
            </div>
        </SlideOverDrawer>
        <DraftDismissalDialog guard={guard} title={t('teamProfiles.unsavedTitle')} />
        </>
    );
};
