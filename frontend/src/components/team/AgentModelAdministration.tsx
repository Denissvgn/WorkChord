import { ModelQuotaLinks } from './ModelQuotaLinks';
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
    AlertTriangle,
    Database,
    Link2,
    Plus,
    X,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { ButtonLink } from '../common/ButtonLink';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { AdminUnlockButton } from '../admin/AdminUnlockButton';
import { useAdminUnlock } from '../admin/useAdminUnlock';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { agentService } from '../../services/agentService';
import type {
    AgentActorRosterItem,
    AgentModelBinding,
    AgentModelBindingCreate,
    AgentModelCatalogCreate,
    AgentModelCatalogEntry,
    ModelEffort,
} from '../../types/agent';
import { normalizeApiError } from '../../utils/apiError';
import {
    createAgentCommandMetadata,
    parseRoutingTags,
} from '../../utils/modelRouting';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Checkbox } from '../common/Checkbox';
import { Input, RequiredIndicator } from '../common/Input';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { InlineEmptyState } from '../ui';
import type { OverflowMenuItem } from '../ui/OverflowMenu';
import { useToast } from '../feedback/toast';
import { useConfirmDialog } from '../common/useConfirmDialog';
import { ModelCleanupDialog } from './ModelCleanupDialog';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { ModelCatalog } from './ModelCatalog';
import { ModelBindings } from './ModelBindings';
import { MODEL_EFFORT_LEVELS, REASONING_TIERS, catalogModelName, reasoningTierLabel, rosterActorLabel } from './directoryModel';
import { AuditedChangeDialog } from './AuditedChangeDialog';
import { catalogLiveAssignments, type AuditedChange, type AuditedOperation } from './auditedChange';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { DraftDismissalDialog } from '../tasks/DraftDismissalDialog';
import { useDraftDismissal } from '../tasks/useDraftDismissal';

import { Select } from '../../components/common/Select';
interface CatalogForm {
    id: number | null;
    revision: number | null;
    key: string;
    provider: string;
    configuredModelAlias: string;
    reasoningTier: 1 | 2 | 3;
    effort: ModelEffort;
    contextTier: 'small' | 'medium' | 'large';
    modalityTags: string;
    costTier: 'low' | 'medium' | 'high';
    localFirst: boolean;
    latencyTier: 'fast' | 'balanced' | 'slow';
    qualificationKeys: string;
    /** The keys as loaded, so an update sends them only when they were edited or kept. */
    originalQualificationKeys: string;
    /** The fields whose change clears the keys, as loaded; null for a new entry. */
    originalEvidence: QualificationEvidence | null;
    /** Restate unedited keys when a change to the fields above would clear them. */
    keepQualificationKeys: boolean;
    lastVerifiedAt: string;
}

interface QualificationEvidence {
    configuredModelAlias: string;
    provider: string;
    reasoningTier: 1 | 2 | 3;
    effort: ModelEffort;
}

/** True when the form changes a field that makes the entry a different model run. */
const qualificationEvidenceChanged = (form: CatalogForm) => (
    form.originalEvidence !== null && (
        form.configuredModelAlias.trim() !== form.originalEvidence.configuredModelAlias
        || form.provider.trim() !== form.originalEvidence.provider
        || form.reasoningTier !== form.originalEvidence.reasoningTier
        || form.effort !== form.originalEvidence.effort
    )
);

interface BindingForm {
    id: number | null;
    revision: number | null;
    actorId: number | null;
    modelCatalogId: number | null;
    isDefault: boolean;
    toolTags: string;
    dataPolicyTags: string;
}

interface ConflictResolution {
    scope: 'catalog' | 'binding';
    currentRevision: number;
}

const EMPTY_CATALOG_FORM: CatalogForm = {
    id: null,
    revision: null,
    key: '',
    provider: '',
    configuredModelAlias: '',
    reasoningTier: 2,
    effort: 'unknown',
    contextTier: 'medium',
    modalityTags: 'text',
    costTier: 'medium',
    localFirst: false,
    latencyTier: 'balanced',
    qualificationKeys: '',
    originalQualificationKeys: '',
    originalEvidence: null,
    keepQualificationKeys: false,
    lastVerifiedAt: '',
};

const EMPTY_BINDING_FORM: BindingForm = {
    id: null,
    revision: null,
    actorId: null,
    modelCatalogId: null,
    isDefault: false,
    toolTags: '',
    dataPolicyTags: '',
};

const toLocalDateTime = (value?: string | null) => {
    if (!value) return '';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return '';
    const offset = date.getTimezoneOffset() * 60_000;
    return new Date(date.getTime() - offset).toISOString().slice(0, 16);
};

const toIsoDateTime = (value: string) => {
    if (!value) return null;
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? null : date.toISOString();
};

const conflictRevisionFromError = (error: unknown): number | null => {
    const detail = (
        error as {
            response?: {
                data?: {
                    detail?: {
                        current_revision?: unknown;
                    };
                };
            };
        }
    )?.response?.data?.detail;
    return typeof detail?.current_revision === 'number'
        && Number.isFinite(detail.current_revision)
        ? detail.current_revision
        : null;
};

export interface ModelHeaderActions {
    primaryAction: ReactNode;
    overflowItems: OverflowMenuItem[];
}

export const AgentModelAdministration = ({ onHeaderActionsChange, bindingId, catalogKey }: {
    bindingId?: number;
    catalogKey?: string | null;
    onHeaderActionsChange?: (actions: ModelHeaderActions | null) => void;
}) => {
    const { t } = useTranslation();
    const { hasAgentKey } = useAgentAccess();
    const { hasAdminAccess } = useAdminAccess();
    // An agent's read-only admin session reads the catalog and bindings as a reader and changes nothing.
    const agentReadOnly = useAgentAdminSession() !== null;
    const hasModelKey = hasAgentKey || hasAdminAccess || agentReadOnly;
    const queryClient = useQueryClient();
    const toast = useToast();
    const { requestConfirmation, confirmationDialog } = useConfirmDialog();
    const [cleanup, setCleanup] = useState<'models' | 'bindings' | null>(null);
    const { readOnly } = useReadOnly();
    const [catalogForm, setCatalogForm] = useState<CatalogForm>(EMPTY_CATALOG_FORM);
    const [bindingForm, setBindingForm] = useState<BindingForm>(EMPTY_BINDING_FORM);
    // What each drawer was opened with: a draft is whatever differs from it.
    const [catalogBase, setCatalogBase] = useState<CatalogForm>(EMPTY_CATALOG_FORM);
    const [bindingBase, setBindingBase] = useState<BindingForm>(EMPTY_BINDING_FORM);
    // Catalog entries and bindings are created and edited in the shared drawer.
    const [catalogDrawerOpen, setCatalogDrawerOpen] = useState(false);
    const [bindingDrawerOpen, setBindingDrawerOpen] = useState(false);
    // The admin view is asked for here, on the Models tab, so unlocking never leaves it.
    const unlock = useAdminUnlock({ returnFocusTo: 'team-tab-models' });
    const [auditRationale, setAuditRationale] = useState('');
    const reasonRef = useRef('');
    const reconcileRef = useRef(false);
    // The change waiting for its audited confirmation, with the request that applies it.
    const [pendingChange, setPendingChange] = useState<{ change: AuditedChange; action: () => void } | null>(null);
    const askReason = (change: AuditedChange, action: () => void) => { setAuditRationale(''); setReconcileLiveAssignments(false); reconcileRef.current = false; setPendingChange({ change, action }); };
    const [reconcileLiveAssignments, setReconcileLiveAssignments] = useState(false);
    const [conflictMessage, setConflictMessage] = useState<string | null>(null);
    const [conflictResolution, setConflictResolution] = useState<ConflictResolution | null>(null);

    // feedback-policy: query loading,error,retry,empty
    const capabilitiesQuery = useQuery({
        queryKey: ['agent-capabilities'],
        queryFn: agentService.getCapabilities,
        enabled: hasAgentKey,
        retry: protectedQueryRetry,
    });
    const capabilitiesCurrent = capabilitiesQuery.isSuccess
        && !capabilitiesQuery.isError;
    const scopes = capabilitiesCurrent
        ? capabilitiesQuery.data?.scopes ?? []
        : [];
    const usesAdminAccess = hasAdminAccess && !hasAgentKey;
    const canRead = agentReadOnly || usesAdminAccess || scopes.includes('admin') || scopes.includes('planning:read');
    const canAdminister = !agentReadOnly && (usesAdminAccess || scopes.includes('admin'));

    // feedback-policy: query loading,error,retry,empty
    const rosterQuery = useQuery({
        queryKey: ['agent-actor-roster', true],
        queryFn: () => agentService.getActorRoster(true),
        enabled: hasModelKey && canRead,
        retry: protectedQueryRetry,
    });

    // feedback-policy: query loading,error,retry,empty
    const catalogQuery = useQuery({
        queryKey: ['agent-model-catalog', true],
        queryFn: () => agentService.getModelCatalog(true),
        enabled: hasModelKey && canRead,
        retry: protectedQueryRetry,
    });

    // feedback-policy: query loading,error,retry,empty
    const bindingsQuery = useQuery({
        queryKey: ['agent-model-bindings', true],
        queryFn: () => agentService.getModelBindings({ includeDisabled: true }),
        enabled: hasModelKey && canRead,
        retry: protectedQueryRetry,
    });

    const refreshEvidence = (clearConflict = true) => {
        if (clearConflict) {
            setConflictMessage(null);
            setConflictResolution(null);
        }
        void queryClient.invalidateQueries({ queryKey: ['agent-capabilities'] });
        void queryClient.invalidateQueries({ queryKey: ['agent-actor-roster'] });
        void queryClient.invalidateQueries({ queryKey: ['agent-model-catalog'] });
        void queryClient.invalidateQueries({ queryKey: ['agent-model-bindings'] });
        void queryClient.invalidateQueries({ queryKey: ['routing-preview'] });
        void queryClient.invalidateQueries({ queryKey: ['supplier-accounts', 'coverage'] });
        void queryClient.invalidateQueries({ queryKey: ['supplier-capacity'] });
        void queryClient.invalidateQueries({ queryKey: ['capacity'] });
    };

    const mutationError = (
        error: unknown,
        fallback: string,
        conflictScope?: ConflictResolution['scope'],
    ) => {
        const normalized = normalizeApiError(error, fallback);
        if (normalized.status === 409) {
            setConflictMessage(normalized.message);
            const currentRevision = conflictRevisionFromError(error);
            setConflictResolution(
                conflictScope && currentRevision != null
                    ? { scope: conflictScope, currentRevision }
                    : null,
            );
            refreshEvidence(false);
            return;
        }
        toast.error(normalized.message);
    };

    const mutationSuccess = (
        message: string,
        completedForm: 'catalog' | 'binding' | null = null,
    ) => {
        refreshEvidence();
        if (completedForm === 'catalog') {
            setCatalogForm(EMPTY_CATALOG_FORM);
            setCatalogDrawerOpen(false);
        }
        if (completedForm === 'binding') {
            setBindingForm(EMPTY_BINDING_FORM);
            setBindingDrawerOpen(false);
        }
        setReconcileLiveAssignments(false);
        toast.success(message);
    };

    // feedback-policy: mutation pending,toast
    const createCatalogMutation = useMutation({
        mutationFn: (data: AgentModelCatalogCreate) => (
            agentService.createModelCatalogEntry(
                data,
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.catalogCreateSuccess'), 'catalog'),
        onError: error => mutationError(error, t('modelAdministration.catalogMutationFailed')),
    });

    // feedback-policy: mutation pending,toast
    const updateCatalogMutation = useMutation({
        mutationFn: ({ id, data }: {
            id: number;
            data: Parameters<typeof agentService.updateModelCatalogEntry>[1];
        }) => agentService.updateModelCatalogEntry(
            id,
            data,
            createAgentCommandMetadata(reasonRef.current),
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.catalogUpdateSuccess'), 'catalog'),
        onError: error => mutationError(
            error,
            t('modelAdministration.catalogMutationFailed'),
            'catalog',
        ),
    });

    // feedback-policy: mutation pending,toast
    const disableCatalogMutation = useMutation({
        mutationFn: (entry: AgentModelCatalogEntry) => (
            agentService.disableModelCatalogEntry(
                entry.id,
                {
                    expected_revision: entry.revision,
                    reconcile_live_assignments: reconcileRef.current,
                },
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.catalogDisableSuccess')),
        onError: error => mutationError(error, t('modelAdministration.catalogMutationFailed')),
    });

    // feedback-policy: mutation pending,toast
    const enableCatalogMutation = useMutation({
        mutationFn: (entry: AgentModelCatalogEntry) => (
            agentService.updateModelCatalogEntry(
                entry.id,
                {
                    expected_revision: entry.revision,
                    enabled: true,
                    reconcile_live_assignments: reconcileRef.current,
                },
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.catalogEnableSuccess')),
        onError: error => mutationError(error, t('modelAdministration.catalogMutationFailed')),
    });

    // feedback-policy: mutation pending,toast
    const createBindingMutation = useMutation({
        mutationFn: (data: AgentModelBindingCreate) => (
            agentService.createModelBinding(
                data,
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.bindingCreateSuccess'), 'binding'),
        onError: error => mutationError(error, t('modelAdministration.bindingMutationFailed')),
    });

    // feedback-policy: mutation pending,toast
    const updateBindingMutation = useMutation({
        mutationFn: ({ id, data }: {
            id: number;
            data: Parameters<typeof agentService.updateModelBinding>[1];
        }) => agentService.updateModelBinding(
            id,
            data,
            createAgentCommandMetadata(reasonRef.current),
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.bindingUpdateSuccess'), 'binding'),
        onError: error => mutationError(
            error,
            t('modelAdministration.bindingMutationFailed'),
            'binding',
        ),
    });

    // feedback-policy: mutation pending,toast
    const disableBindingMutation = useMutation({
        mutationFn: (binding: AgentModelBinding) => (
            agentService.disableModelBinding(
                binding.id,
                {
                    expected_revision: binding.revision,
                    reconcile_live_assignments: reconcileRef.current,
                },
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.bindingDisableSuccess')),
        onError: error => mutationError(error, t('modelAdministration.bindingMutationFailed')),
    });

    // feedback-policy: mutation pending,toast
    const enableBindingMutation = useMutation({
        mutationFn: (binding: AgentModelBinding) => (
            agentService.updateModelBinding(
                binding.id,
                {
                    expected_revision: binding.revision,
                    enabled: true,
                    reconcile_live_assignments: reconcileRef.current,
                },
                createAgentCommandMetadata(reasonRef.current),
            )
        ),
        onSuccess: () => mutationSuccess(t('modelAdministration.bindingEnableSuccess')),
        onError: error => mutationError(error, t('modelAdministration.bindingMutationFailed')),
    });

    const actors = useMemo(() => rosterQuery.data ?? [], [rosterQuery.data]);
    const bindingActors = actors.filter(actor => !actor.directory_archived);
    const bindingActorId = bindingForm.id || bindingActors.some(actor => actor.id === bindingForm.actorId)
        ? bindingForm.actorId
        : null;
    const actorLabel = (actor: AgentActorRosterItem) => rosterActorLabel(actor, key => t(key));
    const catalog = useMemo(() => catalogQuery.data ?? [], [catalogQuery.data]);
    const bindings = useMemo(() => bindingsQuery.data ?? [], [bindingsQuery.data]);
    const catalogById = useMemo(
        () => new Map(catalog.map(entry => [entry.id, entry])),
        [catalog],
    );
    const isMutating = [
        createCatalogMutation,
        updateCatalogMutation,
        disableCatalogMutation,
        enableCatalogMutation,
        createBindingMutation,
        updateBindingMutation,
        disableBindingMutation,
        enableBindingMutation,
    ].some(mutation => mutation.isPending);
    const effortLabel = (effort: ModelEffort) => t(`modelAdministration.effort_${effort}`);
    const actorLabelById = (actorId: number) => {
        const actor = actors.find(candidate => candidate.id === actorId);
        return actor ? actorLabel(actor) : t('modelAdministration.actorNumber', { id: actorId });
    };

    /** A catalog change names the entry as it is saved; a new entry is named from the draft. */
    const catalogChange = (
        operation: AuditedOperation,
        entry: Pick<AgentModelCatalogEntry, 'key' | 'configured_model_alias' | 'effort'> & { id?: number },
    ): AuditedChange => ({
        scope: 'catalog',
        operation,
        modelName: catalogModelName(entry, effortLabel),
        modelKey: entry.key,
        liveAssignments: operation === 'create' || entry.id === undefined ? null : catalogLiveAssignments(entry.id, bindings),
    });

    /** A binding change names the actor and the catalog entry it binds. */
    const bindingChange = (
        operation: AuditedOperation,
        actorId: number,
        modelCatalogId: number,
        binding?: AgentModelBinding,
    ): AuditedChange => {
        const entry = binding?.model_catalog ?? catalogById.get(modelCatalogId);
        return {
            scope: 'binding',
            operation,
            actorLabel: actorLabelById(actorId),
            modelName: entry ? catalogModelName(entry, effortLabel) : '',
            modelKey: entry?.key ?? binding?.model_catalog_key ?? String(modelCatalogId),
            liveAssignments: operation === 'create' || !binding ? null : binding.live_assignment_count,
        };
    };

    const confirmCatalogDraft = () => {
        const saved = catalogForm.id ? catalogById.get(catalogForm.id) : undefined;
        const change = saved
            ? catalogChange('edit', saved)
            : catalogChange(catalogForm.id ? 'edit' : 'create', {
                key: catalogForm.key.trim().toLowerCase(),
                configured_model_alias: catalogForm.configuredModelAlias.trim(),
                effort: catalogForm.effort,
                id: catalogForm.id ?? undefined,
            });
        askReason(change, submitCatalog);
    };

    const confirmBindingDraft = () => {
        if (!bindingActorId || !bindingForm.modelCatalogId) return;
        const saved = bindingForm.id ? bindings.find(binding => binding.id === bindingForm.id) : undefined;
        askReason(
            bindingChange(bindingForm.id ? 'edit' : 'create', bindingActorId, bindingForm.modelCatalogId, saved),
            submitBinding,
        );
    };

    const toggleCatalog = (entry: AgentModelCatalogEntry) => askReason(
        catalogChange(entry.enabled ? 'disable' : 'enable', entry),
        () => entry.enabled ? disableCatalogMutation.mutate(entry) : enableCatalogMutation.mutate(entry),
    );

    const toggleBinding = (binding: AgentModelBinding) => askReason(
        bindingChange(binding.enabled ? 'disable' : 'enable', binding.actor_id, binding.model_catalog_id, binding),
        () => binding.enabled ? disableBindingMutation.mutate(binding) : enableBindingMutation.mutate(binding),
    );

    const submitCatalog = () => {
        if (!canAdminister) return;
        const createData: AgentModelCatalogCreate = {
            key: catalogForm.key.trim().toLowerCase(),
            provider: catalogForm.provider.trim(),
            configured_model_alias: catalogForm.configuredModelAlias.trim(),
            reasoning_tier: catalogForm.reasoningTier,
            effort: catalogForm.effort,
            context_tier: catalogForm.contextTier,
            modality_tags: parseRoutingTags(catalogForm.modalityTags),
            cost_tier: catalogForm.costTier,
            local_first: catalogForm.localFirst,
            latency_tier: catalogForm.latencyTier,
            qualification_keys: parseRoutingTags(catalogForm.qualificationKeys),
            enabled: true,
            revision: 1,
            last_verified_at: toIsoDateTime(catalogForm.lastVerifiedAt),
        };
        if (catalogForm.id && catalogForm.revision) {
            updateCatalogMutation.mutate({
                id: catalogForm.id,
                data: {
                    expected_revision: catalogForm.revision,
                    provider: createData.provider,
                    configured_model_alias: createData.configured_model_alias,
                    reasoning_tier: createData.reasoning_tier,
                    effort: createData.effort,
                    context_tier: createData.context_tier,
                    modality_tags: createData.modality_tags,
                    cost_tier: createData.cost_tier,
                    local_first: createData.local_first,
                    latency_tier: createData.latency_tier,
                    // Unedited keys are left out, so a change of model run clears them
                    // on the server, unless the operator chose to keep them.
                    ...(catalogForm.qualificationKeys !== catalogForm.originalQualificationKeys
                        || (catalogForm.keepQualificationKeys && qualificationEvidenceChanged(catalogForm))
                        ? { qualification_keys: createData.qualification_keys }
                        : {}),
                    last_verified_at: createData.last_verified_at,
                    reconcile_live_assignments: reconcileRef.current,
                },
            });
            return;
        }
        createCatalogMutation.mutate(createData);
    };

    const submitBinding = () => {
        if (
            !canAdminister
            || !bindingActorId
            || !bindingForm.modelCatalogId
        ) return;
        const createData: AgentModelBindingCreate = {
            actor_id: bindingActorId,
            model_catalog_id: bindingForm.modelCatalogId,
            is_default: bindingForm.isDefault,
            enabled: true,
            tool_tags: parseRoutingTags(bindingForm.toolTags),
            data_policy_tags: parseRoutingTags(bindingForm.dataPolicyTags),
            revision: 1,
        };
        if (bindingForm.id && bindingForm.revision) {
            updateBindingMutation.mutate({
                id: bindingForm.id,
                data: {
                    expected_revision: bindingForm.revision,
                    is_default: bindingForm.isDefault,
                    tool_tags: createData.tool_tags,
                    data_policy_tags: createData.data_policy_tags,
                    reconcile_live_assignments: reconcileRef.current,
                },
            });
            return;
        }
        createBindingMutation.mutate(createData);
    };

    const editCatalog = (entry: AgentModelCatalogEntry) => {
        setConflictMessage(null);
        setConflictResolution(null);
        const form: CatalogForm = {
            id: entry.id,
            revision: entry.revision,
            key: entry.key,
            provider: entry.provider,
            configuredModelAlias: entry.configured_model_alias,
            reasoningTier: entry.reasoning_tier,
            effort: entry.effort,
            contextTier: entry.context_tier,
            modalityTags: entry.modality_tags.join(', '),
            costTier: entry.cost_tier,
            localFirst: entry.local_first,
            latencyTier: entry.latency_tier,
            qualificationKeys: (entry.qualification_keys ?? []).join(', '),
            originalQualificationKeys: (entry.qualification_keys ?? []).join(', '),
            originalEvidence: {
                configuredModelAlias: entry.configured_model_alias,
                provider: entry.provider,
                reasoningTier: entry.reasoning_tier,
                effort: entry.effort,
            },
            keepQualificationKeys: false,
            lastVerifiedAt: toLocalDateTime(entry.last_verified_at),
        };
        setCatalogForm(form);
        setCatalogBase(form);
        setCatalogDrawerOpen(true);
    };

    const createCatalog = useCallback(() => {
        setCatalogForm(EMPTY_CATALOG_FORM);
        setCatalogBase(EMPTY_CATALOG_FORM);
        setCatalogDrawerOpen(true);
    }, []);

    const closeCatalogDrawer = () => {
        if (isMutating) return;
        setCatalogForm(EMPTY_CATALOG_FORM);
        setCatalogDrawerOpen(false);
    };

    const editBinding = (binding: AgentModelBinding) => {
        setConflictMessage(null);
        setConflictResolution(null);
        const form: BindingForm = {
            id: binding.id,
            revision: binding.revision,
            actorId: binding.actor_id,
            modelCatalogId: binding.model_catalog_id,
            isDefault: binding.is_default,
            toolTags: binding.tool_tags.join(', '),
            dataPolicyTags: binding.data_policy_tags.join(', '),
        };
        setBindingForm(form);
        setBindingBase(form);
        setBindingDrawerOpen(true);
    };

    const createBinding = useCallback(() => {
        setBindingForm(EMPTY_BINDING_FORM);
        setBindingBase(EMPTY_BINDING_FORM);
        setBindingDrawerOpen(true);
    }, []);

    const closeBindingDrawer = () => {
        if (isMutating) return;
        setBindingForm(EMPTY_BINDING_FORM);
        setBindingDrawerOpen(false);
    };

    const catalogGuard = useDraftDismissal(closeCatalogDrawer);
    const bindingGuard = useDraftDismissal(closeBindingDrawer);
    // Taking the latest revision after a conflict keeps the draft; only the fields the operator can edit count.
    const catalogEdited = catalogDrawerOpen && JSON.stringify({ ...catalogForm, revision: null }) !== JSON.stringify({ ...catalogBase, revision: null });
    const bindingEdited = bindingDrawerOpen && JSON.stringify({ ...bindingForm, revision: null }) !== JSON.stringify({ ...bindingBase, revision: null });
    const { setDirty: setCatalogDirty } = catalogGuard;
    const { setDirty: setBindingDirty } = bindingGuard;
    useEffect(() => { setCatalogDirty(catalogEdited); }, [setCatalogDirty, catalogEdited]);
    useEffect(() => { setBindingDirty(bindingEdited); }, [setBindingDirty, bindingEdited]);

    const prepareConflictOverwrite = () => {
        if (!conflictResolution) return;
        requestConfirmation({
            title: t('modelAdministration.conflictOverwriteTitle'),
            description: t('modelAdministration.conflictOverwriteDescription', {
                revision: conflictResolution.currentRevision,
            }),
            confirmLabel: t('modelAdministration.conflictUseLatestRevision'),
            cancelLabel: t('actions.cancel'),
            closeLabel: t('actions.close'),
            tone: 'warning',
            onConfirm: () => {
                if (conflictResolution.scope === 'catalog') {
                    setCatalogForm(current => ({
                        ...current,
                        revision: conflictResolution.currentRevision,
                    }));
                } else {
                    setBindingForm(current => ({
                        ...current,
                        revision: conflictResolution.currentRevision,
                    }));
                }
                setConflictMessage(null);
                setConflictResolution(null);
            },
        });
    };

    const evidenceLoading = rosterQuery.isPending || catalogQuery.isPending || bindingsQuery.isPending;
    const evidenceError = rosterQuery.error || catalogQuery.error || bindingsQuery.error;
    const evidenceRetrying = (rosterQuery.isError && rosterQuery.isFetching)
        || (catalogQuery.isError && catalogQuery.isFetching)
        || (bindingsQuery.isError && bindingsQuery.isFetching);
    const accessLoading = hasAgentKey && capabilitiesQuery.isPending;
    const accessFailed = hasAgentKey && capabilitiesQuery.isError;
    const { isFetching: accessFetching, refetch: retryAccess } = capabilitiesQuery;
    const { isError: rosterFailed, refetch: retryRoster } = rosterQuery;
    const { isError: catalogFailed, refetch: retryCatalog } = catalogQuery;
    const { isError: bindingsFailed, refetch: retryBindings } = bindingsQuery;
    const retryFailedEvidence = useCallback(() => {
        if (rosterFailed) void retryRoster();
        if (catalogFailed) void retryCatalog();
        if (bindingsFailed) void retryBindings();
    }, [rosterFailed, retryRoster, catalogFailed, retryCatalog, bindingsFailed, retryBindings]);

    const headerActions = useMemo<ModelHeaderActions>(() => {
        // A saved agent key outranks the admin key on agent requests, so entering the admin key here cannot lift it.
        const unlockAction = hasAgentKey ? (
            <ButtonLink variant="primary" to="/settings?tab=access">{t('modelAdministration.removeAgentKey')}</ButtonLink>
        ) : (
            <AdminUnlockButton controls={unlock.controls} variant="primary" />
        );
        const loadingAction = <Button type="button" disabled>{t('modelAdministration.addModel')}</Button>;
        // Without any key the locked card carries the one unlock action, so the header shows none.
        if (!hasModelKey) return { primaryAction: null, overflowItems: [] };
        if (accessLoading) return { primaryAction: loadingAction, overflowItems: [] };
        if (accessFailed) {
            return {
                primaryAction: (
                    <Button type="button" disabled={accessFetching} onClick={() => { void retryAccess(); }}>
                        {t('queryFeedback.retry')}
                    </Button>
                ),
                overflowItems: [],
            };
        }
        if (!canRead) return { primaryAction: unlockAction, overflowItems: [] };
        if (evidenceError) {
            return {
                primaryAction: (
                    <Button type="button" disabled={evidenceRetrying} onClick={retryFailedEvidence}>
                        {t('queryFeedback.retry')}
                    </Button>
                ),
                overflowItems: [],
            };
        }
        if (evidenceLoading) return { primaryAction: loadingAction, overflowItems: [] };
        return {
            primaryAction: canAdminister ? (
                <Button type="button" onClick={catalog.length === 0 ? createCatalog : createBinding} disabled={isMutating}>
                    <Plus className="h-4 w-4" aria-hidden="true" />
                    {t(catalog.length === 0 ? 'modelAdministration.addModel' : 'modelAdministration.addBinding')}
                </Button>
            ) : unlockAction,
            overflowItems: canAdminister ? [
                { label: t('modelAdministration.newModel'), onSelect: createCatalog, disabled: isMutating },
                { label: t('modelAdministration.newBinding'), onSelect: createBinding, disabled: isMutating },
            ] : [],
        };
    }, [hasModelKey, accessLoading, accessFailed, accessFetching, retryAccess,
        hasAgentKey, canRead, canAdminister, evidenceError, evidenceLoading, evidenceRetrying, retryFailedEvidence,
        catalog.length, createBinding, createCatalog, isMutating, unlock.controls, t]);

    useEffect(() => {
        onHeaderActionsChange?.(headerActions);
    }, [headerActions, onHeaderActionsChange]);

    useEffect(() => () => onHeaderActionsChange?.(null), [onHeaderActionsChange]);

    const unlockPanel = !hasAgentKey && unlock.panel;
    const agentKeyNote = <p className="text-sm text-content-secondary">{t('modelAdministration.agentKeyNote')}</p>;
    // The page header carries the unlock action; a card repeats it only when there is no header.
    const cardUnlock = onHeaderActionsChange ? undefined : <AdminUnlockButton controls={unlock.controls} />;
    const withUnlockPanel = (content: ReactNode) => <div className="space-y-4">{unlockPanel}{content}</div>;

    if (!hasModelKey) {
        return <AdminLockedSurface surface="models" returnFocusTo="team-tab-models" unlockVariant="primary" />;
    }

    if (accessLoading) {
        return <QueryLoadingState message={t('modelAdministration.checkingAccess')} />;
    }

    if (accessFailed) {
        return (
            <QueryErrorState
                error={capabilitiesQuery.error}
                fallback={t('modelAdministration.accessFailed')}
            />
        );
    }

    if (!canRead) {
        return withUnlockPanel(
            <>
                <QueryErrorState
                    message={t('modelAdministration.readScopeRequired')}
                    title={t('modelAdministration.accessDenied')}
                />
                {hasAgentKey && agentKeyNote}
            </>,
        );
    }

    if (evidenceError) {
        return (
            <QueryErrorState
                error={evidenceError}
                fallback={t('modelAdministration.loadFailed')}
            />
        );
    }

    if (evidenceLoading) {
        return <QueryLoadingState message={t('modelAdministration.loading')} />;
    }

    const selectedBinding = bindings.find(item => item.id === bindingId);
    const selectedCatalog = catalogKey != null ? catalog.find(item => item.key === catalogKey)
        : catalog.find(item => item.id === selectedBinding?.model_catalog_id);
    if ((bindingId !== undefined && (!selectedBinding || (catalogKey != null && selectedBinding.model_catalog_key !== catalogKey)))
        || (catalogKey != null && !selectedCatalog)) return <p role="status">{t('teamPage.recordUnavailable')}</p>;
    const shownBindings = bindingId !== undefined ? bindings.filter(item => item.id === bindingId)
        : catalogKey != null ? bindings.filter(item => item.model_catalog_key === catalogKey) : bindings;
    const conflictNotice = conflictMessage ? (
        <div className="rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3 text-sm text-feedback-warning-foreground" role="alert">
            <div className="flex items-start gap-2">
                <AlertTriangle aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0" />
                <div className="flex-1">
                    <p className="font-semibold">{t('modelAdministration.conflictTitle')}</p>
                    <p className="wrap-break-word">{conflictMessage}</p>
                    <p className="mt-1 wrap-break-word text-xs">
                        {t(
                            conflictResolution
                                ? 'modelAdministration.conflictRecovery'
                                : 'modelAdministration.conflictRefresh',
                        )}
                    </p>
                    {conflictResolution && (
                        <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            className="mt-2"
                            onClick={prepareConflictOverwrite}
                        >
                            {t('modelAdministration.conflictUseLatestRevision')}
                        </Button>
                    )}
                </div>
                <Button
                    type="button"
                    size="sm"
                    variant="ghost"
                    onClick={() => {
                        setConflictMessage(null);
                        setConflictResolution(null);
                    }}
                    aria-label={t('actions.close')}
                >
                    <X aria-hidden="true" className="h-4 w-4" />
                </Button>
            </div>
        </div>
    ) : null;

    return (
        <div className="space-y-5">
            {unlockPanel}
            {selectedCatalog && <ModelQuotaLinks catalogKey={selectedCatalog.key} />}
            {!canAdminister && (hasAgentKey ? agentKeyNote
                : <p className="text-sm text-content-secondary">{t('modelAdministration.readerNote')}</p>)}
            {!catalogDrawerOpen && !bindingDrawerOpen && conflictNotice}

            <section aria-label={catalog.length === 0 ? t('modelAdministration.modelCatalog') : undefined} aria-labelledby={catalog.length > 0 ? "catalog-heading" : undefined}>
                <div className="card space-y-4">
                    {catalog.length > 0 && <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0">
                            <h3 id="catalog-heading" className="flex items-center gap-2 font-semibold text-content-primary">
                                <Database aria-hidden="true" className="h-4 w-4 text-action" />
                                {t('modelAdministration.modelCatalog')}
                            </h3>
                            <p className="text-sm text-content-secondary">{t('modelAdministration.modelCatalogDescription')}</p>
                        </div>
                        {usesAdminAccess && !readOnly && (
                            <Button type="button" variant="secondary" disabled={isMutating} onClick={() => setCleanup('models')}>
                                {t('modelAdministration.cleanup.action')}
                            </Button>
                        )}
                    </div>}
                    {catalog.length === 0 ? (
                        <InlineEmptyState
                            description={t('emptyStates.team.catalogBody')}
                            actions={canAdminister ? (
                                <Button type="button" variant="secondary" onClick={createCatalog} disabled={isMutating}>{t('modelAdministration.addModel')}</Button>
                            ) : cardUnlock}
                        />
                    ) : (
                        <ModelCatalog entries={selectedCatalog ? [selectedCatalog] : catalog} canAdminister={canAdminister} busy={isMutating} onEdit={editCatalog} onToggle={toggleCatalog} />
                    )}
                </div>

                {canAdminister && (
                    <SlideOverDrawer
                        open={catalogDrawerOpen}
                        title={catalogForm.id ? t('modelAdministration.editCatalogEntry') : t('modelAdministration.createCatalogEntry')}
                        ariaLabel={catalogForm.id ? t('modelAdministration.editCatalogEntry') : t('modelAdministration.createCatalogEntry')}
                        onClose={catalogGuard.requestClose}
                        closeDisabled={isMutating}
                    >
                        <form className="space-y-3 p-5" onSubmit={event => { event.preventDefault(); confirmCatalogDraft(); }} aria-busy={isMutating}>
                            {conflictNotice}
                            <fieldset className="min-w-0 space-y-3" disabled={isMutating}>
                                <Input label={t('modelAdministration.catalogKey')} value={catalogForm.key} onChange={event => setCatalogForm({ ...catalogForm, key: event.target.value })} disabled={Boolean(catalogForm.id)} required />
                                <Input label={t('modelAdministration.provider')} value={catalogForm.provider} onChange={event => setCatalogForm({ ...catalogForm, provider: event.target.value })} required />
                                <Input label={t('modelAdministration.configuredAlias')} value={catalogForm.configuredModelAlias} onChange={event => setCatalogForm({ ...catalogForm, configuredModelAlias: event.target.value })} required />
                                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                                    <label className="field">
                                        <span className="field-lbl">{t('modelAdministration.reasoningTier')}</span>
                                        <Select className="input" value={catalogForm.reasoningTier} onChange={event => setCatalogForm({ ...catalogForm, reasoningTier: Number(event.target.value) as 1 | 2 | 3 })}>
                                            {REASONING_TIERS.map(tier => <option key={tier} value={tier}>{reasoningTierLabel(tier, band => t(`modelAdministration.reasoningTierNames.${band}`))}</option>)}
                                        </Select>
                                    </label>
                                    <label className="field">
                                        <span className="field-lbl">{t('modelAdministration.effort')}</span>
                                        <Select className="input" aria-describedby="catalog-effort-hint" value={catalogForm.effort} onChange={event => setCatalogForm({ ...catalogForm, effort: event.target.value as ModelEffort })}>
                                            {MODEL_EFFORT_LEVELS.map(level => <option key={level} value={level}>{t(`modelAdministration.effort_${level}`)}</option>)}
                                        </Select>
                                        <span id="catalog-effort-hint" className="mt-1 block text-xs text-content-secondary">{t('modelAdministration.effortHint')}</span>
                                    </label>
                                    <label className="field">
                                        <span className="field-lbl">{t('modelAdministration.contextTier')}</span>
                                        <Select className="input" value={catalogForm.contextTier} onChange={event => setCatalogForm({ ...catalogForm, contextTier: event.target.value as CatalogForm['contextTier'] })}>
                                            <option value="small">{t('modelAdministration.small')}</option>
                                            <option value="medium">{t('modelAdministration.medium')}</option>
                                            <option value="large">{t('modelAdministration.large')}</option>
                                        </Select>
                                    </label>
                                    <label className="field">
                                        <span className="field-lbl">{t('modelAdministration.costTier')}</span>
                                        <Select className="input" value={catalogForm.costTier} onChange={event => setCatalogForm({ ...catalogForm, costTier: event.target.value as CatalogForm['costTier'] })}>
                                            <option value="low">{t('modelAdministration.low')}</option>
                                            <option value="medium">{t('modelAdministration.medium')}</option>
                                            <option value="high">{t('modelAdministration.high')}</option>
                                        </Select>
                                    </label>
                                    <label className="field">
                                        <span className="field-lbl">{t('modelAdministration.latencyTier')}</span>
                                        <Select className="input" value={catalogForm.latencyTier} onChange={event => setCatalogForm({ ...catalogForm, latencyTier: event.target.value as CatalogForm['latencyTier'] })}>
                                            <option value="fast">{t('modelAdministration.fast')}</option>
                                            <option value="balanced">{t('modelAdministration.balanced')}</option>
                                            <option value="slow">{t('modelAdministration.slow')}</option>
                                        </Select>
                                    </label>
                                </div>
                                <div>
                                    <Checkbox aria-describedby="catalog-local-first-hint" checked={catalogForm.localFirst} onChange={localFirst => setCatalogForm({ ...catalogForm, localFirst })} label={t('modelAdministration.localFirst')} />
                                    <p id="catalog-local-first-hint" className="mt-1 text-xs text-content-secondary">{t('modelAdministration.localFirstHint')}</p>
                                </div>
                                <Input label={t('modelAdministration.modalities')} value={catalogForm.modalityTags} onChange={event => setCatalogForm({ ...catalogForm, modalityTags: event.target.value })} required />
                                <div>
                                    <Input label={t('modelAdministration.qualificationKeys')} aria-describedby="catalog-qualification-keys-hint" value={catalogForm.qualificationKeys} onChange={event => setCatalogForm({ ...catalogForm, qualificationKeys: event.target.value })} placeholder="qualified.schema-review" />
                                    <p id="catalog-qualification-keys-hint" className="mt-1 text-xs text-content-secondary">{t('modelAdministration.qualificationKeysHint')}</p>
                                    {qualificationEvidenceChanged(catalogForm)
                                        && catalogForm.originalQualificationKeys !== ''
                                        && catalogForm.qualificationKeys === catalogForm.originalQualificationKeys && (
                                        <div className="mt-2 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3 text-sm text-feedback-warning-foreground" role="status">
                                            <p>{t(catalogForm.keepQualificationKeys ? 'modelAdministration.qualificationKeysKept' : 'modelAdministration.qualificationKeysWillClear', { keys: catalogForm.originalQualificationKeys })}</p>
                                            <Checkbox checked={catalogForm.keepQualificationKeys} onChange={keepQualificationKeys => setCatalogForm({ ...catalogForm, keepQualificationKeys })} label={t('modelAdministration.keepQualificationKeys')} />
                                        </div>
                                    )}
                                </div>
                                <Input label={t('modelAdministration.lastVerified')} type="datetime-local" value={catalogForm.lastVerifiedAt} onChange={event => setCatalogForm({ ...catalogForm, lastVerifiedAt: event.target.value })} />
                                <div className="flex flex-wrap justify-end gap-2">
                                    <Button type="button" variant="ghost" onClick={catalogGuard.requestClose}>
                                        {t('actions.cancel')}
                                    </Button>
                                    <Button type="submit" isLoading={createCatalogMutation.isPending || updateCatalogMutation.isPending} disabled={isMutating}>
                                        <Plus aria-hidden="true" className="mr-2 h-4 w-4" />
                                        {catalogForm.id ? t('actions.save') : t('actions.create')}
                                    </Button>
                                </div>
                            </fieldset>
                        </form>
                    </SlideOverDrawer>
                )}
            </section>

            {(catalog.length > 0 || bindingDrawerOpen || usesAdminAccess) && <section aria-labelledby="bindings-heading">
                <div className="card space-y-4">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="min-w-0">
                            <h3 id="bindings-heading" className="flex items-center gap-2 font-semibold text-content-primary">
                                <Link2 aria-hidden="true" className="h-4 w-4 text-action" />
                                {t('modelAdministration.modelBindings')}
                            </h3>
                            <p className="text-sm text-content-secondary">{t('modelAdministration.modelBindingsDescription')}</p>
                        </div>
                        {usesAdminAccess && !readOnly && <Button type="button" variant="secondary" disabled={isMutating} onClick={() => setCleanup('bindings')}>
                            {t('modelAdministration.bindingCleanup.action')}
                        </Button>}
                    </div>
                    {bindings.length === 0 ? (
                        <InlineEmptyState
                            description={t('emptyStates.team.bindingsBody')}
                            actions={canAdminister ? (
                                <Button type="button" variant="secondary" onClick={createBinding} disabled={isMutating}>{t('modelAdministration.addBinding')}</Button>
                            ) : cardUnlock}
                        />
                    ) : (
                        <ModelBindings bindings={shownBindings} actorNames={new Map(actors.map(actor => [actor.id, actorLabel(actor)]))}
                            archivedActorIds={new Set(actors.filter(actor => actor.directory_archived).map(actor => actor.id))}
                            catalog={catalogById} canAdminister={canAdminister} busy={isMutating} onEdit={editBinding} onToggle={toggleBinding} />
                    )}
                </div>

                {canAdminister && (
                    <SlideOverDrawer
                        open={bindingDrawerOpen}
                        title={bindingForm.id ? t('modelAdministration.editBinding') : t('modelAdministration.createBinding')}
                        ariaLabel={bindingForm.id ? t('modelAdministration.editBinding') : t('modelAdministration.createBinding')}
                        onClose={bindingGuard.requestClose}
                        closeDisabled={isMutating}
                    >
                        <form className="space-y-3 p-5" onSubmit={event => { event.preventDefault(); confirmBindingDraft(); }} aria-busy={isMutating}>
                            {conflictNotice}
                            <fieldset className="min-w-0 space-y-3" disabled={isMutating}>
                                <label className="field">
                                    <span className="field-lbl">
                                        {t('modelAdministration.actor')}
                                        <RequiredIndicator />
                                    </span>
                                    {bindingForm.id && bindingActorId ? (
                                        <Select className="input" value={bindingActorId} disabled>
                                            <option value={bindingActorId}>{actorLabelById(bindingActorId)}</option>
                                        </Select>
                                    ) : (
                                        <Select className="input" value={bindingActorId ?? ''} onChange={event => setBindingForm({ ...bindingForm, actorId: Number(event.target.value) || null })} disabled={bindingActors.length === 0} required>
                                            <option value="">{t(bindingActors.length ? 'modelAdministration.selectActor' : 'modelAdministration.noBindingActors')}</option>
                                            {bindingActors.map(actor => <option key={actor.id} value={actor.id}>{actorLabel(actor)}</option>)}
                                        </Select>
                                    )}
                                </label>
                                <label className="field">
                                    <span className="field-lbl">
                                        {t('modelAdministration.catalogEntry')}
                                        <RequiredIndicator />
                                    </span>
                                    <Select className="input" value={bindingForm.modelCatalogId ?? ''} onChange={event => setBindingForm({ ...bindingForm, modelCatalogId: Number(event.target.value) || null })} disabled={Boolean(bindingForm.id)} required>
                                        <option value="">{t('modelAdministration.selectCatalogEntry')}</option>
                                        {catalog.filter(entry => entry.enabled).map(entry => <option key={entry.id} value={entry.id}>{entry.configured_model_alias} ({entry.key}{entry.effort !== 'unknown' ? ` · ${t(`modelAdministration.effort_${entry.effort}`)}` : ''})</option>)}
                                    </Select>
                                </label>
                                <Input label={t('modelAdministration.tools')} value={bindingForm.toolTags} onChange={event => setBindingForm({ ...bindingForm, toolTags: event.target.value })} placeholder="code-edit, shell" />
                                <Input label={t('modelAdministration.dataPolicy')} value={bindingForm.dataPolicyTags} onChange={event => setBindingForm({ ...bindingForm, dataPolicyTags: event.target.value })} placeholder="private-code" />
                                <Checkbox checked={bindingForm.isDefault} onChange={isDefault => setBindingForm({ ...bindingForm, isDefault })} label={t('modelAdministration.defaultBinding')} />
                                <div className="flex flex-wrap justify-end gap-2">
                                    <Button type="button" variant="ghost" onClick={bindingGuard.requestClose}>
                                        {t('actions.cancel')}
                                    </Button>
                                    <Button type="submit" isLoading={createBindingMutation.isPending || updateBindingMutation.isPending} disabled={isMutating || (!bindingForm.id && !bindingActorId)}>
                                        <Plus aria-hidden="true" className="mr-2 h-4 w-4" />
                                        {bindingForm.id ? t('actions.save') : t('actions.create')}
                                    </Button>
                                </div>
                            </fieldset>
                        </form>
                    </SlideOverDrawer>
                )}
            </section>}
            {cleanup && <ModelCleanupDialog kind={cleanup} onClose={() => setCleanup(null)} />}
            {confirmationDialog}
            {/* Mounted only while its drawer is open: the router honours one blocker, so an idle one would shadow the open one. */}
            {catalogDrawerOpen && <DraftDismissalDialog guard={catalogGuard} title={t('teamProfiles.unsavedTitle')} />}
            {bindingDrawerOpen && <DraftDismissalDialog guard={bindingGuard} title={t('teamProfiles.unsavedTitle')} />}
            <AuditedChangeDialog
                change={pendingChange?.change ?? null}
                rationale={auditRationale}
                onRationaleChange={setAuditRationale}
                reconcile={reconcileLiveAssignments}
                onReconcileChange={value => { reconcileRef.current = value; setReconcileLiveAssignments(value); }}
                busy={isMutating}
                onCancel={() => setPendingChange(null)}
                onConfirm={() => {
                    if (!pendingChange) return;
                    reasonRef.current = auditRationale.trim();
                    const { action } = pendingChange;
                    setPendingChange(null);
                    action();
                }}
            />
        </div>
    );
};
