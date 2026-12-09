import { Eye } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useIdentity } from '../../features/identity/identityContext';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { formatDateTime } from '../../utils/formatDate';

/**
 * Stands at the top of every page while an agent's read-only admin session is the credential of
 * this tab: it names the agent, says nothing can be changed, and when the session ends (it is not
 * renewed). A polite status region, so the state is announced once when the page opens. Renders
 * nothing in any other session.
 */
export const AgentAdminSessionBanner = () => {
    const { t, i18n } = useTranslation();
    const session = useAgentAdminSession();
    const name = useIdentity()?.identity?.principal?.display_name ?? '';
    if (!session) return null;
    return (
        <div
            role="status"
            data-testid="agent-admin-session-banner"
            className="flex shrink-0 flex-wrap items-center gap-x-3 gap-y-1 border-b border-feedback-info-border bg-feedback-info-muted px-4 py-3 text-sm text-feedback-info-foreground"
        >
            <Eye aria-hidden="true" className="h-4 w-4 shrink-0" />
            <strong>{t('adminView.agentSession.title')}</strong>
            <span>{t('adminView.agentSession.body', { name })}</span>
            <span>{t('adminView.agentSession.expiry', { time: formatDateTime(session.expires_at, i18n.language) })}</span>
        </div>
    );
};
