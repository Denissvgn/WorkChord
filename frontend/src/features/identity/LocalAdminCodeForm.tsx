import { useId, useState } from 'react';
import type { FormEvent } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { KeyRound } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../../components/common/Button';
import { Input } from '../../components/common/Input';
import { protectedQueryKeys } from '../../components/settings/protectedQueryKeys';
import { setSessionIntegrity } from '../../services/api';
import { getApiErrorStatus } from '../../utils/apiError';
import { useIdentity } from './identityContext';
import { identityService } from './identityService';

/**
 * Confirms a trusted-local browser as admin with the one-time code the server prints. The code is
 * sent once and never stored; the session the server confirms is what holds admin from then on.
 */
export const LocalAdminCodeForm = ({ onConfirmed, onCancel, submitVariant = 'primary', intro = 'change' }: {
    onConfirmed: () => void;
    /** What the one line above the command says: about the change just refused, or about turning the admin view on. */
    intro?: 'change' | 'view';
    onCancel?: () => void;
    submitVariant?: 'primary' | 'secondary';
}) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const identity = useIdentity();
    const ids = useId();
    const [code, setCode] = useState('');
    const [error, setError] = useState<string | null>(null);
    const [checking, setChecking] = useState(false);

    const submit = async (event: FormEvent) => {
        event.preventDefault();
        const trimmed = code.trim();
        if (!trimmed) {
            setError(t('adminView.stepUp.codeFailed'));
            return;
        }
        setChecking(true);
        setError(null);
        try {
            const confirmed = await identityService.confirmLocalAdmin(trimmed);
            // Admin writes from this session carry the token the server just issued.
            if (confirmed.csrf_token) setSessionIntegrity(confirmed.csrf_token, false);
            setCode('');
            // Settings read without the admin view were redacted; read them again now that it is on.
            protectedQueryKeys.forEach(queryKey => { void queryClient.invalidateQueries({ queryKey: [...queryKey] }); });
            identity?.refresh();
            onConfirmed();
        } catch (cause) {
            const status = getApiErrorStatus(cause);
            setError(t(status === 401 || status === 403 || status === 409 || status === 429 ? 'adminView.stepUp.codeFailed' : 'adminView.stepUp.notChecked'));
        } finally {
            setChecking(false);
        }
    };

    return <form className="space-y-3" onSubmit={event => { void submit(event); }} aria-describedby={`${ids}-help`}>
        <p id={`${ids}-help`} className="text-sm text-content-secondary">{t(intro === 'view' ? 'adminView.access.localHow' : 'adminView.stepUp.localBody')}</p>
        <p className="text-sm"><code className="break-all rounded bg-surface-muted px-1.5 py-0.5">{t('adminView.stepUp.command')}</code></p>
        <Input
            label={t('adminView.stepUp.codeLabel')}
            autoComplete="one-time-code"
            autoCapitalize="characters"
            spellCheck={false}
            maxLength={16}
            value={code}
            disabled={checking}
            onChange={event => setCode(event.target.value)}
        />
        <p className="text-xs text-content-secondary">{t('adminView.stepUp.codeHint')}</p>
        {error && <p role="alert" className="text-sm text-feedback-danger-foreground">{error}</p>}
        <div className="flex flex-wrap gap-2">
            <Button type="submit" variant={submitVariant} isLoading={checking} className="inline-flex items-center gap-2">
                <KeyRound aria-hidden="true" className="h-4 w-4" />{t('adminView.stepUp.confirm')}
            </Button>
            {onCancel && <Button type="button" variant="outline" disabled={checking} onClick={onCancel}>{t('adminView.stepUp.cancel')}</Button>}
        </div>
    </form>;
};
