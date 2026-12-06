import { SettingsUnsavedBar } from './SettingsUnsavedBar';
import { useId, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Edit2, Eye, GitPullRequest, Loader2, Plus, Save, Trash2, X } from 'lucide-react';
import { Button } from '../common/Button';
import { Checkbox } from '../common/Checkbox';
import { Input } from '../common/Input';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { useConfirmDialog } from '../common/useConfirmDialog';
import { QueryErrorState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';
import { githubService } from '../../services/githubService';
import { projectService } from '../../services/projectService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { AdminAccessGate } from './AdminAccessGate';
import { useSettingsReadOnly } from './sharedUnlock';
import type {
    GitHubAutomationEventType,
    GitHubAutomationTargetStatus,
    GitHubStatusAutomationRule,
    GitHubStatusAutomationRuleCreate,
} from '../../types/github';
import type { TaskStatus } from '../../types/task';
import { githubRuleDisplay } from '../../i18n/seedDisplay';

import { Select } from '../../components/common/Select';
const eventOptions: Array<{ value: GitHubAutomationEventType; labelKey: string }> = [
    { value: 'github_pr_opened', labelKey: 'settingsGithubAutomation.events.github_pr_opened' },
    { value: 'github_pr_reopened', labelKey: 'settingsGithubAutomation.events.github_pr_reopened' },
    { value: 'github_pr_ready_for_review', labelKey: 'settingsGithubAutomation.events.github_pr_ready_for_review' },
    { value: 'github_pr_synchronize', labelKey: 'settingsGithubAutomation.events.github_pr_synchronize' },
    { value: 'github_pr_closed', labelKey: 'settingsGithubAutomation.events.github_pr_closed' },
    { value: 'github_pr_merged', labelKey: 'settingsGithubAutomation.events.github_pr_merged' },
];

const statusOptions: TaskStatus[] = ['planned', 'active', 'resolved', 'closed'];
// A rule cannot close work: closing records acceptance and needs a review.
const targetStatusOptions: GitHubAutomationTargetStatus[] = ['active', 'resolved'];

const emptyForm = (reasonTemplate: string): GitHubStatusAutomationRuleCreate => ({
    name: '',
    description: '',
    enabled: false,
    github_event_type: 'github_pr_opened',
    from_status: 'planned',
    target_status: 'active',
    reason_template: reasonTemplate,
    sort_order: 100,
});

type FormErrors = Partial<Record<'name' | 'sort_order' | 'project_id' | 'target_branch', string>>;

const formsMatch = (
    left: GitHubStatusAutomationRuleCreate,
    right: GitHubStatusAutomationRuleCreate,
) => JSON.stringify(left) === JSON.stringify(right);

export const GitHubSettingsPanel = () => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const toast = useToast();
    const initialForm = useMemo(
        () => emptyForm(t('settingsGithubAutomation.reasonTemplatePlaceholder')),
        [t],
    );
    const [form, setForm] = useState<GitHubStatusAutomationRuleCreate>(initialForm);
    const [baselineForm, setBaselineForm] = useState<GitHubStatusAutomationRuleCreate>(initialForm);
    const [formErrors, setFormErrors] = useState<FormErrors>({});
    const [editingRuleId, setEditingRuleId] = useState<number | null>(null);
    // Creating, editing and viewing a rule all happen in the shared drawer.
    const [drawerOpen, setDrawerOpen] = useState(false);
    const { requestConfirmation, confirmationDialog } = useConfirmDialog();
    const eventSelectId = useId();
    const projectSelectId = useId();
    const fromStatusSelectId = useId();
    const targetStatusSelectId = useId();
    const saveStatusId = useId();
    // Without the admin key each rule opens read-only through View; everything that changes a rule is disabled.
    const readOnlyNote = useSettingsReadOnly();
    const readOnly = readOnlyNote !== null;

    const eventLabel = (eventType: GitHubAutomationEventType) => {
        const option = eventOptions.find(candidate => candidate.value === eventType);
        return option ? t(option.labelKey) : eventType;
    };

    const statusLabel = (status: string | null | undefined) => (
        status ? t(`statuses.${status}`, { defaultValue: status }) : t('settingsGithubAutomation.any')
    );

    // feedback-policy: query loading,error,retry,empty - page states keep rule management explicit.
    const { data: rules = [], isLoading, error, refetch } = useQuery({
        queryKey: ['github-status-automation-rules'],
        queryFn: githubService.getStatusAutomationRules,
    });
    const isMergeRule = form.github_event_type === 'github_pr_merged';
    // feedback-policy: query loading,error,retry,empty - the project selector shows its own state.
    const { data: projects = [], isPending: projectsPending, error: projectsError, refetch: refetchProjects } = useQuery({
        queryKey: ['projects'],
        queryFn: projectService.getAll,
        enabled: (drawerOpen && isMergeRule) || rules.some(rule => rule.project_id != null),
    });

    const hasUnsavedChanges = !formsMatch(form, baselineForm);

    const resetFormNow = () => {
        const nextForm = emptyForm(t('settingsGithubAutomation.reasonTemplatePlaceholder'));
        setEditingRuleId(null);
        setForm(nextForm);
        setBaselineForm(nextForm);
        setFormErrors({});
        setDrawerOpen(false);
    };

    const openNewRule = () => {
        resetFormNow();
        setDrawerOpen(true);
    };

    // feedback-policy: mutation pending,toast - freeze the draft snapshot and preserve it on failure.
    const createMutation = useMutation({
        meta: { workQueryRoots: [] },
        mutationFn: githubService.createStatusAutomationRule,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['github-status-automation-rules'] });
            resetFormNow();
            toast.success(t('settingsGithubAutomation.createSuccess'));
        },
        onError: (err: unknown) => {
            toast.error(getApiErrorMessage(err, t('settingsGithubAutomation.createFailed')));
        },
    });

    // feedback-policy: mutation pending,toast - freeze the draft snapshot and preserve it on failure.
    const updateMutation = useMutation({
        meta: { workQueryRoots: [] },
        mutationFn: ({ ruleId, data }: { ruleId: number; data: GitHubStatusAutomationRuleCreate }) => (
            githubService.updateStatusAutomationRule(ruleId, data)
        ),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['github-status-automation-rules'] });
            resetFormNow();
            toast.success(t('settingsGithubAutomation.saveSuccess'));
        },
        onError: (err: unknown) => {
            toast.error(getApiErrorMessage(err, t('settingsGithubAutomation.saveFailed')));
        },
    });

    // feedback-policy: mutation pending,toast - only the affected row reports progress; failures remain actionable.
    const toggleMutation = useMutation({
        meta: { workQueryRoots: [] },
        mutationFn: ({ ruleId, enabled }: { ruleId: number; enabled: boolean }) => (
            githubService.updateStatusAutomationRule(ruleId, { enabled })
        ),
        onSuccess: (_result, { ruleId, enabled }) => {
            queryClient.invalidateQueries({ queryKey: ['github-status-automation-rules'] });
            if (editingRuleId === ruleId) {
                setForm(current => ({ ...current, enabled }));
                setBaselineForm(current => ({ ...current, enabled }));
            }
        },
        onError: (err: unknown) => {
            toast.error(getApiErrorMessage(err, t('settingsGithubAutomation.updateFailed')));
        },
    });

    // feedback-policy: mutation pending,toast - confirm first, mark only the affected row, and keep unrelated drafts.
    const deleteMutation = useMutation({
        meta: { workQueryRoots: [] },
        mutationFn: githubService.deleteStatusAutomationRule,
        onSuccess: (_result, deletedRuleId) => {
            queryClient.invalidateQueries({ queryKey: ['github-status-automation-rules'] });
            if (editingRuleId === deletedRuleId) {
                resetFormNow();
            }
            toast.success(t('settingsGithubAutomation.deleteSuccess'));
        },
        onError: (err: unknown) => {
            toast.error(getApiErrorMessage(err, t('settingsGithubAutomation.deleteFailed')));
        },
    });

    const updateField = <K extends keyof GitHubStatusAutomationRuleCreate>(
        field: K,
        value: GitHubStatusAutomationRuleCreate[K],
    ) => {
        if (createMutation.isPending || updateMutation.isPending || rowMutationPending) return;
        setForm(prev => ({ ...prev, [field]: value }));
        if (field === 'name' || field === 'sort_order' || field === 'project_id' || field === 'target_branch') {
            setFormErrors(prev => ({ ...prev, [field]: undefined }));
        }
    };

    const payloadFromForm = (): GitHubStatusAutomationRuleCreate => ({
        ...form,
        name: form.name.trim(),
        description: form.description?.trim() || null,
        from_status: isMergeRule ? 'active' : form.from_status || null,
        target_status: isMergeRule ? 'resolved' : form.target_status,
        ...((isMergeRule || form.project_id || form.target_branch) && {
            project_id: isMergeRule ? form.project_id ?? null : null,
            target_branch: isMergeRule ? form.target_branch?.trim() || null : null,
        }),
        reason_template: form.reason_template?.trim() || null,
        sort_order: Number(form.sort_order) || 0,
    });

    const handleSubmit = () => {
        if (createMutation.isPending || updateMutation.isPending || rowMutationPending) return;

        const payload = payloadFromForm();
        const nextErrors: FormErrors = {};
        if (!payload.name) {
            nextErrors.name = t('settingsGithubAutomation.nameRequired');
        } else if (payload.name.length > 255) {
            nextErrors.name = t('settingsGithubAutomation.nameTooLong');
        }
        if (!Number.isSafeInteger(payload.sort_order)) {
            nextErrors.sort_order = t('settingsGithubAutomation.orderMustBeInteger');
        }
        if (isMergeRule && payload.enabled) {
            if (!payload.project_id) nextErrors.project_id = t('settingsGithubAutomation.chooseProject');
            if (!payload.target_branch) nextErrors.target_branch = t('settingsGithubAutomation.branchRequired');
        }
        if (Object.keys(nextErrors).length > 0) {
            setFormErrors(nextErrors);
            toast.error(t('settingsGithubAutomation.validationTitle'));
            return;
        }

        setFormErrors({});
        if (editingRuleId !== null) {
            updateMutation.mutate({ ruleId: editingRuleId, data: payload });
        } else {
            createMutation.mutate(payload);
        }
    };

    const editRuleNow = (rule: GitHubStatusAutomationRule) => {
        const nextForm: GitHubStatusAutomationRuleCreate = {
            name: rule.name,
            description: rule.description || '',
            enabled: rule.enabled,
            github_event_type: rule.github_event_type,
            from_status: rule.from_status || null,
            target_status: rule.target_status,
            reason_template: rule.reason_template || '',
            sort_order: rule.sort_order,
            ...(rule.github_event_type === 'github_pr_merged' && {
                project_id: rule.project_id,
                target_branch: rule.target_branch,
            }),
        };
        setEditingRuleId(rule.id);
        setForm(nextForm);
        setBaselineForm(nextForm);
        setFormErrors({});
        setDrawerOpen(true);
    };

    const requestDraftTransition = (onDiscard: () => void) => {
        if (createMutation.isPending || updateMutation.isPending || rowMutationPending) return;
        if (!hasUnsavedChanges) {
            onDiscard();
            return;
        }
        requestConfirmation({
            title: t('settingsGithubAutomation.discardDraftTitle'),
            description: t('settingsGithubAutomation.discardDraftDescription'),
            confirmLabel: t('actions.discard'),
            cancelLabel: t('actions.cancel'),
            closeLabel: t('actions.close'),
            tone: 'warning',
            onConfirm: onDiscard,
        });
    };

    const handleEdit = (rule: GitHubStatusAutomationRule) => {
        if (drawerOpen && editingRuleId === rule.id) return;
        requestDraftTransition(() => editRuleNow(rule));
    };

    const closeDrawer = () => requestDraftTransition(resetFormNow);

    const handleDelete = (rule: GitHubStatusAutomationRule) => {
        requestConfirmation({
            title: t('actions.delete'),
            description: t(
                editingRuleId === rule.id && hasUnsavedChanges
                    ? 'settingsGithubAutomation.deleteEditingConfirm'
                    : 'settingsGithubAutomation.deleteConfirm',
            ),
            confirmLabel: t('actions.delete'),
            cancelLabel: t('actions.cancel'),
            closeLabel: t('actions.close'),
            onConfirm: () => deleteMutation.mutateAsync(rule.id),
        });
    };

    if (isLoading) {
        return (
            <div className="flex items-center justify-center py-12">
                <Loader2 className="w-8 h-8 animate-spin text-action" />
                <span className="ml-3 text-content-secondary">{t('settingsGithubAutomation.loading')}</span>
            </div>
        );
    }

    if (error && getApiErrorStatus(error) === 403) {
        // A permission denial is an access state, not a load failure: retrying cannot succeed.
        return <AdminAccessGate accessGranted={false}>{null}</AdminAccessGate>;
    }

    if (error) {
        return <QueryErrorState error={error} fallback={t('settingsGithubAutomation.loadFailed')} onRetry={() => void refetch()} />;
    }

    const isSaving = createMutation.isPending || updateMutation.isPending;
    const rowMutationPending = toggleMutation.isPending || deleteMutation.isPending;
    const formLocked = isSaving || rowMutationPending;
    const editingRule = editingRuleId === null ? undefined : rules.find(rule => rule.id === editingRuleId);
    const editingName = editingRule ? githubRuleDisplay(editingRule).name : form.name;
    const drawerTitle = editingRuleId === null
        ? t('settingsGithubAutomation.newRule')
        : t(readOnly ? 'settingsGithubAutomation.viewRule' : 'settingsGithubAutomation.editRule', { name: editingName });

    return (
        <div className="max-w-6xl space-y-5">
            <SettingsUnsavedBar dirty={hasUnsavedChanges} hint={t('settings.unsaved.saveForm')} />
            <div className="card space-y-4">
                <div className="flex flex-col items-stretch gap-4 sm:flex-row sm:items-start sm:justify-between">
                    <div className="flex min-w-0 items-center gap-3">
                        <div className="shrink-0 rounded-full bg-content-primary p-2 text-content-emphasis">
                            <GitPullRequest aria-hidden="true" className="h-5 w-5" />
                        </div>
                        <div className="min-w-0">
                            <h2 className="wrap-break-word text-lg font-semibold text-content-primary">{t('settingsGithubAutomation.title')}</h2>
                            <p className="wrap-break-word text-sm text-content-secondary">
                                {t('settingsGithubAutomation.description')}
                            </p>
                        </div>
                    </div>
                    <Button
                        variant="outline"
                        size="sm"
                        className="w-full shrink-0 sm:w-auto"
                        onClick={openNewRule}
                        disabled={formLocked || readOnly}
                        aria-describedby={readOnly ? readOnlyNote?.noteId : formLocked ? saveStatusId : undefined}
                        title={formLocked ? t('settingsGithubAutomation.rowUpdateInProgress') : undefined}
                    >
                        <Plus aria-hidden="true" className="mr-1 h-4 w-4" />
                        {t('settingsGithubAutomation.newRule')}
                    </Button>
                </div>

                {readOnly && (
                    <p className="text-sm text-content-secondary">{t('settingsGithubAutomation.readOnlyHint')}</p>
                )}

                <p id={saveStatusId} className="min-h-4 text-right text-xs text-content-secondary" aria-live="polite">
                    {isSaving
                        ? t('common.saving')
                        : rowMutationPending
                            ? t('settingsGithubAutomation.rowUpdateInProgress')
                            : ''}
                </p>
            </div>

            <SlideOverDrawer
                open={drawerOpen}
                title={drawerTitle}
                ariaLabel={drawerTitle}
                onClose={closeDrawer}
                closeDisabled={isSaving}
                closeLabel={t('actions.close')}
                footer={readOnly ? undefined : (
                    <div className="flex flex-col-reverse items-stretch justify-end gap-2 sm:flex-row sm:items-center">
                        <Button
                            variant="ghost"
                            size="sm"
                            className="w-full sm:w-auto"
                            onClick={closeDrawer}
                            disabled={isSaving}
                        >
                            <X aria-hidden="true" className="mr-1 h-4 w-4" />
                            {t('settingsGithubAutomation.cancel')}
                        </Button>
                        <Button className="w-full sm:w-auto" size="sm" onClick={handleSubmit} isLoading={isSaving} disabled={formLocked}>
                            <Save aria-hidden="true" className="mr-1 h-4 w-4" />
                            {editingRuleId !== null ? t('settingsGithubAutomation.saveRule') : t('settingsGithubAutomation.createRule')}
                        </Button>
                    </div>
                )}
            >
                <form
                    className="p-5"
                    onSubmit={event => {
                        event.preventDefault();
                        if (!readOnly) handleSubmit();
                    }}
                >
                    <fieldset
                        className="min-w-0 space-y-4"
                        disabled={formLocked || readOnly}
                        aria-busy={formLocked}
                        aria-describedby={readOnly ? readOnlyNote?.noteId : formLocked ? saveStatusId : undefined}
                    >
                        <Input
                            label={t('settingsGithubAutomation.name')}
                            value={form.name}
                            onChange={event => updateField('name', event.target.value)}
                            placeholder={t('settingsGithubAutomation.namePlaceholder')}
                            maxLength={255}
                            required
                            error={formErrors.name}
                        />
                        <Input
                            label={t('settingsGithubAutomation.descriptionField')}
                            value={form.description || ''}
                            onChange={event => updateField('description', event.target.value)}
                            placeholder={t('settingsGithubAutomation.descriptionPlaceholder')}
                        />
                        <div>
                            <label htmlFor={eventSelectId} className="mb-1 block text-sm font-medium text-content-primary">{t('settingsGithubAutomation.event')}</label>
                            <Select
                                id={eventSelectId}
                                value={form.github_event_type}
                                onChange={event => updateField('github_event_type', event.target.value as GitHubAutomationEventType)}
                                className="w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus"
                            >
                                {eventOptions.map(option => (
                                    <option key={option.value} value={option.value}>{t(option.labelKey)}</option>
                                ))}
                            </Select>
                        </div>
                        {isMergeRule && <>
                            <div>
                                <label htmlFor={projectSelectId} className="mb-1 block text-sm font-medium text-content-primary">{t('settingsGithubAutomation.project')}</label>
                                <Select
                                    id={projectSelectId}
                                    value={form.project_id ?? ''}
                                    disabled={projectsPending || !!projectsError || projects.length === 0}
                                    aria-invalid={!!formErrors.project_id}
                                    aria-describedby={formErrors.project_id ? `${projectSelectId}-error` : undefined}
                                    onChange={event => updateField('project_id', Number(event.target.value) || null)}
                                    className="w-full"
                                >
                                    <option value="">{t(projectsPending ? 'settingsGithubAutomation.loadingProjects'
                                        : projects.length === 0 && !projectsError ? 'settingsGithubAutomation.noProjects'
                                            : 'settingsGithubAutomation.chooseProject')}</option>
                                    {projects.map(project => <option key={project.id} value={project.id}>{project.name}</option>)}
                                </Select>
                                {formErrors.project_id && <p id={`${projectSelectId}-error`} className="mt-1 text-sm text-feedback-danger-foreground">{formErrors.project_id}</p>}
                                {projectsError && <QueryErrorState error={projectsError} fallback={t('settingsGithubAutomation.loadProjectsFailed')} onRetry={() => void refetchProjects()} />}
                            </div>
                            <Input
                                label={t('settingsGithubAutomation.targetBranch')}
                                value={form.target_branch ?? ''}
                                maxLength={255}
                                onChange={event => updateField('target_branch', event.target.value)}
                                error={formErrors.target_branch}
                            />
                            <p className="text-sm text-content-secondary">{t('settingsGithubAutomation.mergeCondition')}</p>
                        </>}
                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                            <div>
                                <label htmlFor={fromStatusSelectId} className="mb-1 block text-sm font-medium text-content-primary">{t('settingsGithubAutomation.fromStatus')}</label>
                                <Select
                                    id={fromStatusSelectId}
                                    value={isMergeRule ? 'active' : form.from_status || ''}
                                    disabled={isMergeRule}
                                    onChange={event => updateField('from_status', (event.target.value || null) as TaskStatus | null)}
                                    className="w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus"
                                >
                                    <option value="">{t('settingsGithubAutomation.any')}</option>
                                    {statusOptions.map(status => (
                                        <option key={status} value={status}>{statusLabel(status)}</option>
                                    ))}
                                </Select>
                            </div>
                            <div>
                                <label htmlFor={targetStatusSelectId} className="mb-1 block text-sm font-medium text-content-primary">{t('settingsGithubAutomation.targetStatus')}</label>
                                <Select
                                    id={targetStatusSelectId}
                                    value={isMergeRule ? 'resolved' : form.target_status}
                                    disabled={isMergeRule}
                                    onChange={event => updateField('target_status', event.target.value as GitHubAutomationTargetStatus)}
                                    className="w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus"
                                >
                                    {targetStatusOptions.map(status => (
                                        <option key={status} value={status}>{statusLabel(status)}</option>
                                    ))}
                                </Select>
                            </div>
                        </div>
                        <Input
                            label={t('settingsGithubAutomation.reasonTemplate')}
                            value={form.reason_template || ''}
                            onChange={event => updateField('reason_template', event.target.value)}
                            placeholder={t('settingsGithubAutomation.reasonTemplatePlaceholder')}
                        />
                        <div className="grid grid-cols-2 items-end gap-4">
                            <Input
                                label={t('settingsGithubAutomation.order')}
                                type="number"
                                step={1}
                                value={form.sort_order}
                                onChange={event => updateField('sort_order', Number(event.target.value))}
                                error={formErrors.sort_order}
                            />
                            <Checkbox
                                label={t('settingsGithubAutomation.enabled')}
                                checked={form.enabled}
                                onChange={checked => updateField('enabled', checked)}
                                className="pb-2"
                            />
                        </div>
                    </fieldset>
                </form>
            </SlideOverDrawer>

            <div className="overflow-hidden rounded-lg border border-border bg-surface-card">
                <div className="overflow-x-auto">
                    <table className="min-w-[720px] divide-y divide-border text-sm">
                        <thead className="bg-surface-muted text-left text-xs font-semibold uppercase text-content-secondary">
                            <tr>
                                <th className="px-3 py-2">{t('settingsGithubAutomation.enabled')}</th>
                                <th className="px-3 py-2">{t('settingsGithubAutomation.rule')}</th>
                                <th className="px-3 py-2">{t('settingsGithubAutomation.event')}</th>
                                <th className="px-3 py-2">{t('settingsGithubAutomation.transition')}</th>
                                <th className="px-3 py-2">{t('settingsGithubAutomation.order')}</th>
                                <th className="px-3 py-2 text-right">{t('settingsGithubAutomation.actions')}</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-border-subtle">
                            {rules.map(rule => {
                                const display = githubRuleDisplay(rule);
                                const isToggling = toggleMutation.isPending
                                    && toggleMutation.variables?.ruleId === rule.id;
                                const isDeleting = deleteMutation.isPending
                                    && deleteMutation.variables === rule.id;
                                const isRowBusy = isToggling || isDeleting;
                                const needsMergeScope = rule.github_event_type === 'github_pr_merged' && !rule.enabled
                                    && (!rule.project_id || !rule.target_branch || rule.from_status !== 'active' || rule.target_status !== 'resolved');
                                const rowDisabledReason = isSaving
                                    ? t('common.saving')
                                    : rowMutationPending
                                        ? t('settingsGithubAutomation.rowUpdateInProgress')
                                        : needsMergeScope ? t('settingsGithubAutomation.configureMergeRule') : undefined;

                                return (
                                    <tr key={rule.id} className="align-top" aria-busy={isRowBusy}>
                                        <td className="px-3 py-3">
                                            <div className="flex items-center gap-2">
                                                <Checkbox
                                                    checked={rule.enabled}
                                                    onChange={checked => toggleMutation.mutate({ ruleId: rule.id, enabled: checked })}
                                                    disabled={readOnly || isSaving || rowMutationPending || needsMergeScope}
                                                    aria-label={t(
                                                        rule.enabled
                                                            ? 'settingsGithubAutomation.disableRule'
                                                            : 'settingsGithubAutomation.enableRule',
                                                        { name: display.name },
                                                    )}
                                                    title={rowDisabledReason}
                                                />
                                                {isToggling && (
                                                    <span className="inline-flex items-center" role="status">
                                                        <Loader2 aria-hidden="true" className="h-4 w-4 animate-spin text-action" />
                                                        <span className="sr-only">{t('settingsGithubAutomation.updatingRule', { name: display.name })}</span>
                                                    </span>
                                                )}
                                            </div>
                                        </td>
                                        <td className="min-w-0 px-3 py-3">
                                            <div className="max-w-xs wrap-break-word font-medium text-content-primary">{display.name}</div>
                                            {display.description && (
                                                <div className="mt-1 max-w-xs wrap-break-word text-xs text-content-secondary">{display.description}</div>
                                            )}
                                            {needsMergeScope && <div className="mt-1 text-xs text-content-secondary">{t('settingsGithubAutomation.configureMergeRule')}</div>}
                                            {rule.target_status === 'closed' && <div className="mt-1 text-xs text-feedback-warning-foreground">{t('settingsGithubAutomation.cannotClose')}</div>}
                                        </td>
                                        <td className="px-3 py-3 text-content-primary">{eventLabel(rule.github_event_type)}</td>
                                        <td className="px-3 py-3">
                                            <span className="inline-block max-w-xs wrap-break-word rounded bg-surface-subtle px-2 py-1 text-xs text-content-primary">
                                                {statusLabel(rule.from_status)} {t('settingsGithubAutomation.transitionTo')} {statusLabel(rule.target_status)}
                                            </span>
                                            {rule.target_branch && <div className="mt-1 wrap-break-word text-xs text-content-secondary">
                                                {projects.find(project => project.id === rule.project_id)?.name}
                                                {' '}<code>{rule.target_branch}</code>
                                            </div>}
                                        </td>
                                        <td className="px-3 py-3 text-content-secondary">{rule.sort_order}</td>
                                        <td className="px-3 py-3">
                                            <div className="flex justify-end gap-2">
                                                <Button
                                                    variant="outline"
                                                    size="sm"
                                                    onClick={() => handleEdit(rule)}
                                                    disabled={!readOnly && (isSaving || rowMutationPending)}
                                                    aria-label={t(readOnly ? 'settingsGithubAutomation.viewRule' : 'settingsGithubAutomation.editRule', { name: display.name })}
                                                    title={readOnly ? undefined : rowDisabledReason}
                                                >
                                                    {readOnly
                                                        ? <Eye aria-hidden="true" className="h-3.5 w-3.5" />
                                                        : <Edit2 aria-hidden="true" className="h-3.5 w-3.5" />}
                                                </Button>
                                                <Button
                                                    variant="danger"
                                                    size="sm"
                                                    onClick={() => handleDelete(rule)}
                                                    isLoading={isDeleting}
                                                    disabled={readOnly || isSaving || rowMutationPending}
                                                    aria-busy={isDeleting}
                                                    aria-label={t('settingsGithubAutomation.deleteRule', { name: display.name })}
                                                    title={rowDisabledReason}
                                                >
                                                    <Trash2 aria-hidden="true" className="h-3.5 w-3.5" />
                                                </Button>
                                            </div>
                                        </td>
                                    </tr>
                                );
                            })}
                            {rules.length === 0 && (
                                <tr>
                                    <td className="px-3 py-8 text-center text-content-secondary" colSpan={6}>
                                        {t('settingsGithubAutomation.empty')}
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
            {confirmationDialog}
        </div>
    );
};
