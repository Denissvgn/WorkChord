import { useEffect, useRef, useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import axios from 'axios';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import { ProfileSetupKey } from './ProfileSetupKey';
import { teamService } from '../../services/teamService';
import type { AgentModelCatalogCreate, AgentModelCatalogEntry, AgentTeamMemberSpec, AgentTeamPlan, AgentTeamRole, ModelEffort } from '../../types/agent';
import {
    AGENT_RUNTIMES, CONNECT_STEPS, RUNTIME_PRODUCT_NAMES, SETUP_GUIDE_URL, STEP_INDEX, applyOutcomeUnknown, buildConnectedMember, connectIssue, currentPM, hasPM, memberConnection,
    hasPendingPM, newAgentIdentityNamespace, recoveryMembers, roleTemplate, runtimeOfMember, waitingMembers, type AgentRuntime, type ConnectIssue, type MemberConnection,
} from '../../features/agentTeamSetup/connectAgent';
import { ruleItems } from '../../features/agentTeamSetup/manifestLocations';
import { codeLines, describeRuleItems, useRequestFailure, type RequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { useRefocusAfterRefusal } from '../../features/agentTeamSetup/useRefocusAfterRefusal';
import { assertAgentTeamMasterSecretFree } from '../../features/agentTeamSetup/manifest';
import { TEAM_TARGETS_KEY, teamStartingPointsKey, teamStatusKey } from '../../features/agentTeamSetup/teamQueries';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { generatedAgentReason } from '../../utils/agentReason';
import { createAgentCommandMetadata } from '../../utils/modelRouting';
import { normalizeApiError } from '../../utils/apiError';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { AdminUnlockButton } from '../admin/AdminUnlockButton';
import { useAdminUnlock } from '../admin/useAdminUnlock';
import { SharedUnlockContext } from '../settings/sharedUnlock';
import AgentManifestWorkflow from './AgentManifestWorkflow';
import { AgentWaitingRemovalDialog } from './AgentWaitingRemovalDialog';
import { ConnectionSteps } from './ConnectionSteps';
import { ServerCodes } from './ServerCodes';
import { RequestFailureText } from './RequestFailureText';
import { ConnectSupplierAccount } from './ConnectSupplierAccount';
import { MemberConnectionSummary } from './ConnectionState';
import { PMProjectOwnership } from './PMProjectOwnership';
import { TeamRecordLink } from './TeamRecordLink';
import { formatDateTime } from '../../utils/formatDate';
import { actorIdentityLabel, catalogModelName, MODEL_EFFORT_LEVELS, REASONING_TIERS, reasoningTierLabel } from './directoryModel';

/** A member the Connect steps are working on. A resumed member has no plan: it already exists and only waits for its runtime. */
type Candidate = ReturnType<typeof buildConnectedMember> & { plan?: AgentTeamPlan; additionalPM?: boolean; existingActorId?: number };

const connectionAction = (plan: AgentTeamPlan, candidate: Candidate) => {
    const [action] = plan.actions;
    if (plan.actions.length !== 1 || action?.actor_key !== candidate.member.actor_key || action.blocker_code) return undefined;
    if (candidate.existingActorId !== undefined && action.preconditions.registered_actor_id !== candidate.existingActorId) return undefined;
    if (candidate.replacement) {
        return action.operation === 'replace_member' && action.target_actor_id === candidate.replacement.actor_id
            && action.preconditions.directory_archived === true ? action : undefined;
    }
    if (candidate.existingActorId !== undefined) {
        return action.operation === 'adopt_member' && action.target_actor_id === candidate.existingActorId ? action : undefined;
    }
    return action.operation === 'create_member' ? action : undefined;
};
const emptyModel: AgentModelCatalogCreate = {
    key: '', provider: '', configured_model_alias: '', reasoning_tier: 2, effort: 'unknown', context_tier: 'medium', cost_tier: 'medium', latency_tier: 'balanced', modality_tags: ['text'],
};
const tierOptions = {
    context_tier: ['small', 'medium', 'large'], cost_tier: ['low', 'medium', 'high'], latency_tier: ['fast', 'balanced', 'slow'],
} as const;
const tierLabels = { context_tier: 'contextTier', cost_tier: 'costTier', latency_tier: 'latencyTier' } as const;
const P = 'agentTeamSetup.connect';
type ModelErrorKind = 'refused' | 'input' | 'unavailable';
const MODEL_ERROR_MESSAGES = { refused: 'addModelRefused', input: 'addModelFailed', unavailable: 'addModelUnavailable' } as const;
/** A refused credential is not an input mistake; only a rejected entry blames the fields. */
const modelErrorKind = (error: unknown): ModelErrorKind => {
    if (!axios.isAxiosError(error)) return 'input';
    const code = error.response?.status;
    if (code === 401 || code === 403) return 'refused';
    if (code === 400 || code === 409 || code === 422) return 'input';
    return 'unavailable';
};

const PREREQUISITES_URL = `${SETUP_GUIDE_URL}#prerequisites`;
/** Names this page gives its own failures, for which no server code exists to quote. */
const PAGE_CODES: ReadonlySet<string> = new Set([
    'request_failed', 'team_unavailable', 'apply_incomplete', 'apply_unconfirmed', 'role_unavailable', 'create_action_unavailable', 'invalid_answer',
]);
/** Reasons whose own sentence says more than the code's words: what to set on the server, or that the outcome is unknown. */
const OWN_SENTENCE: ReadonlySet<string> = new Set(['sink', 'applyUnconfirmed']);
/** The refusals that only mean the reviewed plan is out of date, which "review again" answers in full. */
const PLAN_OUT_OF_DATE: ReadonlySet<string> = new Set(['agent_team_topology_revision_conflict', 'agent_team_plan_digest_conflict']);
/** An unconfirmed key delivery as the apply receipt reports it, in the words the member's persisted state is shown with later. */
const DELIVERY_UNCONFIRMED: MemberConnection = { state: 'delivery_unconfirmed', action: 'advanced', resumable: false, identity: null };
/** A plan warning about another member's unconfirmed key delivery, with or without the validation prefix. */
const DELIVERY_WARNING_CODE = /^(?:agent_team_)?credential_delivery_uncertain$/;
const PACKAGE_ISSUES = new Map([
    ['role_package_missing', 'packageMissing'],
    ['role_package_checksum_mismatch', 'packageChecksum'],
    ['agent_team_skill_catalog_unavailable', 'packageCatalog'],
]);

/** Where Connect was opened from, shown apart from the team it would change. */
export type ConnectOrigin = { project?: string | null; iteration?: string | null };

/**
 * Which waiting actor a handoff is open for. A host that keeps it in the address passes `selectedActor` (the actor key) and
 * `onSelectActor`; without them the selection stays in this component's own state.
 */
export type ConnectActorSelection = { selectedActor?: string | null; onSelectActor?: (actorKey: string | null, options?: { replace?: boolean }) => void };

interface ConnectAgentStepsProps extends ConnectActorSelection {
    profileId?: number;
    showTitle?: boolean;
    origin?: ConnectOrigin;
    topologyKey?: string;
    teamName?: string;
    newTeamName?: string;
    onCreated?: (actorKey: string, actorId: number | null, revision: number) => void;
    onDraftChange?: (dirty: boolean, pending: boolean) => void;
    onTeamRemoved?: () => void;
}

export const ConnectAgentSteps = ({
    showTitle = true, origin, selectedActor, onSelectActor, profileId, topologyKey, teamName, newTeamName,
    onCreated, onDraftChange, onTeamRemoved,
}: ConnectAgentStepsProps) => {
    const { t, i18n } = useTranslation();
    const describe = useRequestFailure();
    const { hasAdminAccess } = useAdminAccess();
    const queryClient = useQueryClient();
    const unlock = useAdminUnlock({ keepOpenAfterUnlock: true });
    const [advanced, setAdvanced] = useState(false);
    // The member whose key delivery Advanced setup recovers; empty opens Advanced as it is.
    const [recoverKey, setRecoverKey] = useState<string | null>(null);
    const openAdvancedFor = (actorKey: string | null) => { setRecoverKey(actorKey); setAdvanced(true); };
    const [step, setStep] = useState(0);
    const [selectedRole, setRole] = useState<AgentTeamRole>('worker');
    const [runtime, setRuntime] = useState<AgentRuntime>('codex');
    const [model, setModel] = useState('');
    const [actorId, setActorId] = useState<number>();
    // A choice made for another runtime is not carried over silently: it waits here until the operator keeps it on purpose.
    const [dropped, setDropped] = useState<{ key: string; from: AgentRuntime } | null>(null);
    const [custom, setCustom] = useState(false);
    // The runtime a kept model was originally chosen for, so returning to it makes the choice plain again.
    const [keptFrom, setKeptFrom] = useState<AgentRuntime | null>(null);
    const [candidate, setCandidate] = useState<Candidate | null>(null);
    const [issues, setIssues] = useState<ConnectIssue[]>([]);
    const [busy, setBusy] = useState(false);
    const inFlight = useRef(false);
    const refocus = useRefocusAfterRefusal(busy);
    const [applied, setApplied] = useState(false);
    const [appliedActorId, setAppliedActorId] = useState<number | null>(null);
    const [uncertain, setUncertain] = useState(false);
    // The server created the member but could not confirm the key delivery; only an explicit replacement recovers it.
    const [deliveryBlocked, setDeliveryBlocked] = useState(false);
    const command = useRef<ReturnType<typeof createAgentCommandMetadata> | null>(null);
    const [adding, setAdding] = useState(false);
    const [draft, setDraft] = useState<AgentModelCatalogCreate>(emptyModel);
    const [modelError, setModelError] = useState<ModelErrorKind | null>(null);
    const [savedModelKey, setSavedModelKey] = useState<string | null>(null);
    const heading = useRef<HTMLHeadingElement>(null);
    const [localActor, setLocalActor] = useState<string | null>(null);
    const selectedKey = onSelectActor ? selectedActor ?? null : localActor;
    // The selection this component has already acted on, so an address that lags a local change is not read as a navigation.
    const handledKey = useRef<string | null>(null);
    // The actor whose handoff was left last, and whether focus still has to return to the waiting list.
    const returnedFrom = useRef<string | null>(null);
    const choiceRefs = useRef(new Map<string, HTMLElement>());
    const waitingHeading = useRef<HTMLHeadingElement>(null);
    // An address named an actor that no longer waits; it is dropped and the operator is told where to go instead.
    const [gone, setGone] = useState(false);
    // Whether the waiting list is open: until the operator chooses, a short list shows and a long one stays folded so the wizard stays in reach.
    const [resumeOpen, setResumeOpen] = useState<boolean | null>(null);
    // An actor chosen from the list while a draft exists; the draft is replaced only after the operator confirms.
    const [pendingResume, setPendingResume] = useState<AgentTeamMemberSpec | null>(null);
    const [removing, setRemoving] = useState<AgentTeamMemberSpec | null>(null);
    const previousStep = useRef(step);

    // feedback-policy: query loading,error,retry,empty - access prompt and loading/retry states precede the steps.
    const status = useQuery({ queryKey: teamStatusKey(topologyKey), queryFn: () => topologyKey ? agentService.getAgentTeamStatus(topologyKey) : agentService.getAgentTeamStatus(),
        enabled: hasAdminAccess, retry: false, refetchInterval: applied ? 3000 : false });
    // feedback-policy: query loading,error,retry,empty - a server template covers an empty topology.
    const points = useQuery({ queryKey: teamStartingPointsKey(topologyKey), queryFn: () => topologyKey ? agentService.getAgentTeamStartingPoints(topologyKey) : agentService.getAgentTeamStartingPoints(),
        enabled: hasAdminAccess && status.data?.can_mutate === true, retry: false });
    // feedback-policy: query loading,error,retry,empty - the model step offers an empty state and Add a model entry.
    const catalog = useQuery({ queryKey: ['agent-model-catalog', false], queryFn: () => agentService.getModelCatalog(),
        enabled: hasAdminAccess && status.data?.can_mutate === true, retry: false });

    // feedback-policy: query loading,error,retry,empty - the name is a courtesy; without it the member's own name is announced.
    const profiles = useQuery({ queryKey: ['team-member-profiles'], queryFn: () => teamService.getProfiles(),
        enabled: hasAdminAccess && status.data?.can_mutate === true, retry: false });
    // feedback-policy: query loading,error,retry,empty - the member name remains available if preset names cannot be read.
    const presets = useQuery({ queryKey: ['agent-profile-presets'], queryFn: () => agentService.getProfilePresets(),
        enabled: hasAdminAccess && status.data?.can_mutate === true, retry: false });

    const needsFirstPM = status.data?.topology_key === null;
    const role = needsFirstPM ? 'pm' : selectedRole;

    const registeredOnly = points.data?.existing_actors_only === true;
    // feedback-policy: query loading,error,retry,empty - the role step offers retry or separate registration.
    const roster = useQuery({
        queryKey: ['agent-actor-roster', false, 'connect', topologyKey],
        queryFn: async () => {
            const [actors, targets] = await Promise.all([agentService.getActorRoster(), agentService.getAgentTeamSetupTargets()]);
            const linked = new Set(targets.flatMap(target => target.members?.map(m => m.actor_id) ?? []));
            return actors.filter(actor => !linked.has(actor.id));
        },
        enabled: registeredOnly && hasAdminAccess,
        retry: false,
    });
    const choices = (roster.data ?? []).filter(actor => actor.role === role && actor.enabled
        && (profileId === undefined || actor.profile_id === profileId)
        && profiles.data?.some(item => item.id === actor.profile_id && item.seed_key && item.automation_enabled)
        && actor.eligible_model_bindings.some(binding => binding.selectable));
    const selectedActorRow = registeredOnly ? choices.find(actor => actor.id === actorId) : undefined;
    const selectedBindings = selectedActorRow?.eligible_model_bindings.flatMap(
        binding => binding.selectable && binding.model_catalog_key ? [binding.model_catalog_key] : []) ?? [];

    useEffect(() => {
        if (previousStep.current !== step) heading.current?.focus();
        previousStep.current = step;
    }, [step]);

    const runtimeName = (value: AgentRuntime) => RUNTIME_PRODUCT_NAMES[value] ?? t(`${P}.runtimes.${value}`);
    /** The name Team and the assignee lists show: the profile's display name, which the profile preset names when the server creates the profile. */
    const announcedName = (member: AgentTeamMemberSpec) => (Array.isArray(profiles.data) ? profiles.data.find(item => item.seed_key === member.profile_key)?.display_name : undefined)
        ?? presets.data?.find(item => item.key === member.profile_key)?.display_name
        ?? member.display_name;
    const effortLabel = (effort: ModelEffort) => t(`modelAdministration.effort_${effort}`);
    /** The catalog entry a member's stable key names, read from the catalog as it is now, so a renamed alias shows its current name. */
    const memberEntry = (member: AgentTeamMemberSpec): AgentModelCatalogEntry | null => catalog.data?.find(entry => entry.key === member.default_model_binding_key) ?? null;
    const entryText = (entry: AgentModelCatalogEntry) => t(`${P}.modelOption`, { name: catalogModelName(entry, effortLabel), provider: entry.provider });
    /** The same model as one line of text, for the final step; the stable key stands in when the catalog cannot name it. */
    const modelSentence = (member: AgentTeamMemberSpec) => {
        const entry = memberEntry(member);
        return entry ? entryText(entry) : member.default_model_binding_key;
    };
    /** The model a member uses, as Review shows it: alias and provider, with the stable key secondary, or the key alone when the catalog cannot name it. */
    const modelDetails = (member: AgentTeamMemberSpec) => {
        const entry = memberEntry(member);
        if (!entry) return <>
            <span className="block">{member.default_model_binding_key}</span>
            <span className="block text-xs font-normal text-content-secondary">{t(`${P}.modelUnresolved`)}</span>
        </>;
        return <>
            <span className="block">{entryText(entry)}</span>
            <span className="block text-xs font-normal text-content-secondary">{t(`${P}.modelKey`, { key: entry.key })}</span>
        </>;
    };
    /** The label that names a waiting actor: its own name first, as the resumed view and Members name it, then the stable actor name, role and runtime. The profile is shown separately. */
    const memberLabel = (member: AgentTeamMemberSpec) => actorIdentityLabel({
        displayName: member.display_name, actorName: member.actor_name, role: t(`${P}.roles.${member.role}.name`), runtime: runtimeOfMember(member) === 'other' ? null : runtimeName(runtimeOfMember(member)),
    });
    /** The exact actor, apart from the reusable profile it was or will be created from: the actor's own name and stable name. */
    const actorLabel = (member: Pick<AgentTeamMemberSpec, 'display_name' | 'actor_name'>) => actorIdentityLabel({ displayName: member.display_name, actorName: member.actor_name });
    /** The reusable profile's display name and its key, which several actors may share. */
    const profileDetails = (member: AgentTeamMemberSpec) => <>
        <span className="block">{announcedName(member)}</span>
        <span className="block text-xs font-normal text-content-secondary">{t(`${P}.profileKey`, { key: member.profile_key })}</span>
        <span className="block text-xs font-normal text-content-secondary">{t(`${P}.profileShared`)}</span>
    </>;
    // A failed status read leaves the member's state Unknown instead of showing the last one read.
    const memberStatus = status.isError ? undefined : status.data?.members.find(member => (
        candidate && member.actor_key === candidate.member.actor_key
        && (!candidate.replacement || member.actor_name === candidate.member.actor_name)
    ));
    const connectedActorId = memberStatus?.directory_archived ? null : appliedActorId ?? memberStatus?.actor_id;
    const changeRuntime = (next: AgentRuntime) => {
        const from = custom && keptFrom ? keptFrom : runtime;
        if (model && from === next) { setCustom(false); setKeptFrom(null); }
        else if (model) { setDropped({ key: model, from }); setModel(''); setCustom(false); setKeptFrom(null); }
        // Returning to the runtime the earlier choice was made for restores it: nothing was changed.
        else if (dropped && dropped.from === next) { setModel(dropped.key); setDropped(null); }
        setRuntime(next); reset();
    };
    const chooseModel = (key: string) => { setModel(key); setDropped(null); setCustom(false); setKeptFrom(null); reset(); };
    const keepDropped = () => { if (!dropped) return; setModel(dropped.key); setCustom(true); setKeptFrom(dropped.from); setDropped(null); reset(); };
    const droppedEntry = dropped && !model ? catalog.data?.find(entry => entry.key === dropped.key && entry.enabled) : undefined;
    const customEntry = custom ? catalog.data?.find(entry => entry.key === model) : undefined;
    /** The chosen entry's recorded operator verification, shown beside the picker because an option's text cannot hold it. */
    const selectedEntry = model ? catalog.data?.find(entry => entry.key === model) : undefined;
    /** Only what the catalog records: its provider and whether it is local-first. It records no runtime compatibility. */
    const compatibility = (entry: { local_first: boolean; provider: string }) => runtime === 'pi'
        ? t(`${P}.${entry.local_first ? 'compatLocal' : 'compatHostedForPi'}`, { provider: entry.provider })
        : t(`${P}.compatUnrecorded`, { runtime: runtimeName(runtime) });
    const reset = () => { setCandidate(null); setAppliedActorId(null); setIssues([]); command.current = null; setUncertain(false); };
    const showIssues = (next: ConnectIssue[]) => { setIssues(next); setStep(Math.min(...next.map(issue => issue.step), STEP_INDEX.review)); };
    const requestIssues = (error: unknown): ConnectIssue[] => {
        const detail = axios.isAxiosError(error) ? error.response?.data?.detail : null;
        const items = ruleItems(Array.isArray(detail) ? detail : detail?.errors);
        // A refusal that names only broken rules is one problem per rule, each beside the answer it is about.
        if (items.length && (Array.isArray(detail) || detail?.code === 'agent_validation_error')) {
            return items.map(item => ({ ...connectIssue(item.code ?? String(item.type ?? 'invalid_answer'), item.path), item }));
        }
        if (typeof detail?.code === 'string') {
            const issue = connectIssue(detail.code);
            const memberKey = typeof detail.actor_key === 'string' ? detail.actor_key : undefined;
            const actorName = typeof detail.actor_name === 'string' ? detail.actor_name : memberKey;
            const displayName = typeof detail.display_name === 'string' ? detail.display_name : actorName;
            const skillPackage = typeof detail.package_name === 'string' && typeof detail.package_version === 'string'
                ? { name: detail.package_name, version: detail.package_version } : undefined;
            return [{ ...issue, member: displayName && actorIdentityLabel({ displayName, actorName }), memberKey, skillPackage, error }];
        }
        const answered = axios.isAxiosError(error) && error.response;
        return [{ step: STEP_INDEX.review, reason: answered ? 'other' : 'unavailable', code: 'request_failed', error }];
    };
    /** What one problem says: its own remedy where the page has one, else the words for its code or its failed request. */
    const issueText = (issue: ConnectIssue): RequestFailure => {
        const sentence = { lines: [t(`${P}.issues.${issue.reason}`)], codes: [], messages: [] };
        const codes = PAGE_CODES.has(issue.code) ? [] : [issue.code];
        if (issue.item) return describeRuleItems(t, [issue.item]);
        // A failed request without a code of its own: the answer, or its absence, is all there is to say.
        if (issue.code === 'request_failed') return describe(issue.error);
        if (PAGE_CODES.has(issue.code)) return sentence;
        const failure = issue.error ? describe(issue.error) : null;
        const withCodes = (lines: string[]) => ({ lines, codes: failure?.codes ?? codes, messages: failure?.messages ?? [] });
        const words = codeLines(t, i18n, issue.code);
        if (OWN_SENTENCE.has(issue.reason) || PLAN_OUT_OF_DATE.has(issue.code)) {
            return { lines: sentence.lines, codes: failure?.codes ?? codes, messages: [] };
        }
        const isRefusal = i18n.exists(`agentTeamSetup.refusals.${issue.code}.label`);
        // A blocker whose step already says what to change keeps that sentence; `action_blocked` names no cause at all.
        if (words && !isRefusal && (issue.reason !== 'other' || issue.code === 'action_blocked')) {
            return { lines: sentence.lines, codes: failure?.codes ?? codes, messages: [] };
        }
        if (words) return withCodes(failure?.lines ?? words);
        return withCodes(failure?.lines ?? [t('agentTeamSetup.requestFailure.unknownCode')]);
    };
    const review = async () => {
        if (inFlight.current) return;
        refocus.remember();
        inFlight.current = true; setBusy(true); reset();
        try {
            // Read both snapshots again together; the plan is fenced to the topology revision read here.
            const [freshStatus, freshPoints] = await Promise.all([status.refetch(), points.refetch()]);
            if (!freshStatus.data || freshStatus.error || !freshPoints.data || freshPoints.error || !freshStatus.data.can_mutate) {
                setIssues([{ step: STEP_INDEX.review, reason: 'unavailable', code: 'team_unavailable' }]); setStep(STEP_INDEX.review); refocus.refuse(); return;
            }
            const { topology_key, topology_revision } = freshStatus.data;
            if ((freshPoints.data.current?.topology_key ?? null) !== topology_key
                || (topologyKey && (topology_key ?? freshPoints.data.template.topology_key) !== topologyKey)
                || (topologyKey && !topology_key && !newTeamName)) {
                showIssues([connectIssue('agent_team_topology_revision_conflict')]);
                return;
            }
            const additionalPM = role === 'pm' && freshStatus.data.members.some(row => row.primary_pm === true && row.configured && !row.directory_archived);
            const built = buildConnectedMember(freshPoints.data, freshStatus.data, role, runtime, model, additionalPM,
                topologyKey ? newAgentIdentityNamespace() : undefined);
            if (freshPoints.data.existing_actors_only) {
                const target = profiles.data?.find(profile => profile.id === selectedActorRow?.profile_id);
                if (!target?.seed_key || !selectedActorRow || !selectedBindings.includes(model)) {
                    showIssues([connectIssue('agent_team_profile_incompatible')]);
                    return;
                }
                built.member.actor_name = selectedActorRow.name;
                built.member.display_name = selectedActorRow.display_name;
                built.member.profile_key = target.seed_key;
                built.member.model_binding_keys = selectedBindings;
            } else if (profileId !== undefined) {
                const latest = await profiles.refetch();
                const target = latest.data?.find(item => item.id === profileId);
                if (latest.error || !target?.seed_key || !target.automation_enabled || target.profile_kind === 'human'
                    || !built.member.assignment_modes.every(mode => target.assignment_modes.some(allowed => allowed === mode))) {
                    showIssues([connectIssue('agent_team_profile_incompatible')]);
                    return;
                }
                built.member.profile_key = target.seed_key;
            }
            const revision = topology_revision ?? 0;
            const plan = await agentService.planAgentTeamConnection({
                topology_key: built.team.topology_key,
                expected_topology_revision: revision,
                member: built.member,
                ...(selectedActorRow && { existing_actor_id: selectedActorRow.id }),
                ...(additionalPM ? { additional_pm: true } : {}),
                ...(newTeamName ? { team_display_name: newTeamName } : {}),
            });
            if (
                plan.topology_key !== built.team.topology_key || plan.expected_topology_revision !== revision
                || !connectionAction(plan, { ...built, existingActorId: selectedActorRow?.id }) || plan.blocker_codes.length
            ) {
                const blockers = [...new Set([...plan.blocker_codes, ...plan.actions.flatMap(action => action.blocker_code ?? [])])];
                showIssues(blockers.length ? blockers.map(code => connectIssue(code)) : [connectIssue('create_action_unavailable')]);
                refocus.refuse();
                return;
            }
            setCandidate({ ...built, plan, additionalPM, existingActorId: selectedActorRow?.id });
            setStep(STEP_INDEX.review);
        } catch (error) {
            showIssues(error instanceof Error && error.message === 'role_unavailable'
                ? [{ step: STEP_INDEX.role, reason: 'role', code: 'role_unavailable' }] : requestIssues(error));
            refocus.refuse();
        } finally { inFlight.current = false; setBusy(false); }
    };
    const apply = async () => {
        const plan = candidate?.plan;
        if (!candidate || !plan || inFlight.current) return;
        const action = connectionAction(plan, candidate);
        if (!action) return;
        refocus.remember();
        inFlight.current = true; setBusy(true); setIssues([]);
        // One idempotency key per candidate, so a retry recovers the first receipt instead of creating a second agent.
        command.current ??= createAgentCommandMetadata(generatedAgentReason(`Connect ${candidate.member.display_name} with model ${candidate.member.default_model_binding_key}.`));
        // A settled refusal: the server keeps and replays it for this idempotency key, so the change is reviewed again.
        const reviewAgain = (next: ConnectIssue[]) => { setCandidate(null); command.current = null; setUncertain(false); showIssues(next); };
        try {
            const receipt = await agentService.applyAgentTeamConnection({
                topology_key: candidate.team.topology_key,
                expected_topology_revision: plan.expected_topology_revision,
                member: candidate.member,
                ...(candidate.existingActorId && { existing_actor_id: candidate.existingActorId }),
                ...(candidate.additionalPM ? { additional_pm: true } : {}),
                ...(newTeamName ? { team_display_name: newTeamName } : {}),
            }, plan, action.action_id, command.current);
            const ownReceipt = receipt.receipts.find(item => item.action_id === action.action_id);
            if (ownReceipt?.status !== 'applied' && ownReceipt?.status !== 'no_change') {
                const code = ownReceipt?.blocker_code ?? receipt.blocker_codes[0] ?? 'apply_incomplete';
                const issue = {
                    ...connectIssue(code),
                    member: actorLabel(candidate.member),
                    memberKey: candidate.member.actor_key,
                    skillPackage: candidate.member.skill_package,
                };
                if (code === 'credential_delivery_uncertain') {
                    setUncertain(false); setDeliveryBlocked(true);
                    setIssues([{ ...issue, step: STEP_INDEX.connect, reason: 'deliveryUncertain' }]);
                    // The member now exists disabled; reading the status again shows it the same way in Members and on return.
                    void status.refetch();
                    void points.refetch();
                    if (newTeamName && receipt.resulting_topology_revision > 0) {
                        onCreated?.(candidate.member.actor_key, ownReceipt?.target_actor_id ?? null, receipt.resulting_topology_revision);
                    }
                } else reviewAgain([issue]);
                return;
            }
            setAppliedActorId(ownReceipt.target_actor_id);
            setUncertain(false); setApplied(true);
            if (newTeamName && onCreated) {
                handledKey.current = candidate.member.actor_key;
                setLocalActor(candidate.member.actor_key);
                onCreated(candidate.member.actor_key, ownReceipt.target_actor_id, receipt.resulting_topology_revision);
            } else select(candidate.member.actor_key);
            if (topologyKey) void queryClient.invalidateQueries({ queryKey: TEAM_TARGETS_KEY });
            if (candidate.existingActorId) void queryClient.invalidateQueries({ queryKey: ['agent-actor-roster'] });
            await Promise.all([status.refetch(), points.refetch()]);
        } catch (error) {
            refocus.refuse();
            if (!applyOutcomeUnknown(error)) { reviewAgain(requestIssues(error)); return; }
            setUncertain(true);
            setIssues([{ step: STEP_INDEX.connect, reason: 'applyUnconfirmed', code: 'apply_unconfirmed', error }]);
        } finally { inFlight.current = false; setBusy(false); }
    };
    const addModel = async () => {
        if (inFlight.current) return;
        inFlight.current = true; setBusy(true); setModelError(null); setSavedModelKey(null);
        try {
            assertAgentTeamMasterSecretFree(draft);
            const result = await agentService.createModelCatalogEntry(draft, createAgentCommandMetadata(generatedAgentReason(`Add model ${draft.key} to connect an agent.`)));
            await catalog.refetch(); chooseModel(result.result.key); setSavedModelKey(result.result.key); setAdding(false); setDraft(emptyModel);
        } catch (error) { setModelError(modelErrorKind(error)); }
        finally { inFlight.current = false; setBusy(false); }
    };
    const loading = status.isPending || (status.data?.can_mutate && (points.isPending || catalog.isPending));
    const failed = status.isError || points.isError || catalog.isError;
    // Three reads fill this page; what one of them says is said once. The status goes with each code, as support quotes both.
    const loadFailures = [status, points, catalog].flatMap(query => {
        if (!query.isError) return [];
        const failure = describe(query.error);
        const answered = axios.isAxiosError(query.error) ? query.error.response?.status : undefined;
        return [answered ? { ...failure, codes: failure.codes.map(code => `${code} (${answered})`) } : failure];
    });
    const loadFailure = {
        lines: [...new Set(loadFailures.flatMap(failure => failure.lines))],
        codes: [...new Set(loadFailures.flatMap(failure => failure.codes))],
        messages: [...new Set(loadFailures.flatMap(failure => failure.messages))],
    };
    const invalidTeam = normalizeApiError(status.error, '').code === 'agent_team_stored_manifest_invalid';
    const scopedProfile = profileId === undefined ? undefined : profiles.data?.find(item => item.id === profileId);
    const compatible = scopedProfile?.automation_enabled && scopedProfile.profile_kind !== 'human';
    const targetMissing = Boolean(topologyKey && !newTeamName && status.isSuccess && status.data.topology_key !== topologyKey);
    const available = hasAdminAccess && !targetMissing && status.data?.can_mutate && points.data && catalog.data;
    const pmAvailable = Boolean(available && !hasPM(points.data.current, status.data!));
    const primary = status.data?.members.find(row => row.primary_pm === true && row.configured && !row.directory_archived);
    const canChoosePm = pmAvailable || Boolean(primary);
    const pmLabel = primary ? t('agentTeamSetup.pm.addAnother') : t(`${P}.roles.pm.name`);
    // Names the PM the active topology already has. This step shows only once the team status is read, so the holder is known.
    const pmHolder = available && status.data ? currentPM(points.data.current, status.data) : null;
    const roles: AgentTeamRole[] = needsFirstPM ? ['pm'] : ['worker', 'verifier', ...(canChoosePm ? ['pm' as const] : [])];
    const rolePackage = points.data && roleTemplate(points.data.template, role)?.skill_package;
    const rolePackageUnavailable = !rolePackage?.version || !rolePackage.sha256;
    const roleAllowed = (value: AgentTeamRole) => {
        if (!scopedProfile || !points.data) return true;
        const member = roleTemplate(points.data.template, value);
        return member?.assignment_modes.every(mode => scopedProfile.assignment_modes.some(allowed => allowed === mode)) ?? false;
    };
    const locked = applied || uncertain || deliveryBlocked;
    const editStep = (index: number) => { if (!locked && !busy) setStep(index); };
    const stepIssues = issues.filter(issue => issue.step === step);
    const inProfile = ({ member }: { member: AgentTeamMemberSpec }) => profileId === undefined
        || Boolean(scopedProfile?.seed_key && member.profile_key === scopedProfile.seed_key);
    const waiting = points.data && status.data ? waitingMembers(points.data.current, status.data).filter(inProfile) : [];
    const pendingChoice = waiting.find(item => item.member.actor_key === pendingResume?.actor_key)?.member;
    const listOpen = resumeOpen ?? waiting.length <= 3;
    const recovery = points.data && status.data && !status.isError ? recoveryMembers(points.data.current, status.data).filter(inProfile) : [];
    // Leaving Connect discards the local steps, so a member that still waits is offered back from the team's own status.
    /** `replace` rewrites the current history entry: it cleans up an address that named an actor that no longer waits, so Back is not trapped by it. */
    const select = (key: string | null, replace = false) => { handledKey.current = key; setLocalActor(key); onSelectActor?.(key, { replace }); };
    const openHandoff = (member: AgentTeamMemberSpec) => {
        if (!points.data?.current || inFlight.current) return false;
        if (status.data?.members.some(item => item.actor_key === member.actor_key && item.directory_archived)) return false;
        reset(); setApplied(true); setStep(STEP_INDEX.connect); setGone(false);
        setCandidate({ team: points.data.current, member });
        return true;
    };
    const resume = (member: AgentTeamMemberSpec) => { if (openHandoff(member)) select(member.actor_key); };
    // Answers given so far; choosing a waiting actor would replace them, so it asks first.
    const draftStarted = !candidate && (step > STEP_INDEX.role || model !== '' || role !== 'worker' || runtime !== 'codex');
    useEffect(() => {
        if (!advanced) onDraftChange?.(!applied && !deliveryBlocked && (draftStarted || Boolean(candidate)), busy);
    }, [onDraftChange, advanced, applied, deliveryBlocked, draftStarted, candidate, busy]);
    const chooseWaiting = (member: AgentTeamMemberSpec) => { if (draftStarted) setPendingResume(member); else resume(member); };
    const discardDraftAndResume = () => {
        const member = pendingChoice; setPendingResume(null);
        if (!member) return;
        if (openHandoff(member)) { setRole('worker'); setRuntime('codex'); setModel(''); setDropped(null); setCustom(false); setKeptFrom(null); select(member.actor_key); }
    };
    const draftPrompt = useRef<HTMLDivElement>(null);
    // The prompt takes focus when it appears so it is reached and announced; Keep returns focus to the choice.
    useEffect(() => { if (pendingResume) draftPrompt.current?.focus(); }, [pendingResume]);
    const toggleList = () => { if (listOpen) setPendingResume(null); setResumeOpen(!listOpen); };
    const keepDraft = () => {
        const key = pendingResume?.actor_key; setPendingResume(null);
        if (key) choiceRefs.current.get(key)?.focus();
    };
    /** Takes the operator to the wizard's current step and folds a long list out of the way. */
    const startNew = () => { setResumeOpen(false); setPendingResume(null); heading.current?.focus(); heading.current?.scrollIntoView?.({ block: 'start' }); };
    /** Leaves an open handoff for the waiting list; focus returns to the choice of the actor just left. */
    const closeHandoff = (from: string | null) => {
        reset(); setApplied(false); setDeliveryBlocked(false); setStep(STEP_INDEX.role); setResumeOpen(true);
        // Answers that created the connection being left are spent; a draft held while an actor was opened from the address stays.
        if (candidate?.plan) { setRole('worker'); setRuntime('codex'); setModel(''); setDropped(null); setCustom(false); setKeptFrom(null); }
        returnedFrom.current = from ?? '';
    };
    const returnToWaiting = () => { const from = candidate?.member.actor_key ?? null; closeHandoff(from); select(null); };
    // Reload, Back and Forward change the address: the same actor opens again while it still waits, otherwise nothing of another actor opens.
    const ready = Boolean(available && !advanced && (profileId === undefined || profiles.isSuccess));
    const archivedHandoff = applied && memberStatus?.directory_archived === true;
    useEffect(() => {
        if (!ready || (handledKey.current === selectedKey && !archivedHandoff)) return;
        const previous = handledKey.current;
        handledKey.current = selectedKey;
        if (!selectedKey) { if (applied) closeHandoff(previous); return; }
        if (candidate?.member.actor_key === selectedKey && applied && !archivedHandoff) return;
        const match = waiting.find(item => item.member.actor_key === selectedKey);
        if (match && openHandoff(match.member)) return;
        if (applied) closeHandoff(previous);
        // An actor that needs recovery has no handoff to resume: the address is cleared and focus goes to its recovery entry.
        if (recovery.some(item => item.member.actor_key === selectedKey)) { returnedFrom.current = selectedKey; select(null, true); return; }
        setGone(true); select(null, true);
        // eslint-disable-next-line react-hooks/exhaustive-deps -- also clears an open connection when its actor is archived
    }, [ready, selectedKey, archivedHandoff]);
    // Focus follows the return: the choice of the actor just left, else the list's own heading.
    useEffect(() => {
        if (returnedFrom.current === null || candidate) return;
        const target = choiceRefs.current.get(returnedFrom.current) ?? waitingHeading.current ?? heading.current;
        returnedFrom.current = null;
        target?.focus();
    });

    // What the status read covers depends on who asks: the operator sees the workspace roster, a bound key only its own team, an unbound key none.
    const rosterScope = status.data?.roster_scope ?? 'workspace';
    const teamSummary = (id: string) => status.data ? <section aria-labelledby={id} className="max-w-3xl space-y-1 rounded-md border border-border p-3 text-sm">
        <h3 id={id} className="font-semibold">{t(`${P}.teamSummary.title`)}</h3>
        <p className="font-medium wrap-break-word">{teamName ?? (status.data.topology_key
            ? t(`${P}.teamSummary.topology`, { key: status.data.topology_key, revision: status.data.topology_revision ?? '—' })
            : t(`${P}.teamSummary.${rosterScope === 'none' ? 'unbound' : 'noTopology'}`))}</p>
        {rosterScope !== 'none' && <p className="text-content-secondary">{t(`${P}.teamSummary.scope.${rosterScope}`, { count: status.data.members.filter(member => !member.directory_archived).length })}</p>}
    </section> : null;
    const originLine = hasAdminAccess && !advanced && (origin?.project || origin?.iteration)
        ? <p className="text-sm text-content-secondary wrap-break-word">{t(`${P}.teamSummary.origin`, { place: [origin.project, origin.iteration].filter(Boolean).join(' · ') })}</p> : null;
    /** An existing actor reopened from the waiting list: it has no plan, so nothing is created and no question is asked again. */
    const resumed = Boolean(candidate && applied && !candidate.plan);
    const confirming = step === STEP_INDEX.connect && !applied && Boolean(candidate);

    return <SharedUnlockContext.Provider value={{ noteId: 'connect-unlock-note' }}>
        <div className="space-y-6">
            {(!advanced || !hasAdminAccess) && <div className="flex items-start justify-between gap-4">
                <div>
                    {/* A resumed handoff is headed by its own step heading, which names the agent, so the page title is not repeated above it. */}
                    {!advanced && showTitle && !resumed && <h2 className="text-lg font-semibold">{t(`${P}.title`)}</h2>}
                    {!advanced && !invalidTeam && <p id="connect-unlock-note" className="mt-1 text-sm text-content-secondary">{t(`${P}.${resumed ? 'resumeStatus' : registeredOnly ? 'registeredIntro' : 'intro'}`)}</p>}
                </div>
                {((advanced && !hasAdminAccess) || (hasAdminAccess && !invalidTeam && (status.isError || status.data?.can_mutate === false))) && (
                    <AdminUnlockButton controls={unlock.controls} />
                )}
            </div>}
            {originLine}
            {hasAdminAccess && !advanced && !confirming && teamSummary('connect-team-header')}
            {available && !advanced && !confirming && !resumed && status.data && <PMProjectOwnership key={status.data.topology_key} status={status.data} />}
            {unlock.panel}
            {!advanced && (!hasAdminAccess ? <AdminLockedSurface surface="connect" returnFocusTo="team-tab-connect" /> : <>
                {loading && <p role="status" className="text-sm">{t(`${P}.loading`)}</p>}
                {invalidTeam && <p role="alert" className="text-sm text-feedback-danger-foreground">{t('agentTeamSetup.brokenConfig')}</p>}
                {targetMissing && <p role="alert" className="text-sm">{t('agentTeamSetup.teamManagement.missingTeam')}</p>}
                {failed && !invalidTeam && <div role="alert" className="space-y-2 text-sm">
                    <RequestFailureText lead={t(`${P}.loadFailed`)} failure={loadFailure} />
                    <Button variant="secondary" onClick={() => { void status.refetch(); void points.refetch(); void catalog.refetch(); }}>{t(`${P}.retryLoading`)}</Button>
                </div>}
                {!loading && !failed && !status.data?.can_mutate && <p role="alert" className="text-sm">{t(`${P}.cannotEdit`)}</p>}
                {available && profileId !== undefined && <>
                    {profiles.isPending ? <p role="status">{t('common.loading')}</p>
                        : profiles.isError ? <Button onClick={() => void profiles.refetch()}>{t(`${P}.retryLoading`)}</Button>
                            : !compatible ? <p role="status">{t('teamPage.recordUnavailable')}</p>
                                : !scopedProfile.seed_key ? <ProfileSetupKey profile={scopedProfile} />
                                    : <p>{t('agentTeamSetup.connect.profileName', { name: scopedProfile.display_name })}</p>}
                </>}
                {available && (profileId === undefined || (profiles.isSuccess && compatible && scopedProfile.seed_key)) && <>
                    {gone && !candidate && <p role="status" className="max-w-3xl text-sm">{t(`${P}.actorGone`)}</p>}
                    {waiting.length > 0 && !candidate && <div role="group" aria-label={t(`${P}.entryLabel`)} className="flex max-w-3xl flex-wrap gap-3" data-testid="connect-entry">
                        <Button className="max-sm:h-auto max-sm:min-h-11" disabled={busy} onClick={startNew}>{t(`${P}.newConnection`)}</Button>
                        <Button variant="secondary" className="max-sm:h-auto max-sm:min-h-11 max-sm:whitespace-normal max-sm:py-2 max-sm:text-left" aria-expanded={listOpen} aria-controls="connect-resume-section" onClick={toggleList}>
                            {t(`${P}.resumeExisting`, { count: waiting.length })}
                        </Button>
                    </div>}
                    {waiting.length > 0 && !candidate && <section id="connect-resume-section" aria-labelledby="connect-resume-title" hidden={!listOpen} className="max-w-3xl space-y-3 border-b border-border pb-5">
                        <h3 ref={waitingHeading} tabIndex={-1} id="connect-resume-title" className="text-base font-semibold">{t(`${P}.resumeTitle`)}</h3>
                        <p className="text-sm text-content-secondary">{t(`${P}.resumeIntro`)}</p>
                        {pendingChoice && <div ref={draftPrompt} tabIndex={-1} role="group" aria-labelledby="connect-draft-title" className="space-y-2 rounded-md border border-border p-3 text-sm">
                            <p id="connect-draft-title" className="font-medium">{t(`${P}.draftTitle`)}</p>
                            <p className="text-content-secondary">{t(`${P}.draftBody`, { name: memberLabel(pendingChoice) })}</p>
                            <div className="flex flex-wrap gap-3">
                                <Button variant="secondary" onClick={keepDraft}>{t(`${P}.draftKeep`)}</Button>
                                <Button variant="secondary" onClick={discardDraftAndResume}>{t(`${P}.draftDiscard`)}</Button>
                            </div>
                        </div>}
                        <ul id="connect-resume-list" className="max-h-64 space-y-3 overflow-y-auto p-1" data-testid="connect-resume-list">
                            {waiting.map(({ member, memberStatus: waitingStatus }) => <li key={member.actor_key} className="space-y-1">
                                <div className="flex flex-wrap gap-2">
                                    <Button variant="secondary" disabled={busy} className="resume-choice"
                                        ref={element => { if (element) choiceRefs.current.set(member.actor_key, element); else choiceRefs.current.delete(member.actor_key); }}
                                        onClick={() => chooseWaiting(member)}>{t(`${P}.resume`, { name: memberLabel(member) })}</Button>
                                    {topologyKey && <Button variant="ghost" disabled={busy}
                                        aria-label={t('agentTeamSetup.teamManagement.removeNamed', { name: memberLabel(member) })}
                                        onClick={() => setRemoving(member)}>{t('agentTeamSetup.teamManagement.removeAgent')}</Button>}
                                </div>
                                <p className="text-xs text-content-secondary">{t(`${P}.profileName`, { name: announcedName(member) })}</p>
                                <p className="text-xs text-content-secondary" data-connection-state={memberConnection(waitingStatus).state}>
                                    {t(`agentTeamSetup.connectionState.states.${memberConnection(waitingStatus).state}`)}
                                </p>
                            </li>)}
                        </ul>
                    </section>}
                    {recovery.length > 0 && !candidate && <section aria-labelledby="connect-recovery-title" className="max-w-3xl space-y-3 border-b border-border pb-5">
                        <h3 id="connect-recovery-title" className="text-base font-semibold">{t(`${P}.recoveryTitle`)}</h3>
                        <p className="text-sm text-content-secondary">{t(`${P}.recoveryIntro`)}</p>
                        {/* Bounded like the waiting list, so the wizard below never sits past a long recovery list. */}
                        <ul className="max-h-64 space-y-3 overflow-y-auto p-1" data-testid="connect-recovery-list">
                            {recovery.map(({ member, memberStatus: blockedStatus }) => <li key={member.actor_key} className="space-y-1 text-sm">
                                <p tabIndex={-1} className="font-semibold"
                                    ref={element => { if (element) choiceRefs.current.set(member.actor_key, element); else choiceRefs.current.delete(member.actor_key); }}>
                                    {memberLabel(member)}
                                </p>
                                <MemberConnectionSummary connection={memberConnection(blockedStatus)} />
                                <Button variant="secondary" disabled={busy} onClick={() => openAdvancedFor(member.actor_key)}>
                                    {t(`${P}.recoverMember`, { name: actorLabel(member) })}
                                </Button>
                                {topologyKey && <Button variant="ghost" disabled={busy}
                                    aria-label={t('agentTeamSetup.teamManagement.removeNamed', { name: memberLabel(member) })}
                                    onClick={() => setRemoving(member)}>{t('agentTeamSetup.teamManagement.removeAgent')}</Button>}
                            </li>)}
                        </ul>
                        <Button variant="secondary" disabled={busy} onClick={() => openAdvancedFor(null)}>{t(`${P}.openAdvanced`)}</Button>
                    </section>}
                    {/* On a narrow screen only the current step keeps its label visible; the others show their number and keep the full name for assistive technology. */}
                    {!resumed && <ol aria-label={t(`${P}.stepsLabel`)} className="flex border-b border-border sm:grid sm:grid-cols-5">
                        {CONNECT_STEPS.map((id, index) => <li key={id} className={step === index ? 'min-w-0 flex-1' : 'shrink-0 sm:shrink'}>
                            <Button type="button" aria-current={step === index ? 'step' : undefined} title="" aria-label={t(`${P}.stepHeading`, { number: index + 1, name: t(`${P}.steps.${id}`) })}
                                disabled={busy || locked || index > step} onClick={() => editStep(index)}
                                className={`w-full border-b-2 px-2 py-3 text-left text-sm [overflow-wrap:anywhere] disabled:cursor-default sm:px-3 ${step === index ? 'border-action font-semibold text-action hover:text-action-hover' : 'border-transparent text-content-secondary'}`} variant="secondary">
                                <span data-testid="step-number">{index + 1}. </span>
                                <span data-testid="step-name" className={step === index ? '' : 'sr-only sm:not-sr-only'}>{t(`${P}.steps.${id}`)}</span>
                            </Button>
                        </li>)}
                    </ol>}
                    <section aria-labelledby="connect-step-title" aria-busy={busy} className="max-w-3xl space-y-5">
                        <h3 ref={heading} tabIndex={-1} id="connect-step-title" className="text-base font-semibold">
                            {resumed && candidate ? t(`${P}.resumeHeading`, { actor: actorLabel(candidate.member) })
                                : t(`${P}.stepHeading`, { number: step + 1, name: t(`${P}.steps.${CONNECT_STEPS[step]}`) })}
                        </h3>
                        {step === STEP_INDEX.role && <fieldset className="space-y-3">
                            <legend className="mb-3 text-sm">{t(`${P}.roleQuestion`)}</legend>
                            {roles.map(value => <label key={value} className="flex cursor-pointer items-start gap-3 py-2">
                                <input type="radio" aria-label={value === 'pm' ? pmLabel : t(`${P}.roles.${value}.name`)} aria-describedby={`role-description-${value}`} name="agent-role"
                                    checked={role === value} disabled={busy || !roleAllowed(value)} onChange={() => { setRole(value); setActorId(undefined); setModel(''); reset(); }} className="mt-1" />
                                <span>
                                    <strong className="text-sm">{value === 'pm' ? pmLabel : t(`${P}.roles.${value}.name`)}</strong>
                                    <span id={`role-description-${value}`} className="block text-sm text-content-secondary">{value === 'pm' && primary && !registeredOnly
                                        ? t('agentTeamSetup.pm.addHelp') : t(`${P}.roles.${value}.description`)}</span>
                                </span>
                            </label>)}
                            {registeredOnly && <div className="space-y-2 text-sm">
                                {roster.isError || profiles.isError
                                    ? <Button variant="secondary" onClick={() => { void roster.refetch(); void profiles.refetch(); }}>{t(`${P}.retryLoading`)}</Button>
                                    : roster.isPending || profiles.isPending
                                        ? <p role="status">{t(`${P}.loadingActors`)}</p>
                                        : choices.length ? <Select label={t(`${P}.registeredActor`)} disabled={busy} value={selectedActorRow?.id ?? ''}
                                            onChange={event => { setActorId(Number(event.target.value)); setModel(''); reset(); }}>
                                            <option value="">{t(`${P}.chooseActor`)}</option>
                                            {choices.map(actor => <option key={actor.id} value={actor.id}>{actorLabel({ display_name: actor.display_name, actor_name: actor.name })}</option>)}
                                        </Select> : <p role="status">{t(`${P}.noActors`)}</p>}
                                <a className="text-action underline" href="/team?tab=members&registerAgent=1">{t(`${P}.registerActor`)}</a>
                            </div>}
                            {!pmAvailable && !primary && pmHolder && <p className="text-sm text-content-secondary" data-testid="pm-unavailable">
                                {t(`${P}.pmTaken`, { name: actorIdentityLabel({ displayName: pmHolder.displayName, actorName: pmHolder.actorName }) })}
                            </p>}
                            {status.data?.members.filter(row => row.role === 'pm' && typeof row.primary_pm === 'boolean' && row.actor_id !== null)
                                .map(row => <p key={row.actor_key} className="text-sm">
                                    <TeamRecordLink target={{ tab: 'members', actorId: row.actor_id! }}>
                                        {t('agentTeamSetup.pm.attachTo', { name: actorIdentityLabel({ displayName: row.display_name, actorName: row.actor_name }) })}
                                    </TeamRecordLink>
                                </p>)}
                            {needsFirstPM && <p className="text-sm text-content-secondary">{t(`${P}.firstPm`)}</p>}
                            {rolePackageUnavailable && <div role="alert" className="space-y-2 text-sm text-feedback-danger-foreground">
                                <p>{t(`${P}.issues.noRolePackage`, { role: t(`${P}.roles.${role}.name`) })}</p>
                                <Button variant="secondary" disabled={points.isFetching} onClick={() => void points.refetch()}>{t(`${P}.retryPackages`)}</Button>
                            </div>}
                        </fieldset>}
                        {step === STEP_INDEX.runtime && <fieldset className="space-y-3">
                            <legend className="mb-3 text-sm">{t(`${P}.runtimeQuestion`)}</legend>
                            {AGENT_RUNTIMES.map(value => <label key={value} htmlFor={`runtime-${value}`} className="flex cursor-pointer items-center gap-3 py-2 text-sm">
                                <input id={`runtime-${value}`} type="radio" name="agent-runtime" checked={runtime === value} disabled={busy} onChange={() => changeRuntime(value)} />
                                {runtimeName(value)}
                            </label>)}
                        </fieldset>}
                        {step === STEP_INDEX.model && <div className="space-y-3">
                            <Select label={t(`${P}.modelQuestion`)} value={model} disabled={busy} onChange={event => chooseModel(event.target.value)}
                                help={runtime === 'pi' ? t(`${P}.piModelNote`) : undefined}>
                                <option value="">{t(`${P}.chooseModel`)}</option>
                                {catalog.data.filter(entry => entry.enabled && (!registeredOnly || selectedBindings.includes(entry.key))).map(entry => <option key={entry.key} value={entry.key}>
                                    {entryText(entry)}
                                </option>)}
                            </Select>
                            {selectedEntry && <div className="space-y-1 text-sm">
                                <p>
                                    <span className="text-content-secondary">{t('modelAdministration.lastVerified')}: </span>
                                    <strong className="font-medium">{selectedEntry.last_verified_at ? formatDateTime(selectedEntry.last_verified_at) : t('modelAdministration.neverVerified')}</strong>
                                </p>
                                {selectedEntry.enabled && <p className="text-content-secondary">{t(`${P}.verificationNote`)}</p>}
                            </div>}
                            {droppedEntry && dropped && <div role="status" className="space-y-2 text-sm">
                                <p>{t(`${P}.droppedModel`, { name: catalogModelName(droppedEntry, effortLabel), from: runtimeName(dropped.from), runtime: runtimeName(runtime) })}</p>
                                <p className="text-content-secondary">{compatibility(droppedEntry)}</p>
                                <Button variant="secondary" disabled={busy} onClick={keepDropped}>
                                    {t(`${P}.keepModel`, { name: catalogModelName(droppedEntry, effortLabel), runtime: runtimeName(runtime) })}
                                </Button>
                            </div>}
                            {customEntry && <p className="text-sm text-content-secondary">{t(`${P}.customNote`, { name: catalogModelName(customEntry, effortLabel) })} {compatibility(customEntry)}</p>}
                            {!catalog.data.some(entry => entry.enabled) && <p className="text-sm">{t(`${P}.noModels`)}</p>}
                            {savedModelKey && <p role="status" className="text-sm text-feedback-success-foreground">{t(`${P}.modelSaved`, { key: savedModelKey })}</p>}
                            {!registeredOnly && <Button variant="secondary" disabled={busy} onClick={() => setAdding(true)}>{t(`${P}.addModel`)}</Button>}
                        </div>}
                        {step === STEP_INDEX.review && candidate && <>
                            <p className="text-sm">{t(`${P}.${candidate.existingActorId ? 'adoptIntro' : 'reviewIntro'}`)}</p>
                            <dl className="divide-y divide-border text-sm">{([
                                ['member', actorLabel(candidate.member)], ['role', t(`${P}.roles.${role}.name`)], ['runtime', runtimeName(runtime)],
                                ['profile', profileDetails(candidate.member)], ['model', modelDetails(candidate.member)],
                                ...(custom ? [['configuration', t(`${P}.customReview`)] as const] : []),
                                ['package', t(`${P}.packageName`, { name: candidate.member.skill_package.name, version: candidate.member.skill_package.version })],
                            ] as const).map(([label, value]) => <div key={label} className="grid grid-cols-[160px_1fr] gap-4 py-3">
                                <dt className="text-content-secondary">{t(`${P}.${label === 'member' && candidate.existingActorId ? 'registeredActor' : `reviewList.${label}`}`)}</dt><dd className="wrap-break-word font-medium">{value}</dd>
                            </div>)}</dl>
                            {!points.data.current && <p className="text-sm text-content-secondary">{t(`${P}.templateNote`)}</p>}
                            {role === 'pm' && hasPendingPM(points.data.current, status.data!) && (
                                <p className="text-sm text-content-secondary">{t(`${P}.pendingPmNote`, { name: points.data.current!.controller.display_name })}</p>
                            )}
                            {candidate.replacement && (
                                <p className="text-sm text-content-secondary">{t(`${P}.archivedReplacement`, { name: actorLabel(candidate.replacement) })}</p>
                            )}
                            {/* Members the plan leaves as they are although their key delivery is unconfirmed: connecting proceeds, and each is named with its recovery. */}
                            {(candidate.plan?.warnings ?? []).filter(warning => DELIVERY_WARNING_CODE.test(warning.code)).map(warning => {
                                const name = actorIdentityLabel({ displayName: warning.display_name, actorName: warning.actor_name });
                                return <div key={warning.actor_key} role="status" className="space-y-2 text-sm" data-testid="connect-delivery-warning">
                                    <p>{t(`${P}.deliveryWarning`, { name })}</p>
                                    <Button variant="secondary" onClick={() => openAdvancedFor(warning.actor_key)}>{t(`${P}.recoverMember`, { name })}</Button>
                                </div>;
                            })}
                        </>}
                        {step === STEP_INDEX.connect && candidate && <>
                            {resumed ? <dl className="divide-y divide-border text-sm" aria-label={t(`${P}.resumeActor`)}>{([
                                ['actor', actorLabel(candidate.member)], ['role', t(`${P}.roles.${candidate.member.role}.name`)],
                                ['runtime', runtimeOfMember(candidate.member) === 'other' ? t(`${P}.runtimes.other`) : runtimeName(runtimeOfMember(candidate.member))],
                                ['model', modelSentence(candidate.member)], ['profile', profileDetails(candidate.member)],
                            ] as const).map(([label, value]) => <div key={label} className="grid grid-cols-[160px_1fr] gap-4 py-3">
                                <dt className="text-content-secondary">{t(`${P}.resumeList.${label}`)}</dt><dd className="wrap-break-word font-medium">{value}</dd>
                            </div>)}</dl>
                                : <p className="text-sm">{t(`${P}.connectModel`, { model: modelSentence(candidate.member) })}</p>}
                            {!memberEntry(candidate.member) && <p className="text-sm text-content-secondary">{t(`${P}.modelUnresolved`)}</p>}
                            {!applied ? <>
                                {teamSummary('connect-team-confirm')}
                                <p className="text-sm">{t(`${P}.${candidate.existingActorId ? 'adoptConfirm' : 'connectIntro'}`, { name: actorLabel(candidate.member) })}</p>
                            </> : <>
                                <ConnectionSteps manifest={candidate.team} member={candidate.member} memberStatus={memberStatus}
                                    checking={status.isFetching} reading={!status.isError && (status.isFetching || busy)}
                                    checkedAt={Math.max(status.dataUpdatedAt, status.errorUpdatedAt) || undefined} checkFailed={status.isError}
                                    onCheck={() => void status.refetch()} />
                                {connectedActorId && !registeredOnly && !memberEntry(candidate.member)?.local_first && (
                                    <ConnectSupplierAccount key={connectedActorId} actorId={connectedActorId} provider={memberEntry(candidate.member)?.provider} />
                                )}
                            </>}
                        </>}
                        {stepIssues.map((issue, index) => {
                            const said = issueText(issue);
                            const packageIssue = issue.skillPackage && issue.member ? PACKAGE_ISSUES.get(issue.code) : undefined;
                            const packageDetails = { member: issue.member, packageName: issue.skillPackage?.name, version: issue.skillPackage?.version };
                            // These three have a remedy of their own above and below; only their code goes to the disclosure.
                            const ownRemedy = Boolean(packageIssue) || issue.reason === 'deliveryUncertain' || issue.reason === 'otherDeliveryUnconfirmed';
                            return <div key={`${issue.reason}-${issue.code}-${index}`} role="alert" className="space-y-2 text-sm text-feedback-danger-foreground [overflow-wrap:anywhere]">
                                {packageIssue
                                    ? <p>{t(`${P}.issues.${packageIssue}`, packageDetails)}</p>
                                    : issue.reason === 'deliveryUncertain'
                                        ? <MemberConnectionSummary connection={DELIVERY_UNCONFIRMED} />
                                        : issue.reason === 'otherDeliveryUnconfirmed'
                                            ? <p>{issue.member ? t(`${P}.issues.otherDeliveryNamed`, { name: issue.member }) : t(`${P}.issues.otherDelivery`)}</p>
                                            : said.lines.map((line, position) => <p key={position}>{line}</p>)}
                                {!packageIssue && issue.skillPackage && issue.member && <p>{t(`${P}.issues.memberPackage`, packageDetails)}</p>}
                                <ServerCodes codes={ownRemedy ? [issue.code] : said.codes} messages={ownRemedy ? [] : said.messages} />
                                {issue.reason === 'sink' && <p><a href={PREREQUISITES_URL} target="_blank" rel="noreferrer" className="underline">{t(`${P}.issues.sinkGuide`)}</a></p>}
                                {issue.reason === 'otherDeliveryUnconfirmed' && <>
                                    <p>{issue.member ? t(`${P}.issues.recoverySteps`, { name: issue.member }) : t(`${P}.issues.recoveryStepsUnnamed`)}</p>
                                    <Button variant="secondary" onClick={() => openAdvancedFor(issue.memberKey ?? null)}>
                                        {issue.member ? t(`${P}.recoverMember`, { name: issue.member }) : t(`${P}.openAdvanced`)}
                                    </Button>
                                </>}
                                {issue.reason === 'deliveryUncertain' && (
                                    <Button variant="secondary" onClick={() => openAdvancedFor(candidate?.member.actor_key ?? null)}>{t(`${P}.openAdvanced`)}</Button>
                                )}
                            </div>;
                        })}
                        <div className="flex gap-3 border-t border-border pt-4">
                            {step > 0 && !locked && <Button variant="secondary" disabled={busy} onClick={() => editStep(step - 1)}>{t(`${P}.back`)}</Button>}
                            {step < STEP_INDEX.model && <Button disabled={busy || (registeredOnly && (!selectedActorRow || roster.isError || profiles.isError)) || !roleAllowed(role) || rolePackageUnavailable || (role === 'pm' && !canChoosePm)} onClick={() => { setIssues([]); setStep(step + 1); }}>{t(`${P}.continue`)}</Button>}
                            {(step === STEP_INDEX.model || (step === STEP_INDEX.review && !candidate)) && (
                                <Button disabled={busy || !model || (registeredOnly && !selectedBindings.includes(model))} onClick={() => void review()}>{busy ? t(`${P}.reviewing`) : t(`${P}.review`)}</Button>
                            )}
                            {step === STEP_INDEX.connect && applied && candidate && (
                                <Button variant="secondary" className="max-sm:h-auto max-sm:min-h-11" onClick={returnToWaiting}>{t(`${P}.returnToWaiting`)}</Button>
                            )}
                            {step === STEP_INDEX.connect && candidate && topologyKey
                                && (deliveryBlocked || (applied && memberConnection(memberStatus).resumable)) && (
                                <Button variant="ghost" disabled={busy} onClick={() => setRemoving(candidate.member)}>
                                    {t('agentTeamSetup.teamManagement.removeAgent')}
                                </Button>
                            )}
                            {step === STEP_INDEX.review && candidate && <Button onClick={() => setStep(STEP_INDEX.connect)}>{t(`${P}.toConnect`)}</Button>}
                            {step === STEP_INDEX.connect && !applied && !deliveryBlocked && (
                                <Button disabled={busy || !candidate} onClick={() => void apply()}>
                                    {busy ? t(`${P}.connecting`) : uncertain ? t(`${P}.retry`) : t(`${P}.connectAction`)}
                                </Button>
                            )}
                        </div>
                    </section>
                </>}
            </>)}
            <details open={advanced} onToggle={event => { setAdvanced(event.currentTarget.open); if (!event.currentTarget.open) setRecoverKey(null); }} className="border-t border-border pt-4">
                <summary className="cursor-pointer py-2 text-sm font-medium max-sm:min-h-11">{t(`${P}.advanced`)}</summary>
                {advanced && <div className="mt-5">
                    <AgentManifestWorkflow key={recoverKey ?? 'advanced'} embedded
                        recoverMember={recoverKey ?? undefined}
                        recoverTeamKey={topologyKey ?? (recoverKey ? status.data?.topology_key ?? undefined : undefined)}
                        scoped={Boolean(topologyKey)}
                        onTeamRemoved={onTeamRemoved}
                        onDraftChange={onDraftChange}
                    />
                </div>}
            </details>
            {removing && topologyKey && <AgentWaitingRemovalDialog
                teamKey={topologyKey} teamName={teamName ?? topologyKey} actor={removing}
                onClose={() => setRemoving(null)}
                onRemoved={() => {
                    if (candidate?.member.actor_key === removing.actor_key) returnToWaiting();
                    else { returnedFrom.current = removing.actor_key; setResumeOpen(true); }
                    setRemoving(null);
                }}
                onTeamRemoved={onTeamRemoved}
            />}
        </div>
        <SlideOverDrawer open={adding} title={t(`${P}.addModel`)} onClose={() => { if (!busy) setAdding(false); }} closeDisabled={busy}
            footer={<Button disabled={busy || !draft.key || !draft.provider || !draft.configured_model_alias} onClick={() => void addModel()}>
                {busy ? t(`${P}.adding`) : t(`${P}.saveModel`)}
            </Button>}>
            <div className="space-y-4 p-5" data-testid="add-model-body">
                <p className="text-sm text-content-secondary">{t(`${P}.modelScope`)}</p>
                <Input label={t('modelAdministration.catalogKey')} value={draft.key} onChange={event => setDraft({ ...draft, key: event.target.value })} required />
                <Input label={t('modelAdministration.provider')} value={draft.provider} onChange={event => setDraft({ ...draft, provider: event.target.value })} required />
                <Input label={t('modelAdministration.configuredAlias')} value={draft.configured_model_alias} onChange={event => setDraft({ ...draft, configured_model_alias: event.target.value })} required />
                <Select label={t('modelAdministration.reasoningTier')} value={draft.reasoning_tier} onChange={event => setDraft({ ...draft, reasoning_tier: Number(event.target.value) as 1 | 2 | 3 })}>
                    {REASONING_TIERS.map(tier => <option key={tier} value={tier}>{reasoningTierLabel(tier, band => t(`modelAdministration.reasoningTierNames.${band}`))}</option>)}
                </Select>
                <Select label={t('modelAdministration.effort')} aria-describedby="connect-model-effort-hint" value={draft.effort} onChange={event => setDraft({ ...draft, effort: event.target.value as ModelEffort })}>
                    {MODEL_EFFORT_LEVELS.map(level => <option key={level} value={level}>{t(`modelAdministration.effort_${level}`)}</option>)}
                </Select>
                <p id="connect-model-effort-hint" className="-mt-2 text-xs text-content-secondary">{t('modelAdministration.effortHint')}</p>
                {(Object.keys(tierOptions) as (keyof typeof tierOptions)[]).map(field => (
                    <Select key={field} label={t(`modelAdministration.${tierLabels[field]}`)} value={draft[field]} onChange={event => setDraft({ ...draft, [field]: event.target.value })}>
                        {tierOptions[field].map(value => <option key={value} value={value}>{t(`modelAdministration.${value}`)}</option>)}
                    </Select>
                ))}
                {modelError && <p role="alert" className="text-sm text-feedback-danger-foreground">{t(`${P}.${MODEL_ERROR_MESSAGES[modelError]}`)}</p>}
            </div>
        </SlideOverDrawer>
    </SharedUnlockContext.Provider>;
};
