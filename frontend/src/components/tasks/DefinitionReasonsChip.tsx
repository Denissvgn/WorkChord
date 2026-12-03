import { useEffect, useId, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import clsx from 'clsx';
import { Button } from '../common/Button';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { OVERVIEW_TASK_PARAM } from '../../features/overview/overviewTaskThread';
import { TASK_FIELD_PARAM } from './taskStateChip';
import type { DefinitionField, DefinitionReason } from './taskStateChip';

const FIX_KEY: Record<DefinitionField, string> = {
    labels: 'taskList.definitionFix.labels',
    brief: 'taskList.definitionFix.brief',
    effort: 'taskList.definitionFix.effort',
};

/**
 * The Needs definition chip. It opens a short list of what the task's own readiness says is missing,
 * each with a link that opens the task editor at the field that fixes it.
 */
export const DefinitionReasonsChip = ({ taskId, reasons, className }: { taskId: number; reasons: DefinitionReason[]; className?: string }) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    const [open, setOpen] = useState(false);
    const panelId = useId();
    const rootRef = useRef<HTMLSpanElement>(null);
    const triggerRef = useRef<HTMLButtonElement>(null);

    useEffect(() => {
        if (!open) return undefined;
        const onPointer = (event: MouseEvent) => {
            if (!rootRef.current?.contains(event.target as Node)) setOpen(false);
        };
        const onKey = (event: KeyboardEvent) => {
            if (event.key !== 'Escape') return;
            setOpen(false);
            triggerRef.current?.focus();
        };
        const onFocusIn = (event: FocusEvent) => {
            if (!rootRef.current?.contains(event.target as Node)) setOpen(false);
        };
        document.addEventListener('mousedown', onPointer);
        document.addEventListener('focusin', onFocusIn);
        document.addEventListener('keydown', onKey);
        return () => {
            document.removeEventListener('mousedown', onPointer);
            document.removeEventListener('focusin', onFocusIn);
            document.removeEventListener('keydown', onKey);
        };
    }, [open]);

    const editorHref = (field: DefinitionField | null) => scopeLink(
        `/tasks?${OVERVIEW_TASK_PARAM}=${taskId}${field ? `&${TASK_FIELD_PARAM}=${field}` : ''}`,
    );

    return (
        <span ref={rootRef} className={clsx('relative shrink-0', className)}>
            <Button
                ref={triggerRef}
                type="button"
                variant="plain"
                data-page-chrome-control="button"
                aria-expanded={open}
                aria-controls={open ? panelId : undefined}
                onClick={event => { event.stopPropagation(); setOpen(value => !value); }}
                className="whitespace-nowrap rounded-full bg-feedback-warning-muted px-2 py-0.5 text-xs text-feedback-warning-foreground focus:outline-hidden focus:ring-2 focus:ring-focus"
            >
                {t('taskList.needsDefinition')}
            </Button>
            {open && (
                <>
                {/* The panel sits inside a clickable row; a click or key in it must not open the task. */}
                {/* eslint-disable-next-line jsx-a11y/no-noninteractive-element-interactions, jsx-a11y/click-events-have-key-events */}
                <div
                    id={panelId}
                    role="region"
                    aria-label={t('taskList.definitionReasons')}
                    onClick={event => event.stopPropagation()}
                    className="absolute right-0 top-full z-50 mt-1 w-72 max-w-[80vw] space-y-2 rounded-md border border-border bg-surface-card p-3 text-left text-xs shadow-lg"
                >
                    <p className="font-semibold text-content-primary">{t('taskList.definitionReasons')}</p>
                    <ul className="space-y-2">
                        {reasons.map(item => (
                            <li key={item.key} className="space-y-0.5">
                                <p className="text-content-secondary">{item.reason}</p>
                                {item.field && (
                                    <Link className="text-action underline" onClick={() => setOpen(false)} to={editorHref(item.field)}>
                                        {t(FIX_KEY[item.field])}
                                    </Link>
                                )}
                            </li>
                        ))}
                    </ul>
                    <Link className="block text-action underline" onClick={() => setOpen(false)} to={editorHref(null)}>{t('taskList.definitionFix.open')}</Link>
                </div>
                </>
            )}
        </span>
    );
};
