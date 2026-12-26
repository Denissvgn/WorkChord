import { useTranslation } from 'react-i18next';
import { getApiNextStep } from '../../utils/apiError';
import { RefusalNextStepNote } from './RefusalNextStepNote';

/** GitHub was not contacted because this server is not set up to read it: a setting to change, not an outage or a failed check. */
export const GitHubReadsOffNote = ({ error }: { error: unknown }) => {
    const { t } = useTranslation();
    const step = getApiNextStep(error);
    return <div role="status" className="space-y-1 rounded-md border border-border bg-surface-muted px-3 py-2 text-sm">
        <p className="font-medium text-content-primary">
            {t(step?.kind === 'demo_reads_no_github' ? 'githubReads.demo' : 'githubReads.notConfigured')}</p>
        <p className="text-content-secondary">{t('githubReads.savedStays')}</p>
        {step && <RefusalNextStepNote step={step} />}
    </div>;
};
