import { Eye, LockKeyhole, ShieldCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAdminView } from '../../hooks/useAdminView';

/**
 * Says in the page chrome whether the admin view is on. The state is always in text for assistive
 * technology, in a polite live region, so a change (unlocking, locking in another tab) is announced.
 * Up to 1440 px only the icon remains visible; the text stays for screen readers and as the tooltip.
 * An agent's read-only admin session has its own state: it reads admin screens and changes nothing.
 */
export const AdminViewIndicator = () => {
    const { t } = useTranslation();
    const { on, agentReadOnly } = useAdminView();
    const state = agentReadOnly ? 'read-only-agent' : on ? 'on' : 'off';
    const Icon = agentReadOnly ? Eye : on ? ShieldCheck : LockKeyhole;
    const text = agentReadOnly ? 'adminView.agentSession.indicator' : on ? 'adminView.indicator.on' : 'adminView.indicator.off';
    const detail = agentReadOnly ? 'adminView.agentSession.indicatorDetail' : on ? 'adminView.indicator.onDetail' : 'adminView.indicator.offDetail';
    return (
        <span
            role="status"
            data-testid="admin-view-indicator"
            data-admin-view={state}
            className="admin-view-indicator"
            title={t(detail)}
        >
            <Icon aria-hidden="true" className="h-4 w-4 shrink-0" />
            <span className="admin-view-indicator-text">{t(text)}</span>
        </span>
    );
};
