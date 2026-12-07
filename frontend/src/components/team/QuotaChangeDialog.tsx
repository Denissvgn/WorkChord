import { useState, type FormEvent } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';

export interface QuotaChange {
    /** What is changed, e.g. "Monthly total" or an agent's name. */
    subject: string;
    /** The amount now, already formatted; null when none is set. */
    from: string | null;
    /** The amount after the change, already formatted. */
    to: string;
    /** Raising a limit needs a reason; lowering one may state one. */
    raises: boolean;
    /** Sensitive changes are confirmed again with the person's identity when the server asks. */
    sensitive: boolean;
}

/**
 * The confirmation for a cost limit change. It names the old and new amounts, asks for the reason a raise
 * needs, and says an identity confirmation may follow; the confirmation itself is the shared prompt of the API client.
 */
export const QuotaChangeDialog = ({
    change, busy, onCancel, onConfirm,
}: {
    change: QuotaChange | null;
    busy: boolean;
    onCancel: () => void;
    onConfirm: (reason: string) => void;
}) => {
    const { t } = useTranslation();
    const [reason, setReason] = useState('');
    const ready = !change?.raises || reason.trim().length > 0;
    const submit = (event: FormEvent) => {
        event.preventDefault();
        if (ready && !busy) onConfirm(reason.trim());
    };
    const close = () => { setReason(''); onCancel(); };
    return (
        <Modal open={change !== null} title={t('quotaAdmin.change.title')} onClose={close} closeLabel={t('actions.close')}>
            {change && (
                <form className="space-y-3" onSubmit={submit}>
                    <p className="text-sm text-content-primary" data-testid="quota-change-summary">
                        {change.from === null
                            ? t('quotaAdmin.change.summarySet', { subject: change.subject, to: change.to })
                            : t(change.raises ? 'quotaAdmin.change.summaryRaise' : 'quotaAdmin.change.summaryLower', {
                                subject: change.subject, from: change.from, to: change.to,
                            })}
                    </p>
                    {change.sensitive && <p className="text-sm text-content-secondary">{t('quotaAdmin.change.elevation')}</p>}
                    <Input
                        label={t(change.raises ? 'quotaAdmin.change.reasonRequired' : 'quotaAdmin.change.reason')}
                        value={reason}
                        onChange={event => setReason(event.target.value)}
                        disabled={busy}
                        required={change.raises}
                    />
                    <div className="flex flex-wrap justify-end gap-2">
                        <Button type="button" variant="ghost" onClick={close}>{t('actions.cancel')}</Button>
                        <Button type="submit" disabled={!ready || busy}>{t('quotaAdmin.change.confirm')}</Button>
                    </div>
                </form>
            )}
        </Modal>
    );
};
