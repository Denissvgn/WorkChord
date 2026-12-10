import { TeamRecordLink } from './TeamRecordLink';
import { useTranslation } from 'react-i18next';
import type { AgentModelCatalogEntry, ModelEffort } from '../../types/agent';
import { catalogModelName, reasoningTierLabel } from './directoryModel';
import { formatDateTime } from '../../utils/formatDate';
import { Button } from '../common/Button';

/** The pinned first cell: it stays at the left edge of the scroller, over the cells that scroll beneath it. */
export const PINNED_HEADER = 'sticky left-0 z-20 max-w-[9rem] border-r border-border bg-surface-card bg-clip-border p-2 shadow-[2px_0_0_0_rgb(var(--color-surface-card))] sm:max-w-none';
export const PINNED_CELL = 'sticky left-0 z-20 max-w-[9rem] break-words border-r border-border bg-surface-card bg-clip-border p-2 text-left shadow-[2px_0_0_0_rgb(var(--color-surface-card))] sm:max-w-none';

/** Name, effort and key: the key tells apart entries that share an alias and effort. */
const actionTarget = (entry: AgentModelCatalogEntry, effortLabel: (effort: ModelEffort) => string) => `${catalogModelName(entry, effortLabel)} · ${entry.key}`;

export function ModelCatalog({ entries, canAdminister, busy, onEdit, onToggle }: {
    entries: AgentModelCatalogEntry[]; canAdminister: boolean; busy: boolean;
    onEdit: (entry: AgentModelCatalogEntry) => void; onToggle: (entry: AgentModelCatalogEntry) => void;
}) {
    const { t } = useTranslation();
    const effortLabel = (effort: ModelEffort) => t(`modelAdministration.effort_${effort}`);
    // The scroller is focusable so the keyboard can reach the actions at the far end of a wide table. The first
    // cell is pinned (sticky) so the model stays visible beside the actions after scrolling.
    // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- a scrollable region must be reachable by keyboard to scroll it.
    return <div className="relative overflow-x-auto" tabIndex={0} role="region" aria-label={t('modelAdministration.catalogTable')}><table className="w-full text-left text-sm">
        <thead><tr>{['configuredAlias', 'provider', 'reasoningTier', 'effort', 'contextTier', 'costTier', 'latencyTier', 'lastVerified'].map(key => <th scope="col" className={key === 'configuredAlias' ? PINNED_HEADER : 'p-2'} key={key}>{t(`modelAdministration.${key}`)}</th>)}<th className="p-2">{t('taskEditor.status')}</th><th className="p-2">{t('actions.edit')}</th></tr></thead>
        <tbody>{entries.map(entry => <tr key={entry.id} className="border-t border-border">
            <th scope="row" className={PINNED_CELL}><span className="font-normal">{entry.configured_model_alias}</span><div className="text-xs font-normal text-content-secondary">{entry.key}</div>{entry.model_cards?.map(card => <div key={card.key}><TeamRecordLink target={{ tab: 'cards', cardKey: card.key }}>{card.name}</TeamRecordLink></div>)}</th><td className="p-2">{entry.provider}</td><td className="p-2">{reasoningTierLabel(entry.reasoning_tier, band => t(`modelAdministration.reasoningTierNames.${band}`))}</td><td className="p-2">{t(`modelAdministration.effort_${entry.effort}`)}{(entry.qualification_keys?.length ?? 0) > 0 && <div className="text-xs text-content-secondary">{entry.qualification_keys?.join(', ')}</div>}</td><td className="p-2">{entry.context_tier}</td><td className="p-2">{entry.cost_tier}{entry.local_first && <div className="text-xs text-content-secondary">{t('modelAdministration.localFirst')}</div>}</td><td className="p-2">{entry.latency_tier}</td><td className="p-2">{entry.last_verified_at ? formatDateTime(entry.last_verified_at) : t('modelAdministration.neverVerified')}</td><td className="p-2">{entry.enabled ? t('common.enabled') : t('common.disabled')}</td>
            <td className="p-2">{canAdminister && <div className="flex flex-col gap-2 sm:flex-row"><Button size="sm" variant="secondary" className="max-sm:h-auto max-sm:min-h-11" disabled={busy} onClick={() => onEdit(entry)} aria-label={t('modelAdministration.editCatalogAction', { alias: actionTarget(entry, effortLabel) })}>{t('actions.edit')}</Button><Button size="sm" variant="outline" className="max-sm:h-auto max-sm:min-h-11" disabled={busy} onClick={() => onToggle(entry)} aria-label={t(entry.enabled ? 'modelAdministration.disableCatalogAction' : 'modelAdministration.enableCatalogAction', { alias: actionTarget(entry, effortLabel) })}>{t(entry.enabled ? 'common.disable' : 'common.enable')}</Button></div>}</td>
        </tr>)}</tbody>
    </table></div>;
}
