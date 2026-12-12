import { useActiveMount } from '../tasks/useDraftDismissal';
import { PlanningInputBoundary } from '../planning/PlanningInputBoundary';
import type { MemberPlanningIntent, ObservedRevisions } from '../../services/planningInputService';
import type { ReactNode } from 'react';
import { useEffect, useRef, useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Save } from 'lucide-react';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { CollapsibleSection } from '../common/CollapsibleSection';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import type { TeamMember, TeamMemberCreate, TeamMemberProfile } from '../../types/team';
import { StaffingRosterStatus } from './StaffingRoster';
import { useStaffingRoster } from './useStaffingRoster';
import { actorRefKey } from '../../services/operatingTeamService';
import { feedbackMessage } from '../../features/mutationFeedback';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';

import { Select } from '../../components/common/Select';
/** Default overhead (meetings, support) taken out of a capacity row's hours. */
const PERSON_OVERHEAD = 20;
const AGENT_OVERHEAD = 0;

interface TeamFormProps {
    iterationId: number;
    projectId?: number | null;
    initialData?: TeamMember;
    initialProfile?: TeamMemberProfile;
    onSuccess: () => void;
    onCancel: () => void;
    onStateChange?: (state: { dirty: boolean; pending: boolean }) => void;
}

const initialFormData = (
    defaultRole: string,
    initialData?: TeamMember,
    initialProfile?: TeamMemberProfile,
): TeamMemberCreate => {
    if (initialData) {
        return {
            name: initialData.profile?.display_name ?? initialData.name,
            position: initialData.position,
            email: initialData.profile?.email || initialData.email || '',
            profile_id: initialData.profile_id ?? null,
            availability_percent: initialData.availability_percent,
            professionalism_coefficient: initialData.professionalism_coefficient,
            operational_utilization: initialData.operational_utilization,
        };
    }

    if (initialProfile) {
        return {
            name: initialProfile.display_name,
            position: initialProfile.headline || defaultRole,
            email: initialProfile.email || '',
            profile_id: initialProfile.id,
            availability_percent: 100,
            professionalism_coefficient: 1.0,
            operational_utilization: 20,
        };
    }

    return {
        name: '',
        position: defaultRole,
        email: '',
        profile_id: null,
        availability_percent: 100,
        professionalism_coefficient: 1.0,
        operational_utilization: 20,
    };
};

const formsMatch = (left: TeamMemberCreate, right: TeamMemberCreate) => (
    left.name === right.name
    && left.position === right.position
    && (left.email ?? '') === (right.email ?? '')
    && (left.profile_id ?? null) === (right.profile_id ?? null)
    && left.agent_id === right.agent_id
    && Object.is(left.availability_percent, right.availability_percent)
    && Object.is(left.professionalism_coefficient, right.professionalism_coefficient)
    && Object.is(left.operational_utilization, right.operational_utilization)
);

const TeamFormEditor = ({
    iterationId,
    projectId,
    initialData,
    initialProfile,
    onSuccess,
    onCancel,
    onStateChange, revisions, contextControls, onIntentChange,
}: TeamFormProps & { revisions: ObservedRevisions; contextControls: ReactNode; onIntentChange: (intent: MemberPlanningIntent) => void }) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const isActive = useActiveMount();
    const [error, setError] = useState<string | null>(null);
    const [baselineFormData] = useState<TeamMemberCreate>(() => (
        initialFormData(t('teamCapacity.defaultRole'), initialData, initialProfile)
    ));
    const [formData, setFormData] = useState<TeamMemberCreate>(
        baselineFormData,
    );

    const roster = useStaffingRoster(projectId);
    const scope = `${projectId}:${roster.project.data?.team_revision}`;
    const [selection, setSelection] = useState<{ key: string; scope: string }>();
    const selectedActor = selection?.scope === scope
        ? roster.actors.find(actor => actorRefKey(actor) === selection.key)
        : undefined;
    const existingProfile = initialData?.profile_id
        ?? initialProfile?.id;
    const eligibleExisting = !selection && existingProfile != null
        && roster.actors.some(actor => actor.profile_id === existingProfile);
    const canSave = roster.ready && (Boolean(selectedActor) || Boolean(initialData && eligibleExisting));
    const selectedProfileKind = selectedActor?.kind ?? roster.actors.find(actor => actor.profile_id === existingProfile)?.kind ?? initialData?.profile?.profile_kind ?? initialProfile?.profile_kind;

    const createMutation = useMutation({
        mutationFn: (data: TeamMemberCreate) => teamService.create(iterationId, data, revisions),
        meta: { success: data => feedbackMessage(t, 'created', 'teamMember', (data as { name?: string }).name) } satisfies MutationFeedbackMeta,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['team', iterationId] });
            queryClient.invalidateQueries({ queryKey: ['teamMemberProfiles'] });
            queryClient.invalidateQueries({ queryKey: ['workload'] });
            queryClient.invalidateQueries({ queryKey: ['gantt'] });
            if (isActive()) onSuccess();
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('teamCapacity.failedCreateMember')));
        }
    });

    const updateMutation = useMutation({
        mutationFn: (data: TeamMemberCreate) => teamService.update(initialData!.id, data, revisions),
        meta: { success: data => feedbackMessage(t, 'saved', 'teamMember', (data as { name?: string }).name) } satisfies MutationFeedbackMeta,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['team', iterationId] });
            queryClient.invalidateQueries({ queryKey: ['workload'] });
            queryClient.invalidateQueries({ queryKey: ['gantt'] });
            if (isActive()) onSuccess();
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('teamCapacity.failedUpdateMember')));
        }
    });

    useEffect(() => { onIntentChange({ profile_id: formData.profile_id, name: formData.name, email: formData.email }); }, [formData.profile_id, formData.name, formData.email, onIntentChange]);
    const isPending = createMutation.isPending || updateMutation.isPending;
    const isDirty = !formsMatch(formData, baselineFormData);

    useEffect(() => {
        onStateChange?.({ dirty: isDirty, pending: isPending });
    }, [isDirty, isPending, onStateChange]);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (isPending || !canSave) return;
        setError(null);
        const payload = { ...formData };
        if (initialData) {
            updateMutation.mutate(payload);
        } else {
            createMutation.mutate(payload);
        }
    };

    const chooseActor = (key: string) => {
        if (isPending) return;
        const actor = roster.actors.find(candidate => actorRefKey(candidate) === key);
        if (!actor) { setSelection(undefined); setFormData(baselineFormData); return; }
        setSelection({ key, scope });
        setError(null);
        setFormData(current => ({
            ...current,
            profile_id: actor.profile_id,
            ...(actor.kind === 'agent' ? { agent_id: actor.id } : { agent_id: undefined }),
            name: actor.display_name,
            email: current.profile_id === actor.profile_id ? current.email : undefined,
            operational_utilization: initialData ? current.operational_utilization
                : actor.kind === 'agent' && current.operational_utilization === PERSON_OVERHEAD ? AGENT_OVERHEAD
                    : actor.kind === 'person' && current.operational_utilization === AGENT_OVERHEAD ? PERSON_OVERHEAD
                        : current.operational_utilization,
        }));
    };

    const updateForm = (patch: Partial<TeamMemberCreate>) => {
        if (isPending) return;
        setError(null);
        setFormData(current => ({ ...current, ...patch }));
    };

    const handleCancel = () => {
        if (isPending) return;
        onCancel();
    };

    return (
        <div className="space-y-6">
            <form onSubmit={handleSubmit} aria-busy={isPending} className="space-y-6">
                {contextControls && <fieldset disabled={isPending} className="m-0 min-w-0 border-0 p-0">{contextControls}</fieldset>}
                <fieldset disabled={isPending} className="min-w-0 space-y-6 border-0 p-0">
                    {error && (
                        <div
                            className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground"
                            role="alert"
                        >
                            {error}
                        </div>
                    )}

                    <StaffingRosterStatus roster={roster} />
                    <Select label={t('operatingTeams.staffingActor')} value={selectedActor ? actorRefKey(selectedActor) : ''}
                        onChange={event => chooseActor(event.target.value)} disabled={isPending || !roster.ready}>
                        <option value="">{eligibleExisting && initialData ? baselineFormData.name : t('operatingTeams.chooseActor')}</option>
                        {roster.actors.map(actor => (
                            <option key={actorRefKey(actor)} value={actorRefKey(actor)}>{t('operatingTeams.actorLabel', {
                                name: actor.display_name, kind: t(`capacity.${actor.kind}`), id: actor.id,
                            })}</option>
                        ))}
                    </Select>
                    <Input label={t('teamCapacity.iterationRole')} value={formData.position}
                        onChange={event => updateForm({ position: event.target.value })} maxLength={255} required />

                    <CollapsibleSection title={t('teamForm.iterationCapacity')} defaultOpen={initialData?.availability_percent !== 100 || initialData?.professionalism_coefficient !== 1 || initialData?.operational_utilization !== 20}>
                        <p className="mb-3 text-sm text-content-secondary">
                            {t(selectedProfileKind === 'agent' ? 'teamForm.capacityMeaningAgent' : 'teamForm.capacityMeaningPerson')}
                        </p>
                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                            <Input
                                type="number"
                                label={t('teamCapacity.availability')}
                                min="0"
                                max="100"
                                value={formData.availability_percent}
                                onChange={event => updateForm({ availability_percent: parseFloat(event.target.value) })}
                                required
                            />
                            <Input
                                type="number"
                                label={t('teamCapacity.professionalismCoefficient')}
                                step="0.1"
                                min="0.5"
                                max="5"
                                value={formData.professionalism_coefficient}
                                onChange={event => updateForm({ professionalism_coefficient: parseFloat(event.target.value) })}
                                required
                            />
                            <Input
                                type="number"
                                label={t('teamCapacity.utilization')}
                                min="0"
                                max="100"
                                value={formData.operational_utilization}
                                onChange={event => updateForm({ operational_utilization: parseFloat(event.target.value) })}
                                required
                            />
                        </div>
                    </CollapsibleSection>

                    <div className="flex justify-end gap-2 border-t pt-4">
                        <Button type="button" variant="ghost" onClick={handleCancel} disabled={isPending}>
                            {t('actions.cancel')}
                        </Button>
                        <Button
                            type="submit"
                            isLoading={isPending}
                            disabled={isPending || !canSave}
                        >
                            <Save aria-hidden="true" className="mr-2 h-4 w-4" />
                            {initialData ? t('teamCapacity.updateAssignment') : t('teamCapacity.addToIteration')}
                        </Button>
                    </div>
                </fieldset>
            </form>
        </div>
    );
};

export const TeamForm = (props: TeamFormProps) => {
    const intent = useRef<MemberPlanningIntent>({ profile_id: props.initialData?.profile_id ?? props.initialProfile?.id });
    return <PlanningInputBoundary<TeamMember> key={`${props.iterationId}:${props.projectId}:${props.initialData?.id ?? 'new'}`} onCancel={props.onCancel} kind="member"
        resourceId={props.initialData?.id ?? props.iterationId} creatingMember={!props.initialData} getIntent={() => intent.current}>
        {(observed, controls) => <TeamFormEditor {...props} initialData={props.initialData ? observed.resource : undefined}
            revisions={observed.expected_revisions} contextControls={controls} onIntentChange={value => { intent.current = value; }} />}
    </PlanningInputBoundary>;
};
