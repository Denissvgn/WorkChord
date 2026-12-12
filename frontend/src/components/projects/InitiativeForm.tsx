import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Save } from 'lucide-react';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { CollapsibleSection } from '../common/CollapsibleSection';
import { projectService } from '../../services/projectService';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { formatTeamMemberProfileLabel } from '../../utils/teamMemberLabels';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { Initiative, InitiativeCreate, InitiativeUpdate, ProjectHealth } from '../../types/project';
import { feedbackMessage } from '../../features/mutationFeedback';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { Textarea } from '../common/Textarea';
import { Select } from '../common/Select';
import { OperatingTeamField } from './OperatingTeamField';
import { useOperatingTeamChoices } from './useOperatingTeamChoices';
import { refreshTeamScope } from '../../services/operatingTeamService';

interface InitiativeFormProps {
    initialData?: Initiative;
    onSuccess: (initiative: Initiative) => void;
    onCancel: () => void;
}

type InitiativeFormState = InitiativeCreate;

const healthOptions: { value: ProjectHealth; labelKey: string }[] = [
    { value: 'unknown', labelKey: 'surfaces.initiativeForm.healths.unknown' },
    { value: 'on_track', labelKey: 'surfaces.initiativeForm.healths.onTrack' },
    { value: 'at_risk', labelKey: 'surfaces.initiativeForm.healths.atRisk' },
    { value: 'off_track', labelKey: 'surfaces.initiativeForm.healths.offTrack' },
];

const dateValue = (value?: string | null) => value?.slice(0, 10) || '';

export const InitiativeForm = ({ initialData, onSuccess, onCancel }: InitiativeFormProps) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const teamChoices = useOperatingTeamChoices();
    const [base, setBase] = useState(initialData);
    const [teamId, setTeamId] = useState<number | null>(initialData?.team_id ?? null);
    const [reviewed, setReviewed] = useState<string>();
    const teamChanged = Boolean(base && teamId !== (base.team_id ?? null));
    const targetVersion = teamChoices.choices.find(team => team.id === teamId)?.version;
    const reviewKey = `${base?.team_revision}:${teamId}:${targetVersion}`;
    const teamReady = !teamChoices.pending && !teamChoices.error &&
        (teamId != null || (!teamChanged && (base != null || !teamChoices.policy.data?.required)));
    // feedback-policy: query loading,error,retry,empty
    const projects = useQuery({ queryKey: ['projects'], queryFn: projectService.getAll, enabled: teamChanged });
    const affected = projects.data?.filter(project => project.initiative_id === base?.id && project.team_override_id == null) ?? [];
    const scopeReviewed = !teamChanged || (projects.isSuccess && reviewed === reviewKey);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<InitiativeFormState>({
        name: initialData?.name || '',
        description: initialData?.description || '',
        owner_id: null,
        owner_profile_id: initialData?.owner_profile_id ?? null,
        health: initialData?.health || 'unknown',
        target_date: dateValue(initialData?.target_date) || null,
    });

    const ownerOptionsQuery = useQuery({
        queryKey: ['teamMemberProfiles'],
        queryFn: teamService.getProfiles,
    });
    const ownerOptions = ownerOptionsQuery.data ?? [];

    const selectedOwnerMissing = Boolean(
        formData.owner_profile_id &&
        !ownerOptions.some(owner => owner.id === formData.owner_profile_id),
    );

    const invalidateInitiativeQueries = () => {
        void refreshTeamScope(queryClient);
    };

    const createMutation = useMutation({
        mutationFn: (data: InitiativeCreate) => projectService.createInitiative(data),
        meta: { success: data => feedbackMessage(t, 'created', 'initiative', (data as Initiative).name) } satisfies MutationFeedbackMeta,
        onSuccess: initiative => {
            invalidateInitiativeQueries();
            onSuccess(initiative);
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('surfaces.initiativeForm.createFailed')));
        },
    });

    // feedback-policy: mutation pending,inline
    const reload = useMutation({
        mutationFn: () => projectService.getInitiativeById(initialData!.id),
        onSuccess: initiative => { setBase(initiative); setReviewed(undefined); setError(null); },
        onError: err => setError(getApiErrorMessage(err, t('operatingTeams.loadFailed'))),
    });

    const updateMutation = useMutation({
        mutationFn: (data: InitiativeUpdate) => projectService.updateInitiative(initialData!.id, data),
        meta: { success: data => feedbackMessage(t, 'saved', 'initiative', (data as Initiative).name) } satisfies MutationFeedbackMeta,
        onSuccess: initiative => {
            invalidateInitiativeQueries();
            onSuccess(initiative);
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('surfaces.initiativeForm.updateFailed')));
        },
    });

    const normalizePayload = () => ({
        name: formData.name.trim(),
        description: formData.description?.trim() || null,
        owner_profile_id: formData.owner_profile_id ?? null,
        health: formData.health,
        target_date: formData.target_date || null,
    });

    const handleSubmit = (event: React.FormEvent) => {
        event.preventDefault();
        setError(null);

        if (!teamReady || !scopeReviewed || reload.isPending) return;
        const payload = normalizePayload();
        if (initialData) {
            updateMutation.mutate({
                ...payload,
                ...(teamChanged && teamId != null ? { team_id: teamId, expected_team_revision: base?.team_revision } : {}),
            });
        }
        else {
            createMutation.mutate({ ...payload, ...(teamId != null ? { team_id: teamId } : {}) });
        }
    };

    return (
        <form onSubmit={handleSubmit} className="space-y-5">
            {ownerOptionsQuery.isLoading && <QueryLoadingState />}
            {ownerOptionsQuery.isError && (
                <QueryErrorState
                    error={ownerOptionsQuery.error}
                    fallback={t('queryFeedback.optionLoadFailed')}
                    onRetry={() => void ownerOptionsQuery.refetch()}
                />
            )}
            {error && (
                <div className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground">
                    {error}
                </div>
            )}

            <Input
                label={t('surfaces.initiativeForm.initiativeName')}
                value={formData.name}
                onChange={event => setFormData({ ...formData, name: event.target.value })}
                required
            />

            <OperatingTeamField state={teamChoices} value={teamId}
                requireSelection={Boolean(teamChoices.policy.data?.required && (!base || teamChanged))} onChange={value => {
                setTeamId(value);
                setReviewed(undefined);
            }} />
            {teamChanged && <section className="space-y-2 rounded-md border border-border p-3 text-sm">
                <h3 className="font-semibold">{t('operatingTeams.initiativeImpact')}</h3>
                {projects.isPending && <QueryLoadingState />}
                {projects.isError && <QueryErrorState error={projects.error} onRetry={() => void projects.refetch()} />}
                {projects.isSuccess && <>
                    {affected.length > 0
                        ? <ul className="list-disc pl-5">{affected.map(project => <li key={project.id}>{project.name}</li>)}</ul>
                        : <p>{t('operatingTeams.noAffectedProjects')}</p>}
                    <label className="flex items-center gap-2"><input type="checkbox" checked={reviewed === reviewKey} onChange={event => setReviewed(event.target.checked ? reviewKey : undefined)} />{t('operatingTeams.confirmImpact')}</label>
                </>}
            </section>}
            {error && [409, 412].includes(getApiErrorStatus(updateMutation.error) ?? 0) && <Button type="button" variant="secondary" isLoading={reload.isPending} onClick={() => reload.mutate()}>{t('operatingTeams.refreshReview')}</Button>}
            <Textarea label={t('surfaces.initiativeForm.description')} value={formData.description || ''} onChange={event => setFormData({ ...formData, description: event.target.value })} className="min-h-[96px]" />

            <Select label={t('surfaces.initiativeForm.health')} value={formData.health} onChange={event => setFormData({ ...formData, health: event.target.value as ProjectHealth })}>{healthOptions.map(option => (
                        <option key={option.value} value={option.value}>{t(option.labelKey)}</option>
                    ))}</Select>

            {/* Collapsible: Details */}
            <CollapsibleSection title={t('taskForm.advancedOptions')}>
                <div className="grid gap-4 md:grid-cols-2">
                    <Select label={t('surfaces.initiativeForm.owner')} value={formData.owner_profile_id ?? ''} onChange={event => setFormData({
                                ...formData,
                                owner_id: null,
                                owner_profile_id: event.target.value ? parseInt(event.target.value) : null,
                            })} disabled={ownerOptionsQuery.isLoading || ownerOptionsQuery.isError}><option value="">{t('surfaces.initiativeForm.unassigned')}</option>{selectedOwnerMissing && formData.owner_profile_id && initialData?.owner_profile && (
                                <option value={formData.owner_profile_id}>
                                    {formatTeamMemberProfileLabel(initialData.owner_profile)}
                                </option>
                            )}{ownerOptions.map(owner => (
                                <option key={owner.id} value={owner.id}>
                                    {formatTeamMemberProfileLabel(owner)}
                                </option>
                            ))}</Select>

                    <Input
                        type="date"
                        label={t('surfaces.initiativeForm.targetDate')}
                        value={formData.target_date || ''}
                        onChange={event => setFormData({ ...formData, target_date: event.target.value || null })}
                    />
                </div>
            </CollapsibleSection>

            <div className="flex justify-end gap-2 border-t pt-4">
                <Button type="button" variant="ghost" onClick={onCancel}>
                    {t('surfaces.initiativeForm.cancel')}
                </Button>
                <Button
                    type="submit"
                    isLoading={createMutation.isPending || updateMutation.isPending}
                    disabled={!formData.name.trim() || ownerOptionsQuery.isLoading || ownerOptionsQuery.isError || !teamReady || !scopeReviewed || reload.isPending}
                >
                    <Save className="mr-2 h-4 w-4" />
                    {initialData ? t('surfaces.initiativeForm.updateInitiative') : t('surfaces.initiativeForm.createInitiative')}
                </Button>
            </div>
        </form>
    );
};
