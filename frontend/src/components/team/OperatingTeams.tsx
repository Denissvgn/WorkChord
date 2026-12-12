import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { ButtonLink } from '../common/ButtonLink';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { useAdminView } from '../../hooks/useAdminView';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import {
    actorRefKey, operatingTeamKey, operatingTeamService, refreshTeamScope,
    type ActorRef, type DirectoryActor, type OperatingTeam,
} from '../../services/operatingTeamService';
import { projectService } from '../../services/projectService';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { ActorDirectoryBrowser } from './ActorDirectoryBrowser';

const NEW_TEAM: OperatingTeam = { id: 0, name: '', version: 0, members: [], archived: false, roster_complete: true };

function TeamEditor({ team, onClose }: { team: OperatingTeam; onClose: () => void }) {
    const { t } = useTranslation();
    const client = useQueryClient();
    const [base, setBase] = useState(team);
    const [name, setName] = useState(team.name);
    const [archived, setArchived] = useState(team.archived);
    const [members, setMembers] = useState<ActorRef[]>(team.members);
    const [actorLabels, setActorLabels] = useState<Record<string, string>>({});
    const [review, setReview] = useState(false);
    const selected = new Set(members.map(actorRefKey));
    const previous = new Set(base.members.map(actorRefKey));
    const added = members.filter(actor => !previous.has(actorRefKey(actor)));
    const removed = base.members.filter(actor => !selected.has(actorRefKey(actor)));
    const dirty = !base.id || name.trim() !== base.name || archived !== base.archived || Boolean(added.length || removed.length);
    const archiving = review && archived && !base.archived;
    // feedback-policy: query loading,error,retry,empty
    const projects = useQuery({ queryKey: ['projects'], queryFn: projectService.getAll, enabled: archiving });
    // feedback-policy: query loading,error,retry,empty
    const initiatives = useQuery({ queryKey: ['initiatives'], queryFn: projectService.getInitiatives, enabled: archiving });
    const archiveQueries = [projects, initiatives];
    const linkedProjects = projects.data?.filter(project => project.effective_team_id === base.id) ?? [];
    const linkedInitiatives = initiatives.data?.filter(initiative => initiative.team_id === base.id) ?? [];
    const canArchive = !archiving || (archiveQueries.every(query => query.isSuccess) && linkedProjects.length === 0 && linkedInitiatives.length === 0);
    // feedback-policy: mutation pending,inline
    const save = useMutation({
        mutationFn: () => {
            const payload = { name: name.trim(), members: members.map(({ kind, id }) => ({ kind, id })) };
            return base.id
                ? operatingTeamService.change(base.id, { ...payload, archived, expected_version: base.version })
                : operatingTeamService.create(payload);
        },
        onSuccess: () => {
            void refreshTeamScope(client);
            onClose();
        },
    });
    // feedback-policy: mutation pending,inline
    const reload = useMutation({
        mutationFn: operatingTeamService.list,
        onSuccess: teams => {
            const latest = teams.find(candidate => candidate.id === base.id && candidate.roster_complete);
            if (!latest) return;
            const removedKeys = new Set(removed.map(actorRefKey));
            const refreshed = new Map(latest.members.filter(actor => !removedKeys.has(actorRefKey(actor))).map(actor => [actorRefKey(actor), actor]));
            for (const actor of added) refreshed.set(actorRefKey(actor), actor);
            setMembers([...refreshed.values()]);
            if (name.trim() === base.name) setName(latest.name);
            if (archived === base.archived) setArchived(latest.archived);
            setBase(latest);
            setReview(false);
            save.reset();
        },
    });
    const conflict = [409, 412].includes(getApiErrorStatus(save.error) ?? 0);
    const label = (actor: ActorRef) => actorLabels[actorRefKey(actor)] ?? t('operatingTeams.actorId', { kind: t(`capacity.${actor.kind}`), id: actor.id });
    const toggle = (actor: DirectoryActor) => {
        const key = actorRefKey(actor);
        setActorLabels(current => ({ ...current, [key]: t('operatingTeams.actorLabel', { name: actor.display_name, kind: t(`capacity.${actor.kind}`), id: actor.id }) }));
        setMembers(current => selected.has(key) ? current.filter(item => actorRefKey(item) !== key) : [...current, { kind: actor.kind, id: actor.id }]);
    };
    return <Modal open onClose={onClose} closeDisabled={save.isPending} closeLabel={t('actions.close')} title={t(base.id ? 'operatingTeams.editTeam' : 'operatingTeams.newTeam')}>
        <div className="space-y-4">
            {save.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(save.error, t('operatingTeams.saveFailed'))}</p>}
            {conflict && <Button type="button" variant="secondary" isLoading={reload.isPending} onClick={() => reload.mutate()}>{t('operatingTeams.refreshReview')}</Button>}
            {reload.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(reload.error, t('operatingTeams.loadFailed'))}</p>}
            {reload.isSuccess && !reload.data.some(item => item.id === base.id && item.roster_complete) && <p role="alert">{t('operatingTeams.editUnavailable')}</p>}
            {review ? <>
                <h3 className="font-semibold">{t('operatingTeams.reviewTitle', { name })}</h3>
                <p className="text-sm">{t('operatingTeams.reviewTeam', { count: members.length })}</p>
                {added.length > 0 && <div><h4 className="text-sm font-medium">{t('operatingTeams.added')}</h4><ul className="list-disc pl-5 text-sm">{added.map(actor => <li key={actorRefKey(actor)}>{label(actor)}</li>)}</ul></div>}
                {removed.length > 0 && <div><h4 className="text-sm font-medium">{t('operatingTeams.removed')}</h4><ul className="list-disc pl-5 text-sm">{removed.map(actor => <li key={actorRefKey(actor)}>{label(actor)}</li>)}</ul></div>}
                {archived !== base.archived && <p className="text-sm">{t(archived ? 'operatingTeams.archiveReview' : 'operatingTeams.restoreReview')}</p>}
                {archiving && <>
                    {archiveQueries.some(query => query.isPending) && <QueryLoadingState />}
                    {archiveQueries.filter(query => query.isError).map((query, index) => <QueryErrorState key={index} error={query.error} onRetry={() => void query.refetch()} />)}
                    {linkedInitiatives.length > 0 && <p className="text-sm">{t('operatingTeams.attachedInitiatives', { names: linkedInitiatives.map(item => item.name).join(', ') })}</p>}
                    {linkedProjects.length > 0 && <p className="text-sm">{t('operatingTeams.attachedProjects', { names: linkedProjects.map(item => item.name).join(', ') })}</p>}
                </>}
                <div className="flex flex-wrap justify-end gap-2">
                    <Button type="button" variant="secondary" onClick={() => setReview(false)} disabled={save.isPending}>{t('operatingTeams.back')}</Button>
                    <Button type="button" isLoading={save.isPending} disabled={!canArchive || conflict || save.isPending} onClick={() => save.mutate()}>{t('actions.save')}</Button>
                </div>
            </> : <>
                <Input label={t('operatingTeams.name')} value={name} onChange={event => setName(event.target.value)} maxLength={255} required />
                {base.id > 0 && <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={archived} onChange={event => setArchived(event.target.checked)} />{t('operatingTeams.archived')}</label>}
                {members.length > 0 && <ul aria-label={t('operatingTeams.selected')} className="flex flex-wrap gap-2">
                    {members.map(actor => <li key={actorRefKey(actor)}>
                        <Button type="button" size="sm" variant="secondary" onClick={() => setMembers(current => current.filter(item => actorRefKey(item) !== actorRefKey(actor)))}>
                            {t('operatingTeams.removeNamed', { actor: label(actor) })}
                        </Button>
                    </li>)}
                </ul>}
                <ActorDirectoryBrowser selected={selected} onToggle={toggle} />
                <ButtonLink variant="ghost" size="sm" to="/team?tab=members" target="_blank" rel="noopener">{t('operatingTeams.openDirectory')}</ButtonLink>
                <div className="flex justify-end gap-2">
                    <Button type="button" variant="secondary" onClick={onClose}>{t('actions.cancel')}</Button>
                    <Button type="button" disabled={!dirty || !name.trim() || conflict} onClick={() => setReview(true)}>{t('operatingTeams.review')}</Button>
                </div>
            </>}
        </div>
    </Modal>;
}

export function OperatingTeams() {
    const { t } = useTranslation();
    const admin = useAdminView();
    const { readOnly } = useReadOnly();
    const canEdit = admin.on && !admin.agentReadOnly && !readOnly;
    const [editing, setEditing] = useState<OperatingTeam | null>(null);
    if (!canEdit && editing) setEditing(null);
    // feedback-policy: query loading,error,retry,empty
    const teams = useQuery({ queryKey: operatingTeamKey, queryFn: operatingTeamService.list });
    // feedback-policy: query loading,error,retry,empty
    const transition = useQuery({ queryKey: [...operatingTeamKey, 'transition'], queryFn: operatingTeamService.transition, enabled: canEdit });
    const missing = canEdit && transition.isSuccess ? transition.data : undefined;
    const gaps = missing ? [
        ['unmappedInitiatives', missing.unmapped_initiatives], ['unmappedProjects', missing.unmapped_projects],
        ['unlinkedAgents', missing.unlinked_agents], ['sharedProfiles', missing.shared_profiles], ['unmappedAllocations', missing.unmapped_allocations],
    ] as const : [];
    return <section className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-semibold">{t('operatingTeams.title')}</h2>
            <div className="flex flex-wrap gap-2">
                <ButtonLink variant="secondary" to="/team?tab=members">{t('operatingTeams.openDirectory')}</ButtonLink>
                {canEdit && <Button type="button" onClick={() => setEditing(NEW_TEAM)}>{t('operatingTeams.newTeam')}</Button>}
            </div>
        </div>
        {!admin.on && !readOnly && <AdminLockedSurface surface="members" compact returnFocusTo="team-tab-teams" /> }
        {teams.isPending && <QueryLoadingState />}
        {teams.isError && <QueryErrorState error={teams.error} fallback={t('operatingTeams.loadFailed')} onRetry={() => void teams.refetch()} />}
        {canEdit && transition.isPending && <QueryLoadingState />}
        {canEdit && transition.isError && <QueryErrorState error={transition.error} fallback={t('operatingTeams.transitionFailed')} onRetry={() => void transition.refetch()} />}
        {gaps.some(([, ids]) => ids.length > 0) && <section className="space-y-1 rounded-md border border-border p-3 text-sm">
            <h3 className="font-medium">{t('operatingTeams.transitionTitle')}</h3>
            {gaps.filter(([, ids]) => ids.length > 0).map(([key, ids]) => <p key={key}>{t(`operatingTeams.${key}`, { ids: ids.join(', ') })}</p>)}
            {missing?.truncated && <p>{t('operatingTeams.truncated')}</p>}
        </section>}
        {teams.isSuccess && teams.data.length === 0 && <p className="text-sm text-content-secondary">{t('operatingTeams.empty')}</p>}
        <ul className="divide-y divide-border">
            {teams.isSuccess && teams.data.map(team => <li key={team.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div>
                    <h3 className="font-medium">{team.name}</h3>
                    <p className="text-sm text-content-secondary">
                        {t('operatingTeams.teamId', { id: team.id })} · {team.roster_complete ? t('operatingTeams.reviewTeam', { count: team.members.length }) : t('operatingTeams.partialTeam')}
                        {team.archived && ` · ${t('operatingTeams.archived')}`}
                    </p>
                </div>
                {canEdit && team.roster_complete && <Button type="button" variant="secondary" onClick={() => setEditing(team)}>{t('actions.edit')}</Button>}
            </li>)}
        </ul>
        {canEdit && editing && <TeamEditor key={editing.id} team={editing} onClose={() => setEditing(null)} />}
    </section>;
}
