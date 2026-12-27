import { useCallback, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { newAgentIdentityNamespace } from '../../features/agentTeamSetup/connectAgent';
import { TEAM_TARGETS_KEY, teamLabel, useTeamTargets } from '../../features/agentTeamSetup/teamQueries';
import type { AgentTeamSetupTarget } from '../../types/agent';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { QueryLoadingState } from '../feedback/QueryState';
import { RequestErrorState } from './RequestFailureText';
import { useDraftDismissal } from '../tasks/useDraftDismissal';
import { DraftDismissalDialog } from '../tasks/DraftDismissalDialog';
import { ConnectAgentSteps, type ConnectOrigin } from './ConnectAgentSteps';

const P = 'agentTeamSetup.teamManagement';

export interface ConnectTeamLocation {
    teamKey: string | null;
    actorKey: string | null;
    creating: boolean;
}

const initialLocation: ConnectTeamLocation = { teamKey: null, actorKey: null, creating: false };

export function TeamConnect({ location, onNavigate, profileId, origin, showTitle }: {
    location?: ConnectTeamLocation;
    onNavigate?: (next: ConnectTeamLocation, options?: { replace?: boolean }) => void;
    profileId?: number;
    origin?: ConnectOrigin;
    showTitle?: boolean;
}) {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly, reason } = useReadOnly();
    const client = useQueryClient();
    const [localLocation, setLocalLocation] = useState(initialLocation);
    const route = location ?? localLocation;
    const navigate = onNavigate ?? setLocalLocation;
    const [name, setName] = useState('');
    const [creation, setCreation] = useState<{ key: string; name: string } | null>(null);
    const targets = useTeamTargets(hasAdminAccess && !readOnly);
    const teams = targets.data ?? [];
    const matches = route.actorKey ? teams.filter(team => team.members?.some(member => member.actor_key === route.actorKey)) : [];
    const selected = route.teamKey
        ? teams.find(team => team.topology_key === route.teamKey)
        : teams.length === 1 ? teams[0] : matches.length === 1 ? matches[0] : undefined;
    const activeCreation = route.creating ? creation : null;
    const key = activeCreation?.key ?? selected?.topology_key;
    const cancelCreation = () => {
        setCreation(null);
        setName('');
        navigate({ ...route, creating: false });
    };
    const guard = useDraftDismissal(cancelCreation);
    const { setDirty, setPending, pending, request } = guard;
    const onDraftChange = useCallback((dirty: boolean, busy: boolean) => {
        setDirty(dirty);
        setPending(busy);
    }, [setDirty, setPending]);
    const onCreated = (actorKey: string, actorId: number | null, revision: number) => {
        if (!activeCreation) return;
        const entry = {
            topology_key: activeCreation.key, topology_revision: revision, display_name: activeCreation.name,
            name_revision: 1, members: actorId === null ? [] : [{ actor_key: actorKey, actor_id: actorId }],
        };
        client.setQueryData<AgentTeamSetupTarget[]>(TEAM_TARGETS_KEY, current => [
            ...(current ?? []).filter(team => team.topology_key !== entry.topology_key), entry,
        ]);
        setDirty(false);
        setPending(false);
        setName('');
        setCreation(null);
        navigate({ teamKey: entry.topology_key, actorKey, creating: false }, { replace: true });
        void client.invalidateQueries({ queryKey: TEAM_TARGETS_KEY });
    };
    if (readOnly) return <p role="status">{reason ?? t('agentTeamSetup.connect.cannotEdit')}</p>;
    if (!hasAdminAccess) return <ConnectAgentSteps profileId={profileId} origin={origin} showTitle={showTitle} />;
    if (targets.isError) return <RequestErrorState error={targets.error} lead={t('agentTeamSetup.loadTeamsFailed')} onRetry={() => void targets.refetch()} />;
    if (targets.isPending) return <QueryLoadingState message={t('agentTeamSetup.loadTeams')} />;

    return <div className="space-y-5">
        {route.creating ? (
            <section aria-label={t(`${P}.create`)} className="space-y-3">
                {activeCreation ? <Button variant="secondary" disabled={pending} onClick={() => request(cancelCreation)}>{t('actions.cancel')}</Button>
                    : <form className="max-w-md space-y-3" onSubmit={event => {
                        event.preventDefault();
                        const displayName = name.trim();
                        if (displayName) setCreation({ key: `team-${newAgentIdentityNamespace()}`, name: displayName });
                    }}>
                        <Input label={t(`${P}.name`)} value={name} onChange={event => setName(event.target.value)} required maxLength={255} />
                        <div className="flex flex-wrap gap-2">
                            <Button type="submit" disabled={!name.trim()}>{t(`${P}.setUpPM`)}</Button>
                            <Button type="button" variant="secondary" onClick={cancelCreation}>{t('actions.cancel')}</Button>
                        </div>
                    </form>}
            </section>
        ) : (
            <div className="flex flex-wrap items-end gap-3">
                {teams.length > 0 ? <div className="w-full max-w-sm">
                    <Select label={t(`${P}.selector`)} value={key ?? ''} disabled={pending} onChange={event => {
                        const teamKey = event.target.value;
                        if (teamKey) request(() => navigate({
                            teamKey, creating: false, actorKey: !selected && matches.some(team => team.topology_key === teamKey) ? route.actorKey : null,
                        }));
                    }}>
                        {!key && <option value="" disabled>{t(`${P}.chooseTeam`)}</option>}
                        {teams.map(team => <option key={team.topology_key} value={team.topology_key}>{teamLabel(team, teams)}</option>)}
                    </Select>
                </div> : <p>{t(`${P}.noTeams`)}</p>}
                <Button variant={teams.length > 0 ? 'secondary' : 'primary'} disabled={pending}
                    onClick={() => request(() => navigate({ ...route, actorKey: null, creating: true }))}>{t(`${P}.create`)}</Button>
            </div>
        )}
        {route.teamKey && !selected && !route.creating && <p role="status">{t(`${P}.missingTeam`)}</p>}
        {!selected && matches.length > 1 && !route.creating && <p role="status">{t(`${P}.ambiguousHandoff`)}</p>}
        {key && (!route.creating || activeCreation) && <ConnectAgentSteps
            key={`${key}:${profileId ?? ''}`}
            topologyKey={key}
            newTeamName={activeCreation?.name}
            teamName={activeCreation?.name ?? (selected ? teamLabel(selected, teams) : undefined)}
            profileId={profileId} origin={origin} showTitle={showTitle}
            selectedActor={route.actorKey}
            onSelectActor={(actorKey, options) => navigate({ ...route, teamKey: key, actorKey }, options)}
            onCreated={onCreated}
            onDraftChange={onDraftChange}
            onTeamRemoved={() => navigate(initialLocation, { replace: true })}
        />}
        <DraftDismissalDialog guard={guard} title={t(`${P}.discardTitle`)} description={t(`${P}.discardBody`)}
            shouldBlock={({ currentLocation, nextLocation }) => {
                if (currentLocation.pathname !== nextLocation.pathname) return true;
                const current = new URLSearchParams(currentLocation.search);
                const next = new URLSearchParams(nextLocation.search);
                return ['tab', 'profileId', 'connect', 'createTeam', 'connectCreate'].some(param => current.get(param) !== next.get(param))
                    || (next.get('team') ?? next.get('connectTeam') ?? null) !==
                        (current.get('team') ?? current.get('connectTeam') ?? null)
                        && (next.get('team') ?? next.get('connectTeam')) !== key;
            }} />
    </div>;
}
