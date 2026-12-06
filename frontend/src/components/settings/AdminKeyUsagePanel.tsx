import { KeyRound } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { identityService } from '../../features/identity/identityService';
import { formatDateTime } from '../../utils/formatDate';
import { Button } from '../common/Button';

/** For admins: whether the static admin key is set and when, and from what kind of client, it was last used. */
export const AdminKeyUsagePanel = () => {
    const { t, i18n } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    // feedback-policy: query loading,error,retry,empty
    const usage = useQuery({ queryKey: ['admin-key-usage'], enabled: hasAdminAccess, retry: false,
        queryFn: ({ signal }) => identityService.adminKeyUsage(signal) });
    if (!hasAdminAccess) return null;
    const data = usage.data;
    return (
        <section className="card max-w-3xl space-y-2" aria-labelledby="admin-key-usage-title">
            <h3 id="admin-key-usage-title" className="flex items-center gap-2 text-base font-semibold text-content-primary">
                <KeyRound aria-hidden="true" className="h-4 w-4 shrink-0" />{t('adminView.keyUsage.title')}
            </h3>
            {usage.isPending ? <p role="status" className="text-sm">{t('common.loading')}</p>
                : usage.isError ? <div role="alert" className="banner warn space-y-3">
                    <p>{t('adminView.keyUsage.loadFailed')}</p>
                    <Button variant="secondary" onClick={() => void usage.refetch()}>{t('taskEditor.retry')}</Button>
                </div>
                    : <p className="text-sm" data-testid="admin-key-usage">
                        {!data?.configured ? t('adminView.keyUsage.notConfigured')
                            : !data.last_used_at ? t('adminView.keyUsage.neverUsed')
                                : t('adminView.keyUsage.lastUsed', {
                                    when: formatDateTime(data.last_used_at, i18n.language),
                                    client: t(`adminView.keyUsage.clients.${data.last_client ?? 'other'}`),
                                })}
                    </p>}
        </section>
    );
};
