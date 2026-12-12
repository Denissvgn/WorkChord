import { useActiveMount } from '../tasks/useDraftDismissal';
import { PlanningInputBoundary } from '../planning/PlanningInputBoundary';
import type { ObservedRevisions } from '../../services/planningInputService';
import type { ReactNode } from 'react';
import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Save } from 'lucide-react';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { CollapsibleSection } from '../common/CollapsibleSection';
import { projectService } from '../../services/projectService';
import { teamService } from '../../services/teamService';
import { templateService } from '../../services/templateService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { formatTeamMemberProfileLabel } from '../../utils/teamMemberLabels';
import {
    appendChecklistToDescription,
    getPayloadNumber,
} from '../../utils/templateDefaults';
import type { Project, ProjectCreate, ProjectHealth, ProjectStatus, ProjectUpdate } from '../../types/project';
import type { WorkTemplate } from '../../types/template';
import { templateDisplay } from '../../i18n/seedDisplay';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { feedbackMessage } from '../../features/mutationFeedback';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { Select } from '../common/Select';
import { Textarea } from '../common/Textarea';
import { OperatingTeamField } from './OperatingTeamField';
import { useOperatingTeamChoices } from './useOperatingTeamChoices';
import { refreshTeamScope } from '../../services/operatingTeamService';

interface ProjectFormProps {
    initialData?: Project;
    onSuccess: (project: Project) => void;
    onCancel: () => void;
}

const statusOptions: { value: ProjectStatus; labelKey: string }[] = [
    { value: 'proposed', labelKey: 'surfaces.projectForm.statuses.proposed' },
    { value: 'planned', labelKey: 'surfaces.projectForm.statuses.planned' },
    { value: 'active', labelKey: 'surfaces.projectForm.statuses.active' },
    { value: 'paused', labelKey: 'surfaces.projectForm.statuses.paused' },
    { value: 'completed', labelKey: 'surfaces.projectForm.statuses.completed' },
    { value: 'canceled', labelKey: 'surfaces.projectForm.statuses.canceled' },
];

const healthOptions: { value: ProjectHealth; labelKey: string }[] = [
    { value: 'unknown', labelKey: 'surfaces.projectForm.healths.unknown' },
    { value: 'on_track', labelKey: 'surfaces.projectForm.healths.onTrack' },
    { value: 'at_risk', labelKey: 'surfaces.projectForm.healths.atRisk' },
    { value: 'off_track', labelKey: 'surfaces.projectForm.healths.offTrack' },
];

const projectStatusValues = statusOptions.map(option => option.value);
const projectHealthValues = healthOptions.map(option => option.value);
const dateValue = (value?: string | null) => value?.slice(0, 10) || '';
const dateTimeValue = (value?: string | null) => value ? value.slice(0, 16) : '';
const isProjectStatus = (value: unknown): value is ProjectStatus => (
    typeof value === 'string' && projectStatusValues.includes(value as ProjectStatus)
);
const isProjectHealth = (value: unknown): value is ProjectHealth => (
    typeof value === 'string' && projectHealthValues.includes(value as ProjectHealth)
);

const ProjectFormEditor = ({ initialData, onSuccess, onCancel, revisions, contextControls }: ProjectFormProps & { revisions?: ObservedRevisions; contextControls?: ReactNode }) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const isActive = useActiveMount();
    const teamChoices = useOperatingTeamChoices();
    const [reviewed, setReviewed] = useState<string>();
    const [error, setError] = useState<string | null>(null);
    const [selectedTemplateId, setSelectedTemplateId] = useState('');
    const canApplyTemplates = !initialData;
    const [formData, setFormData] = useState<ProjectCreate & { completed_at?: string | null }>({
        name: initialData?.name || '',
        description: initialData?.description || '',
        status: initialData?.status || 'planned',
        health: initialData?.health || 'unknown',
        owner_id: null,
        owner_profile_id: initialData?.owner_profile_id ?? null,
        initiative_id: initialData?.initiative_id ?? null,
        team_override_id: initialData?.team_override_id ?? null,
        start_date: dateValue(initialData?.start_date) || null,
        target_date: dateValue(initialData?.target_date) || null,
        completed_at: dateTimeValue(initialData?.completed_at) || null,
        sort_order: initialData?.sort_order ?? 0,
    });

    const projectTemplatesQuery = useQuery({
        queryKey: ['templates', 'project'],
        queryFn: () => templateService.getAll({ template_type: 'project' }),
        enabled: canApplyTemplates,
    });

    const initiativesQuery = useQuery({
        queryKey: ['initiatives'],
        queryFn: projectService.getInitiatives,
    });

    const ownerOptionsQuery = useQuery({
        queryKey: ['teamMemberProfiles'],
        queryFn: teamService.getProfiles,
    });
    const projectTemplates = projectTemplatesQuery.data ?? [];
    const initiatives = initiativesQuery.data ?? [];
    const ownerOptions = ownerOptionsQuery.data ?? [];
    const inheritedTeamId = initiatives.find(item => item.id === formData.initiative_id)?.team_id
        ?? (initialData?.initiative_id === formData.initiative_id ? initialData?.initiative?.team_id : null);
    const teamChanged = Boolean(initialData && (formData.team_override_id !== (initialData.team_override_id ?? null)
        || formData.initiative_id !== (initialData.initiative_id ?? null)));
    const chosenTeamId = formData.team_override_id ?? inheritedTeamId;
    const targetTeam = teamChoices.teams.data?.find(team => team.id === chosenTeamId);
    const reviewKey = `${initialData?.team_revision}:${formData.initiative_id}:${formData.team_override_id}:${chosenTeamId}:${targetTeam?.version}`;
    const teamReady = !teamChoices.pending && !teamChoices.error &&
        (chosenTeamId != null || !teamChoices.policy.data?.required || Boolean(initialData && !teamChanged));
    // feedback-policy: query loading,error,retry,empty
    const affectedTasks = useQuery({
        queryKey: ['projectTasks', initialData?.id],
        queryFn: () => projectService.getTasks(initialData!.id),
        enabled: teamChanged,
    });
    const openWork = affectedTasks.data?.filter(task => task.status !== 'closed' && !task.canceled_at) ?? [];
    const scopeReviewed = !teamChanged || (affectedTasks.isSuccess && reviewed === reviewKey);
    const optionQueries = [projectTemplatesQuery, initiativesQuery, ownerOptionsQuery];
    const optionError = optionQueries.find(query => query.isError)?.error;
    const optionsLoading = optionQueries.some(query => query.isLoading);

    const selectedOwnerMissing = Boolean(
        formData.owner_profile_id &&
        !ownerOptions.some(owner => owner.id === formData.owner_profile_id),
    );

    const invalidateProjectQueries = () => { void refreshTeamScope(queryClient); };

    const createMutation = useMutation({
        mutationFn: (data: ProjectCreate) => projectService.create(data),
        meta: { success: data => feedbackMessage(t, 'created', 'project', (data as Project).name) } satisfies MutationFeedbackMeta,
        onSuccess: (project) => {
            invalidateProjectQueries();
            if (isActive()) onSuccess(project);
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('surfaces.projectForm.createFailed')));
        },
    });

    const updateMutation = useMutation({
        mutationFn: (data: ProjectUpdate) => projectService.update(initialData!.id, data, revisions!),
        meta: { success: data => feedbackMessage(t, 'saved', 'project', (data as Project).name) } satisfies MutationFeedbackMeta,
        onSuccess: (project) => {
            invalidateProjectQueries();
            if (isActive()) onSuccess(project);
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('surfaces.projectForm.updateFailed')));
        },
    });

    const normalizePayload = () => ({
        name: formData.name,
        description: formData.description?.trim() || null,
        status: formData.status,
        health: formData.health,
        owner_profile_id: formData.owner_profile_id ?? null,
        initiative_id: formData.initiative_id ?? null,
        start_date: formData.start_date || null,
        target_date: formData.target_date || null,
        completed_at: formData.completed_at || null,
        sort_order: Number.isFinite(formData.sort_order) ? formData.sort_order : 0,
    });

    const handleSubmit = (event: React.FormEvent) => {
        event.preventDefault();
        if (!teamReady || !scopeReviewed) return;
        setError(null);
        const payload = normalizePayload();
        if (initialData) {
            updateMutation.mutate({
                ...payload,
                ...(teamChanged ? { team_override_id: formData.team_override_id, expected_team_revision: initialData.team_revision } : {}),
            });
        } else {
            const createPayload: ProjectCreate = {
                name: payload.name,
                description: payload.description,
                status: payload.status,
                health: payload.health,
                owner_profile_id: payload.owner_profile_id,
                initiative_id: payload.initiative_id,
                ...(formData.team_override_id != null ? { team_override_id: formData.team_override_id } : {}),
                start_date: payload.start_date,
                target_date: payload.target_date,
                sort_order: payload.sort_order,
            };
            createMutation.mutate(createPayload);
        }
    };

    const applyProjectTemplate = (template: WorkTemplate) => {
        const display = templateDisplay(template);
        setFormData(prev => ({
            ...prev,
            name: display.default_title ?? prev.name,
            description: appendChecklistToDescription(
                display.default_description ?? prev.description,
                display.default_checklist,
            ),
            status: isProjectStatus(template.default_payload.status)
                ? template.default_payload.status
                : prev.status,
            health: isProjectHealth(template.default_payload.health)
                ? template.default_payload.health
                : prev.health,
            sort_order: getPayloadNumber(template.default_payload, 'sort_order', prev.sort_order),
        }));
    };

    const handleTemplateSelect = (templateId: string) => {
        setSelectedTemplateId(templateId);
        const template = projectTemplates.find(candidate => String(candidate.id) === templateId);
        if (template) {
            applyProjectTemplate(template);
        }
    };

    const conflictStatus = getApiErrorStatus(updateMutation.error);
    const versionConflict = conflictStatus === 409 || conflictStatus === 412;

    return (
        <form onSubmit={handleSubmit} className="space-y-6"><fieldset disabled={createMutation.isPending || updateMutation.isPending} className="m-0 min-w-0 space-y-6 border-0 p-0">
            {/* Reloading and comparing revisions only matter after a save meets a newer version. */}
            {contextControls && versionConflict && <fieldset disabled={createMutation.isPending || updateMutation.isPending} className="m-0 min-w-0 space-y-2 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3">
                <legend className="text-sm font-semibold">{t('surfaces.projectForm.conflictTitle')}</legend>
                {contextControls}
            </fieldset>}
            {optionsLoading && <QueryLoadingState />}
            {optionError && (
                <QueryErrorState
                    error={optionError}
                    fallback={t('queryFeedback.optionLoadFailed')}
                    onRetry={() => optionQueries.forEach(query => void query.refetch())}
                />
            )}
            {error && (
                <div role="alert" className="bg-feedback-danger-muted text-feedback-danger-foreground p-3 rounded-md text-sm">
                    {error}
                </div>
            )}

            {canApplyTemplates && projectTemplates.length > 0 && (
                <Select label={t('surfaces.projectForm.template')} value={selectedTemplateId} onChange={event => handleTemplateSelect(event.target.value)}><option value="">{t('surfaces.projectForm.noTemplate')}</option>{projectTemplates.map(template => (
                            <option key={template.id} value={template.id}>
                                {templateDisplay(template).name}
                            </option>
                        ))}</Select>
            )}

            <Input
                label={t('surfaces.projectForm.projectName')}
                value={formData.name}
                onChange={event => setFormData({ ...formData, name: event.target.value })}
                required
            />

            <Textarea label={t('surfaces.projectForm.description')} value={formData.description || ''} onChange={event => setFormData({ ...formData, description: event.target.value })} className="min-h-[96px]" />

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Select label={t('surfaces.projectForm.status')} value={formData.status} onChange={event => setFormData({ ...formData, status: event.target.value as ProjectStatus })}>{statusOptions.map(option => (
                            <option key={option.value} value={option.value}>{t(option.labelKey)}</option>
                        ))}</Select>

                <Select label={t('surfaces.projectForm.health')} value={formData.health} onChange={event => setFormData({ ...formData, health: event.target.value as ProjectHealth })}>{healthOptions.map(option => (
                            <option key={option.value} value={option.value}>{t(option.labelKey)}</option>
                        ))}</Select>
            </div>

            {/* Dates and owner are what the project header asks for, so they are never folded away. */}
            <fieldset className="m-0 min-w-0 space-y-4 border-0 p-0">
                <legend className="mb-2 text-sm font-semibold text-content-primary">{t('projectForm.dates')}</legend>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Input
                        type="date"
                        label={t('surfaces.projectForm.startDate')}
                        value={formData.start_date || ''}
                        onChange={event => setFormData({ ...formData, start_date: event.target.value || null })}
                    />
                    <Input
                        type="date"
                        label={t('surfaces.projectForm.targetDate')}
                        value={formData.target_date || ''}
                        onChange={event => setFormData({ ...formData, target_date: event.target.value || null })}
                    />
                </div>
            </fieldset>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                    <label className="block text-sm font-medium text-content-primary mb-1">{t('surfaces.projectForm.owner')}</label>
                    <Select
                        aria-label={t('surfaces.projectForm.owner')}
                        value={formData.owner_profile_id ?? ''}
                        onChange={event => setFormData({
                            ...formData,
                            owner_id: null,
                            owner_profile_id: event.target.value ? parseInt(event.target.value) : null,
                        })}
                        className="w-full px-3 py-2 border border-border-strong rounded-md shadow-xs focus:outline-hidden focus:ring-1 focus:ring-focus bg-surface-card"
                    >
                        <option value="">{t('surfaces.projectForm.unassigned')}</option>
                        {selectedOwnerMissing && formData.owner_profile_id && initialData?.owner_profile && (
                            <option value={formData.owner_profile_id}>
                                {formatTeamMemberProfileLabel(initialData.owner_profile)}
                            </option>
                        )}
                        {ownerOptions.map(owner => (
                            <option key={owner.id} value={owner.id}>
                                {formatTeamMemberProfileLabel(owner)}
                            </option>
                        ))}
                    </Select>
                </div>
            </div>

            <Select label={t('surfaces.projectForm.initiative')} value={formData.initiative_id ?? ''}
                onChange={event => {
                    setFormData(current => ({ ...current, initiative_id: event.target.value ? Number(event.target.value) : null }));
                    setReviewed(undefined);
                }}>
                <option value="">{t('surfaces.projectForm.noInitiative')}</option>
                {initiatives.map(initiative => <option key={initiative.id} value={initiative.id}>{initiative.name}</option>)}
            </Select>

            <OperatingTeamField state={teamChoices} value={formData.team_override_id ?? null}
                allowInherit={inheritedTeamId != null} inheritedTeamId={inheritedTeamId}
                requireSelection={Boolean(teamChoices.policy.data?.required && (!initialData || teamChanged))}
                onChange={value => { setFormData(current => ({ ...current, team_override_id: value })); setReviewed(undefined); }} />
            {teamChanged && <section className="space-y-2 rounded-md border border-border p-3 text-sm">
                <h3 className="font-semibold">{t('operatingTeams.projectImpact', { name: initialData?.name })}</h3>
                <p>{t('operatingTeams.proposedTeam', { name: targetTeam?.name ?? t('operatingTeams.unresolved') })}</p>
                {affectedTasks.isPending && <QueryLoadingState />}
                {affectedTasks.isError && <QueryErrorState error={affectedTasks.error} onRetry={() => void affectedTasks.refetch()} />}
                {affectedTasks.isSuccess && <>
                    <p>{t('operatingTeams.openWork', { count: openWork.length })}</p>
                    {openWork.length > 0 && <ul className="max-h-40 list-disc overflow-y-auto pl-5">
                        {openWork.map(task => <li key={task.id}>{task.title}</li>)}
                    </ul>}
                    <label className="flex items-center gap-2"><input type="checkbox" checked={reviewed === reviewKey} onChange={event => setReviewed(event.target.checked ? reviewKey : undefined)} />{t('operatingTeams.confirmImpact')}</label>
                </>}
            </section>}

            {/* Collapsible: Advanced Options */}
            <CollapsibleSection title={t('taskForm.advancedOptions')}>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Input
                        type="number"
                        label={t('surfaces.projectForm.sortOrder')}
                        value={formData.sort_order}
                        onChange={event => setFormData({ ...formData, sort_order: parseInt(event.target.value) || 0 })}
                    />
                </div>

                {initialData && (
                    <Input
                        type="datetime-local"
                        label={t('surfaces.projectForm.completedAt')}
                        value={formData.completed_at || ''}
                        onChange={event => setFormData({ ...formData, completed_at: event.target.value || null })}
                    />
                )}
            </CollapsibleSection>

            {/* The footer stays in reach while the form scrolls. */}
            <div className="sticky bottom-0 z-10 -mx-1 flex justify-end gap-2 border-t bg-surface-card px-1 py-3">
                <Button type="button" variant="ghost" onClick={onCancel}>
                    {t('surfaces.projectForm.cancel')}
                </Button>
                <Button
                    type="submit"
                    isLoading={createMutation.isPending || updateMutation.isPending}
                    disabled={optionsLoading || Boolean(optionError) || !teamReady || !scopeReviewed}
                >
                    <Save className="w-4 h-4 mr-2" />
                    {initialData ? t('surfaces.projectForm.updateProject') : t('surfaces.projectForm.createProject')}
                </Button>
            </div>
        </fieldset></form>
    );
};

export const ProjectForm = (props: ProjectFormProps) => props.initialData
    ? <PlanningInputBoundary<Project> onCancel={props.onCancel} kind="project" resourceId={props.initialData.id}>{(observed, controls) =>
        <ProjectFormEditor {...props} initialData={observed.resource} revisions={observed.expected_revisions} contextControls={controls} />}
      </PlanningInputBoundary>
    : <ProjectFormEditor {...props} />;
