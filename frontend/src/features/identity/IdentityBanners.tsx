import { useTranslation } from 'react-i18next';
import { refreshSignInAgain } from './adminUnlockPath';
import { useIdentity } from './identityContext';

/**
 * The notices about the person's session: it expired, signing out failed, or the account has no
 * workspace or project membership. The app shell shows them at the top of its main area; routes
 * outside the shell get them from the identity provider.
 */
export const IdentityBanners = () => {
    const { t } = useTranslation();
    const banners = useIdentity()?.banners;
    if (!banners) return null;
    return <>
        {banners.expired && <div role="alert" className="wc shrink-0 border-b border-feedback-warning-border bg-feedback-warning-muted px-4 py-3 text-feedback-warning-foreground">
            {t('identity.expired')} <a className="font-semibold underline" href={banners.signInHref} onClick={refreshSignInAgain} onAuxClick={refreshSignInAgain}>{t('identity.signIn')}</a>
        </div>}
        {banners.error && <p role="alert" className="wc shrink-0 p-3 text-feedback-danger">{banners.error}</p>}
        {banners.membershipMissing &&
            <p role="status" className="wc shrink-0 border-b border-border bg-surface-muted px-4 py-3 text-sm text-content-secondary">{t('identity.membershipMissing')}</p>}
    </>;
};
