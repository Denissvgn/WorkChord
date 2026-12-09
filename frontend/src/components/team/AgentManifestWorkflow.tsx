import { AgentTeamStepList } from '../../components/settings/AgentTeamStepList';
import { useEffect, useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import axios from 'axios';
import {
    ChevronDown,
    CircleAlert,
    FileJson,
    KeyRound,
    LoaderCircle,
    RefreshCw,
    ShieldCheck,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Breadcrumbs } from '../../components/layout/Breadcrumbs';
import { AdminAccessGate } from '../../components/settings/AdminAccessGate';
import { MasterProgress } from '../../components/ui/MasterProgress';
import {
    AGENT_TEAM_STEP_DEFINITIONS,
    stateTone,
} from '../../features/agentTeamSetup/masters';
import { buildRecoveryManifest } from '../../features/agentTeamSetup/connectAgent';
import { parseAgentTeamMasterEditor } from '../../features/agentTeamSetup/manifest';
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
import { agentService } from '../../services/agentService';
import type {
    AgentTeamApplyResponse,
    AgentTeamMaster,
    AgentTeamPlan,
    AgentTeamPlanAction,
    AgentTeamValidation,
} from '../../types/agent';
import { captureFocusOrigin, focusOwnedTarget } from '../../utils/focusLifecycle';
import { formatDateTime } from '../../utils/formatDate';
import { RuntimeIdentity } from './RuntimeIdentity';
import { DisabledReason } from '../../components/common/DisabledReason';

import { Button } from '../../components/common/Button';
const errorMessage = (error: unknown): string => {
    if (axios.isAxiosError(error)) {
        const detail = error.response?.data?.detail;
        if (typeof detail === 'string') return detail;
        if (detail && typeof detail === 'object') {
            const code = 'code' in detail ? String(detail.code) : '';
            const message = 'message' in detail ? String(detail.message) : '';
            return [code, message].filter(Boolean).join(': ');
        }
    }
    return error instanceof Error ? error.message : String(error);
};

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

const newCommandId = (prefix: string): string => (
    typeof crypto !== 'undefined' && 'randomUUID' in crypto
        ? `${prefix}-${crypto.randomUUID()}`
        : `${prefix}-${Date.now().toString(36)}`
);

const STARTER_MANIFEST = '{\n  "schema_version": "agent-team-master-v1"\n}\n';

/**
 * `recoverMember` is the actor key of one member whose key delivery is to be recovered: the stored manifest is loaded,
 * only that member gets a new credential reference, and the dry run opens for review. When the stored team cannot be
 * read, or has no such member, the view stays empty and says so.
 */
const AgentManifestWorkflow = ({ embedded = false, recoverMember }: { embedded?: boolean; recoverMember?: string }) => {
    const { i18n, t } = useTranslation();
    const codeText = useManifestCodeText();
    const queryClient = useQueryClient();
    const readiness = useAgentTeamReadiness();
    const fileInput = useRef<HTMLInputElement>(null);
    const planHeadingRef = useRef<HTMLHeadingElement>(null);
    const receiptHeadingRef = useRef<HTMLHeadingElement>(null);
    const workflowRegionRef = useRef<HTMLElement>(null);
    const workflowFocusSequence = useRef(0);
    const pendingWorkflowFocus = useRef<WorkflowFocusIntent | null>(null);
    const pendingStatusRecoveryFocus = useRef<HTMLElement | null>(null);
    const commandInFlight = useRef(false);
    const [editor, setEditor] = useState(STARTER_MANIFEST);
    const [missingSection, setMissingSection] = useState<string | null>(null);
    const [validation, setValidation] = useState<AgentTeamValidation | null>(null);
    const [plan, setPlan] = useState<AgentTeamPlan | null>(null);
    const [lastReceipt, setLastReceipt] = useState<AgentTeamApplyResponse | null>(null);
    const [localError, setLocalError] = useState<string | null>(null);
    const [planConflict, setPlanConflict] = useState<PlanConflict | null>(null);
    // The reason is the person's own words; nothing is prefilled.
    const [rationale, setRationale] = useState('');
    const rationaleReady = rationale.trim().length >= 8;
    const [editorIssues, setEditorIssues] = useState<EditorIssue[]>([]);
    const editorRef = useRef<HTMLTextAreaElement>(null);
    const toast = useToast();
    const [confirmations, setConfirmations] = useState<Record<string, boolean>>({});
    const [preservedStatusError, setPreservedStatusError] = useState<string | null>(null);
    const [statusRecoveryFocusVersion, setStatusRecoveryFocusVersion] = useState(0);
    const [workflowFocusVersion, setWorkflowFocusVersion] = useState(0);
    const [runtimeDetailsOpen, setRuntimeDetailsOpen] = useState(() => (
        typeof window === 'undefined' || typeof window.matchMedia !== 'function'
            ? true
            : !window.matchMedia('(max-width: 1100px)').matches
    ));
    const idempotencyKeys = useRef<Record<string, string>>({});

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

    // feedback-policy: mutation pending,inline
    const validateMutation = useMutation({
        mutationFn: (manifest: AgentTeamMaster) => (
            agentService.validateAgentTeamMaster(manifest)
        ),
        onSuccess: result => {
            setValidation(result);
            setPlan(null);
            setLastReceipt(null);
            setLocalError(null);
        },
        onError: error => {
            const issues = axios.isAxiosError(error) ? fieldIssues(editor, error.response?.data?.detail, t) : [];
            setEditorIssues(issues);
            setLocalError(issues.length > 0 ? null : errorMessage(error));
        },
        onSettled: () => {
            commandInFlight.current = false;
        },
    });

    // feedback-policy: mutation pending,inline - identity and revision refusals get their own recovery panel.
    const planMutation = useMutation({
        mutationFn: async ({
            manifest,
        }: {
            editor: string;
            focusToken: number;
            manifest: AgentTeamMaster;
        }) => {
            // Read the team again so the dry run is bound to its current key and revision.
            const fresh = await readiness.refetch();
            const team = fresh.data ?? readiness.status;
            return agentService.planAgentTeamMaster(
                manifest,
                team?.topology_revision ?? 0,
                team?.topology_key ?? null,
            );
        },
        onSuccess: (result, variables) => {
            if (pendingWorkflowFocus.current?.token !== variables.focusToken) return;
            setPlan(result);
            setConfirmations({});
            setLastReceipt(null);
            setLocalError(null);
            setPlanConflict(null);
            settleWorkflowFocus(variables.focusToken);
        },
        onError: (error, variables) => {
            cancelWorkflowFocus(variables.focusToken);
            const conflict = planConflictFrom(error, variables.editor);
            setPlanConflict(conflict);
            setLocalError(conflict ? null : errorMessage(error));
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
            action,
        }: {
            manifest: AgentTeamMaster;
            currentPlan: AgentTeamPlan;
            action: AgentTeamPlanAction;
            focusToken: number;
        }) => {
            const idempotencyKey = (
                idempotencyKeys.current[action.action_id]
                ?? newCommandId(`team-${action.action_id}`)
            );
            idempotencyKeys.current[action.action_id] = idempotencyKey;
            return agentService.applyAgentTeamAction(
                manifest,
                currentPlan,
                action.action_id,
                Boolean(confirmations[action.action_id]),
                {
                    idempotencyKey,
                    rationale,
                    correlationId: newCommandId('agent-team-ui'),
                },
            );
        },
        onSuccess: async (result, variables) => {
            delete idempotencyKeys.current[variables.action.action_id];
            if (pendingWorkflowFocus.current?.token !== variables.focusToken) return;
            setLastReceipt(result);
            setPlan(null);
            setValidation(null);
            setLocalError(null);
            settleWorkflowFocus(variables.focusToken);
            await queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] });
        },
        onError: (error, variables) => {
            cancelWorkflowFocus(variables.focusToken);
            setLocalError(errorMessage(error));
        },
        onSettled: () => {
            commandInFlight.current = false;
        },
    });

    // feedback-policy: query loading,error,retry,empty - the start buttons say when a starting point is unavailable.
    const startingPoints = useQuery({
        queryKey: ['agent-team-setup', 'starting-points'],
        queryFn: () => agentService.getAgentTeamStartingPoints(),
        enabled: readiness.status?.can_mutate === true,
        staleTime: 60000,
    });
    // Apply every safe update at once; authority changes and confirmations keep their own step.
    // feedback-policy: mutation pending,inline
    const applySafeMutation = useMutation({
        mutationFn: ({ manifest, currentPlan, actions }: { manifest: AgentTeamMaster; currentPlan: AgentTeamPlan; actions: AgentTeamPlanAction[]; focusToken: number }) =>
            agentService.applyAgentTeamActions(manifest, currentPlan, actions.map(action => action.action_id), {
                idempotencyKey: newCommandId('team-safe-batch'), rationale, correlationId: newCommandId('agent-team-ui'),
            }),
        onSuccess: async (result, variables) => {
            if (pendingWorkflowFocus.current?.token !== variables.focusToken) return;
            setLastReceipt(result);
            setPlan(null);
            setValidation(null);
            setLocalError(null);
            settleWorkflowFocus(variables.focusToken);
            await queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] });
        },
        onError: (error, variables) => {
            cancelWorkflowFocus(variables.focusToken);
            setLocalError(errorMessage(error));
        },
        onSettled: () => {
            commandInFlight.current = false;
        },
    });
    // A recovery for one named member starts from the stored team and goes straight to plan review.
    const recoveryStarted = useRef(false);
    const [recoveryUnavailable, setRecoveryUnavailable] = useState(false);
    useEffect(() => {
        if (!recoverMember || recoveryStarted.current || readiness.status?.can_mutate !== true) return;
        recoveryStarted.current = true;
        // A fresh read, so the new reference is built on the team as it is now.
        void agentService.getAgentTeamStartingPoints().then(points => {
            const recovery = points.current ? buildRecoveryManifest(points.current, recoverMember) : null;
            if (!recovery) {
                setRecoveryUnavailable(true);
                return;
            }
            const text = `${JSON.stringify(recovery.manifest, null, 2)}\n`;
            setEditor(text);
            commandInFlight.current = true;
            const focusToken = beginWorkflowFocus('plan', captureFocusOrigin());
            planMutation.mutate({ manifest: recovery.manifest, focusToken, editor: text });
        }, () => setRecoveryUnavailable(true));
        // eslint-disable-next-line react-hooks/exhaustive-deps -- starts once per recovery, when the setup can be changed
    }, [recoverMember, readiness.status?.can_mutate]);
    const busy = validateMutation.isPending
        || planMutation.isPending
        || applyMutation.isPending
        || applySafeMutation.isPending;
    const canMutate = readiness.status?.can_mutate === true;
    // Without an admin or agent key the status cannot be read; say that plainly
    // instead of echoing request headers, and do not offer a retry that cannot work.
    const statusAccessDenied = readiness.isError
        && axios.isAxiosError(readiness.error)
        && [401, 403].includes(readiness.error.response?.status ?? 0);
    const statusError = readiness.isError
        ? (statusAccessDenied ? t('agentTeamSetup.statusNeedsKey') : errorMessage(readiness.error))
        : preservedStatusError;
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
            statusError ? origin : workflowRegionRef.current,
        );
        pendingStatusRecoveryFocus.current = null;
    }, [readiness.isFetching, statusError, statusRecoveryFocusVersion]);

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
            setEditorIssues([syntaxIssue(editor, error) ?? pathIssue(editor, errorMessage(error))]);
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
    const replaceEditor = (text: string) => {
        const previous = editor;
        setEditor(text);
        setValidation(null);
        setPlan(null);
        setLastReceipt(null);
        setLocalError(null);
        setEditorIssues([]);
        setMissingSection(null);
        pendingWorkflowFocus.current = null;
        toast.success(t('agentTeamSetup.start.replaced'), { actionLabel: t('feedback.undo'), durationMs: 10000, onAction: () => restoreEditor(previous) });
    };
    const restoreEditor = (text: string) => {
        setEditor(text);
        setValidation(null);
        setPlan(null);
        setLastReceipt(null);
        setLocalError(null);
        setEditorIssues([]);
        setMissingSection(null);
    };
    // Steps that are written in the manifest open the section they describe.
    const STEP_SECTIONS: Partial<Record<string, string>> = {
        master: 'schema_version', controller: 'controller', workers: 'workers', bindings: 'controller.model_binding_keys', verifier: 'verifiers',
    };
    const openStepSection = (stepId: string) => {
        const path = STEP_SECTIONS[stepId];
        if (!path) return;
        const line = lineForExactPath(editor, path);
        if (line !== null) {
            setMissingSection(null);
            goToLine(line);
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
            setLocalError(t('agentTeamSetup.sectionNotAddable', { section: missingSection.split('.').pop() }));
            return;
        }
        const previous = editor;
        toast.success(t('agentTeamSetup.sectionAdded', { section: missingSection.split('.').pop() }), {
            actionLabel: t('feedback.undo'), durationMs: 10000, onAction: () => restoreEditor(previous),
        });
        setEditor(next);
        setValidation(null);
        setPlan(null);
        setLastReceipt(null);
        setLocalError(null);
        setEditorIssues([]);
        pendingWorkflowFocus.current = null;
        const line = lineForExactPath(next, missingSection);
        setMissingSection(null);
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
    const draftStatus = validation
        ? validation.valid === true ? 'valid' : 'invalid'
        : editorIssues.length > 0 || localError
            ? 'invalid'
            : editor === STARTER_MANIFEST ? 'starter' : 'unvalidated';
    const handleValidate = () => {
        if (busy || commandInFlight.current) return;
        const manifest = currentManifest();
        if (manifest) {
            commandInFlight.current = true;
            validateMutation.mutate(manifest);
        }
    };
    const handlePlan = (origin: HTMLElement | null) => {
        if (busy || commandInFlight.current) return;
        const manifest = currentManifest();
        if (manifest) {
            commandInFlight.current = true;
            const focusToken = beginWorkflowFocus(
                'plan',
                origin ?? captureFocusOrigin(),
            );
            planMutation.mutate({ manifest, focusToken, editor });
        }
    };
    // A refused dry run's recovery applies only to the draft it was refused for.
    const activePlanConflict = planConflict?.editor === editor ? planConflict : null;
    const adaptDraftToTeam = (teamKey: string) => {
        const adapted = withTopologyKey(editor, teamKey);
        if (adapted === null) return;
        setPlanConflict(null);
        replaceEditor(adapted);
        // The recovery panel closes; keep the operator in the draft they now validate again.
        window.setTimeout(() => editorRef.current?.focus(), 0);
    };
    const handleApply = (
        action: AgentTeamPlanAction,
        origin: HTMLElement | null,
    ) => {
        if (busy || commandInFlight.current) return;
        const manifest = currentManifest();
        if (!manifest || !plan) return;
        commandInFlight.current = true;
        const focusToken = beginWorkflowFocus(
            'receipt',
            origin ?? captureFocusOrigin(),
        );
        applyMutation.mutate({
            manifest,
            currentPlan: plan,
            action,
            focusToken,
        });
    };
    // Safe updates need no confirmation and change no authority, so they can go together.
    const safeActions = (plan?.actions ?? []).filter(action => actionCanApply(action) && !action.requires_explicit_confirmation && !action.authority_change);
    // Actions that change nothing lead to a summary instead of a card each.
    const planActions = plan?.actions ?? [];
    const actionableActions = planActions.filter(action => action.operation !== 'no_change');
    const unchangedActions = planActions.filter(action => action.operation === 'no_change');
    const planNeedsRationale = planActions.some(actionCanApply);
    const handleApplySafe = (origin: HTMLElement | null) => {
        if (busy || commandInFlight.current || !plan) return;
        const manifest = currentManifest();
        if (!manifest) return;
        commandInFlight.current = true;
        const focusToken = beginWorkflowFocus('receipt', origin ?? captureFocusOrigin());
        applySafeMutation.mutate({ manifest, currentPlan: plan, actions: safeActions, focusToken });
    };
    const loadFile = async (file: File | undefined) => {
        if (!file) return;
        try {
            const nextEditor = await file.text();
            parseAgentTeamMasterEditor(nextEditor);
            setEditor(`${JSON.stringify(JSON.parse(nextEditor), null, 2)}\n`);
            setValidation(null);
            setPlan(null);
            setLastReceipt(null);
            setLocalError(null);
            pendingWorkflowFocus.current = null;
        } catch (error) {
            setLocalError(errorMessage(error));
        } finally {
            if (fileInput.current) fileInput.current.value = '';
        }
    };

    const memberCounts = useMemo(() => ({
        ready: readiness.status?.members.filter(member => member.runtime_ready).length ?? 0,
        total: readiness.status?.members.length ?? 0,
    }), [readiness.status]);
    const confirmedProgress = readiness.progress;
    const setupComplete = Boolean(
        readiness.status
        && confirmedProgress
        && confirmedProgress.done === confirmedProgress.total,
    );
    const currentSetupDefinition = readiness.status
        ? AGENT_TEAM_STEP_DEFINITIONS.find(
            definition => readiness.steps[definition.id]?.state !== 'done',
        ) ?? null
        : null;
    const currentSetupStep = currentSetupDefinition
        ? readiness.steps[currentSetupDefinition.id]
        : null;
    const currentSetupTone = setupComplete ? 'done' : stateTone(currentSetupStep?.state);
    const currentSetupStepId = currentSetupDefinition?.id ?? null;
    const mobileBlockerCodes = currentSetupStep?.blocker_codes.length
        ? currentSetupStep.blocker_codes
        : readiness.status?.blocker_codes ?? [];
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
        const index = planActions.indexOf(action);
                                            const actionHeadingId = `agent-team-plan-action-${index}`;
                                            const actionLabel = operationLabel(action.operation);
                                            const actionHeading = t(
                                                'agentTeamSetup.actionHeadingFor',
                                                {
                                                    action: actionLabel,
                                                    actionId: action.action_id,
                                                    actor: action.actor_key,
                                                },
                                            );
                                            const actionApplying = (
                                                applyMutation.isPending
                                                && applyMutation.variables?.action.action_id
                                                    === action.action_id
                                            );
                                            return (
                                            <section
                                                key={action.action_id}
                                                className="agent-team-plan-action"
                                                aria-labelledby={actionHeadingId}
                                            >
                                                <div className="between agent-team-plan-action-layout">
                                                    <div>
                                                        <h4
                                                            id={actionHeadingId}
                                                            className="agent-team-plan-action-title"
                                                        >
                                                            {actionHeading}
                                                        </h4>
                                                        <div className="row wrap">
                                                            <strong className="mono agent-team-action-id">
                                                                {action.action_id}
                                                            </strong>
                                                            <span className="pill agent-team-technical-pill">
                                                                {t(AGENT_TEAM_RECONCILIATION_KEYS[
                                                                    action.reconciliation_class
                                                                ])}
                                                            </span>
                                                            {action.authority_change && (
                                                                <span className="pill warn">
                                                                    {t('agentTeamSetup.authorityChange')}
                                                                </span>
                                                            )}
                                                        </div>
                                                        <div
                                                            className="muted mono agent-team-technical-line"
                                                            style={{ marginTop: 5 }}
                                                        >
                                                            {action.actor_key}
                                                        </div>
                                                        {action.blocker_code && (
                                                            <div className="agent-team-code-list" style={{ marginTop: 5 }} data-testid="plan-action-code">
                                                                <strong style={{ color: 'var(--blocked)' }}>{codeText(action.blocker_code).label}</strong>
                                                                <span className="muted">{codeText(action.blocker_code).recovery}</span>
                                                                <small className="mono muted">{action.blocker_code}</small>
                                                            </div>
                                                        )}
                                                    </div>
                                                    {action.operation !== 'no_change' && (
<div className="col agent-team-plan-action-controls">
                                                        {action.requires_explicit_confirmation && (
                                                            <label className="row agent-team-action-confirmation">
                                                                <input
                                                                    type="checkbox"
                                                                    checked={Boolean(confirmations[action.action_id])}
                                                                    disabled={busy}
                                                                    onChange={event => setConfirmations(current => ({
                                                                        ...current,
                                                                        [action.action_id]: event.target.checked,
                                                                    }))}
                                                                />
                                                                {t('agentTeamSetup.confirmActionFor', {
                                                                    action: actionLabel,
                                                                    actionId: action.action_id,
                                                                    actor: action.actor_key,
                                                                })}
                                                            </label>
                                                        )}
                                                        <Button
                                                            type="button"

                                                            aria-busy={actionApplying || undefined}
                                                            aria-label={t('agentTeamSetup.applyActionFor', {
                                                                action: actionLabel,
                                                                actionId: action.action_id,
                                                                actor: action.actor_key,
                                                            })}
                                                            disabled={
                                                                applyMutation.isPending
                                                                || applySafeMutation.isPending
                                                                || !rationaleReady
                                                                || !actionCanApply(action)
                                                                || (
                                                                    action.requires_explicit_confirmation
                                                                    && !confirmations[action.action_id]
                                                                )
                                                            }
                                                            onClick={event => handleApply(
                                                                action,
                                                                event.currentTarget,
                                                            )}
                                                         variant="secondary">
                                                            {actionApplying && (
                                                                <LoaderCircle
                                                                    size={13}
                                                                    className="animate-spin"
                                                                    aria-hidden="true"
                                                                />
                                                            )}
                                                            {actionApplying
                                                                ? t('agentTeamSetup.applying')
                                                                : t('agentTeamSetup.applyAction')}
                                                        </Button>
                                                    </div>
)}
                                                </div>
                                            </section>
                                            );
    };

    return (
        <div className="wc agent-team-setup-page">
            <div className={embedded ? "wc-page-stack" : "wc-page-wide wc-page-stack"}>
                {!embedded && <Breadcrumbs items={[
                    { label: t('nav.settings'), path: '/settings' },
                    { label: t('agentTeamSetup.title') },
                ]} />}

                <header className="wc-page-head">
                    <div className="wc-page-copy">
                        <div className="row" style={{ gap: 10 }}>
                            <ShieldCheck size={22} aria-hidden="true" />
                            <h2 className="wc-page-title">{t('agentTeamSetup.title')}</h2>
                        </div>
                        <p className="wc-page-sub">{t('agentTeamSetup.description')}</p>
                    </div>
                    <div className="wc-page-actions">
                        <Button
                            type="button"

                            onClick={() => readiness.refetch()}
                            disabled={readiness.isFetching}
                         variant="secondary" size="sm">
                            <RefreshCw size={13} aria-hidden="true" />
                            {readiness.isFetching
                                ? t('actions.refreshing')
                                : t('actions.refresh')}
                        </Button>
                    </div>
                </header>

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

                {localError && (
                    <div className="card card-pad" role="alert" style={{ borderColor: 'var(--blocked-line)' }}>
                        <div className="row" style={{ alignItems: 'flex-start' }}>
                            <CircleAlert size={17} aria-hidden="true" style={{ color: 'var(--blocked)' }} />
                            <div>
                                <h2 className="wc-state-heading">
                                    {t('agentTeamSetup.errorTitle')}
                                </h2>
                                <div className="muted mono" style={{ marginTop: 4 }}>
                                    {localError}
                                </div>
                            </div>
                        </div>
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
                                    <div className="row wrap">
                                        <Button
                                            type="button"
                                            variant="secondary"
                                            disabled={busy || validation?.valid !== true}
                                            onClick={event => handlePlan(event.currentTarget)}
                                        >
                                            {t('agentTeamSetup.planConflict.retryPlan')}
                                        </Button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                )}

                {statusError && (
                    <div className="card card-pad" role="alert" style={{ borderColor: 'var(--blocked-line)' }}>
                        <div className="between" style={{ alignItems: 'flex-start' }}>
                            <div className="row" style={{ alignItems: 'flex-start' }}>
                                <CircleAlert size={17} aria-hidden="true" style={{ color: 'var(--blocked)' }} />
                                <div>
                                    <h2 className="wc-state-heading">
                                        {t('agentTeamSetup.statusUnavailableTitle')}
                                    </h2>
                                    <div className={statusAccessDenied ? 'muted' : 'muted mono'} style={{ marginTop: 4 }}>
                                        {statusError}
                                    </div>
                                </div>
                            </div>
                            {!statusAccessDenied && <Button
                                type="button"

                                disabled={readiness.isFetching}
                                onClick={event => {
                                    void retryStatus(event.currentTarget);
                                }}
                             variant="secondary" size="sm">
                                <RefreshCw size={13} aria-hidden="true" />
                                {t('queryFeedback.retry')}
                            </Button>}
                        </div>
                    </div>
                )}

                {readiness.status && confirmedProgress && progressText && (
                    <section
                        className="agent-team-mobile-context card"
                        aria-labelledby="agent-team-mobile-readiness-title"
                    >
                        <h2 id="agent-team-mobile-readiness-title">
                            {t('agentTeamSetup.readinessTitle')}
                        </h2>
                        <p className="agent-team-mobile-context-progress">{t('agentTeamSetup.appliedTopology')}</p>
                        <div className="agent-team-mobile-context-head">
                            <div>
                                <h3>
                                    {setupComplete
                                        ? t('agentTeamSetup.setupComplete')
                                        : t('agentTeamSetup.currentCheckNamed', {
                                            check: t(currentSetupDefinition!.titleKey),
                                        })}
                                </h3>
                            </div>
                            <span className={`pill ${currentSetupTone}`}>
                                {t(`agentTeamSetup.stepStates.${currentSetupTone}`)}
                            </span>
                        </div>
                        <p className="agent-team-mobile-context-action">
                            {setupComplete
                                ? t('agentTeamSetup.allChecksCompleteBody')
                                : t(`agentTeamSetup.steps.${currentSetupDefinition!.id}.action`)}
                        </p>
                        {mobileBlockerCodes.length > 0 && (
                            <ul
                                className="agent-team-mobile-blockers"
                                aria-label={t('agentTeamSetup.blockersLabel')}
                            >
                                {mobileBlockerCodes.map(code => (
                                    <li key={code} className="pill warn">
                                        <span>{codeText(code).recovery}</span>
                                        <small className="mono">{code}</small>
                                    </li>
                                ))}
                            </ul>
                        )}
                        <p className="agent-team-mobile-context-progress" aria-hidden="true">
                            {progressText}
                        </p>
                        <MasterProgress
                            completed={confirmedProgress.done}
                            label={t('agentTeamSetup.summaryProgress')}
                            total={confirmedProgress.total}
                            valueText={progressText}
                        />
                        <details className="agent-team-mobile-steps">
                            <summary aria-label={t('agentTeamSetup.allChecks')}>
                                <span>{t('agentTeamSetup.allChecks')}</span>
                                <span className="tnum" aria-hidden="true">{progressText}</span>
                            </summary>
                            <AgentTeamStepList
                                currentStepId={currentSetupStepId}
                                idPrefix="agent-team-mobile"
                                steps={readiness.steps}
                            />
                        </details>
                    </section>
                )}

                <div className="wc-master agent-team-master-layout">
                    <aside
                        className="wc-master-rail"
                        aria-labelledby="agent-team-readiness-heading"
                    >
                        <header className="wc-master-rail-head agent-team-rail-head">
                            <h2
                                id="agent-team-readiness-heading"
                                className="wc-master-rail-title"
                            >
                                {t('agentTeamSetup.readinessTitle')}
                            </h2>
                            <p className="wc-master-rail-progress-text">{t('agentTeamSetup.appliedTopology')}</p>
                            {readiness.status && confirmedProgress && progressText ? (
                                <>
                                    <p className="wc-master-rail-progress-text" aria-hidden="true">
                                        {progressText}
                                    </p>
                                    <MasterProgress
                                        completed={confirmedProgress.done}
                                        label={t('agentTeamSetup.railProgress')}
                                        total={confirmedProgress.total}
                                        valueText={progressText}
                                    />
                                </>
                            ) : (
                                <p className="wc-master-rail-progress-text" role="status">
                                    {statusError
                                        ? t('agentTeamSetup.statusUnavailableTitle')
                                        : t('agentTeamSetup.statusScopes.checking')}
                                </p>
                            )}
                        </header>
                        {readiness.status && confirmedProgress && (
                            <AgentTeamStepList
                                currentStepId={currentSetupStepId}
                                idPrefix="agent-team-desktop"
                                steps={readiness.steps}
                                onOpenSection={canMutate ? openStepSection : undefined}
                            />
                        )}
                    </aside>

                    <section
                        ref={workflowRegionRef}
                        className="wc-master-main wc-master-focus-region"
                        aria-labelledby="agent-team-workflow-heading"
                        tabIndex={-1}
                    >
                        <h2 id="agent-team-workflow-heading" className="sr-only">
                            {t('agentTeamSetup.workflowTitle')}
                        </h2>
                        {readiness.isPending && !readiness.status ? (
                            <div className="card card-pad" role="status">
                                <div className="row">
                                    <LoaderCircle size={16} className="animate-spin" aria-hidden="true" />
                                    {t('agentTeamSetup.statusScopes.checking')}
                                </div>
                            </div>
                        ) : (
                        <AdminAccessGate accessGranted={canMutate} headingLevel={3} surface="setup">
                            <div className="col" style={{ gap: 16 }}>
                            <section className="card card-pad agent-team-master-card">
                                <div className="between agent-team-master-panel-head">
                                    <div className="agent-team-master-panel-copy">
                                        <h3 className="wc-master-section-title">
                                            {t('agentTeamSetup.masterTitle')}
                                        </h3>
                                        <p className="muted" style={{ margin: '4px 0 0' }}>
                                            {t('agentTeamSetup.masterHelp')}
                                        </p>
                                    </div>
                                    <div className="row agent-team-master-starts">
                                        <input
                                            ref={fileInput}
                                            type="file"
                                            accept="application/json,.json"
                                            hidden
                                            onChange={event => loadFile(event.target.files?.[0])}
                                        />
                                        {/* Start from something real instead of an empty object. */}
                                        <Button
                                            type="button"

                                            disabled={!canMutate || busy || !startingPoints.data?.current}
                                            title={startingPoints.data && !startingPoints.data.current ? t('agentTeamSetup.start.noCurrent') : undefined}
                                            onClick={() => startingPoints.data?.current && replaceEditor(`${JSON.stringify(startingPoints.data.current, null, 2)}\n`)}
                                         variant="secondary">
                                            {t('agentTeamSetup.start.current')}
                                        </Button>
                                        <Button
                                            type="button"

                                            disabled={!canMutate || busy || !startingPoints.data}
                                            onClick={() => startingPoints.data && replaceEditor(`${JSON.stringify(startingPoints.data.template, null, 2)}\n`)}
                                         variant="secondary">
                                            {t('agentTeamSetup.start.template')}
                                        </Button>
                                        <Button
                                            type="button"

                                            onClick={() => fileInput.current?.click()}
                                            disabled={!canMutate || busy}
                                         variant="secondary">
                                            <FileJson size={13} aria-hidden="true" />
                                            {t('agentTeamSetup.import')}
                                        </Button>
                                    </div>
                                </div>
                                {startingPoints.isError && <p className="muted" role="status" style={{ marginTop: 8 }}>{t('agentTeamSetup.start.unavailable')}</p>}
                                {recoveryUnavailable && <p className="muted" role="status" style={{ marginTop: 8 }} data-testid="recovery-unavailable">{t('agentTeamSetup.start.recoveryUnavailable')}</p>}
                                <div className="agent-team-master-editor-grid" style={{ marginTop: 14 }}>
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
                                        onChange={event => {
                                            setEditor(event.target.value);
                                            setValidation(null);
                                            setPlan(null);
                                            setLastReceipt(null);
                                            setLocalError(null);
                                            setEditorIssues([]);
                                            setMissingSection(null);
                                            pendingWorkflowFocus.current = null;
                                        }}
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
                                        <ul id="agent-team-editor-issues" role="alert" className="mt-2 space-y-1 text-sm text-feedback-danger-foreground">
                                            {editorIssues.map((issue, index) => (
                                                <li key={`${issue.line}-${index}`} className="flex flex-wrap items-baseline gap-2">
                                                    {issue.line !== null
                                                        ? <Button type="button" className="font-semibold underline" onClick={() => goToLine(issue.line!)} variant="plain">{t('agentTeamSetup.issueLine', { line: issue.line })}</Button>
                                                        : <strong>{t('agentTeamSetup.issueNoLine')}</strong>}
                                                    {issue.path && <code className="mono">{issue.path}</code>}
                                                    <span>{issue.message}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    )}
                                </div>
                                <div className="agent-team-master-preview"><AgentTeamManifestPreview text={editor} /></div>
                                </div>
                                <div className="between agent-team-master-footer" style={{ marginTop: 12 }}>
                                    <div
                                        className="mono muted agent-team-technical-line"
                                        aria-live="polite"
                                    >
                                        {`${t('agentTeamSetup.draftLabel')}: ${t(`agentTeamSetup.draftStatus.${draftStatus}`)}`}
                                        {validation?.manifest_digest
                                            ? ` · ${t('agentTeamSetup.digest')}: ${validation.manifest_digest}`
                                            : ''}
                                    </div>
                                    <div className="row agent-team-master-actions">
                                        <Button
                                            type="button"

                                            disabled={!canMutate || busy}
                                            onClick={handleValidate}
                                         variant="secondary">
                                            {validateMutation.isPending
                                                ? t('agentTeamSetup.validating')
                                                : t('agentTeamSetup.validate')}
                                        </Button>
                                        <Button
                                            type="button"
                                            // The plan step is the next step until a plan exists; then applying it is.

                                            disabled={!canMutate || busy || validation?.valid !== true}
                                            onClick={event => handlePlan(event.currentTarget)}
                                            variant={plan ? "secondary" : "primary"}>
                                            {planMutation.isPending && (
                                                <LoaderCircle
                                                    size={13}
                                                    className="animate-spin"
                                                    aria-hidden="true"
                                                />
                                            )}
                                            {planMutation.isPending
                                                ? t('agentTeamSetup.planning')
                                                : t('agentTeamSetup.dryRun')}
                                        </Button>
                                    </div>
                                </div>
                                {canMutate && !busy && validation?.valid !== true && (
                                    <DisabledReason className="agent-team-technical-line" reason={t(validation ? 'disabledReasons.fixManifest' : 'disabledReasons.validateFirst')} />
                                )}
                                {validation && validation.blocker_codes.length > 0 && (
                                    <ul className="agent-team-code-list" aria-label={t('agentTeamSetup.blockersLabel')} data-testid="validation-codes">
                                        {validation.blocker_codes.map(code => (
                                            <li key={code}>
                                                <strong>{codeText(code).label}</strong>
                                                <span className="muted">{codeText(code).recovery}</span>
                                                <small className="mono muted">{code}</small>
                                            </li>
                                        ))}
                                    </ul>
                                )}
                            </section>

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
                                            <div className="muted mono agent-team-technical-line">
                                                {t('agentTeamSetup.topologyRevision', {
                                                    revision: plan.expected_topology_revision,
                                                })} · {plan.plan_digest}
                                            </div>
                                        </div>
                                        {/* The count is the changes to apply; a plan whose actions are all unchanged shows none, so it never reads as that many changes. */}
                                        {actionableActions.length > 0 && <span className="pill">{actionableActions.length}</span>}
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
                                                    aria-describedby="agent-team-rationale-hint"
                                                    placeholder={t('agentTeamSetup.rationalePlaceholder')}
                                                    onChange={event => setRationale(event.target.value)}
                                                />
                                                <div id="agent-team-rationale-hint" className="field-hint">{t('agentTeamSetup.rationaleHint')}</div>
                                            </div>
                                        )}
                                        {actionableActions.length === 0 && (
                                            <p className="muted agent-team-no-actions" role="status">
                                                {unchangedActions.length > 0
                                                    ? t('agentTeamSetup.nothingToApply', { count: unchangedActions.length })
                                                    : t('agentTeamSetup.noActions')}
                                            </p>
                                        )}
                                        {actionableActions.length > 0 && !planNeedsRationale && (
                                            <p className="muted agent-team-no-actions" role="status">
                                                {t('agentTeamSetup.nothingApplicable')}
                                            </p>
                                        )}
                                        {safeActions.length > 1 && (
                                            <div className="between agent-team-safe-batch">
                                                <p className="muted" style={{ margin: 0 }}>{t('agentTeamSetup.safeBatchHelp')}</p>
                                                <Button
                                                    type="button"

                                                    disabled={busy || !rationaleReady}
                                                    onClick={event => handleApplySafe(event.currentTarget)}
                                                 variant="primary">
                                                    {applySafeMutation.isPending ? t('agentTeamSetup.applying') : t('agentTeamSetup.applySafe', { count: safeActions.length })}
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
                            </div>
                        </AdminAccessGate>
                        )}
                    </section>

                    <aside
                        className="wc-master-aux agent-team-runtime-aux"
                        aria-labelledby="agent-team-runtime-heading"
                    >
                        <h2
                            id="agent-team-runtime-heading"
                            className="wc-master-aux-scope-title"
                        >
                            {t('agentTeamSetup.runtimeDetails')}
                        </h2>
                        <details
                            className="agent-team-runtime-details"
                            open={runtimeDetailsOpen}
                            onToggle={event => setRuntimeDetailsOpen(event.currentTarget.open)}
                        >
                            <summary className="agent-team-runtime-summary">
                                <span className="agent-team-runtime-summary-copy">
                                    <strong>{t('agentTeamSetup.runtimeDetails')}</strong>
                                    <span>{runtimeAction}</span>
                                </span>
                                <span className="agent-team-runtime-summary-state">
                                    <span className={`pill ${runtimeTone[statusScopes.runtime]}`}>
                                        {t(`agentTeamSetup.statusScopes.runtime.states.${statusScopes.runtime}`)}
                                    </span>
                                    <span className="agent-team-runtime-summary-count">
                                        {readiness.status
                                            ? t('agentTeamSetup.membersReadyCount', {
                                                ready: memberCounts.ready,
                                                total: memberCounts.total,
                                            })
                                            : t('agentTeamSetup.notReadable')}
                                    </span>
                                    <ChevronDown
                                        className="agent-team-runtime-summary-chevron"
                                        size={16}
                                        aria-hidden="true"
                                    />
                                </span>
                            </summary>
                            <div className="agent-team-runtime-details-body">
                        <section className="card card-pad">
                            <h3 className="wc-master-aux-title">
                                {t('agentTeamSetup.statusScopes.topology.title')}
                            </h3>
                            <div className="between" style={{ marginTop: 10 }}>
                                <span className="muted">{t('agentTeamSetup.currentState')}</span>
                                <span className={`pill ${topologyTone[statusScopes.topology]}`}>
                                    {t(`agentTeamSetup.statusScopes.topology.states.${statusScopes.topology}`)}
                                </span>
                            </div>
                            <div className="divider" />
                            <div className="mono muted">
                                {readiness.status
                                    ? readiness.status.topology_key ?? t('agentTeamSetup.noTopology')
                                    : t('agentTeamSetup.notReadable')}
                            </div>
                            <div className="mono muted">
                                {t('agentTeamSetup.topologyRevision', {
                                    revision: readiness.status?.topology_revision ?? '—',
                                })}
                            </div>
                            <p className="muted">
                                {readiness.status?.pending_action_ids.length
                                    ? t('agentTeamSetup.pendingReconciliationActions', {
                                        count: readiness.status.pending_action_ids.length,
                                    })
                                    : t('agentTeamSetup.topologyRecordHelp')}
                            </p>
                        </section>
                        <section className="card card-pad">
                            <div className="between">
                                <h3 className="wc-master-aux-title">
                                    {t('agentTeamSetup.statusScopes.runtime.title')}
                                </h3>
                                <span className={`pill ${runtimeTone[statusScopes.runtime]}`}>
                                    {t(`agentTeamSetup.statusScopes.runtime.states.${statusScopes.runtime}`)}
                                </span>
                            </div>
                            <div className="between" style={{ marginTop: 10 }}>
                                <span className="muted">{t('agentTeamSetup.membersReady')}</span>
                                <strong>{readiness.status ? `${memberCounts.ready}/${memberCounts.total}` : t('agentTeamSetup.notReadable')}</strong>
                            </div>
                            <p className="muted">
                                {runtimeAction}
                            </p>
                        </section>
                        {readiness.status?.members.map(member => (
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
                    </aside>
                </div>
            </div>
        </div>
    );
};

export default AgentManifestWorkflow;
