import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import { projectService } from '../../services/projectService';
import type { AgentTeamStatus } from '../../types/agent';
import { Button } from '../common/Button';
import { Select } from '../common/Select';
import { useRequestFailure } from '../../features/agentTeamSetup/requestFailure';
import { useRefocusAfterRefusal } from '../../features/agentTeamSetup/useRefocusAfterRefusal';
import { QueryLoadingState } from '../feedback/QueryState';
import { RequestErrorState, RequestFailureText } from './RequestFailureText';
import { actorIdentityLabel } from './directoryModel';

const p = 'agentTeamSetup.pm';

export function PMProjectOwnership({ status }: { status: AgentTeamStatus }) {
    const { t } = useTranslation();
    const [expanded, setExpanded] = useState(false);
    if (!status.topology_key || !status.topology_revision || !status.members.some(row => row.primary_pm === false && row.configured)) return null;
    return <details className="space-y-3 border-t border-border pt-3" onToggle={event => setExpanded(event.currentTarget.open)}>
        <summary className="cursor-pointer text-sm font-semibold">{t(`${p}.projects`)}</summary>
        {expanded && <PMProjects status={status} topology={status.topology_key} revision={status.topology_revision} />}
    </details>;
}

function PMProjects({ status, topology, revision }: { status: AgentTeamStatus; topology: string; revision: number }) {
    const { t } = useTranslation();
    const describe = useRequestFailure();
    const queryClient = useQueryClient();
    const [projectId, setProjectId] = useState<number | null>(null);
    const [choice, setChoice] = useState<string | null>(null);
    const [primaryChoice, setPrimaryChoice] = useState('');
    // feedback-policy: query loading,error,retry,empty
    const projects = useQuery({ queryKey: ['projects'], queryFn: projectService.getAll, retry: false });
    // feedback-policy: query loading,error,retry,empty
    const owners = useQuery({
        queryKey: ['agent-team-setup', 'project-owners', topology],
        queryFn: () => agentService.getPMProjectOwners(topology),
        retry: false,
    });
    const refresh = () => queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] });
    // feedback-policy: mutation pending,inline
    const save = useMutation({
        mutationFn: ({ id, key, version }: { id: number; key: string | null; version: number }) =>
            agentService.setPMProjectOwner(topology, id, key, version, revision),
        onSuccess: async () => { setChoice(null); await refresh(); },
        onError: () => { refocus.refuse(); void refresh(); },
    });
    // feedback-policy: mutation pending,inline
    const transfer = useMutation({
        mutationFn: (key: string) => agentService.transferPrimaryPM(topology, key, revision),
        onSuccess: async () => { setPrimaryChoice(''); await refresh(); },
        onError: () => { refocus.refuse(); void refresh(); },
    });
    const managers = status.members.filter(member => member.role === 'pm' && member.configured);
    const additionalPMs = managers.filter(row => !row.primary_pm);
    const name = (key?: string | null) => {
        const member = managers.find(row => key ? row.actor_key === key : row.primary_pm);
        return member ? actorIdentityLabel({ displayName: member.display_name, actorName: member.actor_name }) : key || t(`${p}.primary`);
    };
    const waiting = save.isPending || transfer.isPending;
    const refocus = useRefocusAfterRefusal(waiting);
    const currentProject = projectId ?? projects.data?.[0]?.id;
    const owner = owners.data?.find(row => row.project_id === currentProject);
    const target = choice ?? owner?.actor_key ?? '';
    return <div className="max-w-3xl space-y-4 pb-2 text-sm">
        <p>{t(`${p}.currentPrimary`, { name: name() })}</p>
        {projects.isPending || owners.isPending ? <QueryLoadingState message={t('common.loading')} />
            : projects.isError || owners.isError ? <RequestErrorState error={projects.error ?? owners.error}
                lead={t(`${p}.loadProjectsFailed`)} onRetry={() => { void projects.refetch(); void owners.refetch(); }} headingLevel={3} />
                : !projects.data.length ? <p>{t(`${p}.noProjects`)}</p> : <>
                    <p className="text-content-secondary">{t(`${p}.projectHelp`)}</p>
                    <div className="grid gap-2 sm:grid-cols-2">
                        <Select label={t(`${p}.project`)} value={currentProject ?? ''} disabled={waiting} onChange={event => {
                            setProjectId(Number(event.target.value)); setChoice(null); save.reset();
                        }}>
                            {projects.data.map(project => <option key={project.id} value={project.id}>{project.name}</option>)}
                        </Select>
                        <Select label={t(`${p}.owner`)} value={target} disabled={waiting} onChange={event => {
                            setChoice(event.target.value); save.reset();
                        }}>
                            <option value="">{t(`${p}.primaryDefault`, { name: name() })}</option>
                            {additionalPMs.map(row => <option key={row.actor_key} value={row.actor_key}
                                disabled={row.lifecycle_state === 'disabled'}>{name(row.actor_key)}</option>)}
                            {owner?.actor_key && !additionalPMs.some(row => row.actor_key === owner.actor_key)
                                && <option value={owner.actor_key} disabled={!managers.some(row => row.actor_key === owner.actor_key)}>
                                    {name(owner.actor_key)}
                                </option>}
                        </Select>
                    </div>
                    <p>{t(`${p}.currentOwner`, { name: name(owner?.actor_key) })}</p>
                    <Button type="button" variant="secondary" disabled={waiting || !currentProject || target === (owner?.actor_key ?? '')}
                        onClick={() => {
                            if (!currentProject) return;
                            refocus.remember();
                            save.mutate({ id: currentProject, key: target || null, version: owner?.revision ?? 0 });
                        }}>
                        {t(save.isPending ? `${p}.savingOwner` : `${p}.saveOwner`)}
                    </Button>
                    {save.isError && <div role="alert" className="space-y-1 text-feedback-danger-foreground">
                        <RequestFailureText lead={t(`${p}.ownerFailed`)} failure={describe(save.error, true)} />
                    </div>}
                    {save.isSuccess && <p role="status">{t(`${p}.ownerSaved`)}</p>}
                </>}
        <details className="space-y-2 border-t border-border pt-3">
            <summary className="cursor-pointer font-medium">{t(`${p}.transfer`)}</summary>
            <p className="text-content-secondary">{t(`${p}.transferHelp`)}</p>
            <Select label={t(`${p}.newPrimary`)} value={primaryChoice} disabled={waiting}
                onChange={event => { setPrimaryChoice(event.target.value); transfer.reset(); }}>
                <option value="">{t(`${p}.selectPM`)}</option>
                {additionalPMs.filter(row => row.enabled && row.lifecycle_state === 'runtime_ready').map(row => <option key={row.actor_key}
                    value={row.actor_key}>{name(row.actor_key)}</option>)}
            </Select>
            <Button type="button" variant="secondary" disabled={waiting || !primaryChoice} onClick={() => { refocus.remember(); transfer.mutate(primaryChoice); }}>
                {t(transfer.isPending ? `${p}.transferring` : `${p}.transfer`)}
            </Button>
            {transfer.isError && <div role="alert" className="space-y-1 text-feedback-danger-foreground">
                <RequestFailureText lead={t(`${p}.transferFailed`)} failure={describe(transfer.error, true)} />
            </div>}
            {transfer.isSuccess && <p role="status">{t(`${p}.primaryTransferred`)}</p>}
        </details>
    </div>;
}
