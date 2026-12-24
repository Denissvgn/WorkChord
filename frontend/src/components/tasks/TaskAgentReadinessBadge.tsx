import i18n from '../../i18n/i18n';
import { useState, useRef, useEffect, useCallback, useId } from 'react';
import { createPortal } from 'react-dom';
import { useLocation } from 'react-router-dom';
import { AlertTriangle, Bot, CheckCircle2, XCircle } from 'lucide-react';
import clsx from 'clsx';
import type { TaskAgentReadiness } from '../../types/task';
import { DELIVERY_STATE_LABEL_KEY } from '../../features/deliveryState';
import type { DeliveryState } from '../../features/deliveryState';

import { Button } from '../../components/common/Button';
const t = i18n.t.bind(i18n);

interface TaskAgentReadinessBadgeProps {
    readiness: TaskAgentReadiness;
    mode?: 'compact' | 'panel';
    /** Where the task's work stands, from `deliveryStateOf`; a stage past planning is named by it. */
    delivery?: DeliveryState | null;
}

export const TaskAgentReadinessBadge = ({ readiness, mode = 'compact', delivery }: TaskAgentReadinessBadgeProps) => {
    const [isOpen, setIsOpen] = useState(false);
    const triggerRef = useRef<HTMLButtonElement>(null);
    const panelRef = useRef<HTMLDivElement>(null);
    const panelId = useId();
    const [panelPosition, setPanelPosition] = useState({ left: 0, top: 0 });

    const location = useLocation();

    useEffect(() => {
        // eslint-disable-next-line react-hooks/set-state-in-effect
        setIsOpen(false);
    }, [location]);

    const updatePosition = useCallback(() => {
        const trigger = triggerRef.current;
        if (!trigger) return;
        const rect = trigger.getBoundingClientRect();
        const menuWidth = 320; // w-80 is 320px
        const viewportMargin = 8;
        const preferredLeft = rect.left;
        const maxLeft = Math.max(viewportMargin, window.innerWidth - menuWidth - viewportMargin);
        const left = Math.min(Math.max(viewportMargin, preferredLeft), maxLeft);

        let top = rect.bottom + viewportMargin;
        const approxHeight = 250;
        if (top + approxHeight > window.innerHeight && rect.top - approxHeight > viewportMargin) {
            top = rect.top - approxHeight - viewportMargin;
        }
        setPanelPosition({ left, top });
    }, []);

    useEffect(() => {
        if (isOpen) {
            updatePosition();
        }
    }, [isOpen, updatePosition]);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            const target = event.target as Node;
            if (triggerRef.current?.contains(target) || panelRef.current?.contains(target)) {
                return;
            }
            setIsOpen(false);
        };

        const handleKeyDown = (event: KeyboardEvent) => {
            if (event.key === 'Escape') {
                setIsOpen(false);
                triggerRef.current?.focus();
            }
        };

        if (isOpen) {
            document.addEventListener('mousedown', handleClickOutside);
            document.addEventListener('keydown', handleKeyDown);
            window.addEventListener('resize', updatePosition);
            window.addEventListener('scroll', updatePosition, true);
        }
        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
            document.removeEventListener('keydown', handleKeyDown);
            window.removeEventListener('resize', updatePosition);
            window.removeEventListener('scroll', updatePosition, true);
        };
    }, [isOpen, updatePosition]);

    // Work past planning names its stage in a neutral chip instead of a start verdict.
    const stage = readiness.stage && readiness.stage !== 'planned' && readiness.stage !== 'postponed'
        && readiness.blockers.length === 0 && !readiness.is_ready ? readiness.stage : null;
    const badgeClassName = stage
        ? 'border-border bg-surface-muted text-content-secondary hover:bg-surface-hover'
        : readiness.is_ready
        ? 'border-feedback-success-border bg-feedback-success-muted text-feedback-success-foreground hover:bg-feedback-success-muted-hover'
        : 'border-feedback-warning-border bg-feedback-warning-muted text-feedback-warning-foreground hover:bg-feedback-warning-muted-hover';
    const Icon = stage ? Bot : readiness.is_ready ? CheckCircle2 : AlertTriangle;
    const label = stage
        ? delivery ? t(DELIVERY_STATE_LABEL_KEY[delivery]) : t(`surfaces.taskReadiness.stage.${stage}`)
        : t(readiness.is_ready ? 'surfaces.taskReadiness.ready' : 'surfaces.taskReadiness.notReady');

    const details = (
        <div className="space-y-2 text-xs">
            <p className="text-left text-content-secondary">
                {t('surfaces.taskReadiness.explanation')}
            </p>
            {/* The server words the wait for a merge from its held flag, which can outlive the pass. */}
            {stage && stage !== 'in_review' && (stage !== 'waiting_on_merge' || delivery === undefined || delivery === 'acceptedAwaitingMerge') && readiness.stage_reason && (
                <p className="text-left text-content-primary">{readiness.stage_reason}</p>
            )}
            {readiness.blockers.length > 0 && (
                <div>
                    <p className="font-semibold text-feedback-warning-foreground">{t('surfaces.taskReadiness.blockers')}</p>
                    <ul className="mt-1 space-y-1 text-feedback-warning-foreground">
                        {readiness.blockers.map((blocker, index) => (
                            <li key={`${index}-${blocker}`} className="flex gap-1.5">
                                <span aria-hidden="true">-</span>
                                <span className="text-left">{blocker}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}
            {readiness.warnings.length > 0 && (
                <div>
                    <p className="font-semibold text-content-primary">{t('surfaces.taskReadiness.warnings')}</p>
                    <ul className="mt-1 space-y-1 text-content-secondary">
                        {readiness.warnings.map((warning, index) => (
                            <li key={`${index}-${warning}`} className="flex gap-1.5">
                                <span aria-hidden="true">-</span>
                                <span className="text-left">{warning}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}
            <div className="grid gap-1 pt-1 border-t border-border-subtle">
                {readiness.criteria.filter(criterion => !(stage && criterion.key === 'status')).map(criterion => (
                    <div key={criterion.key} className="flex items-start gap-2">
                        {criterion.passed ? (
                            <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-feedback-success" />
                        ) : (
                            <XCircle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-feedback-warning" />
                        )}
                        <div className="min-w-0">
                            <p className="font-medium text-content-primary text-left truncate">{criterion.label}</p>
                            <p className="text-content-secondary text-left text-wc-micro leading-snug">{criterion.reason}</p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );

    if (mode === 'panel') {
        return (
            <section className={clsx('rounded-md border p-3', badgeClassName)}>
                <div className="mb-2 flex items-center gap-2 text-sm font-semibold">
                    <Bot className="h-4 w-4" />
                    <span>{label}</span>
                </div>
                {details}
            </section>
        );
    }

    return (
        <>
            <Button data-page-chrome-control="button"
                ref={triggerRef}
                type="button"
                onClick={(e) => {
                    e.stopPropagation();
                    e.preventDefault();
                    setIsOpen(!isOpen);
                }}
                aria-expanded={isOpen}
                aria-controls={isOpen ? panelId : undefined}
                className={clsx('flex items-center rounded-full border px-2 py-0.5 text-xs font-medium focus:outline-hidden focus:ring-2 focus:ring-focus focus:ring-offset-1', badgeClassName)}
             variant="plain">
                <Icon className="mr-1 h-3 w-3" />
                {label}
            </Button>
            {isOpen && typeof document !== 'undefined' && createPortal(
                <div
                    id={panelId}
                    ref={panelRef}
                    role="region"
                    aria-label={t('surfaces.taskReadiness.detailsLabel', { status: label })}
                    aria-live="polite"
                    className="fixed w-80 rounded-md border border-border bg-surface-card p-3 shadow-lg z-100 animate-in fade-in slide-in-from-top-1 text-left"
                    style={{ left: panelPosition.left, top: panelPosition.top }}
                >
                    {details}
                </div>,
                document.body
            )}
        </>
    );
};
