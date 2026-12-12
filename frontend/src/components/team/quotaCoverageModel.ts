import type { AgentQuotaMode, AgentQuotaSource, SupplierAccount } from '../../types/supplierQuota';

export const agentQuotaCoverageKey = ['supplier-accounts', 'coverage'];

export const quotaModeKey = (mode: AgentQuotaMode | null) => mode === 'free_local' ? 'operatingTeams.freeLocal'
    : mode == null ? 'operatingTeams.needsQuota' : `quotaAdmin.kind.${mode}`;

export const hasApprovedQuota = (value: AgentQuotaSource, accounts: SupplierAccount[]) => (
    (value.account_id == null && value.free_local)
    || accounts.some(account => account.state === 'active' && account.id === value.account_id)
);
