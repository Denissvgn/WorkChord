import { Button } from '../common/Button';
import { useId, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { QuotaWindowRow } from '../team/QuotaWindowRow';
import { QUOTA_POLL_MS } from '../team/quotaAdminModel';

const AccountReadings = ({ id }: { id: number }) => {
    const { t } = useTranslation();
    // feedback-policy: query loading,error,retry,empty
    const accounts = useQuery({
        queryKey: ['supplier-accounts'],
        queryFn: supplierQuotaService.list,
        retry: protectedQueryRetry,
        refetchInterval: QUOTA_POLL_MS,
        refetchIntervalInBackground: false,
    });
    if (accounts.isPending) return <QueryLoadingState message={t('quotaAdmin.loading')} />;
    if (accounts.isError) {
        return <QueryErrorState error={accounts.error} message={t('quotaAdmin.loadFailed')}
            onRetry={() => void accounts.refetch()} headingLevel={3} />;
    }
    const account = accounts.data.find(row => row.id === id);
    if (!account || account.state !== 'active') return <p>{t('quotaAdmin.window.unavailable')}</p>;
    if (!account.windows.length) return <p>{t('quotaAdmin.window.none')}</p>;
    return <ul className="space-y-2">
        {account.windows.map(item => <QuotaWindowRow key={item.key} account={account} item={item} receivedAt={accounts.dataUpdatedAt} />)}
    </ul>;
};

/** Keep account detail on demand and share the Team query and its permission boundary. */
export function PlanQuotaWindows({ id, name }: { id: number; name: string }) {
    const { t } = useTranslation();
    const [expanded, setExpanded] = useState(false);
    const panel = useId();
    const Icon = expanded ? ChevronUp : ChevronDown;
    return (
        <div className="min-w-0 text-sm">
            <Button variant="plain" size="sm" className="inline-flex items-center gap-1 py-1 font-medium text-action hover:underline"
                aria-label={t('quotaAdmin.window.forAccount', { name })} aria-expanded={expanded}
                aria-controls={panel} onClick={() => setExpanded(value => !value)}>
                {t('quotaAdmin.window.reading')}<Icon size={16} aria-hidden="true" />
            </Button>
            <div id={panel} hidden={!expanded}>
                {expanded && <AccountReadings id={id} />}
            </div>
        </div>
    );
}
