import type { FormEvent } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Checkbox } from '../common/Checkbox';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import type { AuditedChange, AuditedOperation, AuditedScope } from './auditedChange';
import { useAgentReasonRefusal } from '../../hooks/useAgentReasonRefusal';

const TITLE_KEYS: Record<AuditedScope, Record<AuditedOperation, string>> = {
    catalog: {
        create: 'modelAdministration.auditCatalogCreateTitle',
        edit: 'modelAdministration.auditCatalogEditTitle',
        disable: 'modelAdministration.auditCatalogDisableTitle',
        enable: 'modelAdministration.auditCatalogEnableTitle',
    },
    binding: {
        create: 'modelAdministration.auditBindingCreateTitle',
        edit: 'modelAdministration.auditBindingEditTitle',
        disable: 'modelAdministration.auditBindingDisableTitle',
        enable: 'modelAdministration.auditBindingEnableTitle',
    },
};

const COMMIT_KEYS: Record<AuditedScope, Record<AuditedOperation, string>> = {
    catalog: {
        create: 'modelAdministration.auditCatalogCreateCommit',
        edit: 'modelAdministration.auditCatalogEditCommit',
        disable: 'modelAdministration.auditCatalogDisableCommit',
        enable: 'modelAdministration.auditCatalogEnableCommit',
    },
    binding: {
        create: 'modelAdministration.auditBindingCreateCommit',
        edit: 'modelAdministration.auditBindingEditCommit',
        disable: 'modelAdministration.auditBindingDisableCommit',
        enable: 'modelAdministration.auditBindingEnableCommit',
    },
};

/**
 * The confirmation for an audited model catalog or binding change. It names the operation and its target
 * before the rationale is asked for, labels the commit button with that operation, and offers live-assignment
 * reconciliation only when the change touches live assignments the request can reconcile.
 */
export const AuditedChangeDialog = ({
    change, rationale, onRationaleChange, reconcile, onReconcileChange, busy, onCancel, onConfirm,
}: {
    change: AuditedChange | null;
    rationale: string;
    onRationaleChange: (value: string) => void;
    reconcile: boolean;
    onReconcileChange: (value: boolean) => void;
    busy: boolean;
    onCancel: () => void;
    onConfirm: () => void;
}) => {
    const { t } = useTranslation();
    const refusal = useAgentReasonRefusal(rationale);
    const ready = rationale.trim().length > 0 && !refusal;
    const submit = (event: FormEvent) => {
        event.preventDefault();
        if (ready && !busy) onConfirm();
    };
    const live = change?.liveAssignments ?? null;
    return (
        <Modal
            open={change !== null}
            title={change ? t(TITLE_KEYS[change.scope][change.operation]) : ''}
            onClose={onCancel}
            closeLabel={t('actions.close')}
        >
            {change && (
                <form className="space-y-3" onSubmit={submit}>
                    <dl className="space-y-2 rounded-md border border-border p-3 text-sm" aria-label={t('modelAdministration.auditTarget')}>
                        {change.actorLabel !== undefined && (
                            <div>
                                <dt className="text-xs text-content-secondary">{t('modelAdministration.actor')}</dt>
                                <dd className="wrap-break-word font-medium text-content-primary">{change.actorLabel}</dd>
                            </div>
                        )}
                        <div>
                            <dt className="text-xs text-content-secondary">{t('modelAdministration.auditModel')}</dt>
                            <dd className="wrap-break-word font-medium text-content-primary">{change.modelName || change.modelKey}</dd>
                            {change.modelKey && change.modelName && (
                                <dd className="wrap-break-word text-xs text-content-secondary">{t('modelAdministration.auditModelKey', { key: change.modelKey })}</dd>
                            )}
                        </div>
                    </dl>
                    {live !== null && (
                        live > 0 ? (
                            <div className="space-y-2 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-3 text-sm text-feedback-warning-foreground">
                                <p>{t(change.scope === 'catalog' ? 'modelAdministration.auditCatalogLiveImpact' : 'modelAdministration.auditBindingLiveImpact', { count: live })}</p>
                                <Checkbox
                                    checked={reconcile}
                                    onChange={onReconcileChange}
                                    label={t('modelAdministration.reconcileLiveAssignments')}
                                    disabled={busy}
                                />
                            </div>
                        ) : (
                            <p className="text-sm text-content-secondary">{t(change.scope === 'catalog' ? 'modelAdministration.auditCatalogNoLiveImpact' : 'modelAdministration.auditBindingNoLiveImpact')}</p>
                        )
                    )}
                    <Input
                        label={t('modelAdministration.auditRationale')}
                        value={rationale}
                        onChange={event => onRationaleChange(event.target.value)}
                        placeholder={t('modelAdministration.auditRationalePlaceholder')}
                        disabled={busy}
                        required
                        error={refusal}
                    />
                    <div className="flex justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={onCancel}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={!ready || busy}>{t(COMMIT_KEYS[change.scope][change.operation])}</Button>
                    </div>
                </form>
            )}
        </Modal>
    );
};
