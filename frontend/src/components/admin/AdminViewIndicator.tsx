import { LockKeyhole, ShieldCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAdminView } from '../../hooks/useAdminView';

/**
 * Says in the page chrome whether the admin view is on. The state is always in text for assistive
 * technology, in a polite live region, so a change (unlocking, locking in another tab) is announced.
 * Below 720 px only the icon remains visible; the text stays for screen readers and as the tooltip.
 */
export const AdminViewIndicator = () => {
    const { t } = useTranslation();
    const { on } = useAdminView();
    const Icon = on ? ShieldCheck : LockKeyhole;
    return (
        <span
            role="status"
            data-testid="admin-view-indicator"
            data-admin-view={on ? 'on' : 'off'}
            className="admin-view-indicator"
            title={t(on ? 'adminView.indicator.onDetail' : 'adminView.indicator.offDetail')}
        >
            <Icon aria-hidden="true" className="h-4 w-4 shrink-0" />
            <span className="admin-view-indicator-text">{t(on ? 'adminView.indicator.on' : 'adminView.indicator.off')}</span>
        </span>
    );
};
