import { useId, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import type { Task } from '../../types/task';
import { describeRefusal } from '../../utils/describeRefusal';
import { TechnicalDetails } from '../common/TechnicalDetails';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { useIdentity } from '../../features/identity/identityContext';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { useActiveMount } from './useDraftDismissal';

/** Whether the signed-in person may review in a project, mirroring the server rule. The server remains the authority. */
const useProjectReviewAccess = (projectId: number | null | undefined) => {
    const identity = useIdentity()?.identity;
    if (!identity || identity.access === 'observe' || identity.principal?.kind === 'agent') return false;
    const operator = identity.workspace_role === 'owner' || identity.workspace_role === 'operator';
    const local = identity.mode === 'trusted_local' && !identity.principal;
    return operator || local || (projectId != null && ['reviewer', 'manager'].includes(identity.projects?.[String(projectId)] ?? ''));
};

/**
 * Records the acceptance that was given for closed work whose acceptance is unknown. The task stays
 * closed; the server checks reviewer independence and the project's review policy.
 */
export const TaskRecordAcceptance = ({ task, disabled, onPending, onUpdated }: {
    task: Task; disabled: boolean; onPending: (pending: boolean) => void; onUpdated: (task: Task) => void;
}) => {
    const { t } = useTranslation();
    const id = useId();
    const isActive = useActiveMount();
    const mayReview = useProjectReviewAccess(task.project_id);
    const [reason, setReason] = useState('');
    const [evidence, setEvidence] = useState('');
    // feedback-policy: mutation pending,inline
    const record = useMutation({
        meta: { success: t('feedback.acceptanceRecorded', { name: task.title }) } satisfies MutationFeedbackMeta,
        mutationFn: () => taskService.recordAcceptance(task.id, { expected_version: task.version, brief_revision: task.brief_revision ?? 0,
            artifact_revision: task.artifact_revision ?? 0, verdict: 'accept', reason: reason.trim(), evidence: evidence.trim() }),
        onSuccess: latest => { setReason(''); setEvidence(''); onUpdated(latest); },
        onSettled: () => { if (isActive()) onPending(false); },
        // feedback-policy: mutation pending,inline
    });
    const missing = [!reason.trim() && t('domain.recordAcceptanceNeedsReason'), !evidence.trim() && t('domain.recordAcceptanceNeedsEvidence')].filter(Boolean);
    const refusal = record.isError ? describeRefusal(record.error, t('domain.recordAcceptanceFailed')) : null;
    return <section className="space-y-3 border-t border-border pt-3" aria-labelledby={`${id}-heading`}>
        <h4 id={`${id}-heading`} className="font-medium text-content-primary">{t('domain.recordAcceptance')}</h4>
        <p className="text-sm text-content-secondary">{t('domain.recordAcceptanceHelp')}</p>
        {!mayReview && <p role="status" className="text-sm text-content-secondary">{t('domain.recordAcceptanceNoAuthority')}</p>}
        {mayReview && <div className="space-y-3">
            <Input label={t('domain.recordAcceptanceReason')} required value={reason} maxLength={2000} disabled={disabled || record.isPending}
                onChange={event => setReason(event.target.value)} />
            <div>
                <label className="field-lbl" htmlFor={`${id}-evidence`}>{t('domain.recordAcceptanceEvidence')}</label>
                <textarea id={`${id}-evidence`} className="input min-h-20 w-full" required maxLength={8000} value={evidence}
                    disabled={disabled || record.isPending} onChange={event => setEvidence(event.target.value)} />
            </div>
            {refusal && <div className="space-y-1">
                <p role="alert" className="text-sm text-feedback-danger-foreground">{refusal.message}</p>
                <TechnicalDetails details={refusal.details} />
            </div>}
            <div className="flex flex-wrap items-center gap-2">
                <Button type="button" isLoading={record.isPending} aria-describedby={missing.length ? `${id}-missing` : undefined}
                    disabled={disabled || missing.length > 0} onClick={() => { onPending(true); record.mutate(); }}>{t('domain.recordAcceptance')}</Button>
                {missing.length > 0 && <p id={`${id}-missing`} className="text-sm text-content-secondary">{missing.join(' ')}</p>}
            </div>
        </div>}
    </section>;
};
