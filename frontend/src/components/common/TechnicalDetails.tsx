import { useTranslation } from 'react-i18next';
import type { RefusalDetails } from '../../utils/describeRefusal';

/** The server's code and sentence, closed until someone who helps with the problem needs them. */
export const TechnicalDetails = ({ details }: { details: RefusalDetails | null | undefined }) => {
    const { t } = useTranslation();
    if (!details) return null;
    return <details className="text-xs text-content-secondary">
        <summary className="cursor-pointer">{t('deliveryRefusals.technicalDetails')}</summary>
        <p className="mt-1 wrap-break-word">
            {details.code && <code className="mr-1 rounded bg-surface-muted px-1 py-0.5">{details.code}</code>}
            <span lang="en">{details.message}</span>
        </p>
    </details>;
};
