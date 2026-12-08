import { useState, type FormEvent } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { QueryErrorState } from '../feedback/QueryState';
import type { TeamMemberProfileMergeConflict, TeamMemberProfileMergePreview, TeamMemberProfileMergeResult } from '../../types/team';

/** Conflict codes the dialog words itself; any other code shows the server's message. */
const KNOWN_CONFLICTS = new Set([
    'rows_share_iteration', 'profile_kind_differs', 'merged_profile_signs_in', 'availability_differs',
    'seed_key_kept_on_merged_profile', 'automation_differs', 'quota_accounts_differ',
]);

interface ProfileMergeDialogProps {
    open: boolean;
    /** The profile that survives the merge: the one whose drawer is open. */
    survivor: { id: number; name: string };
    onClose: () => void;
    onMerged: (result: TeamMemberProfileMergeResult) => void;
}

/**
 * Merges a duplicate profile into the open one. The operator picks the duplicate, reads the preview (every
 * conflict, and the rows, agents and tasks that move), gives a reason and merges. Nothing changes until then;
 * a merge with a blocking conflict cannot be sent, and one the server finds out of date is refused and can be
 * previewed again.
 */
export const ProfileMergeDialog = ({ open, survivor, onClose, onMerged }: ProfileMergeDialogProps) => {
    const { t } = useTranslation();
    const [sourceId, setSourceId] = useState<number | null>(null);
    const [reason, setReason] = useState('');

    // feedback-policy: query loading,error,retry,empty
    const profiles = useQuery({
        queryKey: ['teamMemberProfiles'],
        queryFn: teamService.getProfiles,
        enabled: open,
    });
    const candidates = (profiles.data ?? [])
        .filter(profile => profile.id !== survivor.id && !profile.merged_into_profile_id)
        .sort((a, b) => a.display_name.localeCompare(b.display_name) || a.id - b.id);

    // feedback-policy: query loading,error,retry,empty
    const preview = useQuery({
        queryKey: ['profileMergePreview', survivor.id, sourceId],
        queryFn: () => teamService.getProfileMergePreview(survivor.id, sourceId as number),
        enabled: open && sourceId !== null,
        staleTime: 0,
        gcTime: 0,
        retry: false,
    });

    // feedback-policy: mutation pending,inline
    const merge = useMutation({
        mutationFn: (observed: TeamMemberProfileMergePreview) => teamService.mergeProfile(survivor.id, observed, reason.trim()),
        onSuccess: result => {
            setSourceId(null);
            setReason('');
            onMerged(result);
        },
    });

    const close = () => {
        if (merge.isPending) return;
        setSourceId(null);
        setReason('');
        merge.reset();
        onClose();
    };
    const choose = (value: string) => {
        merge.reset();
        setSourceId(value ? Number(value) : null);
    };
    const observed = preview.data && preview.data.source_profile_id === sourceId ? preview.data : null;
    const ready = observed !== null && observed.can_apply && reason.trim().length > 0 && !merge.isPending && !preview.isFetching;
    const submit = (event: FormEvent) => {
        event.preventDefault();
        if (ready && observed) merge.mutate(observed);
    };
    const conflictText = (conflict: TeamMemberProfileMergeConflict) => (KNOWN_CONFLICTS.has(conflict.code)
        ? t(`teamProfiles.merge.conflicts.${conflict.code}`, {
            iteration: conflict.iteration_name ?? conflict.iteration_id ?? '',
            rows: conflict.row_ids.join(', '),
            sourceKey: String(conflict.details.source_seed_key ?? ''),
            survivorKey: String(conflict.details.survivor_seed_key ?? ''),
        })
        : conflict.message);
    const blocking = observed?.conflicts.filter(conflict => conflict.blocking) ?? [];
    const warnings = observed?.conflicts.filter(conflict => !conflict.blocking) ?? [];

    return (
        <Modal open={open} title={t('teamProfiles.merge.title', { survivor: survivor.name })} onClose={close}
            closeLabel={t('actions.close')} closeDisabled={merge.isPending}>
            <form className="space-y-4" onSubmit={submit} aria-label={t('teamProfiles.merge.title', { survivor: survivor.name })}>
                <p className="text-sm text-content-secondary">{t('teamProfiles.merge.intro', { survivor: survivor.name })}</p>
                {profiles.isLoading && <p role="status" className="text-sm text-content-secondary">{t('common.loading')}</p>}
                {profiles.isError && <QueryErrorState error={profiles.error} onRetry={() => void profiles.refetch()} isRetrying={profiles.isFetching} headingLevel={3} />}
                {profiles.isSuccess && candidates.length === 0 && <p className="text-sm text-content-secondary">{t('teamProfiles.merge.noCandidates')}</p>}
                {profiles.isSuccess && candidates.length > 0 && (
                    <div className="field">
                        <label htmlFor="profile-merge-source" className="field-lbl">{t('teamProfiles.merge.source')}</label>
                        <Select id="profile-merge-source" className="input" value={sourceId ?? ''} disabled={merge.isPending}
                            onChange={event => choose(event.target.value)}>
                            <option value="">{t('teamProfiles.merge.chooseSource')}</option>
                            {candidates.map(profile => (
                                <option key={profile.id} value={profile.id}>
                                    {t('teamProfiles.merge.sourceOption', { name: profile.display_name, kind: t(`teamProfiles.profileKinds.${profile.profile_kind}`), id: profile.id })}
                                </option>
                            ))}
                        </Select>
                    </div>
                )}
                {sourceId !== null && preview.isFetching && <p role="status" className="text-sm text-content-secondary">{t('teamProfiles.merge.previewing')}</p>}
                {sourceId !== null && preview.isError && !preview.isFetching && (
                    <QueryErrorState error={preview.error} onRetry={() => void preview.refetch()} headingLevel={3} />
                )}
                {observed && !preview.isFetching && (
                    <section aria-label={t('teamProfiles.merge.previewLabel')} className="space-y-3 text-sm">
                        {blocking.length > 0 && (
                            <div role="alert" className="space-y-1 rounded-md bg-feedback-danger-muted p-3 text-feedback-danger-foreground">
                                <p className="font-medium">{t('teamProfiles.merge.blockingHeading', { n: blocking.length })}</p>
                                <ul className="list-disc space-y-1 pl-5">
                                    {blocking.map((conflict, index) => <li key={`${conflict.code}-${index}`}>{conflictText(conflict)}</li>)}
                                </ul>
                            </div>
                        )}
                        {warnings.length > 0 && (
                            <div className="space-y-1 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3 text-feedback-warning-foreground">
                                <p className="font-medium">{t('teamProfiles.merge.warningsHeading')}</p>
                                <ul className="list-disc space-y-1 pl-5">
                                    {warnings.map((conflict, index) => <li key={`${conflict.code}-${index}`}>{conflictText(conflict)}</li>)}
                                </ul>
                            </div>
                        )}
                        {observed.conflicts.length === 0 && <p className="text-content-secondary">{t('teamProfiles.merge.noConflicts')}</p>}
                        <h3 className="font-semibold text-content-primary">{t('teamProfiles.merge.movesHeading', { source: observed.source_name, survivor: observed.survivor_name })}</h3>
                        <MoveList label={t('teamProfiles.merge.rows', { n: observed.rows.length })} empty={t('teamProfiles.merge.none')}
                            items={observed.rows.map(row => ({ key: row.id, text: t('teamProfiles.merge.rowItem', {
                                iteration: row.iteration_name ?? t('teamProfiles.merge.noIteration'), percent: row.availability_percent,
                                vacations: row.vacations, adjustments: row.adjustments }) }))} />
                        <MoveList label={t('teamProfiles.merge.actors', { n: observed.actors.length })} empty={t('teamProfiles.merge.none')}
                            items={observed.actors.map(actor => ({ key: actor.id, text: t('teamProfiles.merge.actorItem', {
                                name: actor.display_name || actor.name, models: actor.models.join(', ') || t('teamProfiles.merge.noModels'),
                                live: actor.live_assignments }) }))} />
                        <MoveList label={t('teamProfiles.merge.tasks', { n: observed.tasks_total })} empty={t('teamProfiles.merge.none')}
                            items={observed.tasks.map(task => ({ key: task.id, text: t('teamProfiles.merge.taskItem', {
                                id: task.id, title: task.title,
                                references: task.references.map(reference => t(`teamProfiles.merge.references.${reference}`)).join(', ') }) }))} />
                        {observed.tasks_truncated && <p className="text-content-secondary">{t('teamProfiles.merge.tasksTruncated', { shown: observed.tasks.length, total: observed.tasks_total })}</p>}
                        <ul className="space-y-1 text-content-secondary">
                            {observed.models_added.length > 0 && <li>{t('teamProfiles.merge.modelsAdded', { models: observed.models_added.join(', ') })}</li>}
                            {observed.skills_added.length > 0 && <li>{t('teamProfiles.merge.skillsAdded', { skills: observed.skills_added.join(', ') })}</li>}
                            {observed.assignment_modes_added.length > 0 && <li>{t('teamProfiles.merge.modesAdded', {
                                modes: observed.assignment_modes_added.map(mode => t(`teamProfiles.assignmentModeOptions.${mode}`)).join(', ') })}</li>}
                            {observed.absences > 0 && <li>{t('teamProfiles.merge.absences', { n: observed.absences })}</li>}
                            {observed.owned_project_ids.length + observed.owned_initiative_ids.length > 0 && <li>{t('teamProfiles.merge.ownership', {
                                projects: observed.owned_project_ids.length, initiatives: observed.owned_initiative_ids.length })}</li>}
                            {observed.seed_key_moves && <li>{t('teamProfiles.merge.seedKeyMoves', { key: observed.seed_key_moves })}</li>}
                        </ul>
                        <p className="text-content-secondary">{t('teamProfiles.merge.tombstone', { source: observed.source_name, survivor: observed.survivor_name })}</p>
                        <Input label={t('teamProfiles.merge.reason')} value={reason} required disabled={merge.isPending || !observed.can_apply}
                            onChange={event => setReason(event.target.value)} placeholder={t('teamProfiles.merge.reasonPlaceholder')} />
                    </section>
                )}
                {merge.isError && (
                    <div role="alert" className="space-y-2 rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground">
                        <p>{getApiErrorMessage(merge.error, t('teamProfiles.merge.failed'))}</p>
                        <Button type="button" size="sm" variant="secondary" onClick={() => { merge.reset(); void preview.refetch(); }}>
                            {t('teamProfiles.merge.previewAgain')}
                        </Button>
                    </div>
                )}
                <div className="flex justify-end gap-2">
                    <Button type="button" variant="ghost" onClick={close} disabled={merge.isPending}>{t('actions.cancel')}</Button>
                    <Button type="submit" disabled={!ready} isLoading={merge.isPending}>{t('teamProfiles.merge.apply')}</Button>
                </div>
            </form>
        </Modal>
    );
};

const MoveList = ({ label, empty, items }: { label: string; empty: string; items: { key: number; text: string }[] }) => (
    <div>
        <p className="font-medium text-content-primary">{label}</p>
        {items.length === 0
            ? <p className="text-content-secondary">{empty}</p>
            : <ul aria-label={label} className="list-disc space-y-0.5 pl-5 text-content-primary">{items.map(item => <li key={item.key}>{item.text}</li>)}</ul>}
    </div>
);
