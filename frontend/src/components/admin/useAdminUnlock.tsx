import { useCallback, useContext, useId, useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { ToastContext } from '../feedback/toast';
import { AdminAccessPanel } from '../settings/AdminAccessPanel';
import { useAgentAdminSession } from '../../hooks/useAdminView';

interface AdminUnlockOptions {
    /** Id of the element that takes focus once the view is on, because the opener goes away with the lock. */
    returnFocusTo?: string;
    /** Open when first shown, for a gate whose whole purpose is the unlock. */
    defaultOpen?: boolean;
    headingLevel?: 2 | 3;
    saveVariant?: 'primary' | 'secondary';
    /** Leave the panel open after the view turns on, for a page that shows its own confirmation there. */
    keepOpenAfterUnlock?: boolean;
}

/**
 * The one entry point for turning the admin view on. Every locked surface and header control
 * opens the unlock in place through this hook, so the person stays on the same page, tab, drawer
 * or step. The method (today the admin key panel) is chosen here and nowhere else.
 */
export const useAdminUnlock = ({ returnFocusTo, defaultOpen = false, headingLevel = 3, saveVariant, keepOpenAfterUnlock = false }: AdminUnlockOptions = {}) => {
    const { t } = useTranslation();
    const toast = useContext(ToastContext);
    const panelId = `${useId()}-admin-unlock`;
    const [open, setOpen] = useState(defaultOpen);
    // A successful unlock removes the surface that held focus, so the result is announced and focus moves on.
    const accepted = () => {
        if (keepOpenAfterUnlock) return;
        setOpen(false);
        toast?.success(t('adminView.unlocked'));
        if (returnFocusTo) document.getElementById(returnFocusTo)?.focus();
    };
    const toggle = useCallback(() => setOpen(value => !value), []);
    const close = useCallback(() => setOpen(false), []);
    // An agent's read-only admin session never unlocks: every unlock control is disabled and says why.
    const agentReadOnly = useAgentAdminSession() !== null;
    const unavailable = agentReadOnly ? t('adminView.agentSession.unlockUnavailable') : undefined;
    // Stable while the open state holds, so a header that holds the button does not rebuild on every render.
    const controls = useMemo(() => (agentReadOnly
        ? { 'aria-expanded': false, 'aria-controls': undefined, onClick: undefined, disabled: true, title: unavailable }
        : { 'aria-expanded': open, 'aria-controls': panelId, onClick: toggle }), [agentReadOnly, unavailable, open, panelId, toggle]);
    return {
        open: open && !agentReadOnly,
        close,
        controls,
        panel: open && !agentReadOnly
            ? <div id={panelId}><AdminAccessPanel headingLevel={headingLevel} saveVariant={saveVariant} onAccepted={accepted} /></div>
            : null,
    };
};

export type AdminUnlockState = ReturnType<typeof useAdminUnlock>;
