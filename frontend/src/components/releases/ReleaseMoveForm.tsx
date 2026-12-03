import { useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { ArrowRightLeft } from 'lucide-react';
import { Button } from '../common/Button';
import { DisabledReason } from '../common/DisabledReason';
import { Select } from '../common/Select';
import { QueryErrorState } from '../feedback/QueryState';
import { projectService } from '../../services/projectService';
import { releaseService } from '../../services/releaseService';
import { getApiErrorMessage } from '../../utils/apiError';
import type { Release } from '../../types/release';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';

const inputClassName = 'mt-1 w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus';

interface ReleaseMoveFormProps {
    release: Release;
    onSuccess: (release: Release) => void;
    onCancel: () => void;
}

/**
 * Moves one release to another project. The server reports every refusal before
 * anything changes; linked tasks from another project are unlinked only when the
 * person ticks them here.
 */
export const ReleaseMoveForm = ({ release, onSuccess, onCancel }: ReleaseMoveFormProps) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const [targetProjectId, setTargetProjectId] = useState<number | null>(null);
    const [unlinkTaskIds, setUnlinkTaskIds] = useState<number[]>([]);
    const [reason, setReason] = useState('');
    const [error, setError] = useState<string | null>(null);

    // feedback-policy: query loading,error,retry,empty - a failed destination list shows a retryable error and leaves the move disabled.
    const projectsQuery = useQuery({
        queryKey: ['projects', 'all'],
        queryFn: ({ signal }) => projectService.getAll({ signal }),
    });
    const destinations = (projectsQuery.data ?? []).filter(project => project.id !== release.project_id);

    const request = {
        target_project_id: targetProjectId ?? 0,
        expected_project_id: release.project_id,
        unlink_task_ids: unlinkTaskIds,
    };
    // feedback-policy: query loading,error,retry,empty - a failed check shows a retryable error and keeps the move disabled.
    const checkQuery = useQuery({
        queryKey: ['releaseMoveCheck', release.id, targetProjectId, unlinkTaskIds],
        queryFn: () => releaseService.checkMove(release.id, request),
        enabled: targetProjectId !== null,
    });
    const check = checkQuery.data;
    // Links are resolved with the checkboxes below; every other refusal is shown as the server says it.
    // Tasks the person cannot read are only counted, so that refusal stays visible as the server words it.
    const otherRefusals = (check?.refusals ?? []).filter(refusal => (
        refusal.code !== 'release_move_incompatible_links' || (check?.hidden_incompatible_task_count ?? 0) > 0
    ));
    const incompatible = check?.incompatible_tasks ?? [];
    const linkedElsewhere = release.tasks.filter(task => unlinkTaskIds.includes(task.id));

    // feedback-policy: mutation pending,inline - the submit shows pending and a refusal appears inline.
    const moveMutation = useMutation({
        meta: { success: data => t('surfaces.releaseDetail.moveSucceeded', { name: (data as Release).name }) } satisfies MutationFeedbackMeta,
        mutationFn: () => releaseService.move(release.id, { ...request, reason: reason.trim() || null }),
        onSuccess: moved => {
            queryClient.setQueryData(['release', moved.id], moved);
            queryClient.invalidateQueries({ queryKey: ['release', moved.id] });
            queryClient.invalidateQueries({ queryKey: ['projectReleases', release.project_id] });
            queryClient.invalidateQueries({ queryKey: ['projectReleases', moved.project_id] });
            onSuccess(moved);
        },
        onError: (err: unknown) => {
            setError(getApiErrorMessage(err, t('surfaces.releaseDetail.moveFailed')));
            void checkQuery.refetch();
        },
    });

    const toggleUnlink = (taskId: number) => {
        setUnlinkTaskIds(previous => (
            previous.includes(taskId) ? previous.filter(id => id !== taskId) : [...previous, taskId].sort((a, b) => a - b)
        ));
        setError(null);
    };

    const disabledReason = targetProjectId === null
        ? t('surfaces.releaseDetail.moveChooseProject')
        : checkQuery.isFetching ? null
        : check && !check.can_move ? t('surfaces.releaseDetail.moveResolveFirst')
        : null;
    const canSubmit = Boolean(check?.can_move) && !checkQuery.isFetching && !moveMutation.isPending;

    const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (!canSubmit) return;
        setError(null);
        moveMutation.mutate();
    };

    return (
        <form onSubmit={handleSubmit} className="space-y-5" aria-label={t('surfaces.releaseDetail.moveRelease')}>
            <p className="text-sm text-content-secondary">{t('surfaces.releaseDetail.moveExplanation')}</p>
            {projectsQuery.isError && (
                <QueryErrorState error={projectsQuery.error} fallback={t('queryFeedback.optionLoadFailed')} onRetry={() => void projectsQuery.refetch()} />
            )}
            {error && (
                <div role="alert" className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground">{error}</div>
            )}
            <label className="block text-sm font-medium text-content-primary" htmlFor="release-move-target">
                {t('surfaces.releaseDetail.moveDestination')}
                <Select
                    id="release-move-target"
                    value={targetProjectId ?? ''}
                    onChange={event => {
                        setTargetProjectId(event.target.value ? Number(event.target.value) : null);
                        setUnlinkTaskIds([]);
                        setError(null);
                    }}
                    className={inputClassName}
                >
                    <option value="">{t('surfaces.releaseDetail.moveChooseProjectOption')}</option>
                    {destinations.map(project => <option key={project.id} value={project.id}>{project.name}</option>)}
                </Select>
            </label>

            {checkQuery.isError && (
                <QueryErrorState error={checkQuery.error} onRetry={() => void checkQuery.refetch()} />
            )}
            {otherRefusals.length > 0 && (
                <ul className="space-y-2" aria-label={t('surfaces.releaseDetail.moveRefusals')}>
                    {otherRefusals.map(refusal => (
                        <li key={refusal.code} className="rounded-md bg-feedback-warning-muted p-3 text-sm text-feedback-warning-foreground">
                            {refusal.message}
                        </li>
                    ))}
                </ul>
            )}
            {(incompatible.length > 0 || linkedElsewhere.length > 0) && (
                <fieldset className="rounded-md border border-border p-3">
                    <legend className="px-1 text-sm font-semibold text-content-primary">{t('surfaces.releaseDetail.moveIncompatibleTitle')}</legend>
                    <p className="mb-2 text-xs text-content-secondary">{t('surfaces.releaseDetail.moveIncompatibleHelp')}</p>
                    {[...incompatible, ...linkedElsewhere.filter(task => !incompatible.some(item => item.id === task.id))].map(task => (
                        <label key={task.id} className="flex items-center gap-3 py-1 text-sm">
                            <input
                                type="checkbox"
                                checked={unlinkTaskIds.includes(task.id)}
                                onChange={() => toggleUnlink(task.id)}
                                className="h-4 w-4 rounded border-border-strong text-action focus:ring-focus"
                            />
                            <span className="min-w-0 flex-1 truncate">{task.title}</span>
                            <span className="text-xs text-content-secondary">{t('surfaces.releaseDetail.taskNumber', { id: task.id })}</span>
                        </label>
                    ))}
                </fieldset>
            )}
            {check?.can_move && (
                <p className="text-sm text-content-secondary">{t('surfaces.releaseDetail.moveReady')}</p>
            )}

            <label className="block text-sm font-medium text-content-primary" htmlFor="release-move-reason">
                {t('surfaces.releaseDetail.moveReason')}
                <textarea
                    id="release-move-reason"
                    value={reason}
                    onChange={event => setReason(event.target.value)}
                    className={inputClassName}
                    rows={2}
                    maxLength={2000}
                />
            </label>

            <div className="flex flex-wrap items-center justify-end gap-3">
                <DisabledReason className="mr-auto" reason={disabledReason} />
                <Button type="button" variant="secondary" onClick={onCancel}>{t('actions.cancel')}</Button>
                <Button type="submit" isLoading={moveMutation.isPending} disabled={!canSubmit}>
                    {!moveMutation.isPending && <ArrowRightLeft aria-hidden="true" className="mr-2 h-4 w-4" />}
                    {t('surfaces.releaseDetail.moveRelease')}
                </Button>
            </div>
        </form>
    );
};
