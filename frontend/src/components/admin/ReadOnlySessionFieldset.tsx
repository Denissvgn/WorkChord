import { useId } from 'react';
import type { ReactNode } from 'react';
import { useTranslation } from 'react-i18next';
import { useAgentAdminSession } from '../../hooks/useAdminView';

/**
 * Wraps the controls that commit a change (a drawer's or dialog's footer). In an agent's read-only
 * admin session every control inside is disabled and described by a visible line saying why; in any
 * other session it adds nothing. The server refuses the change either way.
 */
export const ReadOnlySessionFieldset = ({ children }: { children: ReactNode }) => {
    const { t } = useTranslation();
    const id = useId();
    const agentReadOnly = useAgentAdminSession() !== null;
    if (!agentReadOnly) return <>{children}</>;
    return (
        <fieldset disabled aria-describedby={id} data-testid="read-only-session-fieldset" className="m-0 min-w-0 space-y-2 border-0 p-0">
            <p id={id} className="text-xs text-content-secondary">{t('adminView.agentSession.writeRefused')}</p>
            {children}
        </fieldset>
    );
};
