import { useId, useState } from 'react';
import { Eye } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useIdentity } from '../../features/identity/identityContext';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { formatDateTime } from '../../utils/formatDate';
import { Button } from '../common/Button';

/**
 * Stands at the top of every page while an agent's read-only admin session is the credential of
 * this tab: it names the agent, says nothing can be changed, and when the session ends (it is not
 * renewed). A polite status region, so the state is announced once when the page opens. Renders
 * nothing in any other session. On a narrow screen it keeps only its title on screen, with a
 * Details control for the rest, so the page below keeps its room; screen readers get it all.
 */
export const AgentAdminSessionBanner = () => {
    const { t, i18n } = useTranslation();
    const session = useAgentAdminSession();
    const name = useIdentity()?.identity?.principal?.display_name ?? '';
    const [expanded, setExpanded] = useState(false);
    const detailId = useId();
    if (!session) return null;
    return (
        <div
            role="status"
            data-testid="agent-admin-session-banner"
            data-expanded={expanded ? 'true' : 'false'}
            className="agent-admin-session-banner flex shrink-0 flex-wrap items-center gap-x-3 gap-y-1 border-b border-feedback-info-border bg-feedback-info-muted px-4 py-3 text-sm text-feedback-info-foreground"
        >
            <Eye aria-hidden="true" className="h-4 w-4 shrink-0" />
            <strong>{t('adminView.agentSession.title')}</strong>
            <span id={detailId} className="agent-admin-session-banner-detail">
                <span>{t('adminView.agentSession.body', { name })}</span>
                {' '}
                <span>{t('adminView.agentSession.expiry', { time: formatDateTime(session.expires_at, i18n.language) })}</span>
            </span>
            <Button
                variant="plain"
                className="agent-admin-session-banner-toggle font-medium underline"
                aria-expanded={expanded}
                aria-controls={detailId}
                onClick={() => setExpanded(value => !value)}
            >
                {/* One fixed label: aria-expanded says whether the rest is shown, so the status region does not change its words. */}
                {t('adminView.agentSession.showDetails')}
            </Button>
        </div>
    );
};
