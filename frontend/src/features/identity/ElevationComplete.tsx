import { useEffect } from 'react';
import { CheckCircle2 } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../../components/common/Button';

/**
 * Where the confirmation sign-in lands. It runs in the second window the prompt opened, says the
 * confirmation is done and closes itself; the page that asked notices the server's answer on its own.
 */
export const ElevationComplete = () => {
    const { t } = useTranslation();
    useEffect(() => {
        const timer = window.setTimeout(() => window.close(), 800);
        return () => window.clearTimeout(timer);
    }, []);
    return <section className="mx-auto max-w-md space-y-3 px-6 py-16 text-content-primary">
        <h1 className="flex items-center gap-2 text-xl font-semibold">
            <CheckCircle2 aria-hidden="true" className="h-5 w-5 text-feedback-success-foreground" />
            {t('adminView.stepUp.doneTitle')}
        </h1>
        <p role="status" className="text-content-secondary">{t('adminView.stepUp.doneBody')}</p>
        <Button type="button" variant="secondary" onClick={() => window.close()}>{t('adminView.stepUp.closeWindow')}</Button>
    </section>;
};

