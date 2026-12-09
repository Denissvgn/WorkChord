import { useEffect, useId, useRef, useState } from 'react';
import type { KeyboardEvent as ReactKeyboardEvent, ReactNode } from 'react';
import clsx from 'clsx';
import { MoreHorizontal } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import type { ButtonSize, ButtonVariant } from '../common/buttonStyles';

export type OverflowMenuItem = {
    label: ReactNode;
    icon?: ReactNode;
    onSelect: () => void;
    tone?: 'default' | 'danger';
    disabled?: boolean;
    /** Why the action is unavailable, such as a read-only session: it disables the item and becomes its tooltip and description. */
    disabledReason?: string | null;
};

const isUnavailable = (item: OverflowMenuItem) => Boolean(item.disabled || item.disabledReason);

export const OverflowMenu = ({
    items,
    label,
    className,
    alwaysMenu = false,
    align = 'end',
    trigger,
    triggerClassName,
    triggerVariant = 'outline',
    triggerSize = 'md',
    triggerIconOnly = true,
}: {
    items: OverflowMenuItem[];
    label?: string;
    className?: string;
    /** Keep the menu button even for one item, so a page header never gains a visible extra action. */
    alwaysMenu?: boolean;
    /** Which edge of the button the menu lines up with. */
    align?: 'start' | 'end';
    /** Replaces the three-dot icon, such as a status icon that opens its moves. */
    trigger?: ReactNode;
    triggerClassName?: string;
    triggerVariant?: ButtonVariant;
    triggerSize?: ButtonSize;
    triggerIconOnly?: boolean;
}) => {
    const { t } = useTranslation();
    const [open, setOpen] = useState(false);
    const triggerRef = useRef<HTMLButtonElement>(null);
    const menuItemRefs = useRef<Array<HTMLButtonElement | null>>([]);
    const menuId = useId();
    const accessibleLabel = label ?? t('actions.moreActions');

    const closeMenu = (restoreFocus = true) => {
        setOpen(false);
        if (restoreFocus) {
            triggerRef.current?.focus();
        }
    };

    useEffect(() => {
        if (!open) return;
        const handleKeyDown = (event: globalThis.KeyboardEvent) => {
            if (event.key === 'Escape') {
                event.preventDefault();
                setOpen(false);
                triggerRef.current?.focus();
            }
        };
        window.addEventListener('keydown', handleKeyDown);
        menuItemRefs.current.find(Boolean)?.focus();
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [open]);

    const handleMenuItemKeyDown = (event: ReactKeyboardEvent<HTMLButtonElement>, index: number) => {
        const navigableIndexes = items.map((_, itemIndex) => itemIndex);
        const currentPosition = navigableIndexes.indexOf(index);
        if (currentPosition < 0) return;

        let nextIndex: number;
        if (event.key === 'ArrowDown') {
            nextIndex = navigableIndexes[(currentPosition + 1) % navigableIndexes.length];
        } else if (event.key === 'ArrowUp') {
            nextIndex = navigableIndexes[
                (currentPosition - 1 + navigableIndexes.length) % navigableIndexes.length
            ];
        } else if (event.key === 'Home') {
            nextIndex = navigableIndexes[0];
        } else if (event.key === 'End') {
            nextIndex = navigableIndexes[navigableIndexes.length - 1];
        } else if (event.key === 'Tab') {
            closeMenu(false);
            return;
        } else {
            return;
        }

        event.preventDefault();
        menuItemRefs.current[nextIndex]?.focus();
    };

    // One action needs no menu: show it as a labelled button.
    if (items.length === 1 && !alwaysMenu) {
        const [only] = items;
        const unavailable = isUnavailable(only);
        return (
            <div className={clsx('relative', className)}>
                {/* An unavailable action stays focusable so its label, which says why, can be read. */}
                <button data-page-chrome-control="button" type="button" className={clsx('btn', only.tone === 'danger' && 'text-feedback-danger-foreground', unavailable && 'cursor-not-allowed opacity-70')}
                    aria-disabled={unavailable || undefined} title={only.disabledReason ?? undefined}
                    aria-describedby={only.disabledReason ? `${menuId}-reason-0` : undefined}
                    onClick={() => { if (!unavailable) only.onSelect(); }}>
                    {only.icon}{only.label}
                </button>
                {only.disabledReason && <span id={`${menuId}-reason-0`} className="sr-only">{only.disabledReason}</span>}
            </div>
        );
    }

    return (
        <div className={clsx('relative', className)}>
            <Button
                ref={triggerRef}
                type="button"
                onClick={() => open ? closeMenu() : setOpen(true)}
                aria-label={accessibleLabel} title={accessibleLabel}
                aria-haspopup="menu"
                aria-expanded={open}
                aria-controls={open ? menuId : undefined}
                variant={triggerVariant}
                size={triggerSize}
                iconOnly={triggerIconOnly}
                className={triggerClassName}
            >
                {trigger ?? <MoreHorizontal className="h-4 w-4" />}
            </Button>
            {open && (
                <>
                    <div style={{ position: 'fixed', inset: 0, zIndex: 10 }} onClick={() => closeMenu()} aria-hidden />
                    <div
                        id={menuId}
                        role="menu"
                        style={{
                            position: 'absolute', ...(align === 'start' ? { left: 0 } : { right: 0 }), top: '100%', zIndex: 20, marginTop: 4, width: 208,
                            overflow: 'hidden', borderRadius: 'var(--r-md)', border: '1px solid var(--border-2)',
                            background: 'var(--panel)', padding: 4, boxShadow: 'var(--sh-pop)',
                        }}
                    >
                        {items.map((item, index) => (
                            <button
                                data-page-chrome-control="button"
                                key={index}
                                ref={node => { menuItemRefs.current[index] = node; }}
                                role="menuitem"
                                type="button"
                                aria-disabled={isUnavailable(item) || undefined}
                                title={item.disabledReason ?? undefined}
                                aria-describedby={item.disabledReason ? `${menuId}-reason-${index}` : undefined}
                                className="ofm-item"
                                style={item.tone === 'danger' ? { color: 'var(--blocked)' } : undefined}
                                onClick={() => {
                                    if (isUnavailable(item)) return;
                                    closeMenu();
                                    item.onSelect();
                                }}
                                onKeyDown={event => handleMenuItemKeyDown(event, index)}
                            >
                                {item.icon}
                                <span>{item.label}</span>
                            </button>
                        ))}
                    </div>
                    {/* Outside the menu, so a reason is each item's description and never part of its name. */}
                    {items.map((item, index) => item.disabledReason
                        ? <span key={index} id={`${menuId}-reason-${index}`} className="sr-only">{item.disabledReason}</span>
                        : null)}
                </>
            )}
        </div>
    );
};
