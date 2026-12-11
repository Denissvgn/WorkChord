import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import {
    AGENT_RUNTIMES, RUNTIME_PRODUCT_NAMES, buildRecoveryManifest, newAgentIdentityNamespace, roleTemplate,
    runtimeOfMember, type AgentRuntime,
} from '../../features/agentTeamSetup/connectAgent';
import { parseAgentTeamMasterEditor } from '../../features/agentTeamSetup/manifest';
import { agentService } from '../../services/agentService';
import { teamService } from '../../services/teamService';
import type { AgentTeamMaster, AgentTeamMemberSpec, AgentTeamRole, AgentTeamSkillPackage, AgentTeamStartingPoints, AgentTeamStatus } from '../../types/agent';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { TeamRecordLink } from './TeamRecordLink';

const P = 'agentTeamSetup.teamManagement';
const groups = ['additional_pms', 'workers', 'verifiers'] as const;
const roles = ['pm', 'worker', 'verifier'] as const;
const modes = ['ownership', 'execution', 'verification', 'design_handoff'] as const;
type Group = typeof groups[number];
const groupForRole: Record<AgentTeamRole, Group> = { pm: 'additional_pms', worker: 'workers', verifier: 'verifiers' };
const split = (value: string) => value === '' ? [] : value.split(',');
const pinKey = (pin: AgentTeamSkillPackage) => `${pin.name}@${pin.version}:${pin.sha256}`;

const defaultPolicy = {
    minimum_execution_workers: 1,
    require_independent_verifier_when_assessed: true,
    maximum_runtime_staleness_seconds: 300,
};

function draftForForm(text: string): AgentTeamMaster | null {
    try {
        const value = parseAgentTeamMasterEditor(text);
        if (!value.controller || !Array.isArray(value.workers)
            || (value.verifiers !== undefined && !Array.isArray(value.verifiers))
            || (value.additional_pms !== undefined && !Array.isArray(value.additional_pms))) return null;
        const members = [value.controller, ...groups.flatMap(group => value[group] ?? [])];
        if (members.some(member => !member?.actor_key || !member.skill_package
            || !Array.isArray(member.assignment_modes) || !Array.isArray(member.model_binding_keys)
            || typeof member.runtime_ref !== 'string')) return null;
        return value;
    } catch {
        return null;
    }
}

function newIdentity(team: AgentTeamMaster, runtime: AgentRuntime) {
    const identity = `agent-${newAgentIdentityNamespace()}`;
    return {
        actor_name: identity,
        runtime_ref: `runtime://${runtime}/${identity}`,
        credential_ref: `${team.credential_sink_ref}/${identity}`,
    };
}

export function TeamManifestForm({ text, template, rolePackages = [], status, busy, onChange, issues }: {
    text: string;
    template?: AgentTeamMaster;
    rolePackages?: AgentTeamStartingPoints['role_packages'];
    status?: AgentTeamStatus;
    busy: boolean;
    onChange: (manifest: AgentTeamMaster) => void;
    issues: { path: string | null; message: string }[];
}) {
    const { t } = useTranslation();
    const [opened, setOpened] = useState<string | null>(null);
    // feedback-policy: query loading,error,retry,empty - preserve pinned values when an option is unavailable.
    const catalog = useQuery({ queryKey: ['agent-model-catalog', false], queryFn: () => agentService.getModelCatalog(), retry: false });
    // feedback-policy: query loading,error,retry,empty - the draft retains its current profile and shows a retry.
    const profiles = useQuery({ queryKey: ['team-member-profiles'], queryFn: () => teamService.getProfiles(), retry: false });
    const draft = draftForForm(text);
    if (!draft) return <p role="status">{t(`${P}.invalidForm`)}</p>;
    const policy = { ...defaultPolicy, ...draft.readiness_policy };
    const field = (path: string) => t(`${P}.fields.${path}`);
    const errorAt = (path: string) => issues.find(issue =>
        issue.path === path || issue.path?.startsWith(path + '.') || issue.path?.startsWith(path + '['))?.message;
    const names = new Map((profiles.data ?? []).filter(profile => profile.seed_key && profile.automation_enabled && profile.profile_kind !== 'human')
        .map(profile => [profile.seed_key!, profile.display_name]));
    const models = catalog.data?.filter(model => model.enabled) ?? [];
    const roleLabel = (role: AgentTeamRole) => role === 'pm' ? t(`${P}.additionalPM`) : t(`agentTeamSetup.connect.roles.${role}.name`);

    const editMember = (group: Group | 'controller', member: AgentTeamMemberSpec, next?: AgentTeamMemberSpec) => {
        if (group === 'controller') {
            if (next) onChange({ ...draft, controller: next });
            return;
        }
        const destination = next ? groupForRole[next.role] : group;
        const edited = { ...draft, [group]: (draft[group] ?? []).flatMap(row => {
            if (row.actor_key !== member.actor_key) return [row];
            return next && destination === group ? [next] : [];
        }) };
        if (next && destination !== group) edited[destination] = [...(edited[destination] ?? []), next];
        if (edited.additional_pms?.length) edited.schema_version = 'agent-team-master-v2';
        onChange(edited);
    };
    const addMember = (role: AgentTeamRole) => {
        const defaults = roleTemplate(template, role);
        if (!defaults) return;
        const identity = newIdentity(draft, runtimeOfMember(defaults));
        const member = { ...structuredClone(defaults), ...identity, actor_key: identity.actor_name };
        const group = groupForRole[role];
        setOpened(member.actor_key);
        onChange({
            ...draft, schema_version: role === 'pm' ? 'agent-team-master-v2' : draft.schema_version,
            [group]: [...(draft[group] ?? []), member],
        });
    };
    const renderMember = (group: Group | 'controller', member: AgentTeamMemberSpec, path: string) => {
        const edit = (values: Partial<AgentTeamMemberSpec>) => editMember(group, member, { ...member, ...values });
        const statusRow = status?.members.find(row => row.actor_key === member.actor_key);
        const pins = rolePackages.filter(pin => pin.role === member.role);
        const selectedPin = pinKey(member.skill_package);
        const runtime = runtimeOfMember(member);
        const profileOptions = new Map(names);
        if (!profileOptions.has(member.profile_key)) profileOptions.set(member.profile_key, member.profile_key);
        return <details key={member.actor_key} open={opened === member.actor_key || Boolean(errorAt(path))}
            onToggle={event => {
                if (event.currentTarget.open) setOpened(member.actor_key);
                else setOpened(current => current === member.actor_key ? null : current);
            }} className="rounded-md border border-border p-3">
            <summary className="cursor-pointer wrap-break-word font-medium">{member.display_name || member.actor_key} · {group === 'controller' ? t(`${P}.primary`) : roleLabel(member.role)}</summary>
            <div className="mt-3 space-y-3">
                <div className="grid gap-3 md:grid-cols-2">
                    <Input label={field('display_name')} value={member.display_name ?? ''} maxLength={255} required error={errorAt(`${path}.display_name`)}
                        onChange={event => edit({ display_name: event.target.value })} />
                    {group !== 'controller' && <Select label={field('role')} value={member.role} error={errorAt(`${path}.role`)}
                        onChange={event => {
                            const role = event.target.value as AgentTeamRole;
                            const defaults = roleTemplate(template, role);
                            if (defaults) edit({ ...newIdentity(draft, runtime), role, scope_preset: defaults.scope_preset,
                                skill_package: defaults.skill_package, profile_key: defaults.profile_key, assignment_modes: defaults.assignment_modes });
                        }}>
                        {roles.map(role => <option key={role} value={role} disabled={role !== member.role && !roleTemplate(template, role)}>{roleLabel(role)}</option>)}
                    </Select>}
                    <Select label={field('profile_key')} value={member.profile_key} error={errorAt(`${path}.profile_key`)}
                        onChange={event => edit({ profile_key: event.target.value })}>
                        {[...profileOptions].map(([key, name]) => <option key={key} value={key}>{name}</option>)}
                    </Select>
                    <Select label={field('skill_package')} value={selectedPin} error={errorAt(`${path}.skill_package`)}
                        help={<span className="break-all">{member.skill_package.sha256}</span>} onChange={event => {
                            const pin = pins.find(item => pinKey(item) === event.target.value);
                            if (pin) edit({ skill_package: { name: pin.name, version: pin.version, sha256: pin.sha256 } });
                        }}>
                        {!pins.some(pin => pinKey(pin) === selectedPin) && <option value={selectedPin}>{member.skill_package.name} {member.skill_package.version}</option>}
                        {pins.map(pin => <option key={pinKey(pin)} value={pinKey(pin)}>{pin.name} {pin.version} · {pin.sha256.slice(0, 12)}</option>)}
                    </Select>
                    <Select label={field('runtime')} value={runtime} onChange={event => edit(newIdentity(draft, event.target.value as AgentRuntime))}>
                        {AGENT_RUNTIMES.map(value => <option key={value} value={value}>{RUNTIME_PRODUCT_NAMES[value] ?? t(`agentTeamSetup.connect.runtimes.${value}`)}</option>)}
                    </Select>
                </div>
                <fieldset className="space-y-2">
                    <legend className="font-medium">{field('assignment_modes')}</legend>
                    {modes.map(mode => <label key={mode} className="flex items-center gap-2"><input type="checkbox"
                        checked={member.assignment_modes.includes(mode)} onChange={event => edit({
                            assignment_modes: event.target.checked ? [...member.assignment_modes, mode] : member.assignment_modes.filter(item => item !== mode),
                        })} />{t(`${P}.modes.${mode}`)}</label>)}
                    {errorAt(`${path}.assignment_modes`) && <p role="alert">{errorAt(`${path}.assignment_modes`)}</p>}
                </fieldset>
                <fieldset className="space-y-2">
                    <legend className="font-medium">{field('model_binding_keys')}</legend>
                    <Select label={field('default_model_binding_key')} value={member.default_model_binding_key}
                        error={errorAt(`${path}.default_model_binding_key`)} onChange={event => edit({ default_model_binding_key: event.target.value })}>
                        {member.model_binding_keys.map(key => <option key={key} value={key}>{key}</option>)}
                    </Select>
                    {member.model_binding_keys.map(key => <div key={key} className="flex flex-wrap items-end gap-2">
                        <div className="min-w-0 flex-1">
                            <Input label={t(`${P}.fields.declared_tool_tags`, { key })} value={member.declared_tool_tags?.[key]?.join(',') ?? ''}
                                error={errorAt(`${path}.declared_tool_tags.${key}`)} onChange={event => {
                                    const tags = { ...member.declared_tool_tags };
                                    if (event.target.value) tags[key] = split(event.target.value);
                                    else delete tags[key];
                                    edit({ declared_tool_tags: tags });
                                }} />
                        </div>
                        <Button variant="secondary" disabled={member.model_binding_keys.length <= 1} onClick={() => {
                            const remaining = member.model_binding_keys.filter(item => item !== key);
                            const tags = { ...member.declared_tool_tags };
                            delete tags[key];
                            edit({ model_binding_keys: remaining, declared_tool_tags: tags,
                                default_model_binding_key: member.default_model_binding_key === key ? remaining[0] : member.default_model_binding_key });
                        }}>{t(`${P}.removeBinding`, { key })}</Button>
                    </div>)}
                    <Select label={t(`${P}.addBinding`)} value="" error={errorAt(`${path}.model_binding_keys`)}
                        onChange={event => edit({ model_binding_keys: [...member.model_binding_keys, event.target.value] })}>
                        <option value="" disabled>{t(`${P}.addBinding`)}</option>
                        {models.filter(model => !member.model_binding_keys.includes(model.key)).map(model =>
                            <option key={model.key} value={model.key}>{model.configured_model_alias} · {model.key}</option>)}
                    </Select>
                </fieldset>
                <details className="space-y-2">
                    <summary className="cursor-pointer font-medium">{t(`${P}.memberDetails`)}</summary>
                    <Input label={field('actor_key')} value={member.actor_key} readOnly />
                    <Input label={field('scope_preset')} value={member.scope_preset} readOnly />
                    {(['actor_name', 'runtime_ref', 'credential_ref'] as const).map(prop => <Input
                        key={prop} label={field(prop)} value={member[prop] ?? ''} error={errorAt(`${path}.${prop}`)}
                        onChange={event => edit({ [prop]: event.target.value })} />)}
                    <Button variant="secondary" onClick={() => edit(newIdentity(draft, runtime))}>{t(`${P}.replaceIdentity`)}</Button>
                    {(statusRow?.credential_delivery_state === 'uncertain' || statusRow?.credential_delivery_state === 'pending') && (
                        <Button variant="secondary" onClick={() => {
                            const recovery = buildRecoveryManifest(draft, member.actor_key);
                            if (recovery) onChange(recovery.manifest);
                        }}>{t(`${P}.recoverCredential`)}</Button>
                    )}
                </details>
                <div className="flex flex-wrap gap-3">
                    {statusRow?.actor_id && <TeamRecordLink target={{ tab: 'members', actorId: statusRow.actor_id }}>{t(`${P}.memberRecord`)}</TeamRecordLink>}
                    {group !== 'controller' && <Button variant="secondary" onClick={() => editMember(group, member)}>{t(`${P}.removeMember`)}</Button>}
                </div>
            </div>
        </details>;
    };

    const options = [catalog, profiles];
    return <fieldset disabled={busy} className="min-w-0 space-y-5">
        {options.some(query => query.isPending) && <QueryLoadingState message={t(`${P}.loadOptions`)} />}
        {options.some(query => query.isError) && <QueryErrorState message={t(`${P}.optionsError`)}
            onRetry={() => options.filter(query => query.isError).forEach(query => { void query.refetch(); })} />}
        <section className="space-y-3">
            <h4 className="font-semibold">{t(`${P}.connection`)}</h4>
            {(['server_url', 'credential_sink_ref'] as const).map(prop => <Input key={prop} label={field(prop)}
                value={draft[prop] ?? ''} required error={errorAt(prop)} onChange={event => onChange({ ...draft, [prop]: event.target.value })} />)}
            <Input label={field('required_server_features')} value={draft.required_server_features?.join(',') ?? ''}
                required error={errorAt('required_server_features')} onChange={event => onChange({ ...draft, required_server_features: split(event.target.value) })} />
        </section>
        <section className="space-y-3">
            <h4 className="font-semibold">{t(`${P}.readiness`)}</h4>
            <div className="grid gap-3 md:grid-cols-2">
                {(['minimum_execution_workers', 'maximum_runtime_staleness_seconds'] as const).map(prop => <Input
                    key={prop} label={field(prop)} type="number" step={1} value={policy[prop] || ''} error={errorAt(`readiness_policy.${prop}`)}
                    min={prop === 'minimum_execution_workers' ? 1 : 30} max={prop === 'minimum_execution_workers' ? 64 : 86400}
                    onChange={event => onChange({ ...draft, readiness_policy: { ...policy, [prop]: Number(event.target.value) } })} />)}
            </div>
            <label className="flex items-center gap-2">
                <input type="checkbox" checked={policy.require_independent_verifier_when_assessed}
                    onChange={event => onChange({ ...draft, readiness_policy: { ...policy, require_independent_verifier_when_assessed: event.target.checked } })} />
                {field('require_independent_verifier_when_assessed')}
            </label>
        </section>
        <section className="space-y-3">
            <h4 className="font-semibold">{t(`${P}.members`)}</h4>
            {renderMember('controller', draft.controller, 'controller')}
            {groups.flatMap(group => (draft[group] ?? []).map((member, index) => renderMember(group, member, `${group}[${index}]`)))}
            <Select label={t(`${P}.addMember`)} value="" disabled={!template} onChange={event => addMember(event.target.value as AgentTeamRole)}>
                <option value="" disabled>{t(`${P}.addMember`)}</option>
                {roles.map(role => <option key={role} value={role} disabled={!roleTemplate(template, role)}>{roleLabel(role)}</option>)}
            </Select>
        </section>
    </fieldset>;
}
