import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { AgentDeletionDialog } from './AgentDeletionDialog';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { actorDirectoryKey, actorRefKey, operatingTeamService, type DirectoryActor } from '../../services/operatingTeamService';

export function ActorDirectoryBrowser({ selected, onToggle, onOpen }: {
    selected?: Set<string>;
    onToggle?: (actor: DirectoryActor) => void;
    onOpen?: (actor: DirectoryActor) => void;
}) {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly } = useReadOnly();
    const canReviewCleanup = !onToggle && hasAdminAccess && !readOnly;
    const [cleanup, setCleanup] = useState<DirectoryActor | null>(null);
    const [search, setSearch] = useState('');
    const [offset, setOffset] = useState(0);
    const [role, setRole] = useState('');
    const [availability, setAvailability] = useState(onToggle ? 'available' : '');
    const limit = 25;
    // feedback-policy: query loading,error,retry,empty
    const directory = useQuery({
        queryKey: [...actorDirectoryKey, 'page', search.trim(), offset],
        queryFn: ({ signal }) => operatingTeamService.directory({ q: search.trim(), offset, limit }, signal),
    });
    const data = directory.data;
    const visible = (data?.items ?? []).filter(actor => actor.reason !== 'archived' && (!role || actor.role === role)
        && (!availability || actor.available === (availability === 'available')));
    return <div className="space-y-3">
        <div className="grid gap-2 sm:grid-cols-3">
            <Input label={t('operatingTeams.searchActors')} value={search} maxLength={255} onChange={event => {
                setSearch(event.target.value);
                setOffset(0);
            }} />
            <Select label={t('teamPage.columns.role')} value={role} onChange={event => setRole(event.target.value)}>
                <option value="">{t('operatingTeams.allRoles')}</option>
                {['person', 'pm', 'worker', 'verifier'].map(value => <option key={value} value={value}>{t(value === 'person' ? 'capacity.person' : `teamPage.roles.${value}`)}</option>)}
            </Select>
            <Select label={t('operatingTeams.availability')} value={availability} onChange={event => setAvailability(event.target.value)}>
                <option value="">{t('operatingTeams.anyAvailability')}</option>
                <option value="available">{t('operatingTeams.available')}</option>
                <option value="unavailable">{t('operatingTeams.unavailable')}</option>
            </Select>
        </div>
        {directory.isPending && <QueryLoadingState />}
        {directory.isError && <QueryErrorState error={directory.error} fallback={t('operatingTeams.directoryFailed')} onRetry={() => void directory.refetch()} />}
        {data && !data.roster_complete && <p role="status" className="text-sm text-content-secondary">{t('operatingTeams.incomplete', { reason: t(`operatingTeams.actorReasons.${data.roster_reason}`, { defaultValue: data.roster_reason ?? '' }) })}</p>}
        {data && visible.length === 0 && <p className="text-sm text-content-secondary">{t('operatingTeams.noActors')}</p>}
        <ul className="divide-y divide-border">
            {visible.map(actor => {
                const key = actorRefKey(actor);
                const checked = selected?.has(key) ?? false;
                const label = t('operatingTeams.actorLabel', { name: actor.display_name, kind: t(`capacity.${actor.kind}`), id: actor.id });
                return <li key={key} className="flex flex-wrap items-start gap-3 py-2 text-sm">
                    {onToggle ? <label className="flex min-w-0 flex-1 items-start gap-3">
                        <input type="checkbox" className="mt-1" checked={checked} disabled={!checked && !actor.available} onChange={() => onToggle(actor)} />
                        <span className="break-all">{label}</span>
                    </label> : <Button type="button" variant="ghost" size="sm" className="h-auto min-w-0 break-all text-left whitespace-normal! text-action underline" onClick={() => onOpen?.(actor)}>{label}</Button>}
                    <div className="ml-auto min-w-0 text-right text-xs text-content-secondary">
                        <div>{actor.kind === 'person' ? t('capacity.person') : t(`teamPage.roles.${actor.role}`)}</div>
                        {!actor.available && <div>{t('operatingTeams.actorBlocked', { reason: t(`operatingTeams.actorReasons.${actor.reason}`, { defaultValue: actor.reason ?? '' }) })}</div>}
                        {actor.capabilities.length > 0 && <div className="break-all">{actor.capabilities.join(', ')}</div>}
                    </div>
                    {canReviewCleanup && actor.kind === 'agent' && actor.profile_id === null && actor.reason === 'inactive' && (
                        <Button type="button" variant="secondary" size="sm" aria-haspopup="dialog"
                            aria-label={t('teamPage.deletion.namedAction', { name: label })} onClick={() => setCleanup(actor)}>
                            {t('teamPage.deletion.action')}
                        </Button>
                    )}
                </li>;
            })}
        </ul>
        {cleanup && canReviewCleanup && <AgentDeletionDialog actor={{ id: cleanup.id, name: cleanup.display_name }}
            onClose={() => setCleanup(null)} onRemoved={() => {
                if (offset > 0 && data?.items.length === 1) setOffset(offset - limit);
            }} />}
        {(offset > 0 || data?.next_offset != null) && <nav className="flex gap-2" aria-label={t('operatingTeams.directoryPages')}>
            <Button type="button" size="sm" variant="secondary" disabled={!offset} onClick={() => setOffset(offset - limit)}>{t('operatingTeams.previous')}</Button>
            <Button type="button" size="sm" variant="secondary" disabled={data?.next_offset == null} onClick={() => data?.next_offset != null && setOffset(data.next_offset)}>{t('operatingTeams.next')}</Button>
        </nav>}
    </div>;
}
