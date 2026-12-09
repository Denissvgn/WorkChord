import { useEffect, useId, useRef, useState } from 'react';
import { Eye, LockKeyhole, ShieldCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAdminView } from '../../hooks/useAdminView';
import { Button } from '../common/Button';

/**
 * Says in the page chrome whether the admin view is on. The state is always in text for assistive
 * technology, in a polite live region, so a change (unlocking, locking in another tab) is announced.
 * Up to 1600 px only the icon remains visible; the text stays for screen readers and as the tooltip.
 * The indicator is a control: keyboard focus and a tap show the state and what it means in a small
 * panel below it, without hover; Escape, a second tap or moving away closes it.
 * An agent's read-only admin session has its own state: it reads admin screens and changes nothing.
 */
export const AdminViewIndicator = () => {
    const { t } = useTranslation();
    const { on, agentReadOnly } = useAdminView();
    const [shown, setShown] = useState(false);
    const pointerDown = useRef(false);
    const wrapper = useRef<HTMLSpanElement>(null);
    const panelId = useId();
    const state = agentReadOnly ? 'read-only-agent' : on ? 'on' : 'off';
    const Icon = agentReadOnly ? Eye : on ? ShieldCheck : LockKeyhole;
    const text = agentReadOnly ? 'adminView.agentSession.indicator' : on ? 'adminView.indicator.on' : 'adminView.indicator.off';
    const detail = agentReadOnly ? 'adminView.agentSession.indicatorDetail' : on ? 'adminView.indicator.onDetail' : 'adminView.indicator.offDetail';

    useEffect(() => {
        if (!shown) return undefined;
        const onKeyDown = (event: KeyboardEvent) => { if (event.key === 'Escape') setShown(false); };
        const onPointerDown = (event: PointerEvent) => {
            if (!wrapper.current?.contains(event.target as Node)) setShown(false);
        };
        document.addEventListener('keydown', onKeyDown);
        document.addEventListener('pointerdown', onPointerDown);
        return () => {
            document.removeEventListener('keydown', onKeyDown);
            document.removeEventListener('pointerdown', onPointerDown);
        };
    }, [shown]);

    return (
        <span
            ref={wrapper}
            role="status"
            data-testid="admin-view-indicator"
            data-admin-view={state}
            className="admin-view-indicator-wrap"
            title={t(detail)}
        >
            <Button
                variant="plain"
                className="admin-view-indicator"
                aria-expanded={shown}
                aria-controls={panelId}
                // A pointer focuses the control just before its click: only the click decides then.
                onPointerDown={() => { pointerDown.current = true; }}
                onFocus={() => { if (!pointerDown.current) setShown(true); }}
                onBlur={() => { pointerDown.current = false; setShown(false); }}
                onClick={() => { pointerDown.current = false; setShown(value => !value); }}
            >
                <Icon aria-hidden="true" className="h-4 w-4 shrink-0" />
                <span className="admin-view-indicator-text">{t(text)}</span>
            </Button>
            {/* The panel sits in the live region, so opening it announces the detail; the state is already the
                control's own words there, so the panel's copy of it is shown, not spoken again. */}
            <span id={panelId} className="admin-view-indicator-panel" hidden={!shown}>
                <strong aria-hidden="true">{t(text)}</strong>
                <span>{t(detail)}</span>
            </span>
        </span>
    );
};
