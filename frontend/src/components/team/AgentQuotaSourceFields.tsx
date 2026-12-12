import { useTranslation } from 'react-i18next';
import { Select } from '../common/Select';
import type { AgentQuotaSource, SupplierAccount } from '../../types/supplierQuota';

export function AgentQuotaSourceFields({ accounts, value, onChange, disabled }: {
    accounts: SupplierAccount[];
    value: AgentQuotaSource;
    onChange: (value: AgentQuotaSource) => void;
    disabled?: boolean;
}) {
    const { t } = useTranslation();
    const available = accounts.filter(account => account.state === 'active');
    return <fieldset disabled={disabled} className="space-y-2 rounded-md border border-border p-3">
        <legend className="px-1 text-sm font-semibold">{t('operatingTeams.quotaSource')}</legend>
        <Select label={t('operatingTeams.supplierAccount')} value={value.account_id ?? ''}
            onChange={event => onChange({ ...value, account_id: event.target.value ? Number(event.target.value) : null })}>
            <option value="">{t('operatingTeams.noPaidAccount')}</option>
            {value.account_id != null && !available.some(account => account.id === value.account_id) &&
                <option value={value.account_id} disabled>{t('operatingTeams.unavailableAccount', { id: value.account_id })}</option>}
            {available.map(account => <option key={account.id} value={account.id}>{account.name} · {t(`quotaAdmin.kind.${account.kind}`)} · #{account.id}</option>)}
        </Select>
        {available.length === 0 && <p className="text-sm text-content-secondary">{t('operatingTeams.noAvailableAccounts')}</p>}
        <p className="text-sm text-content-secondary">{t('operatingTeams.sharedQuota')}</p>
        <label className="flex items-start gap-2 text-sm"><input type="checkbox" className="mt-1" checked={value.free_local}
            onChange={event => onChange({ ...value, free_local: event.target.checked })} />{t('operatingTeams.approveLocal')}</label>
        <p className="text-sm text-content-secondary">{t('operatingTeams.localHelp')}</p>
    </fieldset>;
}
