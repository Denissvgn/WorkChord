import { useId, useRef } from 'react';
import type { ReactNode } from 'react';
import { AlertTriangle } from 'lucide-react';
import clsx from 'clsx';
import { Button } from './Button';
import { Modal } from './Modal';
import { useTranslation } from 'react-i18next';
import { useAgentAdminSession } from '../../hooks/useAdminView';

export type ConfirmDialogTone = 'danger' | 'warning' | 'neutral';

export interface ConfirmDialogProps {
    open: boolean;
    title: ReactNode;
    description: ReactNode;
    confirmLabel: string;
    cancelLabel: string;
    closeLabel: string;
    onConfirm: () => void;
    onCancel: () => void;
    tone?: ConfirmDialogTone;
    pending?: boolean;
    /** Keeps the confirm action unavailable until the caller's own check passes. */
    confirmDisabled?: boolean;
}

const toneTitleClassName: Record<ConfirmDialogTone, string> = {
    danger: 'text-feedback-danger-foreground',
    warning: 'text-feedback-warning-foreground',
    neutral: 'text-content-primary',
};

/**
 * A deliberately small destructive-action contract layered on the shared
 * accessible Modal. All human-readable copy is supplied by the caller, except
 * the shared line that explains a read-only agent session's disabled confirm.
 */
export const ConfirmDialog = ({
    open,
    title,
    description,
    confirmLabel,
    cancelLabel,
    closeLabel,
    onConfirm,
    onCancel,
    tone = 'danger',
    pending = false,
    confirmDisabled = false,
}: ConfirmDialogProps) => {
    const cancelButtonRef = useRef<HTMLButtonElement>(null);
    const { t } = useTranslation();
    // An agent's read-only admin session can look at the confirmation but not confirm it.
    const agentReadOnly = useAgentAdminSession() !== null;
    const refusedId = useId();

    return (
        <Modal
            open={open}
            title={(
                <span className={clsx('flex items-center gap-2', toneTitleClassName[tone])}>
                    {tone !== 'neutral' && <AlertTriangle aria-hidden="true" className="h-5 w-5 shrink-0" />}
                    <span>{title}</span>
                </span>
            )}
            description={description}
            footer={(
                <div className="flex flex-wrap items-center justify-end gap-3">
                    {agentReadOnly && <p id={refusedId} className="mr-auto text-xs text-content-secondary">{t('adminView.agentSession.writeRefused')}</p>}
                    <Button
                        ref={cancelButtonRef}
                        type="button"
                        variant="secondary"
                        disabled={pending}
                        onClick={onCancel}
                    >
                        {cancelLabel}
                    </Button>
                    <Button
                        type="button"
                        variant={tone === 'neutral' ? 'primary' : tone}
                        className={tone === 'warning'
                            ? 'border-feedback-warning bg-feedback-warning text-feedback-warning-emphasis hover:bg-feedback-warning/90'
                            : undefined}
                        isLoading={pending}
                        disabled={confirmDisabled || agentReadOnly}
                        aria-describedby={agentReadOnly ? refusedId : undefined}
                        onClick={onConfirm}
                    >
                        {confirmLabel}
                    </Button>
                </div>
            )}
            onClose={onCancel}
            closeLabel={closeLabel}
            closeDisabled={pending}
            footerCommits={false}
            initialFocusRef={pending ? undefined : cancelButtonRef}
            className="max-w-lg"
        />
    );
};
