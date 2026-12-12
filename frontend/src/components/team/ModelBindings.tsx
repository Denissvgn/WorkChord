import { TeamRecordLink } from './TeamRecordLink';
import { useTranslation } from 'react-i18next';
import type { AgentModelBinding, AgentModelCatalogEntry } from '../../types/agent';
import { Button } from '../common/Button';
import { PINNED_CELL, PINNED_HEADER } from './ModelCatalog';
import { catalogModelName } from './directoryModel';

export function ModelBindings({ bindings, actorNames, archivedActorIds, catalog, canAdminister, busy, onEdit, onToggle }: {
    archivedActorIds: ReadonlySet<number>;
    bindings: AgentModelBinding[]; actorNames: Map<number, string>; catalog: Map<number, AgentModelCatalogEntry>;
    canAdminister: boolean; busy: boolean; onEdit: (binding: AgentModelBinding) => void; onToggle: (binding: AgentModelBinding) => void;
}) {
    const { t } = useTranslation();
    // The scroller is focusable so the keyboard can reach the actions at the far end of a wide table. The first
    // cell is pinned (sticky) so the actor and model stay visible beside the actions after scrolling.
    // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- a scrollable region must be reachable by keyboard to scroll it.
    return <div className="relative overflow-x-auto" tabIndex={0} role="region" aria-label={t('modelAdministration.bindingsTable')}><table className="w-full text-left text-sm">
        <thead><tr>{['actor', 'catalogEntry', 'tools', 'dataPolicy', 'default'].map(key => <th scope="col" className={key === 'actor' ? PINNED_HEADER : 'p-2'} key={key}>{t(`modelAdministration.${key}`)}</th>)}<th className="p-2">{t('taskEditor.status')}</th><th className="p-2">{t('actions.edit')}</th></tr></thead>
        <tbody>{bindings.map(binding => {
            const actor = actorNames.get(binding.actor_id) ?? String(binding.actor_id);
            const entry = binding.model_catalog ?? catalog.get(binding.model_catalog_id);
            const model = entry?.configured_model_alias ?? binding.model_catalog_key ?? String(binding.model_catalog_id);
            const effort = entry?.effort;
            const modelName = entry ? catalogModelName(entry, level => t(`modelAdministration.effort_${level}`)) : model;
            // With no catalog entry the name already is the key, so it is shown once.
            const target = { actor, model: entry ? `${modelName} · ${entry.key}` : modelName };
            return <tr key={binding.id} className="border-t border-border"><th scope="row" className={PINNED_CELL}>{archivedActorIds.has(binding.actor_id)
                ? <span>{actor} · {t('operatingTeams.archived')}</span>
                : <TeamRecordLink target={{ tab: 'members', actorId: binding.actor_id }}>{actor}</TeamRecordLink>}<div className="text-xs font-normal text-content-secondary sm:hidden">{modelName}</div></th><td className="p-2">{entry ? <TeamRecordLink target={{ tab: 'models', catalogKey: entry.key }}>{model}</TeamRecordLink> : model}{effort && <div className="text-xs text-content-secondary">{t('modelAdministration.effort')}: {t(`modelAdministration.effort_${effort}`)}</div>}</td><td className="p-2">{binding.tool_tags.join(', ') || t('common.none')}</td><td className="p-2">{binding.data_policy_tags.join(', ') || t('common.none')}</td><td className="p-2">{t(binding.is_default ? 'common.yes' : 'common.no')}</td><td className="p-2">{t(binding.enabled ? 'common.enabled' : 'common.disabled')}</td><td className="p-2">{canAdminister && <div className="flex flex-col gap-2 sm:flex-row"><Button size="sm" variant="secondary" className="max-sm:h-auto max-sm:min-h-11" disabled={busy} onClick={() => onEdit(binding)} aria-label={t('modelAdministration.editBindingAction', target)}>{t('actions.edit')}</Button><Button size="sm" variant="outline" className="max-sm:h-auto max-sm:min-h-11" disabled={busy} onClick={() => onToggle(binding)} aria-label={t(binding.enabled ? 'modelAdministration.disableBindingAction' : 'modelAdministration.enableBindingAction', target)}>{t(binding.enabled ? 'common.disable' : 'common.enable')}</Button></div>}</td></tr>;
        })}</tbody>
    </table></div>;
}
