import { useTranslation } from 'react-i18next';
import type { BriefCriterion, Task } from '../../types/task';
import { completedProgress } from './closedAcceptance';

/** The final state of each criterion of a closed, accepted task: met with its evidence, or accepted without it. */
export const AcceptedCriteria = ({ task, criteria }: { task: Pick<Task, 'progress'>; criteria: BriefCriterion[] }) => {
    const { t } = useTranslation();
    return <ol className="flex flex-col gap-2">
        {criteria.map(criterion => {
            const done = completedProgress(task, criterion);
            // On a narrow screen the badge stands above its criterion: beside it, a long badge leaves the text no width.
            return <li key={criterion.id} className="flex flex-col items-start gap-1.5 rounded-lg border border-border px-3 py-2.5 sm:flex-row sm:gap-3">
                <span className={done ? 'mt-0.5 shrink-0 rounded-full bg-feedback-success-muted px-2 py-0.5 text-xs font-semibold text-feedback-success-foreground'
                    : 'mt-0.5 shrink-0 rounded-full bg-surface-subtle px-2 py-0.5 text-xs font-semibold text-content-secondary'}>
                    {t(done ? 'domain.criterionMet' : 'domain.acceptedWithoutCriterionEvidence')}
                </span>
                <div className="min-w-0 space-y-1 self-stretch">
                    <p className="break-words text-sm leading-relaxed">{criterion.text}</p>
                    {done?.evidence && <p className="whitespace-pre-wrap break-words text-sm text-content-secondary">
                        <span className="font-medium">{t('domain.evidence')}:</span> {done.evidence}
                    </p>}
                </div>
            </li>;
        })}
    </ol>;
};
