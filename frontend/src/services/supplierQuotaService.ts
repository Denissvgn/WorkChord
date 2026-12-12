import api from './api';
import type {
    AgentQuotaCoverage,
    AgentQuotaSource,
    SupplierAccount,
    SupplierAccountCreate,
    SupplierCapacity,
    SupplierCapacityRead,
    SupplierLedgerPage,
    SupplierObservationCreate,
} from '../types/supplierQuota';

const base = (accountId: number) => `/supplier-accounts/${accountId}`;

/**
 * Supplier accounts: reads for everyone who may see quota, writes for the admin capability. A sensitive
 * write the server refuses with `step_up_required` is confirmed and sent again by the API client.
 */
export const supplierQuotaService = {
    coverage: async () => (await api.get<AgentQuotaCoverage[]>('/supplier-accounts/coverage', { skipIdentityExpiry: true })).data,
    repairCoverage: async (actorId: number, data: AgentQuotaSource & { expected_revision: string; reason: string }) =>
        (await api.put<AgentQuotaCoverage>(`/supplier-accounts/coverage/${actorId}`, data)).data,
    list: async () => {
        const { data } = await api.get<SupplierAccount[]>('/supplier-accounts');
        if (!Array.isArray(data)) throw new Error('Invalid supplier account response');
        return data;
    },
    resolveModel: async (catalogKey: string) => (await api.get<{
        status: 'set' | 'none' | 'ambiguous'; reason: string | null;
        candidates: { account_id: number; account_key: string }[];
    }>('/supplier-accounts/resolve', { params: { catalog_key: catalogKey } })).data,
    create: async (data: SupplierAccountCreate) => (await api.post<SupplierAccount>('/supplier-accounts', data)).data,
    rename: async (accountId: number, expectedRevision: number, name: string) => (
        await api.patch<SupplierAccount>(base(accountId), { expected_revision: expectedRevision, name })
    ).data,
    merge: async (accountId: number, sourceAccountId: number, expectedRevision: number, reason?: string) => (
        await api.post<SupplierAccount>(`${base(accountId)}/merge`, {
            source_account_id: sourceAccountId, expected_revision: expectedRevision, ...(reason ? { reason } : {}),
        })
    ).data,
    setMonthLimit: async (accountId: number, windowKey: string, limit: number, expectedRevision: number, reason?: string) => (
        await api.patch<SupplierAccount>(`${base(accountId)}/windows/${encodeURIComponent(windowKey)}`, {
            limit, expected_revision: expectedRevision, ...(reason ? { reason } : {}),
        })
    ).data,
    observe: async (accountId: number, data: SupplierObservationCreate) => (
        await api.post<SupplierAccount>(`${base(accountId)}/observations`, data)
    ).data,
    linkActor: async (accountId: number, actorId: number, expectedAccountId: number | null, revision: number) => (
        await api.put<SupplierAccount>(`${base(accountId)}/actors/${actorId}`, {
            expected_account_id: expectedAccountId, expected_revision: revision,
        })
    ).data,
    unlinkActor: async (accountId: number, actorId: number, revision: number) => (
        await api.delete<SupplierAccount>(`${base(accountId)}/actors/${actorId}`, { params: { expected_revision: revision } })
    ).data,
    setAllocation: async (accountId: number, actorId: number, amount: number, expectedRevision?: number, reason?: string) => (
        await api.put<SupplierAccount>(`${base(accountId)}/allocations/${actorId}`, {
            amount, ...(expectedRevision ? { expected_revision: expectedRevision } : {}), ...(reason ? { reason } : {}),
        })
    ).data,
    ledger: async (accountId: number, beforeId?: number) => (
        await api.get<SupplierLedgerPage>(`${base(accountId)}/ledger`, { params: { limit: 25, ...(beforeId ? { before_id: beforeId } : {}) } })
    ).data,
    capacity: async (accountId: number) => (
        await api.get<SupplierCapacityRead>('/supplier-capacity', { params: { account_id: accountId } })
    ).data,
    setModelWeight: async (accountId: number, catalogKey: string, personWeight: number | null, expectedRevision?: number | null) => (
        await api.put<SupplierCapacity>(`${base(accountId)}/models/${encodeURIComponent(catalogKey)}`, {
            person_weight: personWeight, ...(expectedRevision ? { expected_revision: expectedRevision } : {}),
        })
    ).data,
};
