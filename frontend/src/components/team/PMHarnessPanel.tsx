import { useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { agentService } from '../../services/agentService';
import { AGENT_RUNTIMES, RUNTIME_PRODUCT_NAMES, SETUP_GUIDE_URL, type AgentRuntime } from '../../features/agentTeamSetup/connectAgent';
import { getApiErrorMessage } from '../../utils/apiError';
import { formatDateTime } from '../../utils/formatDate';
import type { PMHarnessAttach, PMHarnessHandoff } from '../../types/agent';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { CopyableBlock } from './CopyableBlock';

const p = 'agentTeamSetup.pm';
const quote = (value: string) => "'" + value.replaceAll("'", "'\\''") + "'";

export function PMHarnessPanel({ actorId, actorName, server, accountName }: {
    actorId: number;
    actorName: string;
    server: string;
    accountName?: string;
}) {
    const { t } = useTranslation();
    const [expanded, setExpanded] = useState(false);
    return <details className="space-y-3 border-t border-border pt-3" onToggle={event => setExpanded(event.currentTarget.open)}>
        <summary className="cursor-pointer text-sm font-semibold">{t(`${p}.harnesses`, { name: actorName })}</summary>
        {expanded && <PMHarnesses actorId={actorId} actorName={actorName} server={server} accountName={accountName} />}
    </details>;
}

function PMHarnesses({ actorId, actorName, server, accountName }: {
    actorId: number; actorName: string; server: string; accountName?: string;
}) {
    const { t, i18n } = useTranslation();
    const queryClient = useQueryClient();
    const [label, setLabel] = useState('');
    const [kind, setKind] = useState<AgentRuntime>('codex');
    const [binding, setBinding] = useState('');
    const [handoff, setHandoff] = useState<PMHarnessHandoff | null>(null);
    const [confirm, setConfirm] = useState<string | null>(null);
    const attempt = useRef<{ input: string; ref: string } | null>(null);
    // feedback-policy: query loading,error,retry,empty
    const harnesses = useQuery({
        queryKey: ['agent-team-setup', 'pm-harnesses', actorId],
        queryFn: () => agentService.getPMHarnesses(actorId),
        retry: false,
    });
    const refresh = async () => {
        await queryClient.invalidateQueries({ queryKey: ['agent-team-setup'] });
    };
    // feedback-policy: mutation pending,inline
    const attach = useMutation({
        mutationFn: (data: PMHarnessAttach) => agentService.attachPMHarness(actorId, data),
        onSuccess: async result => { attempt.current = null; setHandoff(result); setLabel(''); await refresh(); },
    });
    // feedback-policy: mutation pending,inline
    const revoke = useMutation({
        mutationFn: (id: string) => agentService.revokePMHarness(actorId, id),
        onSuccess: async (_, id) => {
            setConfirm(null);
            if (id === handoff?.installation_id) setHandoff(null);
            await refresh();
        },
    });
    const bindingKey = binding || harnesses.data?.model_binding_keys[0] || '';
    const pending = attach.isPending || revoke.isPending;
    if (harnesses.isPending) return <QueryLoadingState message={t('common.loading')} />;
    if (harnesses.isError) return <QueryErrorState error={harnesses.error} message={t(`${p}.loadHarnessesFailed`)}
        onRetry={() => void harnesses.refetch()} headingLevel={3} />;
    const { data } = harnesses;
    const active = data.installations.find(row => row.id === data.active_installation_id);
    const runtimeName = (value: string) => RUNTIME_PRODUCT_NAMES[value as AgentRuntime]
        ?? (AGENT_RUNTIMES.includes(value as AgentRuntime) ? t(`agentTeamSetup.connect.runtimes.${value}`) : value);
    return <div className="space-y-4 pb-1 text-sm">
        <div className="flex flex-wrap items-center justify-between gap-2">
            <p role="status">{active
                ? t(`${p}.activeUntil`, { name: active.label, time: formatDateTime(data.expires_at, i18n.language) })
                : t(`${p}.${data.sessions_required ? 'noWriter' : 'legacyConnection'}`)}</p>
            <Button size="sm" variant="secondary" disabled={harnesses.isFetching || pending}
                onClick={() => void harnesses.refetch()}>{t(`${p}.refresh`)}</Button>
        </div>
        {data.installations.length > 0 && <ul className="divide-y divide-border">
            {data.installations.map(row => {
                const state = row.revoked_at ? 'revoked' : row.current
                    ? (row.id === data.active_installation_id ? 'active' : 'standby')
                    : row.acknowledged_at ? 'stale' : 'enrollment';
                return <li key={row.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 py-2">
                    <div className="min-w-0 flex-1 basis-44 break-words">
                        <p className="font-medium">{row.label}</p>
                        <p className="text-content-secondary">{runtimeName(row.kind)} · {t(`${p}.state.${state}`)}</p>
                        {row.last_seen_at && <p className="text-content-secondary">
                            {t(`${p}.lastContact`, { time: formatDateTime(row.last_seen_at, i18n.language) })}
                        </p>}
                    </div>
                    {!row.revoked_at && (confirm === row.id ? <>
                        <Button size="sm" variant="danger" disabled={pending} onClick={() => revoke.mutate(row.id)}>{t(`${p}.revoke`)}</Button>
                        <Button size="sm" variant="secondary" disabled={pending} onClick={() => setConfirm(null)}>{t('common.cancel')}</Button>
                    </> : <Button size="sm" variant="secondary" disabled={pending}
                        aria-label={t(`${p}.revokeNamed`, { name: row.label })}
                        onClick={() => { revoke.reset(); setConfirm(row.id); }}>{t(`${p}.revoke`)}</Button>)}
                </li>;
            })}
        </ul>}
        {revoke.isError && <p role="alert" className="text-feedback-danger-foreground">{getApiErrorMessage(revoke.error, t(`${p}.revokeFailed`))}</p>}
        <form className="space-y-3" onSubmit={event => {
            event.preventDefault();
            if (pending || !label.trim() || !data.model_binding_keys.includes(bindingKey)) return;
            const fields = { label: label.trim(), kind, model_binding_key: bindingKey, supplier_account_id: data.supplier_account_id };
            const input = JSON.stringify(fields);
            if (attempt.current?.input !== input) {
                const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), value => value.toString(16).padStart(2, '0')).join('');
                attempt.current = { input, ref: `runtime://${kind}/${id}` };
            }
            attach.mutate({ ...fields, runtime_ref: attempt.current.ref });
        }}>
            <fieldset disabled={pending} className="space-y-2">
                <legend className="font-semibold">{t(`${p}.attach`)}</legend>
                <Input label={t(`${p}.label`)} value={label} onChange={event => setLabel(event.target.value)} maxLength={120} required />
                <div className="grid gap-2 sm:grid-cols-2">
                    <Select label={t(`${p}.runtime`)} value={kind} onChange={event => setKind(event.target.value as AgentRuntime)}>
                        {AGENT_RUNTIMES.map(value => <option key={value} value={value}>{runtimeName(value)}</option>)}
                    </Select>
                    <Select label={t(`${p}.binding`)} value={bindingKey} onChange={event => setBinding(event.target.value)}>
                        {data.model_binding_keys.length === 0 && <option value="">{t(`${p}.noBindings`)}</option>}
                        {data.model_binding_keys.map(key => <option key={key} value={key}>{key}</option>)}
                    </Select>
                </div>
            </fieldset>
            <p className="text-content-secondary">{data.supplier_account_id === null ? t(`${p}.noAccount`)
                : t(`${p}.account`, { account: accountName ?? data.supplier_account_id })}</p>
            <Button type="submit" variant="secondary" disabled={pending || !label.trim() || !data.model_binding_keys.includes(bindingKey)}>
                {t(attach.isPending ? `${p}.attaching` : `${p}.attach`)}
            </Button>
            {attach.isError && <p role="alert" className="text-feedback-danger-foreground">{getApiErrorMessage(attach.error, t(`${p}.attachFailed`))}</p>}
        </form>
        {handoff && <div className="space-y-2 border-t border-border pt-3">
            <p role="status">{t(`${p}.grantDelivered`, { time: formatDateTime(handoff.expires_at, i18n.language) })}</p>
            <p className="text-content-secondary">{t(`${p}.privatePaths`)}</p>
            <CopyableBlock actor={actorName} label={t(`${p}.enroll`)} text={[
                '.venv/bin/python scripts/api_keys/pm_harness.py enroll \\',
                `  --server ${quote(server)} --pm-key-file "$WORKCHORD_PM_KEY_FILE" \\`,
                `  --grant-file "$WORKCHORD_CREDENTIAL_DIR"/${quote(handoff.credential_filename)} \\`,
                `  --handoff-digest ${quote(handoff.handoff_digest)} \\`,
                `  --connection-file "$WORKCHORD_CREDENTIAL_DIR/pm-${handoff.installation_id}.json"`,
            ].join('\n')} />
            <a className="text-action underline" href={`${SETUP_GUIDE_URL}#switch-the-writing-harness`}>
                {t(`${p}.activationGuide`)}
            </a>
        </div>}
    </div>;
}
