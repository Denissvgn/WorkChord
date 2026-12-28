import { useTranslation } from 'react-i18next';
import type { RefusalNextStep } from '../../types/task';
import { inRussian, nextStepText, stepCommands, stepSentence } from '../../utils/refusalSentences';
import { TechnicalDetails } from '../common/TechnicalDetails';

/**
 * What a person may do about a refusal, set beside the refusal. The sentence says what to do; the commands name the
 * routes and tools an agent or script uses for the same step. The form that takes the step, when this page has one,
 * is shown by the caller next to this note.
 */
export const RefusalNextStepNote = ({ step, className }: { step: RefusalNextStep; className?: string }) => {
    const { t } = useTranslation();
    const commands = stepCommands(step);
    // Where Russian has no sentence for the step, the server's own is kept for whoever helps with it.
    const untranslated = inRussian() && stepSentence(step) === null;
    return <div className={className ?? 'space-y-1 text-sm text-content-secondary'} data-testid="refusal-next-step">
        <p><span className="font-medium text-content-primary">{t('domain.nextStep')}</span> {nextStepText(step)}</p>
        {untranslated && <TechnicalDetails details={{ code: step.kind, message: step.message }} />}
        {commands.length > 0 && <p>{t('domain.nextStepCommands')} {commands.map((command, index) => <span key={command}>
            {index > 0 && ', '}<code className="rounded bg-surface-muted px-1 py-0.5 text-xs">{command}</code></span>)}</p>}
    </div>;
};
