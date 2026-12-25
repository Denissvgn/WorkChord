import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useRequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { useRefocusAfterRefusal } from '../../features/agentTeamSetup/useRefocusAfterRefusal';
import { TEAM_TARGETS_KEY, teamLabel, useTeamTargets } from '../../features/agentTeamSetup/teamQueries';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { agentService } from '../../services/agentService';
import type { AgentTeamSetupTarget } from '../../types/agent';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { QueryLoadingState } from '../feedback/QueryState';
import { RequestErrorState, RequestFailureText } from './RequestFailureText';
import AgentManifestWorkflow from './AgentManifestWorkflow';
import { TeamRecordLink } from './TeamRecordLink';

const P = 'agentTeamSetup.teamManagement';

function TeamNameEditor({ team }: { team: AgentTeamSetupTarget }) {
    const { t } = useTranslation();
    const describe = useRequestFailure();
    const client = useQueryClient();
    const [draft, setDraft] = useState<{ name: string; revision: number } | null>(null);
    const display = team.display_name ?? team.topology_key;
    // feedback-policy: mutation pending,inline - keep the name in the form after refusal and show the newer saved name.
    const rename = useMutation({
        mutationFn: ({ name, revision }: NonNullable<typeof draft>) => agentService.renameAgentTeam(team.topology_key, name, revision),
        onSuccess: saved => {
            client.setQueryData<AgentTeamSetupTarget[]>(TEAM_TARGETS_KEY, current => current?.map(row =>
                row.topology_key === team.topology_key ? { ...row, ...saved } : row));
            setDraft(null);
        },
        onError: () => { refocus.refuse(); void client.invalidateQueries({ queryKey: TEAM_TARGETS_KEY }); },
    });
    const refocus = useRefocusAfterRefusal(rename.isPending);
    if (!draft) return <Button variant="secondary" onClick={() => {
        rename.reset();
        setDraft({ name: display, revision: team.name_revision ?? 1 });
    }}>{t(`${P}.rename`)}</Button>;

    return <form className="max-w-md space-y-3" onSubmit={event => {
        event.preventDefault();
        if (!draft.name.trim() || rename.isPending) return;
        refocus.remember();
        rename.mutate({ ...draft, name: draft.name.trim() });
    }}>
        <Input label={t(`${P}.name`)} value={draft.name} required maxLength={255} disabled={rename.isPending}
            onChange={event => setDraft({ ...draft, name: event.target.value })} />
        {rename.isError && <div role="alert" className="space-y-1"><RequestFailureText lead={t(`${P}.renameFailed`)} failure={describe(rename.error, true)} /></div>}
        {draft.revision !== (team.name_revision ?? 1) && <div className="space-y-2" role="status">
            <p>{t(`${P}.currentName`, { name: display })}</p>
            <Button type="button" variant="secondary" onClick={() => {
                rename.reset();
                setDraft({ ...draft, revision: team.name_revision ?? 1 });
            }}>{t(`${P}.reviewNewName`)}</Button>
        </div>}
        <div className="flex flex-wrap gap-2">
            <Button type="submit" isLoading={rename.isPending}
                disabled={!draft.name.trim() || display === draft.name.trim() || draft.revision !== (team.name_revision ?? 1)}>{t(`${P}.saveName`)}</Button>
            <Button type="button" variant="secondary" disabled={rename.isPending} onClick={() => setDraft(null)}>{t('actions.cancel')}</Button>
        </div>
    </form>;
}

export function AgentTeams({ teamKey, onTeamRemoved }: { teamKey?: string; onTeamRemoved: () => void }) {
    const { t } = useTranslation();
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly } = useReadOnly();
    const canManage = hasAdminAccess && !readOnly;
    const targets = useTeamTargets(canManage);
    if (!canManage) return <AdminLockedSurface surface="setup" />;
    if (targets.isError) return <RequestErrorState error={targets.error} lead={t('agentTeamSetup.loadTeamsFailed')} onRetry={() => void targets.refetch()} />;
    if (targets.isPending) return <QueryLoadingState message={t('agentTeamSetup.loadTeams')} />;
    const teams = targets.data;
    const selected = teamKey ? teams.find(team => team.topology_key === teamKey) : undefined;

    if (selected) return <div key={selected.topology_key} className="space-y-4">
        <TeamRecordLink target={{ tab: 'teams' }}>{t(`${P}.allTeams`)}</TeamRecordLink>
        <div className="space-y-2">
            <h2 className="text-xl font-semibold wrap-break-word">{teamLabel(selected, teams)}</h2>
            <p className="text-sm text-content-secondary wrap-break-word">{t(`${P}.teamKey`, { key: selected.topology_key })}</p>
            <div className="flex flex-wrap items-center gap-3">
                <TeamRecordLink target={{ tab: 'connect', team: selected.topology_key }}>{t('teamPage.connectAgent')}</TeamRecordLink>
                <TeamNameEditor team={selected} />
            </div>
        </div>
        <AgentManifestWorkflow embedded structured scoped recoverTeamKey={selected.topology_key} onTeamRemoved={onTeamRemoved} />
    </div>;

    return <section aria-label={t(`${P}.allTeams`)} className="space-y-4">
        {teamKey && <p role="status">{t(`${P}.missingTeam`)}</p>}
        <TeamRecordLink target={{ tab: 'connect', createTeam: 1 }}>{t(`${P}.create`)}</TeamRecordLink>
        {teams.length ? <ul className="divide-y divide-border rounded-md border border-border">
            {teams.map(team => <li className="flex flex-wrap items-center justify-between gap-3 p-4" key={team.topology_key}>
                <span className="min-w-0 wrap-break-word font-medium">{teamLabel(team, teams)}</span>
                <div className="flex flex-wrap gap-3">
                    <TeamRecordLink target={{ tab: 'teams', team: team.topology_key }}>{t(`${P}.settings`)}</TeamRecordLink>
                    <TeamRecordLink target={{ tab: 'connect', team: team.topology_key }}>{t('teamPage.connectAgent')}</TeamRecordLink>
                </div>
            </li>)}
        </ul> : <p>{t(`${P}.noTeams`)}</p>}
    </section>;
}
