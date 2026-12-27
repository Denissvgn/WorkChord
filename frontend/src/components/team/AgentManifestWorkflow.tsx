import { AgentTeamStepList } from '../../components/settings/AgentTeamStepList';
import { useEffect, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import axios from 'axios';
import {
    ChevronDown,
    CircleAlert,
    KeyRound,
    RefreshCw,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Breadcrumbs } from '../../components/layout/Breadcrumbs';
import { AdminAccessGate } from '../../components/settings/AdminAccessGate';
import { MasterProgress } from '../../components/ui/MasterProgress';
import { buildRecoveryManifest } from '../../features/agentTeamSetup/connectAgent';
import { parseAgentTeamMasterEditor } from '../../features/agentTeamSetup/manifest';
import { useRequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { useRefocusAfterRefusal } from '../../features/agentTeamSetup/useRefocusAfterRefusal';
import { addManifestSection, fieldIssues, lineForExactPath, lineRange, pathIssue, syntaxIssue } from '../../features/agentTeamSetup/manifestLocations';
import type { EditorIssue } from '../../features/agentTeamSetup/manifestLocations';
import { AgentTeamManifestPreview } from '../../components/settings/AgentTeamManifestPreview';
import { useToast } from '../../components/feedback/toast';
import {
    deriveAgentTeamStatusScopes,
    type RuntimeReadinessState,
    type SessionAuthorityState,
    type TopologyConfigurationState,
} from '../../features/agentTeamSetup/statusScopes';
import { useManifestCodeText } from '../../features/agentTeamSetup/manifestCodes';
import { useAgentTeamReadiness } from '../../features/agentTeamSetup/useAgentTeamReadiness';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { agentService } from '../../services/agentService';
import type {
    AgentCommandMetadata,
    AgentTeamApplyResponse,
    AgentTeamMaster,
    AgentTeamPlan,
    AgentTeamPlanAction,
    AgentTeamSetupTarget,
    AgentTeamValidation,
} from '../../types/agent';
import { captureFocusOrigin, focusOwnedTarget } from '../../utils/focusLifecycle';
import { formatDateTime } from '../../utils/formatDate';
import { normalizeApiError } from '../../utils/apiError';
import { createAgentCommandMetadata } from '../../utils/modelRouting';
import { RuntimeIdentity } from './RuntimeIdentity';
import { ServerCodes } from './ServerCodes';
import { RequestErrorState, RequestFailureText } from './RequestFailureText';
import { AgentTeamRemovalDialog } from './AgentTeamRemovalDialog';
import { TeamManifestForm } from './TeamManifestForm';
import { PMProjectOwnership } from './PMProjectOwnership';
import { TEAM_TARGETS_KEY as TARGETS_KEY, teamLabel, teamStartingPointsKey as startingPointsKey } from '../../features/agentTeamSetup/teamQueries';
import { Button } from '../../components/common/Button';
import { Select } from '../../components/common/Select';
import { UnsavedLeaveGuard } from '../common/UnsavedLeaveGuard';
import { navigateWithoutLeaveGuards } from '../common/leaveGuardBypass';
import { QueryErrorState, QueryLoadingState } from '../../components/feedback/QueryState';
import { useAgentReasonRefusal } from '../../hooks/useAgentReasonRefusal';
/**
 * Why a dry run was refused before planning. A draft for another topology cannot be
 * fixed by refreshing, only by naming the team; a revision change is fixed by reading
 * the team again. Each keeps the editor text it was found for.
 */
type PlanConflict =
    | { kind: 'identity'; editor: string; draftKey: string; teamKey: string | null }
    | { kind: 'revision'; editor: string; expected: number | null; current: number | null };

const planConflictFrom = (error: unknown, editor: string): PlanConflict | null => {
    if (!axios.isAxiosError(error)) return null;
    const detail: unknown = error.response?.data?.detail;
    if (!detail || typeof detail !== 'object') return null;
    const fields = detail as Record<string, unknown>;
    const text = (value: unknown) => (typeof value === 'string' ? value : null);
    const count = (value: unknown) => (typeof value === 'number' ? value : null);
    if (fields.code === 'agent_team_topology_identity_mismatch') {
        const configured = Array.isArray(fields.configured_topology_keys) ? fields.configured_topology_keys : [];
        return {
            kind: 'identity',
            editor,
            draftKey: text(fields.draft_topology_key) ?? '',
            teamKey: text(fields.expected_topology_key) ?? (configured.length === 1 ? text(configured[0]) : null),
        };
    }
    if (fields.code === 'agent_team_topology_revision_conflict') {
        return {
            kind: 'revision',
            editor,
            expected: count(fields.expected_topology_revision),
            current: count(fields.current_topology_revision),
        };
    }
    return null;
};

const withTopologyKey = (editor: string, topologyKey: string): string | null => {
    try {
        const parsed: unknown = JSON.parse(editor);
        if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return null;
        return `${JSON.stringify({ ...parsed, topology_key: topologyKey }, null, 2)}\n`;
    } catch {
        return null;
    }
};

const actionCanApply = (action: AgentTeamPlanAction): boolean => ![
    'blocked',
    'no_change',
    'unmanaged',
].includes(action.operation);

type StatusTone = 'done' | 'warn' | 'blocked' | 'opt' | 'accent';

const topologyTone: Record<TopologyConfigurationState, StatusTone> = {
    unavailable: 'opt',
    notConfigured: 'warn',
    reconciliationNeeded: 'warn',
    configured: 'done',
    disabled: 'opt',
};

const authorityTone: Record<SessionAuthorityState, StatusTone> = {
    checking: 'opt',
    unverified: 'warn',
    readOnly: 'opt',
    changesAllowed: 'done',
};

const runtimeTone: Record<RuntimeReadinessState, StatusTone> = {
    unknown: 'opt',
    blocked: 'blocked',
    onboarding: 'warn',
    ready: 'done',
    disabled: 'opt',
};

const AGENT_TEAM_OPERATION_KEYS: Record<string, string> = {
    update_team_settings: 'agentTeamSetup.teamManagement.changeSettings',
    create_member: 'agentTeamSetup.operations.createMember',
    adopt_member: 'agentTeamSetup.operations.adoptMember',
    update_member: 'agentTeamSetup.operations.updateMember',
    no_change: 'agentTeamSetup.operations.noChange',
    disable_member: 'agentTeamSetup.operations.disableMember',
    replace_member: 'agentTeamSetup.operations.replaceMember',
    blocked: 'agentTeamSetup.operations.blocked',
    unmanaged: 'agentTeamSetup.operations.unmanaged',
    keep_extra_scopes: 'agentTeamSetup.operations.keepExtraScopes',
    revoke_extra_scopes: 'agentTeamSetup.operations.revokeExtraScopes',
};

// Plan notes naming scopes an owner granted beyond a member's preset, and work:execute on a PM member, which no apply keeps.
const EXTRA_SCOPE_WARNING_KEYS: Record<string, string> = {
    keep_extra_scopes: 'agentTeamSetup.planKeepExtraScopes',
    privileged_extra_scopes: 'agentTeamSetup.planPrivilegedExtraScopes',
    pm_holds_work_execute: 'agentTeamSetup.planPmHoldsWorkExecute',
};

const AGENT_TEAM_RECONCILIATION_KEYS: Record<
    AgentTeamPlanAction['reconciliation_class'],
    string
> = {
    create: 'agentTeamSetup.reconciliationClasses.create',
    safe_update: 'agentTeamSetup.reconciliationClasses.safeUpdate',
    no_change: 'agentTeamSetup.reconciliationClasses.noChange',
    blocked_conflict: 'agentTeamSetup.reconciliationClasses.blockedConflict',
    requires_replacement: 'agentTeamSetup.reconciliationClasses.requiresReplacement',
    propose_disable: 'agentTeamSetup.reconciliationClasses.proposeDisable',
    unmanaged: 'agentTeamSetup.reconciliationClasses.unmanaged',
};

const AGENT_TEAM_APPLY_STATUS_KEYS: Record<
    AgentTeamApplyResponse['status'],
    string
> = {
    completed: 'agentTeamSetup.applyStatuses.completed',
    partial: 'agentTeamSetup.applyStatuses.partial',
    blocked: 'agentTeamSetup.applyStatuses.blocked',
};

const AGENT_TEAM_APPLY_STATUS_TONES: Record<
    AgentTeamApplyResponse['status'],
    StatusTone
> = {
    completed: 'done',
    partial: 'warn',
    blocked: 'blocked',
};

type AgentTeamActionReceiptStatus = AgentTeamApplyResponse['receipts'][number]['status'];
type WorkflowFocusTarget = 'plan' | 'receipt';

interface WorkflowFocusIntent {
    origin: HTMLElement | null;
    target: WorkflowFocusTarget;
    token: number;
}

const AGENT_TEAM_ACTION_STATUS_KEYS: Record<
    AgentTeamActionReceiptStatus,
    string
> = {
    pending: 'agentTeamSetup.actionStatuses.pending',
    applied: 'agentTeamSetup.actionStatuses.applied',
    no_change: 'agentTeamSetup.actionStatuses.noChange',
    blocked: 'agentTeamSetup.actionStatuses.blocked',
};

const AGENT_TEAM_ACTION_STATUS_TONES: Record<
    AgentTeamActionReceiptStatus,
    StatusTone
> = {
    pending: 'warn',
    applied: 'done',
    no_change: 'opt',
    blocked: 'blocked',
};

const manifestText = (manifest: AgentTeamMaster) => `${JSON.stringify(manifest, null, 2)}\n`;

function TeamPlanDiff({ before, after }: Pick<AgentTeamPlanAction, 'before' | 'after'>) {
    const { t } = useTranslation();
    const flatten = (fields: typeof before): Record<string, unknown> => {
        const { readiness_policy, ...values } = fields ?? {};
        return { ...values, ...(readiness_policy && typeof readiness_policy === 'object' && !Array.isArray(readiness_policy) ? readiness_policy : {}) };
    };
    const current = flatten(before);
    const proposed = flatten(after);
    const changed = [...new Set([...Object.keys(current), ...Object.keys(proposed)])]
        .filter(key => JSON.stringify(current[key]) !== JSON.stringify(proposed[key]));
    const display = (value: unknown) => {
        if (value === undefined || value === null) return t('agentTeamSetup.teamManagement.unset');
        if (Array.isArray(value)) return value.join(', ');
        return typeof value === 'object' ? JSON.stringify(value) : String(value);
    };
    if (!changed.length) return null;
    return <dl className="mt-3 space-y-2 border-t border-border pt-3 text-sm">
        {changed.map(key => <div key={key} className="grid gap-1 md:grid-cols-3">
            <dt className="font-medium wrap-break-word">{t(`agentTeamSetup.teamManagement.fields.${key}`, { defaultValue: key })}</dt>
            <dd className="wrap-break-word"><span className="text-content-secondary">{t('agentTeamSetup.teamManagement.before')} </span>{display(current[key])}</dd>
            <dd className="wrap-break-word"><span className="text-content-secondary">{t('agentTeamSetup.teamManagement.after')} </span>{display(proposed[key])}</dd>
        </div>)}
    </dl>;
}

interface WorkflowProps {
    embedded?: boolean;
    recoverMember?: string;
    recoverTeamKey?: string;
    scoped?: boolean;
    structured?: boolean;
    onTeamRemoved?: () => void;
    onDraftChange?: (dirty: boolean, pending: boolean) => void;
}

const AgentManifestWorkflow = ({ embedded = false, ...props }: WorkflowProps) => {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly } = useReadOnly();
    const canMutate = hasAdminAccess && !readOnly;
    // feedback-policy: query loading,error,retry,empty - an empty list opens team creation.
    const targets = useQuery({
        queryKey: TARGETS_KEY,
        queryFn: () => agentService.getAgentTeamSetupTargets(),
        enabled: canMutate,
        retry: false,
    });

    return (
        <div className="wc agent-team-setup-page">
            <div className={embedded ? 'wc-page-stack' : 'wc-page-wide wc-page-stack'}>
                {!embedded && <Breadcrumbs items={[
                    { label: t('nav.settings'), path: '/settings' },
                    { label: t('agentTeamSetup.title') },
                ]} />}
                <h2 className="wc-page-title">{t('agentTeamSetup.title')}</h2>
                {!canMutate ? (
                    <AgentManifestEditor canMutate={false} targets={[]} selectedRevision={0} />
                ) : targets.data ? (
                    <TeamSelection targets={targets.data} {...props} />
                ) : targets.isError ? (
                    <RequestErrorState
                        error={targets.error}
                        lead={t('agentTeamSetup.loadTeamsFailed')}
                        isRetrying={targets.isFetching}
                        onRetry={() => void targets.refetch()}
                    />
                ) : <QueryLoadingState message={t('agentTeamSetup.loadTeams')} />}
            </div>
        </div>
    );
};

const TeamSelection = ({ targets, recoverMember, recoverTeamKey, scoped = false, structured = false, onTeamRemoved, onDraftChange }: {
    targets: AgentTeamSetupTarget[];
    recoverMember?: string;
    recoverTeamKey?: string;
    scoped?: boolean;
    structured?: boolean;
    onTeamRemoved?: () => void;
    onDraftChange?: (dirty: boolean, pending: boolean) => void;
}) => {
    const { t } = useTranslation();
    const toast = useToast();
    const queryClient = useQueryClient();
    const [selection, setSelection] = useState(() => {
        const initial = recoverTeamKey ? targets.find(team => team.topology_key === recoverTeamKey) : targets[0];
        return { key: recoverTeamKey ?? initial?.topology_key, revision: initial?.topology_revision ?? 0, generation: 0 };
    });
    const select = (key: string) => setSelection({
        key,
        revision: targets.find(team => team.topology_key === key)?.topology_revision ?? 0,
        generation: selection.generation + 1,
    });
    const removed = (key: string) => {
        queryClient.setQueryData<AgentTeamSetupTarget[]>(TARGETS_KEY, current => current?.filter(team => team.topology_key !== key));
        queryClient.removeQueries({ queryKey: startingPointsKey(key), exact: true });
        setSelection({ key, revision: 0, generation: selection.generation + 1 });
        toast.success(t('agentTeamSetup.removal.done', { team: key }));
        if (onTeamRemoved) navigateWithoutLeaveGuards(onTeamRemoved);
        // The roster and any work views can now show the disabled actors and released work.
        void queryClient.invalidateQueries({
            predicate: ({ queryKey }) => queryKey[0] !== 'agent-team-setup' || queryKey[1] !== 'removal',
        });
    };

    return <AgentManifestEditor
        key={selection.generation}
        canMutate
        targets={targets}
        teamKey={selection.key}
        selectedRevision={selection.revision}
        focusOnMount={selection.generation > 0}
        recoverMember={selection.generation === 0 ? recoverMember : undefined}
        onSelect={scoped ? undefined : select}
        scoped={scoped}
        structured={structured}
        onDraftChange={onDraftChange}
        onRemoved={removed}
        onApplied={result => {
            if (result.resulting_topology_revision > 0) setSelection({
                ...selection,
                key: result.topology_key,
                revision: result.resulting_topology_revision,
            });
        }}
    />;
};

/**
 * `recoverMember` is the actor key of one member whose key delivery is to be recovered: the stored manifest is loaded,
 * only that member gets a new credential reference, and the dry run opens for review. When the stored team cannot be
 * read, or has no such member, the view stays empty and says so.
 */
const AgentManifestEditor = ({
    canMutate, targets, teamKey, selectedRevision, focusOnMount, recoverMember, onSelect, onApplied, onRemoved,
    scoped = false, structured = false, onDraftChange,
}: {
    canMutate: boolean;
    targets: AgentTeamSetupTarget[];
    teamKey?: string;
    selectedRevision: number;
    focusOnMount?: boolean;
    recoverMember?: string;
    onSelect?: (key: string) => void;
    onApplied?: (result: AgentTeamApplyResponse) => void;
    onRemoved?: (key: string) => void;
    scoped?: boolean;
    structured?: boolean;
    onDraftChange?: (dirty: boolean, pending: boolean) => void;
}) => {
    const { i18n, t } = useTranslation();
    const codeText = useManifestCodeText();
    const queryClient = useQueryClient();
    const readiness = useAgentTeamReadiness(teamKey);
    const fileInput = useRef<HTMLInputElement>(null);
    const planHeadingRef = useRef<HTMLHeadingElement>(null);
    const receiptHeadingRef = useRef<HTMLHeadingElement>(null);
    const workflowRegionRef = useRef<HTMLElement>(null);
    const workflowFocusSequence = useRef(0);
    const pendingWorkflowFocus = useRef<WorkflowFocusIntent | null>(null);
    const pendingStatusRecoveryFocus = useRef<HTMLElement | null>(null);
    const statusRefreshed = useRef(false);
    const statusRetryRef = useRef<HTMLButtonElement>(null);
    const commandInFlight = useRef(false);
    const [draft, setEditor] = useState<string | null>(null);
    const draftRevision = useRef<number | null>(null);
    const [comparison, setComparison] = useState<{ manifest: AgentTeamMaster; revision: number } | null>(null);
    const [editorOpen, setEditorOpen] = useState(false);
    const [showRemoval, setShowRemoval] = useState(false);
    const [importing, setImporting] = useState(false);
    const [missingSection, setMissingSection] = useState<string | null>(null);
    const [validation, setValidation] = useState<AgentTeamValidation | null>(null);
    const [plan, setPlan] = useState<AgentTeamPlan | null>(null);
    const [archiveCleanupIds, setArchiveCleanupIds] = useState<number[] | null>(null);
    const [lastReceipt, setLastReceipt] = useState<AgentTeamApplyResponse | null>(null);
    // The failure itself is kept, not its sentence, so it follows a change of language. `write` marks a refused apply.
    const [localError, setLocalError] = useState<{ error: unknown; write: boolean } | null>(null);
    const describe = useRequestFailure();
    const [planConflict, setPlanConflict] = useState<PlanConflict | null>(null);
    // The reason is the person's own words; nothing is prefilled.
    const [rationale, setRationale] = useState('');
    const rationaleRefusal = useAgentReasonRefusal(rationale);
    const rationaleReady = rationale.trim().length >= 8 && !rationaleRefusal;
    const [editorIssues, setEditorIssues] = useState<EditorIssue[]>([]);
    const editorRef = useRef<HTMLTextAreaElement>(null);
    const toast = useToast();
    const [confirmations, setConfirmations] = useState<Record<string, boolean>>({});
    const [preservedStatusError, setPreservedStatusError] = useState<unknown>(null);
    const [statusRecoveryFocusVersion, setStatusRecoveryFocusVersion] = useState(0);
    const [workflowFocusVersion, setWorkflowFocusVersion] = useState(0);
    const applyAttempts = useRef(new Map<string, AgentCommandMetadata>());
    const configured = targets.some(team => team.topology_key === teamKey);
    // feedback-policy: query loading,error,retry,empty - the current draft loads automatically and an empty team can import or use a template.
    const startingPoints = useQuery({
        queryKey: startingPointsKey(teamKey),
        queryFn: () => agentService.getAgentTeamStartingPoints(teamKey),
        enabled: canMutate,
        retry: false,
        staleTime: 60_000,
    });
    const saved = startingPoints.data?.current;
    const archiveCleanup = startingPoints.data?.archive_cleanup;
    const editor = draft ?? (saved ? manifestText(saved) : '');
    useEffect(() => {
        if (focusOnMount) workflowRegionRef.current?.focus();
    }, [focusOnMount]);

    useEffect(() => {
        const intent = pendingWorkflowFocus.current;
        if (!intent) return;

        const target = (
            intent.target === 'plan' && plan
                ? planHeadingRef.current
                : intent.target === 'receipt' && lastReceipt
                    ? receiptHeadingRef.current
                    : null
        ) ?? workflowRegionRef.current;
        focusOwnedTarget(intent.origin, target);
        pendingWorkflowFocus.current = null;
    }, [lastReceipt, plan, workflowFocusVersion]);

    const beginWorkflowFocus = (
        target: WorkflowFocusTarget,
        origin: HTMLElement | null,
    ) => {
        const token = workflowFocusSequence.current + 1;
        workflowFocusSequence.current = token;
        pendingWorkflowFocus.current = { origin, target, token };
        return token;
    };

    const cancelWorkflowFocus = (token: number) => {
        if (pendingWorkflowFocus.current?.token === token) {
            pendingWorkflowFocus.current = null;
        }
    };

    const settleWorkflowFocus = (token: number) => {
        if (pendingWorkflowFocus.current?.token === token) {
            setWorkflowFocusVersion(current => current + 1);
        }
    };

    // feedback-policy: mutation pending,inline - identity and revision refusals get their own recovery panel.
    const planMutation = useMutation({
        mutationFn: async ({
            manifest,
            cleanup,
        }: {
            editor: string;
            focusToken: number;
            manifest: AgentTeamMaster;
            cleanup?: { expectedRevision: number; actorIds: number[] };
        }) => {
            const validation = await agentService.validateAgentTeamMaster(manifest);
            if (!validation.valid) return { validation, plan: null };
            if (cleanup && teamKey) {
                const plan = await agentService.planAgentTeamMaster(manifest, cleanup.expectedRevision, teamKey);
                const archivedActorIds = new Set(plan.actions
                    .filter(action => action.operation === 'disable_member' && action.preconditions.directory_archived === true)
                    .map(action => action.target_actor_id));
                if (plan.topology_key !== teamKey || plan.expected_topology_revision !== cleanup.expectedRevision
                    || cleanup.actorIds.some(id => !archivedActorIds.has(id))) {
                    throw new Error(t('agentTeamSetup.archiveCleanupChanged'));
                }
                return { validation, plan };
            }
            let plan: AgentTeamPlan;
            if (scoped) {
                const revision = draftRevision.current ?? startingPoints.data?.topology_revision ?? selectedRevision;
                plan = await agentService.planAgentTeamMaster(manifest, revision, teamKey ?? null, true);
            } else {
                const fresh = await agentService.getAgentTeamSetupTargets();
                const target = fresh.find(team => team.topology_key === teamKey);
                // A draft bound to a saved team cannot silently become a create when that team disappears.
                const revision = selectedRevision ? target?.topology_revision ?? selectedRevision : 0;
                plan = await agentService.planAgentTeamMaster(manifest, revision, teamKey ?? null);
            }
            return { validation, plan };
        },
        onSuccess: ({ validation, plan }, variables) => {
            if (pendingWorkflowFocus.current?.token !== variables.focusToken) return;
            setValidation(validation);
            setPlan(plan);
            setArchiveCleanupIds(variables.cleanup?.actorIds ?? null);
            setConfirmations({});
            setLastReceipt(null);
            setLocalError(null);
            setPlanConflict(null);
            if (!plan) setEditorOpen(true);
            settleWorkflowFocus(variables.focusToken);
        },
        onError: (error, variables) => {
            cancelWorkflowFocus(variables.focusToken);
            if (variables.cleanup) {
                setEditor(null);
                setLocalError({ error, write: false });
                void queryClient.invalidateQueries({ queryKey: startingPointsKey(teamKey), exact: true });
                return;
            }
            const conflict = planConflictFrom(error, variables.editor);
            setPlanConflict(conflict);
            const issues = axios.isAxiosError(error) ? fieldIssues(variables.editor, error.response?.data?.detail, t) : [];
            setEditorIssues(issues);
            if (issues.length && !structured) setEditorOpen(true);
            setLocalError(conflict || issues.length ? null : { error, write: false });
            refocus.refuse();
        },
        onSettled: () => {
            commandInFlight.current = false;
        },
    });

    // feedback-policy: mutation pending,inline
    const applyMutation = useMutation({
        mutationFn: ({
            manifest,
            currentPlan,
            actions,
            group,
        }: {
            manifest: AgentTeamMaster;
            currentPlan: AgentTeamPlan;
            actions: AgentTeamPlanAction[];
            group: boolean;
            focusToken: number;
        }) => {
            const actionIds = actions.map(action => action.action_id);
            const confirmedIds = actionIds.filter(id => confirmations[id]);
            const attempt = JSON.stringify([currentPlan.plan_digest, actionIds, confirmedIds, rationale]);
            const metadata = applyAttempts.current.get(attempt) ?? createAgentCommandMetadata(rationale);
            applyAttempts.current.set(attempt, metadata);
            const reviewTeamSettings = scoped && archiveCleanupIds === null;
            if (reviewTeamSettings) return group
                ? agentService.applyAgentTeamActions(manifest, currentPlan, actionIds, metadata, confirmedIds, true)
                : agentService.applyAgentTeamAction(manifest, currentPlan, actionIds[0], confirmedIds.length > 0, metadata, true);
            if (!group) return agentService.applyAgentTeamAction(manifest, currentPlan, actionIds[0], confirmedIds.length > 0, metadata);
            return confirmedIds.length
                ? agentService.applyAgentTeamActions(manifest, currentPlan, actionIds, metadata, confirmedIds)
                : agentService.applyAgentTeamActions(manifest, currentPlan, actionIds, metadata);
        },
        onSuccess: async (result, variables) => {
            applyAttempts.current.clear();
            setLastReceipt(result);
            if (archiveCleanupIds !== null && result.status === 'completed') setEditor(null);
            setPlan(null);
            setValidation(null);
            setLocalError(null);
            onApplied?.(result);
            if (scoped) {
                draftRevision.current = result.status === 'completed' ? null : result.resulting_topology_revision;
                if (result.status === 'completed') setEditor(null);
            }
            settleWorkflowFocus(variables.focusToken);
            await queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] });
        },
        onError: (error, variables) => {
            cancelWorkflowFocus(variables.focusToken);
            setLocalError({ error, write: true });
            refocus.refuse();
        },
        onSettled: () => {
            commandInFlight.current = false;
        },
    });
    // A recovery for one named member starts from the stored team and goes straight to plan review.
    const recoveryStarted = useRef(false);
    const [recoveryUnavailable, setRecoveryUnavailable] = useState(false);
    useEffect(() => {
        if (!recoverMember || recoveryStarted.current || !canMutate) return;
        recoveryStarted.current = true;
        // A fresh read, so the new reference is built on the team as it is now.
        void agentService.getAgentTeamStartingPoints(teamKey).then(points => {
            const recovery = points.current ? buildRecoveryManifest(points.current, recoverMember) : null;
            if (!recovery) {
                setRecoveryUnavailable(true);
                return;
            }
            const text = manifestText(recovery.manifest);
            setEditor(text);
            commandInFlight.current = true;
            const focusToken = beginWorkflowFocus('plan', captureFocusOrigin());
            planMutation.mutate({ manifest: recovery.manifest, focusToken, editor: text });
        }, () => setRecoveryUnavailable(true));
        // eslint-disable-next-line react-hooks/exhaustive-deps -- starts once per recovery, when the setup can be changed
    }, [canMutate, recoverMember, teamKey]);
    const busy = planMutation.isPending || applyMutation.isPending || importing;
    const refocus = useRefocusAfterRefusal(planMutation.isPending || applyMutation.isPending);
    const dirty = draft !== null && (!saved || draft !== manifestText(saved));
    useEffect(() => { onDraftChange?.(dirty, busy); }, [onDraftChange, dirty, busy]);
    const statusFailure = normalizeApiError(readiness.error, '');
    const broken = configured && (
        statusFailure.code === 'agent_team_stored_manifest_invalid'
        || (startingPoints.isSuccess && !saved)
    );
    const statusAccessDenied = statusFailure.status === 401 || statusFailure.status === 403;
    const statusError: unknown = readiness.isError && !broken ? readiness.error : preservedStatusError;
    const statusScopes = deriveAgentTeamStatusScopes({
        status: readiness.status,
        isLoading: readiness.isPending,
    });
    const lastConfirmed = readiness.dataUpdatedAt > 0
        ? formatDateTime(new Date(readiness.dataUpdatedAt), i18n.language)
        : null;

    useEffect(() => {
        const origin = pendingStatusRecoveryFocus.current;
        if (!origin || readiness.isFetching) return;

        focusOwnedTarget(
            origin,
            statusError !== null ? origin : workflowRegionRef.current,
        );
        pendingStatusRecoveryFocus.current = null;
    }, [readiness.isFetching, statusError, statusRecoveryFocusVersion]);

    // A refresh that fails replaces its own button with the message and Retry, so focus goes there.
    useEffect(() => {
        if (!statusRefreshed.current || readiness.isFetching) return;
        statusRefreshed.current = false;
        if (statusError !== null && document.activeElement === document.body) statusRetryRef.current?.focus();
    }, [readiness.isFetching, statusError]);

    const retryStatus = async (origin: HTMLElement) => {
        if (readiness.isFetching) return;
        pendingStatusRecoveryFocus.current = origin;
        setPreservedStatusError(statusError);
        try {
            await readiness.refetch();
        } finally {
            setPreservedStatusError(null);
            setStatusRecoveryFocusVersion(current => current + 1);
        }
    };

    const currentManifest = (): AgentTeamMaster | null => {
        try {
            const manifest = parseAgentTeamMasterEditor(editor);
            setLocalError(null);
            setEditorIssues([]);
            return manifest;
        } catch (error) {
            // Point at the line: a syntax position, or the JSON path the secret check names.
            setEditorOpen(true);
            const refusal = describe(error);
            const issue = syntaxIssue(editor, error) ?? pathIssue(editor, error instanceof Error ? error.message : String(error));
            // The page's own checks are worded; a syntax error keeps the browser's words in the disclosure.
            setEditorIssues([{ ...issue, message: refusal.lines.join(' '), ...(refusal.messages.length ? { serverMessage: refusal.messages.join(' ') } : {}) }]);
            setLocalError(null);
            return null;
        }
    };
    const goToLine = (line: number) => {
        const target = editorRef.current;
        if (!target) return;
        const [start, end] = lineRange(editor, line);
        target.focus();
        target.setSelectionRange(start, end);
        const lineHeight = Number.parseFloat(getComputedStyle(target).lineHeight) || 18;
        target.scrollTop = Math.max(0, (line - 3) * lineHeight);
    };
    const replaceEditor = (text: string | null) => {
        const previous = draft;
        resetDraft(text);
        toast.success(t('agentTeamSetup.start.replaced'), { actionLabel: t('feedback.undo'), durationMs: 10000, onAction: () => restoreEditor(previous) });
    };
    const resetDraft = (text: string | null) => {
        if (text === null) draftRevision.current = null;
        else if (draft === null || draftRevision.current === null) draftRevision.current = startingPoints.data?.topology_revision ?? selectedRevision;
        setComparison(null);
        setEditor(text);
        setValidation(null);
        setPlan(null);
        setPlanConflict(null);
        setLastReceipt(null);
        setLocalError(null);
        setEditorIssues([]);
        setMissingSection(null);
        pendingWorkflowFocus.current = null;
    };
    const restoreEditor = (text: string | null) => {
        if (!commandInFlight.current) resetDraft(text);
    };
    // Steps that are written in the manifest open the section they describe.
    const STEP_SECTIONS: Partial<Record<string, string>> = {
        master: 'schema_version', controller: 'controller', workers: 'workers', bindings: 'controller.model_binding_keys', verifier: 'verifiers',
    };
    const openStepSection = (stepId: string) => {
        const path = STEP_SECTIONS[stepId];
        if (!path) return;
        setEditorOpen(true);
        const line = lineForExactPath(editor, path);
        if (line !== null) {
            setMissingSection(null);
            window.setTimeout(() => goToLine(line), 0);
            return;
        }
        // The draft has no such section: say so and offer to add it, or point at the JSON problem.
        setMissingSection(currentManifest() ? path : null);
    };
    const addMissingSection = () => {
        if (!missingSection) return;
        const next = addManifestSection(editor, missingSection);
        if (next === null) {
            setMissingSection(null);
            setLocalError({ error: t('agentTeamSetup.sectionNotAddable', { section: missingSection.split('.').pop() }), write: false });
            return;
        }
        const previous = draft;
        toast.success(t('agentTeamSetup.sectionAdded', { section: missingSection.split('.').pop() }), {
            actionLabel: t('feedback.undo'), durationMs: 10000, onAction: () => restoreEditor(previous),
        });
        resetDraft(next);
        const line = lineForExactPath(next, missingSection);
        if (line === null) return;
        // The textarea shows the new text after the next render.
        window.setTimeout(() => {
            const target = editorRef.current;
            if (!target) return;
            const [start, end] = lineRange(next, line);
            target.focus();
            target.setSelectionRange(start, end);
        }, 0);
    };
    const handlePlan = (origin: HTMLElement | null) => {
        if (!canMutate || busy || commandInFlight.current) return;
        const manifest = currentManifest();
        if (manifest) {
            commandInFlight.current = true;
            setEditor(editor);
            setValidation(null);
            setPlan(null);
            setLastReceipt(null);
            const control = origin ?? captureFocusOrigin();
            refocus.remember(control);
            const focusToken = beginWorkflowFocus('plan', control);
            planMutation.mutate({ manifest, focusToken, editor });
        }
    };
    const reviewArchiveCleanup = (origin: HTMLElement) => {
        if (!canMutate || busy || commandInFlight.current || !archiveCleanup?.manifest) return;
        const text = manifestText(archiveCleanup.manifest);
        resetDraft(text);
        commandInFlight.current = true;
        const focusToken = beginWorkflowFocus('plan', origin);
        planMutation.mutate({
            manifest: archiveCleanup.manifest, editor: text, focusToken,
            cleanup: { expectedRevision: archiveCleanup.topology_revision, actorIds: archiveCleanup.actor_ids },
        });
    };
    // A refused dry run's recovery applies only to the draft it was refused for.
    const activePlanConflict = planConflict?.editor === editor ? planConflict : null;
    const adaptDraftToTeam = (teamKey: string) => {
        const adapted = withTopologyKey(editor, teamKey);
        if (adapted === null) return;
        setPlanConflict(null);
        replaceEditor(adapted);
        setEditorOpen(true);
        window.setTimeout(() => editorRef.current?.focus(), 0);
    };
    const handleApply = (
        actions: AgentTeamPlanAction[],
        origin: HTMLElement | null,
        group = false,
    ) => {
        if (!canMutate || busy || commandInFlight.current || !rationaleReady || !actions.length) return;
        const manifest = currentManifest();
        if (!manifest || !plan) return;
        commandInFlight.current = true;
        const control = origin ?? captureFocusOrigin();
        refocus.remember(control);
        const focusToken = beginWorkflowFocus('receipt', control);
        applyMutation.mutate({
            manifest,
            currentPlan: plan,
            actions,
            group,
            focusToken,
        });
    };
    // Safe updates need no confirmation and change no authority, so they can go together.
    const planActions = (plan?.actions ?? []).filter(action => (
        archiveCleanupIds === null || (action.operation === 'disable_member' && action.preconditions.directory_archived === true
            && action.target_actor_id !== null && archiveCleanupIds.includes(action.target_actor_id))
    ));
    const ordinaryActions = planActions.filter(action => actionCanApply(action) && !action.requires_explicit_confirmation && !action.authority_change);
    const controllerKey = validation?.normalized_manifest?.controller?.actor_key;
    const initialController = plan?.expected_topology_revision === 0
        ? planActions.find(action => action.actor_key === controllerKey)
        : undefined;
    const safeActions = !initialController || ordinaryActions.includes(initialController) ? ordinaryActions : [];
    const cleanupActions = archiveCleanupIds === null ? [] : planActions.filter(actionCanApply);
    const selectedActions = scoped && !initialController ? [
        ...safeActions,
        ...planActions.filter(action => actionCanApply(action) && confirmations[action.action_id] && !safeActions.includes(action)),
    ] : safeActions;
    const groupedActions = archiveCleanupIds === null ? selectedActions : cleanupActions;
    const groupNeedsConfirmation = groupedActions.some(action => action.requires_explicit_confirmation && !confirmations[action.action_id]);
    const actionableActions = planActions.filter(action => action.operation !== 'no_change');
    const unchangedActions = planActions.filter(action => action.operation === 'no_change');
    const repairAction = broken && !actionableActions.some(actionCanApply) ? unchangedActions[0] : undefined;
    const planNeedsRationale = Boolean(repairAction)
        || (initialController ? actionCanApply(initialController) : planActions.some(actionCanApply));
    const loadFile = async (file: File | undefined) => {
        if (!file || busy || commandInFlight.current) return;
        setImporting(true);
        try {
            const nextEditor = await file.text();
            const manifest = parseAgentTeamMasterEditor(nextEditor);
            replaceEditor(manifestText(manifest));
        } catch (error) {
            setLocalError({ error, write: false });
        } finally {
            setImporting(false);
            if (fileInput.current) fileInput.current.value = '';
        }
    };

    const receiptCodes = [...new Set([...(lastReceipt?.blocker_codes ?? []), ...(lastReceipt?.receipts ?? []).flatMap(receipt => receipt.blocker_code ?? [])])];
    const visibleMembers = readiness.status?.members.filter(member => !member.directory_archived) ?? [];
    const memberCounts = {
        ready: visibleMembers.filter(member => member.runtime_ready).length,
        total: visibleMembers.length,
    };
    const confirmedProgress = readiness.progress;
    const runtimeAction = t(`agentTeamSetup.statusScopes.runtime.actions.${
        statusScopes.topology === 'notConfigured'
            ? 'topologyRequired'
            : statusScopes.runtime
    }`);
    const progressText = confirmedProgress
        ? t('agentTeamSetup.checksComplete', {
            done: confirmedProgress.done,
            total: confirmedProgress.total,
        })
        : null;
    const operationLabel = (operation: string) => {
        const key = AGENT_TEAM_OPERATION_KEYS[operation];
        return key ? t(key) : operation;
    };

    const renderPlanAction = (action: AgentTeamPlanAction) => {
        const headingId = 'agent-team-plan-action-' + action.action_id;
        const labels = {
            action: operationLabel(action.operation),
            actor: typeof action.after?.display_name === 'string'
                ? action.after.display_name
                : action.actor_key,
        };
        const heading = action.operation === 'update_team_settings' ? labels.action : t('agentTeamSetup.actionHeadingFor', labels);
        const individualApply = actionCanApply(action) && (scoped || !ordinaryActions.includes(action))
            && (!initialController || action === initialController);
        const applying = applyMutation.isPending
            && !applyMutation.variables?.group
            && applyMutation.variables?.actions[0] === action;
        return (
            <section key={action.action_id} className="agent-team-plan-action" aria-labelledby={headingId}>
                <div className="between agent-team-plan-action-layout">
                    <div className="min-w-0">
                        <h4 id={headingId} className="agent-team-plan-action-title wrap-anywhere">
                            {heading}
                        </h4>
                        <div className="row wrap">
                            <span className="pill agent-team-technical-pill">{t(AGENT_TEAM_RECONCILIATION_KEYS[action.reconciliation_class])}</span>
                            {action.authority_change && <span className="pill warn">{t('agentTeamSetup.authorityChange')}</span>}
                        </div>
                        {action.blocker_code && (
                            <div className="agent-team-code-list mt-2" data-testid="plan-action-code">
                                <strong className="text-feedback-danger-foreground">{codeText(action.blocker_code).label}</strong>
                                <span className="muted">{codeText(action.blocker_code).recovery}</span>
                                <ServerCodes codes={[action.blocker_code]} subject={heading} />
                            </div>
                        )}
                    </div>
                    {individualApply && (
                        <div className="col agent-team-plan-action-controls">
                            {action.requires_explicit_confirmation && (
                                <label className="row agent-team-action-confirmation">
                                    <input
                                        type="checkbox"
                                        checked={Boolean(confirmations[action.action_id])}
                                        disabled={busy}
                                        onChange={event => setConfirmations(current => ({ ...current, [action.action_id]: event.target.checked }))}
                                    />
                                    {t('agentTeamSetup.confirmActionFor', labels)}
                                </label>
                            )}
                            {archiveCleanupIds === null && <Button
                                variant="secondary"
                                isLoading={applying}
                                aria-label={t('agentTeamSetup.applyActionFor', labels)}
                                disabled={busy || !rationaleReady || (action.requires_explicit_confirmation && !confirmations[action.action_id])}
                                onClick={event => handleApply([action], event.currentTarget)}
                            >
                                {t('agentTeamSetup.applyAction')}
                            </Button>}
                        </div>
                    )}
                </div>
                {scoped && (action.before || action.after) && <TeamPlanDiff before={action.before} after={action.after} />}
            </section>
        );
    };

    const canChooseTeam = Boolean(onSelect) && (targets.length > 1 || (targets.length > 0 && !configured));
    const showStartActions = !editor && !saved;
    const template = startingPoints.data?.template;
    const importButton = (label: string) => (
        <Button type="button" variant="secondary" disabled={busy} onClick={() => fileInput.current?.click()}>
            {label}
        </Button>
    );

    return (
        <div className="space-y-4">
            {structured && <UnsavedLeaveGuard when={dirty || busy} blockSearchChanges
                title={t('agentTeamSetup.teamManagement.discardSettingsTitle')}
                description={t('agentTeamSetup.teamManagement.discardSettingsBody')}
                leaveLabel={t('taskEditor.discard')} stayLabel={t('taskEditor.keepEditing')} closeLabel={t('actions.close')} />}
            <section
                ref={workflowRegionRef}
                className="wc-master-focus-region space-y-4"
                aria-label={t('agentTeamSetup.workflowTitle')}
                tabIndex={-1}
            >
                <AdminAccessGate accessGranted={canMutate} headingLevel={3} surface="setup">
                    <section className="card card-pad space-y-4" aria-label={t('agentTeamSetup.savedTeam')}>
                        {teamKey && (
                            <div className="flex flex-wrap items-start justify-between gap-3">
                                {canChooseTeam ? (
                                    <div className="w-64 min-w-0 max-w-full">
                                        <Select label={t('agentTeamSetup.savedTeam')} disabled={busy || showRemoval} value={teamKey} onChange={event => onSelect?.(event.target.value)}>
                                            {!configured && <option value={teamKey}>{teamKey}</option>}
                                            {targets.map(team => (
                                                <option key={team.topology_key} value={team.topology_key}>{teamLabel(team, targets)}</option>
                                            ))}
                                        </Select>
                                    </div>
                                ) : <h3 className="m-0 min-w-0 wrap-anywhere text-base font-semibold">{teamKey}</h3>}
                                {configured && (
                                    <Button
                                        type="button"
                                        size="sm"
                                        variant="secondary"
                                        disabled={applyMutation.isPending}
                                        onClick={() => setShowRemoval(true)}
                                    >
                                        {t('agentTeamSetup.removal.action')}
                                    </Button>
                                )}
                            </div>
                        )}
                        <input
                            ref={fileInput}
                            type="file"
                            aria-label={t('agentTeamSetup.import')}
                            accept="application/json,.json"
                            hidden
                            onChange={event => void loadFile(event.target.files?.[0])}
                        />
                        {broken && (
                            <p role="alert" className="m-0 text-sm text-feedback-danger-foreground">
                                {t('agentTeamSetup.brokenConfig')}
                            </p>
                        )}
                        {configured && !broken && memberCounts.total > 0 && (
                            <p className="m-0 text-sm text-content-secondary">
                                {t('agentTeamSetup.membersReadyCount', memberCounts)}
                            </p>
                        )}
                        {configured && !broken && saved && archiveCleanup && (draft === null || editor === manifestText(saved)) && (
                            <div className="space-y-2">
                                {archiveCleanup.needs_replacement && <p className="m-0 text-sm text-content-secondary">{t('agentTeamSetup.archiveCleanupNeedsReplacement')}</p>}
                                {archiveCleanup.manifest && (
                                    <Button type="button" variant="secondary" disabled={busy || showRemoval} onClick={event => reviewArchiveCleanup(event.currentTarget)}>
                                        {t('agentTeamSetup.reviewArchiveCleanup')}
                                    </Button>
                                )}
                            </div>
                        )}
                        {recoveryUnavailable && (
                            <p role="status" className="m-0 text-sm text-content-secondary" data-testid="recovery-unavailable">
                                {t('agentTeamSetup.start.recoveryUnavailable')}
                            </p>
                        )}
                        {startingPoints.isPending && configured && !draft && !broken && (
                            <p className="m-0 text-sm text-content-secondary" role="status">{t('agentTeamSetup.loadDraft')}</p>
                        )}
                        {startingPoints.isError && (
                            <QueryErrorState
                                message={t('agentTeamSetup.start.unavailable')}
                                isRetrying={startingPoints.isFetching}
                                onRetry={() => void startingPoints.refetch()}
                            >
                                <RequestFailureText failure={describe(startingPoints.error)} subject={t('agentTeamSetup.start.unavailable')} />
                            </QueryErrorState>
                        )}
                        {showStartActions && (
                            <>
                                {!configured && <p className="m-0 text-sm text-content-secondary">
                                    {teamKey ? t('agentTeamSetup.rebuildTeam', { team: teamKey }) : t('agentTeamSetup.emptyTeam')}
                                </p>}
                                <div className="flex flex-wrap gap-2">
                                    {(!configured || broken) && (
                                        <Button disabled={busy || !template} onClick={() => { if (template) replaceEditor(manifestText(template)); }}>
                                            {t('agentTeamSetup.start.template')}
                                        </Button>
                                    )}
                                    {importButton(t(broken ? 'agentTeamSetup.importReplacement' : 'agentTeamSetup.import'))}
                                </div>
                            </>
                        )}
                        {structured && editor.trim() && (
                            <TeamManifestForm text={editor} template={template} rolePackages={startingPoints.data?.role_packages}
                                status={readiness.status ?? undefined} busy={busy}
                                onChange={manifest => resetDraft(manifestText(manifest))} issues={editorIssues} />
                        )}
                        {structured && readiness.status?.topology_key === teamKey && readiness.status?.can_mutate && (
                            <PMProjectOwnership status={readiness.status} />
                        )}
                        {!structured && editor.trim() && <AgentTeamManifestPreview text={editor} teamKey={teamKey} />}
                        <details open={editorOpen} onToggle={event => setEditorOpen(event.currentTarget.open)}>
                            <summary className="cursor-pointer rounded-sm py-2 text-sm font-medium max-sm:min-h-11">
                                {t(structured ? 'agentTeamSetup.teamManagement.advanced' : 'agentTeamSetup.editJson')}
                            </summary>
                            <div className="mt-3 space-y-3">
                                {!showStartActions && <div className="flex flex-wrap gap-2">
                                    {importButton(t('agentTeamSetup.import'))}
                                    {draft !== null && saved && (
                                        <Button variant="secondary" disabled={busy} onClick={() => replaceEditor(null)}>
                                            {t('agentTeamSetup.start.current')}
                                        </Button>
                                    )}
                                </div>}
                                <div className="field">
                                    <label className="field-lbl" htmlFor="agent-team-master-editor">
                                        {t('agentTeamSetup.secretFreeJson')}
                                    </label>
                                    <textarea
                                        ref={editorRef}
                                        aria-describedby={editorIssues.length > 0 ? 'agent-team-editor-issues' : undefined}
                                        id="agent-team-master-editor"
                                        className="input mono agent-team-master-editor"
                                        rows={18}
                                        spellCheck={false}
                                        value={editor}
                                        disabled={!canMutate || busy}
                                        onChange={event => resetDraft(event.target.value)}
                                    />
                                    <div className="field-hint">
                                        <KeyRound size={12} aria-hidden="true" />{' '}
                                        {t('agentTeamSetup.noSecrets')}
                                    </div>
                                    {missingSection && (
                                        <div role="status" className="mt-2 flex flex-wrap items-center gap-2 text-sm">
                                            <span>{t('agentTeamSetup.sectionMissing', { section: missingSection.split('.').pop() })}</span>
                                            <Button type="button" variant="secondary" onClick={addMissingSection}>
                                                {t('agentTeamSetup.addSection', { section: missingSection.split('.').pop() })}
                                            </Button>
                                        </div>
                                    )}
                                    {editorIssues.length > 0 && (
                                        <div role="alert" className="mt-2 space-y-1 text-sm text-feedback-danger-foreground">
                                            <ul id="agent-team-editor-issues" className="space-y-1">
                                                {editorIssues.map((issue, index) => (
                                                    <li key={`${issue.line}-${index}`} className="flex flex-wrap items-baseline gap-2">
                                                        {issue.line !== null
                                                            ? <Button type="button" className="font-semibold underline" onClick={() => goToLine(issue.line!)} variant="plain">{t('agentTeamSetup.issueLine', { line: issue.line })}</Button>
                                                            : <strong>{t('agentTeamSetup.issueNoLine')}</strong>}
                                                        {issue.path && <code className="mono break-all">{issue.path}</code>}
                                                        <span className="min-w-0 wrap-anywhere">{issue.message}</span>
                                                    </li>
                                                ))}
                                            </ul>
                                            <ServerCodes codes={[...new Set(editorIssues.flatMap(issue => issue.code ?? []))]}
                                                messages={editorIssues.flatMap(issue => issue.serverMessage ?? [])} subject={t('agentTeamSetup.secretFreeJson')} />
                                        </div>
                                    )}
                                </div>
                            </div>
                        </details>

                        {validation && validation.blocker_codes.length > 0 && (
                            <div role="alert">
                                <p className="text-sm font-semibold">{t('agentTeamSetup.validationIssues')}</p>
                                <ul className="agent-team-code-list" aria-label={t('agentTeamSetup.blockersLabel')} data-testid="validation-codes">
                                    {validation.blocker_codes.map(code => (
                                        <li key={code}>
                                            <strong>{codeText(code).label}</strong>
                                            <span className="muted">{codeText(code).recovery}</span>
                                        </li>
                                    ))}
                                </ul>
                                <ServerCodes codes={validation.blocker_codes} subject={t('agentTeamSetup.validationIssues')} />
                            </div>
                        )}
                        {!plan && editor.trim() && (
                            <Button
                                type="button"
                                disabled={busy}
                                isLoading={planMutation.isPending}
                                onClick={event => handlePlan(event.currentTarget)}
                            >
                                {t(planMutation.isPending ? 'agentTeamSetup.reviewingChanges' : 'agentTeamSetup.reviewChanges')}
                            </Button>
                        )}
                    </section>
                    {localError && (
                        <div className="space-y-2">
                            <RequestErrorState error={localError.error} write={localError.write} title={t('agentTeamSetup.errorTitle')} />
                            {plan && applyMutation.isError && (
                                <Button variant="secondary" onClick={event => handlePlan(event.currentTarget)}>
                                    {t('agentTeamSetup.planConflict.retryPlan')}
                                </Button>
                            )}
                        </div>
                    )}
                    {activePlanConflict && (
                        <div className="card card-pad" role="alert" style={{ borderColor: 'var(--blocked-line)' }}>
                            <div className="row" style={{ alignItems: 'flex-start' }}>
                                <CircleAlert size={17} aria-hidden="true" style={{ color: 'var(--blocked)' }} />
                                {activePlanConflict.kind === 'identity' ? (
                                    <div className="col" style={{ gap: 8 }}>
                                        <h2 className="wc-state-heading">{t('agentTeamSetup.planConflict.identityTitle')}</h2>
                                        <p className="muted" style={{ margin: 0 }}>
                                            {activePlanConflict.teamKey
                                                ? t('agentTeamSetup.planConflict.identityBody', { draft: activePlanConflict.draftKey, team: activePlanConflict.teamKey })
                                                : t('agentTeamSetup.planConflict.identityNoTeamBody', { draft: activePlanConflict.draftKey })}
                                        </p>
                                        {activePlanConflict.teamKey && (
                                            <div className="row wrap">
                                                <Button
                                                    type="button"
                                                    variant="secondary"
                                                    disabled={busy}
                                                    onClick={() => adaptDraftToTeam(activePlanConflict.teamKey as string)}
                                                >
                                                    {t('agentTeamSetup.planConflict.useTeamKey', { team: activePlanConflict.teamKey })}
                                                </Button>
                                                <span className="muted">{t('agentTeamSetup.planConflict.identityNext')}</span>
                                            </div>
                                        )}
                                    </div>
                                ) : (
                                    <div className="col" style={{ gap: 8 }}>
                                        <h2 className="wc-state-heading">{t('agentTeamSetup.planConflict.revisionTitle')}</h2>
                                        <p className="muted" style={{ margin: 0 }}>
                                            {t('agentTeamSetup.planConflict.revisionBody', {
                                                expected: activePlanConflict.expected ?? '—',
                                                current: activePlanConflict.current ?? '—',
                                            })}
                                        </p>
                                        {scoped && comparison && <details open className="space-y-2">
                                            <summary>{t('agentTeamSetup.teamManagement.compareSaved')}</summary>
                                            <TeamManifestForm text={manifestText(comparison.manifest)} template={template} busy onChange={() => {}} issues={[]} />
                                            <Button variant="secondary" onClick={event => {
                                                draftRevision.current = comparison.revision;
                                                setComparison(null);
                                                handlePlan(event.currentTarget);
                                            }}>{t('agentTeamSetup.teamManagement.rebase')}</Button>
                                        </details>}
                                        <div className="row wrap">
                                            <Button
                                                type="button"
                                                variant="secondary"
                                                disabled={busy}
                                                onClick={event => {
                                                    if (!scoped) { handlePlan(event.currentTarget); return; }
                                                    void startingPoints.refetch().then(result => {
                                                        if (result.data?.current && result.data.topology_revision) {
                                                            setComparison({ manifest: result.data.current, revision: result.data.topology_revision });
                                                        }
                                                    });
                                                }}
                                            >
                                                {t('agentTeamSetup.planConflict.retryPlan')}
                                            </Button>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {plan && (
                        <section className="card">
                            <div className="card-head between">
                                <div>
                                    <h3
                                        ref={planHeadingRef}
                                        className="wc-master-section-title wc-master-focus-heading"
                                        tabIndex={-1}
                                    >
                                        {t('agentTeamSetup.planTitle')}
                                    </h3>
                                </div>
                            </div>
                            <div className="card-pad col">
                                {/* Members the plan leaves unchanged although their key delivery is unconfirmed; the plan is not blocked by them. */}
                                {(plan.warnings ?? []).filter(warning => warning.code === 'credential_delivery_uncertain').map(warning => (
                                    <p key={`${warning.code}-${warning.actor_key}`} className="muted" role="status" data-testid="plan-delivery-warning">
                                        {t('agentTeamSetup.planDeliveryWarning', { name: `${warning.display_name} (${warning.actor_name})` })}
                                    </p>
                                ))}
                                {/* Members whose actor already has a link to a person's profile: the link is kept, and routing gives the agent no work through it. */}
                                {(plan.warnings ?? []).filter(warning => warning.code === 'agent_profile_is_person').map(warning => (
                                    <p key={`${warning.code}-${warning.actor_key}`} className="muted" role="status" data-testid="plan-person-profile-warning">
                                        {t('agentTeamSetup.planPersonProfileWarning', { name: `${warning.display_name} (${warning.actor_name})` })}
                                    </p>
                                ))}
                                {(plan.warnings ?? []).filter(warning => EXTRA_SCOPE_WARNING_KEYS[warning.code] && warning.scopes?.length).map(warning => (
                                    <p key={`${warning.code}-${warning.actor_key}`} className="muted" role="status" data-testid="plan-extra-scopes-warning">
                                        {t(EXTRA_SCOPE_WARNING_KEYS[warning.code], {
                                            name: `${warning.display_name} (${warning.actor_name})`,
                                            scopes: (warning.scopes ?? []).join(', '),
                                        })}
                                    </p>
                                ))}
                                {planNeedsRationale && (
                                    <div className="field">
                                        <label className="field-lbl" htmlFor="agent-team-rationale">
                                            {t('agentTeamSetup.rationale')}
                                        </label>
                                        <input
                                            id="agent-team-rationale"
                                            className="input"
                                            value={rationale}
                                            disabled={busy}
                                            aria-describedby={rationaleRefusal ? 'agent-team-rationale-error agent-team-rationale-hint' : 'agent-team-rationale-hint'}
                                            aria-invalid={Boolean(rationaleRefusal)}
                                            placeholder={t('agentTeamSetup.rationalePlaceholder')}
                                            onChange={event => setRationale(event.target.value)}
                                        />
                                        {rationaleRefusal && <p id="agent-team-rationale-error" className="field-error" role="alert">{rationaleRefusal}</p>}
                                        <div id="agent-team-rationale-hint" className="field-hint">{t('agentTeamSetup.rationaleHint')}</div>
                                    </div>
                                )}
                                {actionableActions.length === 0 && !repairAction && (
                                    <p className="muted agent-team-no-actions" role="status">
                                        {unchangedActions.length > 0
                                            ? t('agentTeamSetup.nothingToApply', { count: unchangedActions.length })
                                            : t('agentTeamSetup.noActions')}
                                    </p>
                                )}
                                {initialController && !ordinaryActions.includes(initialController) && (
                                    <p className="muted agent-team-no-actions" role="status">
                                        {t('agentTeamSetup.applyControllerFirst')}
                                    </p>
                                )}
                                {actionableActions.length > 0 && !planNeedsRationale && !initialController && (
                                    <p className="muted agent-team-no-actions" role="status">
                                        {t('agentTeamSetup.nothingApplicable')}
                                    </p>
                                )}
                                {(groupedActions.length > 0 || repairAction) && (
                                    <div className="flex flex-wrap items-center gap-3">
                                        {repairAction && <p className="text-sm text-content-secondary">{t('agentTeamSetup.repairConfig')}</p>}
                                        <Button
                                            disabled={busy || !rationaleReady || groupNeedsConfirmation}
                                            onClick={event => handleApply(repairAction ? [repairAction] : groupedActions, event.currentTarget, !repairAction)}
                                            isLoading={applyMutation.isPending && (applyMutation.variables?.group || Boolean(repairAction))}
                                        >
                                            {t(archiveCleanupIds !== null ? 'agentTeamSetup.applyArchiveCleanup' : scoped ? 'agentTeamSetup.teamManagement.applySelected' : 'agentTeamSetup.applyChanges')}
                                        </Button>
                                    </div>
                                )}
                                {actionableActions.map(renderPlanAction)}
                                {unchangedActions.length > 0 && (
                                    <details className="agent-team-unchanged">
                                        <summary className="agent-team-unchanged-summary">
                                            {t('agentTeamSetup.unchangedSummary', { count: unchangedActions.length })}
                                            <ChevronDown size={15} aria-hidden="true" />
                                        </summary>
                                        <div className="col agent-team-unchanged-list">
                                            {unchangedActions.map(renderPlanAction)}
                                        </div>
                                    </details>
                                )}
                            </div>
                        </section>
                    )}

                    {lastReceipt && (
                        <section className="card card-pad">
                            <h3
                                ref={receiptHeadingRef}
                                className="wc-master-section-title wc-master-focus-heading"
                                tabIndex={-1}
                            >
                                {t('agentTeamSetup.receiptTitle')}
                            </h3>
                            <div className="muted agent-team-technical-line" style={{ marginTop: 6 }}>
                                <span className="mono">{lastReceipt.apply_id}</span>
                                {' · '}
                                <span className={`pill sm ${AGENT_TEAM_APPLY_STATUS_TONES[lastReceipt.status]}`}>
                                    {t(AGENT_TEAM_APPLY_STATUS_KEYS[lastReceipt.status])}
                                </span>
                                {' · '}
                                <span className="mono">
                                    {t('agentTeamSetup.topologyRevision', {
                                        revision: lastReceipt.resulting_topology_revision,
                                    })}
                                </span>
                            </div>
                            {receiptCodes.length > 0 && (
                                <div role="alert" className="mt-2">
                                    <ul className="agent-team-code-list" aria-label={t('agentTeamSetup.blockersLabel')}>
                                        {receiptCodes.map(code => (
                                            <li key={code}>
                                                <strong>{codeText(code).label}</strong>
                                                <span className="muted">{codeText(code).recovery}</span>
                                            </li>
                                        ))}
                                    </ul>
                                    <ServerCodes codes={receiptCodes} subject={t('agentTeamSetup.receiptTitle')} />
                                </div>
                            )}
                            <ul className="agent-team-receipts">
                                {lastReceipt.receipts.map(receipt => (
                                    <li
                                        key={receipt.action_id}
                                        className={`pill agent-team-technical-pill ${
                                            AGENT_TEAM_ACTION_STATUS_TONES[receipt.status]
                                        }`}
                                    >
                                        <span className="mono">{receipt.action_id}</span>
                                        <span aria-hidden="true">:</span>
                                        {t(AGENT_TEAM_ACTION_STATUS_KEYS[receipt.status])}
                                    </li>
                                ))}
                            </ul>
                        </section>
                    )}
                </AdminAccessGate>
            </section>
            {canMutate && teamKey && showRemoval && (
                <AgentTeamRemovalDialog teamKey={teamKey} onClose={() => setShowRemoval(false)} onRemoved={() => onRemoved?.(teamKey)} />
            )}
            <details className="card card-pad">
                <summary className="cursor-pointer rounded-sm py-2 text-sm font-semibold max-sm:min-h-11">
                    {t('agentTeamSetup.diagnostics')}
                </summary>
                <div className="mt-4 space-y-4">
                    {statusError !== null && (
                        <RequestErrorState
                            title={t('agentTeamSetup.statusUnavailableTitle')}
                            error={statusError}
                            isRetrying={readiness.isFetching}
                            keepRetryFocus
                            retryButtonRef={statusRetryRef}
                            onRetry={statusAccessDenied ? undefined : () => {
                                const origin = captureFocusOrigin();
                                if (origin) void retryStatus(origin);
                            }}
                        />
                    )}
                    <section
                        className="agent-team-status-summary"
                        aria-labelledby="agent-team-status-heading"
                        aria-busy={readiness.isFetching}
                    >
                        <h2 id="agent-team-status-heading" className="sr-only">
                            {t('agentTeamSetup.statusScopes.label')}
                        </h2>
                        <dl className="agent-team-status-scopes">
                            <div className="agent-team-status-scope">
                                <dt>{t('agentTeamSetup.statusScopes.topology.title')}</dt>
                                <dd className="agent-team-status-state">
                                    <span className={`pill ${topologyTone[statusScopes.topology]}`}>
                                        {t(`agentTeamSetup.statusScopes.topology.states.${statusScopes.topology}`)}
                                    </span>
                                </dd>
                                <dd className="agent-team-status-evidence">
                                    {readiness.status?.topology_key
                                        ? t('agentTeamSetup.statusScopes.topology.recordEvidence', {
                                            key: readiness.status.topology_key,
                                            revision: readiness.status.topology_revision ?? '—',
                                        })
                                        : t('agentTeamSetup.statusScopes.topology.noRecordEvidence')}
                                </dd>
                            </div>
                            <div className="agent-team-status-scope">
                                <dt>{t('agentTeamSetup.statusScopes.authority.title')}</dt>
                                <dd className="agent-team-status-state">
                                    <span className={`pill ${authorityTone[statusScopes.authority]}`}>
                                        {t(`agentTeamSetup.statusScopes.authority.states.${statusScopes.authority}`)}
                                    </span>
                                </dd>
                                <dd className="agent-team-status-evidence">
                                    {t(`agentTeamSetup.statusScopes.authority.evidence.${statusScopes.authority}`)}
                                </dd>
                            </div>
                            <div className="agent-team-status-scope">
                                <dt>{t('agentTeamSetup.statusScopes.runtime.title')}</dt>
                                <dd className="agent-team-status-state">
                                    <span className={`pill ${runtimeTone[statusScopes.runtime]}`}>
                                        {t(`agentTeamSetup.statusScopes.runtime.states.${statusScopes.runtime}`)}
                                    </span>
                                </dd>
                                <dd className="agent-team-status-evidence">
                                    {readiness.status
                                        ? t('agentTeamSetup.statusScopes.runtime.memberEvidence', {
                                            ready: memberCounts.ready,
                                            total: memberCounts.total,
                                        })
                                        : t('agentTeamSetup.statusScopes.runtime.noEvidence')}
                                </dd>
                            </div>
                        </dl>
                        <p className="agent-team-status-freshness" role="status">
                            {readiness.isFetching && !lastConfirmed
                                ? t('agentTeamSetup.statusScopes.checking')
                                : readiness.isFetching && lastConfirmed
                                    ? t('agentTeamSetup.statusScopes.refreshingLastConfirmed', {
                                        date: lastConfirmed,
                                    })
                                : lastConfirmed
                                    ? t('agentTeamSetup.statusScopes.lastConfirmed', {
                                        date: lastConfirmed,
                                    })
                                    : t('agentTeamSetup.statusScopes.notConfirmed')}
                        </p>
                    </section>

                    {statusError === null && !broken && (
                        <Button variant="secondary" size="sm" onClick={() => { statusRefreshed.current = true; void readiness.refetch(); }} isLoading={readiness.isFetching}>
                            <RefreshCw size={13} aria-hidden="true" />
                            {t('actions.refresh')}
                        </Button>
                    )}
                    {confirmedProgress && progressText && (
                        <section aria-label={t('agentTeamSetup.readinessTitle')} className="space-y-3">
                            <MasterProgress
                                completed={confirmedProgress.done}
                                total={confirmedProgress.total}
                                label={t('agentTeamSetup.summaryProgress')}
                                valueText={progressText}
                            />
                            <AgentTeamStepList
                                currentStepId={null}
                                idPrefix="agent-team-diagnostics"
                                steps={readiness.steps}
                                onOpenSection={canMutate && !busy ? openStepSection : undefined}
                            />
                        </section>
                    )}
                    {readiness.status && <p className="m-0 text-sm text-content-secondary">{runtimeAction}</p>}
                    {Boolean(readiness.status?.blocker_codes.length) && (
                        <div>
                            <ul className="agent-team-code-list" aria-label={t('agentTeamSetup.blockersLabel')}>
                                {readiness.status?.blocker_codes.map(code => (
                                    <li key={code}>
                                        <strong>{codeText(code).label}</strong>
                                        <span className="muted">{codeText(code).recovery}</span>
                                    </li>
                                ))}
                            </ul>
                            <ServerCodes codes={readiness.status?.blocker_codes ?? []} subject={t('agentTeamSetup.blockersLabel')} />
                        </div>
                    )}
                    {visibleMembers.map(member => (
                        <section key={member.actor_key} className="card card-pad">
                            <div className="between">
                                <h3 className="agent-team-member-title">{member.display_name}</h3>
                                <span className="pill opt">
                                    {t(`agentTeamSetup.roles.${member.role}`)}
                                </span>
                            </div>
                            <div className="muted mono" style={{ marginTop: 5 }}>{member.actor_key}</div>
                            <dl className="agent-team-member-facts">
                                <div>
                                    <dt>{t('agentTeamSetup.memberConfiguration')}</dt>
                                    <dd>
                                        <span className={`pill ${member.configured ? 'done' : 'warn'}`}>
                                            {t(member.configured
                                                ? 'agentTeamSetup.configured'
                                                : 'agentTeamSetup.notConfigured')}
                                        </span>
                                    </dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.statusScopes.runtime.title')}</dt>
                                    <dd>
                                        <span className={`pill ${member.runtime_ready ? 'done' : 'blocked'}`}>
                                            {t(member.runtime_ready
                                                ? 'agentTeamSetup.statusScopes.runtime.states.ready'
                                                : 'agentTeamSetup.statusScopes.runtime.states.blocked')}
                                        </span>
                                    </dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.acknowledgement')}</dt>
                                    <dd>{t(`agentTeamSetup.acknowledgementStates.${member.acknowledgement_state ?? 'unknown'}`)}</dd>
                                </div>
                                <RuntimeIdentity identity={member.runtime_identity} acknowledgementState={member.acknowledgement_state} />
                                <div>
                                    <dt>{t('agentTeamSetup.modelAttestation')}</dt>
                                    <dd>{t('agentTeamSetup.notIndependentlyAttested')}</dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.memberLifecycle')}</dt>
                                    <dd>{t(`agentTeamSetup.lifecycleStates.${member.lifecycle_state}`)}</dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.connectionEvidence')}</dt>
                                    <dd>{t(`agentTeamSetup.connectionStates.${member.connection_state}`)}</dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.lastObserved')}</dt>
                                    <dd>{member.last_seen_at
                                        ? formatDateTime(member.last_seen_at, i18n.language)
                                        : t('agentTeamSetup.neverObserved')}</dd>
                                </div>
                                <div>
                                    <dt>{t('agentTeamSetup.dispatchAvailability')}</dt>
                                    <dd>{t('agentTeamSetup.availabilityNotEvaluated')}</dd>
                                </div>
                            </dl>
                            <div className="muted" style={{ marginTop: 6 }}>
                                {t('agentTeamSetup.queueEvidence', {
                                    queued: member.queued_assignments ?? '—',
                                    accepted: member.accepted_assignments ?? '—',
                                    running: member.running_runs ?? '—',
                                })}
                            </div>
                            <div className="muted" style={{ marginTop: 6 }}>
                                {member.skill_package.name}@{member.skill_package.version}
                            </div>
                            {member.handoff && (
                                <details className="agent-team-runtime-handoff">
                                    <summary>
                                        {t('agentTeamSetup.handoffFor', {
                                            actor: member.actor_key,
                                            name: member.display_name,
                                        })}
                                    </summary>
                                    <dl className="agent-team-handoff-facts">
                                        <div>
                                            <dt>{t('agentTeamSetup.credentialReference')}</dt>
                                            <dd className="mono">{member.handoff.credential_ref}</dd>
                                        </div>
                                        <div>
                                            <dt>{t('agentTeamSetup.serverUrl')}</dt>
                                            <dd className="mono">{member.handoff.server_url}</dd>
                                        </div>
                                        {member.handoff.network_access && (
                                            <div>
                                                <dt>{t('agentTeamSetup.networkAccess')}</dt>
                                                <dd className="mono">
                                                    {member.handoff.network_access.mode !== 'loopback_only'
                                                        ? member.handoff.network_access.public_origin
                                                        : t('agentTeamSetup.networkLoopbackOnly')}
                                                </dd>
                                                {member.handoff.network_access.certificate && (
                                                    <dd className="mono">
                                                        {t('agentTeamSetup.networkCertificate', {
                                                            issuer: member.handoff.network_access.certificate.issuer
                                                                ?? t('agentTeamSetup.networkIssuerUnknown'),
                                                            fingerprint: member.handoff.network_access.certificate.sha256_fingerprint,
                                                        })}
                                                    </dd>
                                                )}
                                            </div>
                                        )}
                                    </dl>
                                </details>
                            )}
                        </section>
                    ))}
                </div>
            </details>
        </div>
    );
};

export default AgentManifestWorkflow;
