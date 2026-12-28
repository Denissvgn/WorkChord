import type { RefusalNextStep } from '../../types/task';
import { mergeCase } from '../../utils/refusalSentences';
import { RefusalNextStepNote } from './RefusalNextStepNote';

/** Why the delivery merge is not verified, and what to do about it. */
export const MergeHoldNote = ({ step }: { step: RefusalNextStep }) => {
    const what = mergeCase(step.remedy);
    return <div className="w-full space-y-1 text-sm text-content-secondary">
        {what && <p className="text-content-primary">{what}</p>}
        <RefusalNextStepNote step={step} />
    </div>;
};
