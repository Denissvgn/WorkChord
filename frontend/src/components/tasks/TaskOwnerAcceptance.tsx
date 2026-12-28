import { useId, useState, type Ref } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import type { Task, TaskActionAvailability } from '../../types/task';
import { getApiNextStep } from '../../utils/apiError';
import { describeBlocker, describeRefusal } from '../../utils/describeRefusal';
import { mergeSentences, nextStepText } from '../../utils/refusalSentences';
import { TechnicalDetails } from '../common/TechnicalDetails';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { useIdentity } from '../../features/identity/identityContext';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { completedProgress } from './closedAcceptance';
import { RefusalNextStepNote } from './RefusalNextStepNote';
import { useActiveMount } from './useDraftDismissal';

/** The code the server gives Accept while the project needs a verified agent publisher to review. */
export const VERIFIED_PUBLISHER_CODE = 'verified_publisher_review_required';

/** The step the server names when an owner may accept work they did by hand themselves. */
export const OWN_WORK_STEP = 'accept_own_work_as_owner';
const EVIDENCE_CODES = ['criterion_evidence_missing', 'brief_evidence_stale'];

/**
 * Accepting resolved work as an owner: while the different-publisher policy stays on, or, with `ownWork`,
 * for work the owner did by hand themselves. Only a signed-in workspace owner or operator is offered the
 * form; everyone else, including a trusted-local browser with no signed-in person, is told why it is
 * unavailable and what to do.
 */
export const TaskOwnerAcceptance = ({ task, disabled, disabledReasons = [], ownWork, sectionRef, onPending, onUpdated, onReload }: {
    task: Task; disabled: boolean; /** Why the action is disabled for a reason outside this form, such as unsaved progress. */ disabledReasons?: string[];
    /** Set for the owner's own work: whether the server would accept it now, and what is missing. */
    ownWork?: TaskActionAvailability;
    sectionRef?: Ref<HTMLElement>; onPending: (pending: boolean) => void; onUpdated: (task: Task) => void; onReload?: () => void;
}) => {
    const { t } = useTranslation();
    const id = useId();
    const isActive = useActiveMount();
    const identity = useIdentity()?.identity;
    const [reason, setReason] = useState('');
    // feedback-policy: mutation pending,inline
    const accept = useMutation({
        meta: { success: t('feedback.ownerAccepted', { name: task.title }) } satisfies MutationFeedbackMeta,
        mutationFn: () => taskService.ownerAccept(task.id, { expected_version: task.version,
            brief_revision: task.brief_revision ?? 0, artifact_revision: task.artifact_revision ?? 0, reason: reason.trim() }),
        onSuccess: latest => { setReason(''); onUpdated(latest); },
        onSettled: () => { if (isActive()) onPending(false); },
        // feedback-policy: mutation pending,inline
    });
    const signedInHuman = identity?.principal?.kind === 'human' && identity.access !== 'observe';
    const mayOverride = signedInHuman && (identity?.workspace_role === 'owner' || identity?.workspace_role === 'operator');
    const trustedLocalBrowser = identity?.mode === 'trusted_local' && !identity.principal;
    const unavailable = !identity ? null : trustedLocalBrowser ? t('domain.ownerAcceptTrustedLocal')
        : mayOverride ? null : t('domain.ownerAcceptNoAuthority');
    // Everything that keeps the button disabled is named, so it never looks broken.
    const unproven = (task.brief?.acceptance_criteria ?? []).filter(criterion => !completedProgress(task, criterion)?.evidence.trim());
    // Each blocker says what to do where the page has that sentence, and otherwise what is so; the server's own
    // words stay below, closed.
    const blocked = (ownWork?.blockers ?? []).map(blocker => {
        if (EVIDENCE_CODES.includes(blocker.code) && unproven.length) {
            return { message: t('domain.ownWork.evidenceMissing', { criteria: unproven.map(criterion => t('domain.ownWork.criterion', { text: criterion.text })).join(', ') }), details: null };
        }
        const described = describeBlocker(blocker);
        if (blocker.code === 'delivery_merge_pending') {
            return { ...described, message: mergeSentences(blocker.next_step) ?? described.message };
        }
        return blocker.next_step ? { ...described, message: nextStepText(blocker.next_step) } : described;
    });
    const ownWorkMissing = blocked.map(item => item.message);
    const held = disabled || ownWorkMissing.length > 0;
    const refusal = accept.isError ? describeRefusal(accept.error, t('domain.ownerAcceptFailed')) : null;
    const refusedStep = accept.isError && !refusal?.carriesStep ? getApiNextStep(accept.error) : null;
    const missing = [...disabledReasons, ...ownWorkMissing, !reason.trim() && t('domain.ownerAcceptNeedsReason')].filter(Boolean);
    return <section ref={sectionRef} tabIndex={-1} className="space-y-3 border-t border-border pt-3" aria-labelledby={`${id}-heading`}>
        <h4 id={`${id}-heading`} className="font-medium text-content-primary">{t(ownWork ? 'domain.ownWork.heading' : 'domain.ownerAccept')}</h4>
        <p className="text-sm text-content-secondary">{t(ownWork ? 'domain.ownWork.help' : 'domain.ownerAcceptHelp')}</p>
        {unavailable && <p role="status" className="text-sm text-content-secondary">{unavailable}</p>}
        {mayOverride && <div className="space-y-3">
            <Input label={t('domain.ownerAcceptReason')} required value={reason} maxLength={2000} disabled={disabled || accept.isPending}
                onChange={event => setReason(event.target.value)} />
            {refusal && <div className="space-y-2">
                <p role="alert" className="text-sm text-feedback-danger-foreground">{refusal.message}</p>
                <TechnicalDetails details={refusal.details} />
                {refusedStep && <RefusalNextStepNote step={refusedStep} />}
                {onReload && <Button type="button" variant="secondary" size="sm" onClick={onReload}>{t('domain.reloadReview')}</Button>}
            </div>}
            <div className="flex flex-wrap items-center gap-2">
                <Button type="button" isLoading={accept.isPending} aria-describedby={missing.length ? `${id}-missing` : undefined}
                    disabled={held || !reason.trim()} onClick={() => { onPending(true); accept.mutate(); }}>{t('domain.ownerAccept')}</Button>
                {missing.length > 0 && <p id={`${id}-missing`} className="text-sm text-content-secondary">{missing.join(' ')}</p>}
            </div>
            {blocked.map((item, index) => <TechnicalDetails key={index} details={item.details} />)}
        </div>}
    </section>;
};
