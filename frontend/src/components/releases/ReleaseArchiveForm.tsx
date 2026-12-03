import { useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Archive } from 'lucide-react';
import { Button } from '../common/Button';
import { DisabledReason } from '../common/DisabledReason';
import { releaseService } from '../../services/releaseService';
import { getApiErrorMessage } from '../../utils/apiError';
import type { Release } from '../../types/release';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';

const inputClassName = 'mt-1 w-full rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus';

interface ReleaseArchiveFormProps {
    release: Release;
    onSuccess: (release: Release) => void;
    onCancel: () => void;
}

/** Archives a historical or duplicate release with its reason; links and history stay. */
export const ReleaseArchiveForm = ({ release, onSuccess, onCancel }: ReleaseArchiveFormProps) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const [reason, setReason] = useState('');
    const [supersededBy, setSupersededBy] = useState('');
    const [error, setError] = useState<string | null>(null);
    const supersededId = supersededBy.trim() ? Number(supersededBy) : null;
    const supersededInvalid = supersededId !== null && (!Number.isInteger(supersededId) || supersededId <= 0 || supersededId === release.id);

    // feedback-policy: mutation pending,inline - the submit shows pending and a refusal appears inline.
    const archiveMutation = useMutation({
        meta: { success: data => t('surfaces.releaseDetail.archiveSucceeded', { name: (data as Release).name }) } satisfies MutationFeedbackMeta,
        mutationFn: () => releaseService.archive(release.id, { reason: reason.trim(), superseded_by_release_id: supersededId }),
        onSuccess: archived => {
            queryClient.setQueryData(['release', archived.id], archived);
            queryClient.invalidateQueries({ queryKey: ['release', archived.id] });
            queryClient.invalidateQueries({ queryKey: ['projectReleases', archived.project_id] });
            onSuccess(archived);
        },
        onError: (err: unknown) => setError(getApiErrorMessage(err, t('surfaces.releaseDetail.archiveFailed'))),
    });

    const disabledReason = !reason.trim() ? t('surfaces.releaseDetail.archiveReasonRequired')
        : supersededInvalid ? t('surfaces.releaseDetail.archiveSupersededInvalid')
        : null;

    const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (disabledReason || archiveMutation.isPending) return;
        setError(null);
        archiveMutation.mutate();
    };

    return (
        <form onSubmit={handleSubmit} className="space-y-5" aria-label={t('surfaces.releaseDetail.archiveRelease')}>
            <p className="text-sm text-content-secondary">{t('surfaces.releaseDetail.archiveExplanation')}</p>
            {error && (
                <div role="alert" className="rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground">{error}</div>
            )}
            <label className="block text-sm font-medium text-content-primary" htmlFor="release-archive-reason">
                {t('surfaces.releaseDetail.archiveReason')}
                <textarea
                    id="release-archive-reason"
                    value={reason}
                    onChange={event => { setReason(event.target.value); setError(null); }}
                    className={inputClassName}
                    rows={3}
                    maxLength={2000}
                />
            </label>
            <label className="block text-sm font-medium text-content-primary" htmlFor="release-archive-superseded">
                {t('surfaces.releaseDetail.archiveSupersededBy')}
                <input
                    id="release-archive-superseded"
                    inputMode="numeric"
                    value={supersededBy}
                    onChange={event => { setSupersededBy(event.target.value); setError(null); }}
                    className={inputClassName}
                />
            </label>
            <div className="flex flex-wrap items-center justify-end gap-3">
                <DisabledReason className="mr-auto" reason={disabledReason} />
                <Button type="button" variant="secondary" onClick={onCancel}>{t('actions.cancel')}</Button>
                <Button type="submit" isLoading={archiveMutation.isPending} disabled={Boolean(disabledReason)}>
                    {!archiveMutation.isPending && <Archive aria-hidden="true" className="mr-2 h-4 w-4" />}
                    {t('surfaces.releaseDetail.archiveRelease')}
                </Button>
            </div>
        </form>
    );
};
