import { useState } from 'react';
import { useInfiniteQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { formatDateTime } from '../../utils/formatDate';
import { formatDecimal } from '../../utils/workNumbers';
import type { SupplierAccount } from '../../types/supplierQuota';
import { formatQuotaAmount, toNumber } from './quotaAdminModel';

/** The account's append-only ledger, newest first, read only when it is opened. Admin only: the server withholds it from planning readers. */
export const QuotaLedger = ({ account }: { account: SupplierAccount }) => {
    const { t, i18n } = useTranslation();
    const [open, setOpen] = useState(false);

    // feedback-policy: query loading,error,retry,empty
    const ledger = useInfiniteQuery({
        queryKey: ['supplier-ledger', account.id, account.revision],
        queryFn: ({ pageParam }) => supplierQuotaService.ledger(account.id, pageParam),
        initialPageParam: undefined as number | undefined,
        getNextPageParam: last => (last.has_more ? last.next_before_id ?? undefined : undefined),
        enabled: open,
        retry: protectedQueryRetry,
    });
    const entries = ledger.data?.pages.flatMap(page => page.items) ?? [];
    const names = new Map(account.actors.map(actor => [actor.id, actor.display_name || actor.name]));

    return (
        <section aria-label={t('quotaAdmin.ledger.title')} className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-sm font-semibold text-content-primary">{t('quotaAdmin.ledger.title')}</h4>
                <Button type="button" variant="ghost" aria-expanded={open} onClick={() => setOpen(value => !value)}>
                    {t(open ? 'quotaAdmin.ledger.hide' : 'quotaAdmin.ledger.show')}
                </Button>
            </div>
            {open && (ledger.isPending ? <QueryLoadingState message={t('quotaAdmin.ledger.loading')} /> : ledger.isError ? (
                <QueryErrorState error={ledger.error} message={t('quotaAdmin.ledger.loadFailed')} onRetry={() => void ledger.refetch()} headingLevel={3} />
            ) : entries.length === 0 ? (
                <p className="text-sm text-content-secondary">{t('quotaAdmin.ledger.empty')}</p>
            ) : (
                <>
                    <ul className="space-y-1">
                        {entries.map(entry => {
                            const amount = toNumber(entry.amount);
                            const actor = entry.actor_id ? names.get(entry.actor_id) : null;
                            return (
                                <li key={entry.id} className="rounded-md border border-border p-2 text-sm" data-testid="quota-ledger-entry">
                                    <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                                        <span className="font-medium">
                                            {t(`quotaAdmin.ledger.kind.${entry.kind}`, { defaultValue: entry.kind })}
                                            {entry.estimate && ` (${t('quotaAdmin.ledger.estimate')})`}
                                        </span>
                                        <span>
                                            {amount !== null && !entry.details.superseded && entry.kind !== 'configuration' && `${amount > 0 ? '+' : ''}${formatQuotaAmount(amount, account.quota_unit, account.currency, i18n.language)}`}
                                            {entry.used_after != null && ` → ${formatQuotaAmount(toNumber(entry.used_after), account.quota_unit, account.currency, i18n.language)}`}
                                        </span>
                                    </div>
                                    <p className="text-xs text-content-secondary">
                                        {[
                                            formatDateTime(entry.created_at, i18n.language),
                                            entry.window_key,
                                            actor,
                                            entry.principal_id != null ? t('quotaAdmin.ledger.byPerson', { id: entry.principal_id }) : null,
                                        ].filter(Boolean).join(' · ')}
                                    </p>
                                    {Boolean(entry.details.superseded) && <p className="text-xs font-medium text-feedback-warning-foreground">
                                        {t('quotaAdmin.ledger.setAside', { sent: formatDecimal(toNumber(String(entry.details.used_percent)), i18n.language, 2) })}{' '}
                                        {t(`quotaAdmin.ledger.setAsideReason.${String(entry.details.superseded_reason)}`, { defaultValue: '' })}
                                    </p>}
                                    {entry.reason && <p className="wrap-break-word text-xs text-content-secondary">{entry.reason}</p>}
                                </li>
                            );
                        })}
                    </ul>
                    {ledger.hasNextPage && (
                        <Button type="button" variant="secondary" disabled={ledger.isFetchingNextPage} onClick={() => void ledger.fetchNextPage()}>
                            {t('quotaAdmin.ledger.more')}
                        </Button>
                    )}
                </>
            ))}
        </section>
    );
};
