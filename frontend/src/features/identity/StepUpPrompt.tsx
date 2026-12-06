import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { LogIn } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../../components/common/Button';
import { Modal } from '../../components/common/Modal';
import {
    currentStepUp, elevationSignInUrl, settleStepUp, subscribeStepUp,
} from '../../services/stepUp';
import { identityService } from './identityService';
import { useIdentity } from './identityContext';
import { LocalAdminCodeForm } from './LocalAdminCodeForm';

const POLL_MS = 1500;

type SignInState = 'idle' | 'waiting' | 'blocked' | 'closed' | 'failed';

/**
 * Sign in again in a second window and wait for the server to say this session is elevated. The
 * page that asked is never navigated away from, so a half-filled form stays exactly as it was.
 */
const SignInConfirmation = ({ elevateUrl, onConfirmed, onCancel }: { elevateUrl?: string; onConfirmed: () => void; onCancel: () => void }) => {
    const { t } = useTranslation();
    const identity = useIdentity();
    const [state, setState] = useState<SignInState>('idle');
    const popup = useRef<Window | null>(null);
    const timer = useRef<number | null>(null);
    // A poll that is still waiting for the server is not joined by another.
    const polling = useRef(false);

    const stop = useCallback(() => {
        if (timer.current !== null) window.clearInterval(timer.current);
        timer.current = null;
    }, []);
    useEffect(() => stop, [stop]);

    const elevated = async () => {
        try {
            const current = await identityService.get();
            return Boolean(current.elevated_until && Date.parse(current.elevated_until) > Date.now());
        } catch {
            return false;
        }
    };

    const start = () => {
        const url = elevationSignInUrl(elevateUrl);
        const opened = window.open(url, 'workchord-elevation', 'popup=yes,width=520,height=720');
        if (!opened) {
            setState('blocked');
            return;
        }
        popup.current = opened;
        setState('waiting');
        stop();
        timer.current = window.setInterval(() => {
            if (polling.current) return;
            polling.current = true;
            void (async () => {
                const closed = popup.current?.closed ?? true;
                const done = await elevated();
                polling.current = false;
                if (done) {
                    stop();
                    if (!popup.current?.closed) popup.current?.close();
                    identity?.refresh();
                    onConfirmed();
                } else if (closed) {
                    stop();
                    setState('closed');
                }
            })();
        }, POLL_MS);
    };

    const continueHere = () => {
        // The server returns the person to this page when the sign-in is done.
        const here = `${window.location.pathname}${window.location.search}`;
        const url = new URL(elevationSignInUrl(elevateUrl), window.location.origin);
        url.searchParams.set('return_to', here);
        window.location.assign(`${url.pathname}${url.search}`);
    };

    return <div className="space-y-3">
        <p className="text-sm text-content-secondary">{t('adminView.stepUp.signInBody')}</p>
        {state === 'waiting' && <p role="status" className="text-sm">{t('adminView.stepUp.waiting')}</p>}
        {state === 'blocked' && <p role="alert" className="text-sm text-feedback-warning-foreground">{t('adminView.stepUp.blocked')}</p>}
        {state === 'closed' && <p role="alert" className="text-sm text-feedback-warning-foreground">{t('adminView.stepUp.closedEarly')}</p>}
        <div className="flex flex-wrap gap-2">
            {state === 'blocked'
                ? <Button type="button" onClick={continueHere}>{t('adminView.stepUp.continueHere')}</Button>
                : <Button type="button" onClick={start} disabled={state === 'waiting'} className="inline-flex items-center gap-2">
                    <LogIn aria-hidden="true" className="h-4 w-4" />
                    {t(state === 'closed' || state === 'failed' ? 'adminView.stepUp.tryAgain' : 'adminView.stepUp.signInAction')}
                </Button>}
            <Button type="button" variant="outline" onClick={onCancel}>{t('adminView.stepUp.cancel')}</Button>
        </div>
    </div>;
};

/**
 * Asks for confirmation of a sensitive admin change the server refused: a fresh sign-in for a
 * signed-in admin, a code from the server for a trusted-local browser. Mounted once for the app;
 * the refused write is sent again by the API client when the person confirms.
 */
export const StepUpPrompt = () => {
    const { t } = useTranslation();
    const request = useSyncExternalStore(subscribeStepUp, currentStepUp, currentStepUp);
    if (!request) return null;
    const close = () => settleStepUp(false);
    return <Modal
        open
        title={t('adminView.stepUp.title')}
        onClose={close}
        closeLabel={t('adminView.stepUp.close')}
        className="max-w-lg"
    >
        {request.kind === 'local_code'
            ? <LocalAdminCodeForm onConfirmed={() => settleStepUp(true)} onCancel={close} />
            : <SignInConfirmation key={request.elevateUrl ?? 'sign-in'} elevateUrl={request.elevateUrl} onConfirmed={() => settleStepUp(true)} onCancel={close} />}
    </Modal>;
};
