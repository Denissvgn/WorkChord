import { useTranslation } from 'react-i18next';
import type { TaskMergeHold } from '../../types/task';
import { inRussian, knownText } from '../../utils/refusalSentences';
import { TechnicalDetails } from '../common/TechnicalDetails';
import { RefusalNextStepNote } from './RefusalNextStepNote';

/** Why Implemented work waits for its merge, and what to do about it. */
export const PipelineMergeHold = ({ taskId, hold }: { taskId: number; hold: TaskMergeHold }) => {
    const { t } = useTranslation();
    const step = hold.next_step;
    // One reason can have several remedies, so the remedy says it where the server names one.
    const reason = (step?.remedy ? knownText(`agentPipeline.mergeHoldReasons.${step.remedy}`) : null)
        ?? knownText(`agentPipeline.mergeHoldReasons.${hold.reason}`)
        ?? (inRussian() ? null : hold.message);
    return <>
        {reason && <p className="text-sm text-feedback-warning-foreground" data-testid={`merge-hold-${taskId}`}>
            {t('agentPipeline.mergeHold', { pullRequest: hold.external_key ?? hold.pull_request ?? '', reason })}
        </p>}
        {step && <RefusalNextStepNote step={step} />}
        {!reason && !step && <TechnicalDetails details={{ code: hold.reason, message: hold.message }} />}
    </>;
};
