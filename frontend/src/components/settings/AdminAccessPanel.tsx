import { LogIn, ShieldCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { buttonClassName } from '../common/buttonStyles';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useIdentity } from '../../features/identity/identityContext';
import { LocalAdminCodeForm } from '../../features/identity/LocalAdminCodeForm';
import { signInAgainUrl, useAdminUnlockPath } from '../../features/identity/adminUnlockPath';
import { requestStepUp } from '../../services/stepUp';

const elevatedUntil = (value: string | null | undefined) => {
    const until = value ? Date.parse(value) : NaN;
    return Number.isFinite(until) && until > Date.now() ? new Date(until) : null;
};

/**
 * Settings → Access, admin part: whether the admin view is on for this session and what a person
 * can do about it. There is no key field. A signed-in person has admin by role, a trusted-local
 * browser is confirmed with a one-time code from the server, and a sensitive change asks for a
 * fresh confirmation at the moment it is made.
 */
export const AdminAccessPanel = ({
    headingLevel = 2,
    saveVariant = 'primary',
    onAccepted,
}: {
    headingLevel?: 2 | 3;
    /** Secondary when the page around the panel already leads with a primary action. */
    saveVariant?: 'primary' | 'secondary';
    /** Called once the server has confirmed this browser, for a host that closes the panel and moves focus. */
    onAccepted?: () => void;
}) => {
    const { t, i18n } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const identity = useIdentity()?.identity;
    const { path, reason } = useAdminUnlockPath();
    // An agent's read-only admin session has no admin view and nothing here turns it on.
    const agentReadOnly = identity?.principal?.kind === 'agent' && Boolean(identity.agent_admin_session);
    const Heading = headingLevel === 2 ? 'h2' : 'h3';
    const local = identity?.mode === 'trusted_local' && !identity.principal;
    const until = elevatedUntil(identity?.elevated_until);

    return (
        <section className="card max-w-3xl space-y-4" aria-labelledby="admin-access-title">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div className="min-w-0">
                    <Heading
                        id="admin-access-title"
                        className={`flex items-center gap-2 font-semibold text-content-primary ${headingLevel === 3 ? 'text-base' : 'text-lg'}`}
                    >
                        <ShieldCheck aria-hidden="true" className="h-5 w-5 shrink-0 text-action" />
                        {t('adminView.access.title')}
                    </Heading>
                    <p className="mt-1 text-sm text-content-secondary">{t('adminView.access.description')}</p>
                </div>
                <div
                    className={`inline-flex w-fit items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${
                        hasAdminAccess
                            ? 'border-feedback-info-border bg-feedback-info-muted text-feedback-info-foreground'
                            : 'border-feedback-warning-border bg-feedback-warning-muted text-feedback-warning-foreground'
                    }`}
                    role="status"
                >
                    {t(hasAdminAccess ? 'adminView.indicator.on' : 'adminView.indicator.off')}
                </div>
            </div>

            {identity?.workspace_role && <p className="text-sm">{t('adminView.access.role', { role: identity.workspace_role })}</p>}

            {hasAdminAccess ? <div className="space-y-3">
                {identity?.local_admin_confirmed && <p className="text-sm">{t('adminView.access.localConfirmed')}</p>}
                <p className="text-sm" data-testid="elevation-state">
                    {until
                        ? t('adminView.access.elevatedUntil', { time: until.toLocaleTimeString(i18n.language, { hour: '2-digit', minute: '2-digit' }) })
                        : t('adminView.access.elevationNeeded')}
                </p>
                {!until && <Button type="button" variant="secondary" onClick={() => { void requestStepUp({ kind: local ? 'local_code' : 'sign_in' }); }}>
                    {t('adminView.access.confirmNow')}
                </Button>}
            </div> : path === 'local_code' ? <div className="space-y-3">
                <p className="text-sm">{t('adminView.access.localOff')}</p>
                <LocalAdminCodeForm intro="view" submitVariant={saveVariant} onConfirmed={() => onAccepted?.()} />
            </div> : path === 'sign_in' ? <div className="space-y-3">
                <p className="text-sm">{t('adminView.access.signedOut')}</p>
                <a href={signInAgainUrl()} className={buttonClassName('primary', 'md', 'inline-flex items-center gap-2')}><LogIn aria-hidden="true" className="h-4 w-4" />{t('adminView.signInAction')}</a>
            </div> : <p className="text-sm">{t(agentReadOnly ? 'adminView.agentSession.accessUnavailable' : reason === 'observer' ? 'adminView.access.observer' : 'adminView.access.notAdmin')}</p>}

            <p className="text-xs text-content-secondary">{t('adminView.access.scripts')}</p>
        </section>
    );
};
