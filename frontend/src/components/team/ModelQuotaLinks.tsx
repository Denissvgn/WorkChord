import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { TeamRecordLink } from './TeamRecordLink';

export function ModelQuotaLinks({ catalogKey }: { catalogKey: string }) {
    const { t } = useTranslation();
    // feedback-policy: query loading,error,retry,empty
    const resolution = useQuery({ queryKey: ['supplier-resolution', catalogKey],
        queryFn: () => supplierQuotaService.resolveModel(catalogKey), retry: protectedQueryRetry });
    if (resolution.isPending) return <QueryLoadingState />;
    if (resolution.isError) return <QueryErrorState error={resolution.error} onRetry={() => void resolution.refetch()} />;
    const data = resolution.data;
    if (data.status === 'none') return <p>{t(data.reason === 'local_model' ? 'teamPage.localQuota' : 'teamPage.quotaUnavailable')}</p>;
    return <ul aria-label={t('teamPage.tabs.quotas')} className="space-y-1">
        {data.candidates.map(item => <li key={item.account_id}><TeamRecordLink target={{ tab: 'quotas', accountId: item.account_id }}>{item.account_key}</TeamRecordLink></li>)}
    </ul>;
}
