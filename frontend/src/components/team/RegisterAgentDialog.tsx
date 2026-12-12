import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useAdminView } from '../../hooks/useAdminView';
import { agentService } from '../../services/agentService';
import api from '../../services/api';
import { refreshTeamScope } from '../../services/operatingTeamService';
import { supplierQuotaService } from '../../services/supplierQuotaService';
import { teamService } from '../../services/teamService';
import type { AgentActorRole } from '../../types/agent';
import type { AgentQuotaSource } from '../../types/supplierQuota';
import { getApiErrorMessage } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { AdminLockedSurface } from '../admin/AdminLockedSurface';
import { Button } from '../common/Button';
import { ButtonLink } from '../common/ButtonLink';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { AgentQuotaSourceFields } from './AgentQuotaSourceFields';
import { hasApprovedQuota } from './quotaCoverageModel';
import { ASSIGNMENT_MODES_FOR_ROLE } from './roleAssignmentModes';

// Adoption uses the same standard scopes for each runtime role.
const ROLE_SCOPES: Record<AgentActorRole, string[]> = {
    pm: ['assignments:read', 'assignments:write', 'planning:read', 'planning:write', 'recovery:read',
        'recovery:write', 'reports:write', 'skills:read', 'tasks:read', 'team:read', 'team:write'],
    worker: ['assignments:read', 'events:write', 'runs:write', 'skills:read', 'triage:write', 'work:execute'],
    verifier: ['assignments:read', 'skills:read', 'verification:read', 'verification:write'],
};
const STABLE_KEY_PATTERN = /^[a-z0-9](?:[a-z0-9._-]{0,98}[a-z0-9])?$/;

export function RegisterAgentDialog({ onClose }: { onClose: () => void }) {
    const { t } = useTranslation();
    const client = useQueryClient();
    const { on, agentReadOnly } = useAdminView();
    const canRegister = on && !agentReadOnly;
    const [handle, setHandle] = useState('');
    const [name, setName] = useState('');
    const [role, setRole] = useState<AgentActorRole>('worker');
    const [profileId, setProfileId] = useState<number>();
    const [model, setModel] = useState('');
    const [quota, setQuota] = useState<AgentQuotaSource>({ account_id: null, free_local: false });
    // feedback-policy: query loading,error,retry,empty
    const profiles = useQuery({ queryKey: ['teamMemberProfiles'], queryFn: teamService.getProfiles, enabled: canRegister });
    // feedback-policy: query loading,error,retry,empty
    const models = useQuery({ queryKey: ['registration-model-catalog'], queryFn: () => agentService.getModelCatalog(), enabled: canRegister, retry: protectedQueryRetry });
    // feedback-policy: query loading,error,retry,empty
    const accounts = useQuery({ queryKey: ['supplier-accounts'], queryFn: supplierQuotaService.list, enabled: canRegister, retry: protectedQueryRetry });
    const options = [profiles, models, accounts];
    const error = options.find(query => query.isError)?.error;
    const roleProfiles = profiles.data?.filter(profile => profile.automation_enabled && !profile.merged_into_profile_id
        && profile.profile_kind !== 'human' && ASSIGNMENT_MODES_FOR_ROLE[role].every(mode => profile.assignment_modes.includes(mode))) ?? [];
    const eligible = roleProfiles.filter(profile => STABLE_KEY_PATTERN.test(profile.seed_key ?? ''));
    const hasInvalidSeedKey = roleProfiles.some(profile => profile.seed_key && !STABLE_KEY_PATTERN.test(profile.seed_key));
    const catalog = models.data?.filter(entry => entry.enabled) ?? [];
    const selectedModel = catalog.find(entry => entry.key === model);
    const validHandle = STABLE_KEY_PATTERN.test(handle.trim());
    const ready = canRegister && !error && validHandle && name.trim()
        && eligible.some(profile => profile.id === profileId) && selectedModel
        && hasApprovedQuota(quota, accounts.data ?? []) && (selectedModel.local_first || quota.account_id != null);
    // feedback-policy: mutation pending,inline
    const register = useMutation({
        gcTime: 0,
        mutationFn: async () => (await api.post<{ id: number; api_key: string }>('/agent/actors', {
            name: handle.trim(), display_name: name.trim(), role, profile_id: profileId, scopes: ROLE_SCOPES[role], quota,
            model_binding: { model_catalog_key: model },
        }, { skipIdentityExpiry: true })).data,
        onSuccess: () => {
            void refreshTeamScope(client);
            void client.invalidateQueries({ queryKey: ['supplier-accounts'] });
            void client.invalidateQueries({ queryKey: ['agent-actor-roster'] });
        },
    });
    const close = () => { register.reset(); onClose(); };
    return <Modal open onClose={close} closeDisabled={register.isPending} closeLabel={t('actions.close')} title={t('operatingTeams.registerAgent')}>
        {!canRegister ? <AdminLockedSurface surface="members" compact returnFocusTo="team-tab-members" /> : register.isSuccess ? (
            <div className="space-y-3">
                <p>{t('operatingTeams.registeredAgent', { name, id: register.data.id })}</p>
                <Input label={t('operatingTeams.oneTimeKey')} value={register.data.api_key} readOnly autoComplete="off" spellCheck={false}
                    onFocus={event => event.currentTarget.select()} />
                <div className="flex flex-wrap justify-end gap-2">
                    <Button type="button" variant="secondary" onClick={close}>{t('actions.close')}</Button>
                    <ButtonLink to="/team?tab=connect" onClick={close}>{t('operatingTeams.runtimeSetup')}</ButtonLink>
                </div>
            </div>
        ) : <form className="space-y-3" onSubmit={event => { event.preventDefault(); if (ready && !register.isPending) register.mutate(); }}>
            <p className="text-sm text-content-secondary">{t('operatingTeams.registrationHelp')}</p>
            {options.some(query => query.isPending) && <QueryLoadingState />}
            {Boolean(error) && <QueryErrorState error={error} onRetry={() => options.filter(query => query.isError).forEach(query => void query.refetch())} />}
            <fieldset disabled={register.isPending} className="space-y-3">
                <Input label={t('operatingTeams.actorHandle')} value={handle} onChange={event => setHandle(event.target.value)} maxLength={100} required
                    error={handle.length > 0 && !validHandle ? t('operatingTeams.invalidActorHandle') : undefined} />
                <Input label={t('operatingTeams.actorName')} value={name} onChange={event => setName(event.target.value)} maxLength={255} required />
                <Select label={t('teamPage.columns.role')} value={role} onChange={event => { setRole(event.target.value as AgentActorRole); setProfileId(undefined); }}>
                    {Object.keys(ROLE_SCOPES).map(value => <option key={value} value={value}>{t(`teamPage.roles.${value}`)}</option>)}
                </Select>
                <Select label={t('operatingTeams.agentProfile')} value={profileId ?? ''} required
                    onChange={event => setProfileId(event.target.value ? Number(event.target.value) : undefined)}>
                    <option value="">{t('teamCapacity.selectProfile')}</option>
                    {eligible.map(profile => <option key={profile.id} value={profile.id}>{profile.display_name} · {profile.seed_key} · #{profile.id}</option>)}
                </Select>
                {hasInvalidSeedKey && <p className="text-sm text-feedback-warning-foreground">{t('operatingTeams.invalidRegistrationProfiles')}</p>}
                {profiles.isSuccess && eligible.length === 0 && <p className="text-sm text-content-secondary">{t('operatingTeams.noRegistrationProfiles')}</p>}
                <Select label={t('operatingTeams.defaultModel')} value={model} required onChange={event => setModel(event.target.value)}>
                    <option value="">{t('operatingTeams.chooseModel')}</option>
                    {catalog.map(entry => <option key={entry.key} value={entry.key}>{entry.configured_model_alias} · {entry.key}</option>)}
                </Select>
                {models.isSuccess && !catalog.length && <p className="text-sm text-content-secondary">{t('operatingTeams.noRegistrationModels')}</p>}
                <AgentQuotaSourceFields accounts={accounts.data ?? []} value={quota} onChange={setQuota} />
                {selectedModel && !selectedModel.local_first && quota.account_id == null && <p className="text-sm text-content-secondary">{t('operatingTeams.remoteNeedsAccount')}</p>}
                {register.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(register.error, t('operatingTeams.registrationFailed'))}</p>}
                <div className="flex justify-end gap-2">
                    <Button type="button" variant="secondary" disabled={register.isPending} onClick={close}>{t('actions.cancel')}</Button>
                    <Button type="submit" isLoading={register.isPending} disabled={!ready || register.isPending}>{t('operatingTeams.registerAgent')}</Button>
                </div>
            </fieldset>
        </form>}
    </Modal>;
}
