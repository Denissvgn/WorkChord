import axios from 'axios';
import type { RuleItem } from './manifestLocations';
import type { AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamRole, AgentTeamSkillPackage, AgentTeamStartingPoints, AgentTeamStatus } from '../../types/agent';
import { assertAgentTeamMasterSecretFree } from './manifest';

export const AGENT_RUNTIMES = ['claude-code', 'codex', 'antigravity', 'pi', 'other'] as const;
export type AgentRuntime = (typeof AGENT_RUNTIMES)[number];
/** Product names are not translated; the other runtimes take their label from the catalog. */
export const RUNTIME_PRODUCT_NAMES: Partial<Record<AgentRuntime, string>> = { 'claude-code': 'Claude Code', codex: 'Codex', antigravity: 'Antigravity' };

/** Stored with the new member, so the record reads the same in every interface language. */
const runtimeRecordNames: Record<AgentRuntime, string> = {
    'claude-code': 'Claude Code', codex: 'Codex', antigravity: 'Antigravity', pi: 'Pi', other: 'Agent',
};
const roleRecordNames: Record<AgentTeamRole, string> = { pm: 'PM', worker: 'Worker', verifier: 'Reviewer' };

export const teamMembers = (manifest: AgentTeamMaster) => [manifest.controller, ...(manifest.additional_pms ?? []), ...manifest.workers, ...manifest.verifiers];

/** A declared member the server reports as not configured: kept in the manifest but never created. */
const isPending = (key: string, status: AgentTeamStatus) => status.members.some(item => item.actor_key === key && !item.configured);

const archivedMember = (spec: AgentTeamMemberSpec, status: AgentTeamStatus) => status.members.find(
    member => member.actor_key === spec.actor_key && member.actor_name === spec.actor_name
        && member.actor_id !== null && member.directory_archived,
);

/**
 * The primary seat can be declared before it is configured.
 */
export const hasPM = (current: AgentTeamMaster | null, status: AgentTeamStatus) => Boolean(
    status.members.some(member => member.role === 'pm' && member.configured && member.primary_pm !== false && !member.directory_archived)
    || (current?.controller && !isPending(current.controller.actor_key, status) && !archivedMember(current.controller, status)),
);

/**
 * Who fills the primary seat of the active topology: the configured primary PM the team status reports, else the
 * manifest's controller when it is not a pending declaration. Null when nobody does.
 */
export const currentPM = (current: AgentTeamMaster | null, status: AgentTeamStatus): { displayName: string; actorName: string } | null => {
    const member = status.members.find(item => item.role === 'pm' && item.configured && item.primary_pm !== false && !item.directory_archived);
    if (member) return { displayName: member.display_name, actorName: member.actor_name };
    const controller = current?.controller;
    return controller && !isPending(controller.actor_key, status) && !archivedMember(controller, status)
        ? { displayName: controller.display_name, actorName: controller.actor_name } : null;
};

/** True when Connect will configure the saved PM for the first time. */
export const hasPendingPM = (current: AgentTeamMaster | null, status: AgentTeamStatus) => Boolean(
    current?.controller && isPending(current.controller.actor_key, status),
);

/** Runtime segments as they were stored, including spellings from before the current names, mapped to the runtime they meant. */
const runtimeSpellings = new Map<string, AgentRuntime>([
    ['claude-code', 'claude-code'], ['claude_code', 'claude-code'],
    ['codex', 'codex'], ['antigravity', 'antigravity'],
    ['pi', 'pi'], ['pi_lab', 'pi'],
]);

/**
 * The runtime a member was connected on, read from the runtime reference the server keeps with it. A reference
 * without a runtime segment (the server template writes `runtime://<actor key>`) and an unknown spelling take the
 * manual path, `other`.
 */
export const runtimeOfReference = (runtimeRef: string | undefined): AgentRuntime => {
    const segment = /^runtime:\/\/([^/]+)\//.exec(runtimeRef ?? '')?.[1];
    return (segment && runtimeSpellings.get(segment.toLowerCase())) || 'other';
};

export const runtimeOfMember = (member: AgentTeamMemberSpec): AgentRuntime => runtimeOfReference(member.runtime_ref);

/**
 * The one reading of a team member's connection, in the order a person has to act on it:
 * - `unknown`: the team status does not include this member, so nothing is known.
 * - `not_configured`: declared in the topology, but the member was never created.
 * - `delivery_unconfirmed`: the member was created, but the server never confirmed that it wrote the member's key to
 *   the credential folder (delivery `uncertain` or still `pending`), so it cannot connect. Waiting, checking again
 *   or retrying cannot change that; only the operator's credential recovery in Advanced does.
 * - `disabled`: the server disabled the member, or its actor is not enabled after a current acknowledgement
 *   (a member waiting for its first acknowledgement is not enabled yet, so that alone is not disabled);
 *   its handoff cannot be resumed as it is.
 * - `identity_refused`: the server refused a runtime that returned another identity. That runtime holds this
 *   member's key, so the server does not count contact while the refusal stands; the member is not connected
 *   until the runtime with the current handoff acknowledges again, which clears the refusal.
 * - `identity_stale`: a runtime acknowledged with an earlier handoff identity.
 * - `awaiting_acknowledgement`: created, and no runtime has acknowledged its package.
 * - `acknowledgement_stale`: an acknowledgement exists but no longer matches the member.
 * - `awaiting_observation`: the current package is acknowledged, but the runtime was never seen.
 * - `observation_stale`: the current package is acknowledged, but the runtime was last seen longer
 *   ago than the topology's freshness limit.
 * - `connected`: the current package is acknowledged and the runtime was seen within that limit.
 */
export type MemberConnectionState =
    | 'unknown' | 'not_configured' | 'delivery_unconfirmed' | 'disabled' | 'identity_refused' | 'identity_stale' | 'awaiting_acknowledgement'
    | 'acknowledgement_stale' | 'awaiting_observation' | 'observation_stale' | 'connected';

/** What to do next: start Connect, resume the handoff, check again after starting the runtime, recover or review in Advanced, or nothing. */
export type MemberConnectionAction = 'connect' | 'resume' | 'check' | 'advanced' | 'none';

/**
 * A runtime identity condition shown beside the state: acknowledged under an earlier identity, replaced by another
 * instance (kept until an operator acknowledges the change in the member drawer), or an instance refused.
 */
export type RuntimeIdentityCondition = 'stale' | 'changed' | 'refused';

export interface MemberConnection {
    state: MemberConnectionState;
    action: MemberConnectionAction;
    /** Whether Connect and the member drawer offer this member's connection steps again. */
    resumable: boolean;
    /** Shown beside the state, in the same words wherever the state is shown. */
    identity: RuntimeIdentityCondition | null;
}

const NEXT_ACTION: Record<MemberConnectionState, MemberConnectionAction> = {
    unknown: 'check', not_configured: 'connect', delivery_unconfirmed: 'advanced', disabled: 'advanced', identity_refused: 'resume', identity_stale: 'resume',
    awaiting_acknowledgement: 'resume', acknowledgement_stale: 'resume', awaiting_observation: 'check', observation_stale: 'check', connected: 'none',
};
const RESUMABLE = new Set<MemberConnectionState>([
    'identity_refused', 'identity_stale', 'awaiting_acknowledgement', 'acknowledgement_stale', 'awaiting_observation', 'observation_stale',
]);

const identityCondition = (memberStatus: AgentTeamMemberStatus): RuntimeIdentityCondition | null => {
    const identity = memberStatus.runtime_identity;
    if (identity?.refused_instance_id) return 'refused';
    if (identity?.state === 'stale') return 'stale';
    if (identity?.state === 'changed') return 'changed';
    return null;
};

const connectionState = (memberStatus: AgentTeamMemberStatus | undefined): MemberConnectionState => {
    if (!memberStatus) return 'unknown';
    if (memberStatus.directory_archived) return 'disabled';
    if (!memberStatus.configured) return 'not_configured';
    // The persisted delivery outcome comes first: it is why the server disabled the member, and only recovery clears it.
    if (memberStatus.credential_delivery_state === 'uncertain' || memberStatus.credential_delivery_state === 'pending') return 'delivery_unconfirmed';
    if (memberStatus.lifecycle_state === 'disabled') return 'disabled';
    if (memberStatus.runtime_identity?.refused_instance_id) return 'identity_refused';
    if (memberStatus.runtime_identity?.state === 'stale') return 'identity_stale';
    if (memberStatus.acknowledgement_state === 'stale') return 'acknowledgement_stale';
    if (!memberStatus.package_acknowledged || memberStatus.acknowledgement_state !== 'current') return 'awaiting_acknowledgement';
    // A current acknowledgement enables the actor, so a disabled actor after it was turned off since.
    if (!memberStatus.enabled) return 'disabled';
    if (memberStatus.connection_state === 'unobserved') return 'awaiting_observation';
    if (memberStatus.connection_state === 'stale') return 'observation_stale';
    return 'connected';
};

/**
 * The shared connection state of one team member, read from the server's team status alone. The server
 * judges observation age by the live topology's `readiness_policy.maximum_runtime_staleness_seconds`, so
 * no window is applied here. Members, the member drawer and Connect all show this state. Connected never
 * means that the member can take work now: dispatch availability is not evaluated.
 * Pass `undefined` when the status could not be read or does not include the member.
 */
export const memberConnection = (memberStatus: AgentTeamMemberStatus | undefined): MemberConnection => {
    const state = connectionState(memberStatus);
    return {
        state,
        action: NEXT_ACTION[state],
        resumable: RESUMABLE.has(state),
        identity: memberStatus?.configured ? identityCondition(memberStatus) : null,
    };
};

/** Whether the server has seen this member's runtime acknowledge its current package and reach the team in time. */
export const isConnected = (memberStatus: AgentTeamMemberStatus | undefined) => memberConnection(memberStatus).state === 'connected';

/**
 * Configured members whose connection can be resumed: no current acknowledgement yet, or a current one whose
 * runtime has not been seen within the freshness limit. They are read from the server's team status, so a
 * connection can be resumed after the page was left and reopened.
 */
export const waitingMembers = (current: AgentTeamMaster | null, status: AgentTeamStatus) => {
    if (!current) return [];
    return teamMembers(current).flatMap(member => {
        const memberStatus = status.members.find(item => item.actor_key === member.actor_key);
        if (!memberStatus || !memberConnection(memberStatus).resumable) return [];
        return [{ member, memberStatus }];
    });
};

/**
 * Configured members whose key delivery was not confirmed: the operator must recover the delivery in Advanced before
 * they can connect, and their handoff is not resumed, because waiting or checking again cannot clear that. A member
 * that is only disabled is not listed here; it may have been disabled on purpose.
 */
export const recoveryMembers = (current: AgentTeamMaster | null, status: AgentTeamStatus) => {
    if (!current) return [];
    return teamMembers(current).flatMap(member => {
        const memberStatus = status.members.find(item => item.actor_key === member.actor_key);
        if (!memberStatus || memberConnection(memberStatus).state !== 'delivery_unconfirmed') return [];
        return [{ member, memberStatus }];
    });
};

export const roleTemplate = (template: AgentTeamMaster | null | undefined, role: AgentTeamRole) => (
    role === 'pm' ? template?.controller : role === 'worker' ? template?.workers?.[0] : template?.verifiers?.[0]
);

/** Build the one candidate from the server's role defaults and the chosen answers. */
export function buildConnectedMember(
    points: AgentTeamStartingPoints,
    status: AgentTeamStatus, role: AgentTeamRole, runtime: AgentRuntime, model: string,
    additionalPM = false,
    namespace?: string,
): {
    team: Pick<AgentTeamMaster, 'topology_key' | 'credential_sink_ref' | 'server_url'>;
    member: AgentTeamMemberSpec;
    replacement?: AgentTeamMemberStatus;
} {
    const { topology_key, server_url, credential_sink_ref } = points.current ?? points.template;
    const source = roleTemplate(points.template, role);
    const primaryConfigured = hasPM(points.current, status);
    if (!source || (role === 'pm' && primaryConfigured !== additionalPM)) throw new Error('role_unavailable');

    const pendingPM = role === 'pm' && !additionalPM && hasPendingPM(points.current, status) ? points.current?.controller : undefined;
    const occupied = new Set([
        ...(points.current ? teamMembers(points.current).map(member => member.actor_key) : []),
        ...status.members.map(member => member.actor_key),
        ...(points.reserved_actor_keys ?? []),
    ]);
    const activeTeam = points.current;
    const archivedWorkers = role === 'worker' ? activeTeam?.workers.flatMap(worker => {
        const archived = archivedMember(worker, status);
        return archived ? [archived] : [];
    }) ?? [] : [];
    const replacingWorker = activeTeam
        && activeTeam.workers.length - archivedWorkers.length < activeTeam.readiness_policy.minimum_execution_workers;
    const replacement = role === 'pm' && !additionalPM && activeTeam ? archivedMember(activeTeam.controller, status)
        : replacingWorker ? archivedWorkers[0] : undefined;

    let index = 1;
    while (occupied.has(`${runtime}-${role}-${index}`)) index += 1;
    const key = `${runtime}-${role}-${index}`;
    const actorKey = replacement?.actor_key ?? pendingPM?.actor_key ?? key;
    const identityKey = replacement ? `${key}-${replacement.actor_id}` : actorKey;
    const identity = namespace ? `${namespace}-${identityKey}` : identityKey;
    const member: AgentTeamMemberSpec = {
        ...structuredClone(source), role, actor_key: actorKey, actor_name: pendingPM?.actor_name ?? `workchord-${identity}`,
        display_name: pendingPM?.display_name ?? `${runtimeRecordNames[runtime]} ${roleRecordNames[role]} ${index}`,
        runtime_ref: `runtime://${runtime}/${identity}`, credential_ref: pendingPM?.credential_ref ?? `${credential_sink_ref}/${identity}`,
        model_binding_keys: [model], default_model_binding_key: model,
    };
    assertAgentTeamMasterSecretFree(member);
    return { team: { topology_key, server_url, credential_sink_ref }, member, replacement };
}

export function newAgentIdentityNamespace(): string {
    return Array.from(crypto.getRandomValues(new Uint8Array(12)), byte => byte.toString(16).padStart(2, '0')).join('');
}

/**
 * The manifest that recovers one member's key delivery: the stored manifest unchanged except that the named member
 * has a new credential reference, named like Connect names a member's reference (`<sink>/<actor key>`) with a
 * numbered suffix that no member uses yet. Returns null when no member has that actor key.
 */
export function buildRecoveryManifest(current: AgentTeamMaster, actorKey: string): { manifest: AgentTeamMaster; member: AgentTeamMemberSpec } | null {
    const manifest = structuredClone(current);
    const member = teamMembers(manifest).find(item => item.actor_key === actorKey);
    if (!member) return null;
    const used = new Set(teamMembers(manifest).map(item => item.credential_ref));
    const base = member.credential_ref.startsWith(`${manifest.credential_sink_ref}/`)
        ? member.credential_ref : `${manifest.credential_sink_ref}/${actorKey}`;
    let index = 2;
    while (used.has(`${base}-${index}`)) index += 1;
    member.credential_ref = `${base}-${index}`;
    assertAgentTeamMasterSecretFree(manifest);
    return { manifest, member };
}

/**
 * The name the server's filesystem credential sink gives this member's file:
 * the first 24 hex digits of SHA-256 over the public credential reference, then
 * the actor key. Only the public reference is hashed; no key is involved.
 */
export async function credentialFilename(member: Pick<AgentTeamMemberSpec, 'credential_ref' | 'actor_key'>): Promise<string> {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(member.credential_ref));
    return `${Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join('').slice(0, 24)}-${member.actor_key}.json`;
}

const shellQuote = (value: string) => `'${value.replaceAll("'", "'\\''")}'`;

/** Where the repository's files and the agent team setup guide are published. */
export const REPO_BLOB_URL = 'https://github.com/Denissvgn/WorkChord/blob/main';
export const SETUP_GUIDE_URL = `${REPO_BLOB_URL}/docs/agent-team-setup.md`;

/** The generated role adapter in the WorkChord repository for a runtime; Pi and other runtimes have none. */
export const runtimeAdapterFolder = (runtime: AgentRuntime): string | null => (
    runtime === 'claude-code' || runtime === 'codex' || runtime === 'antigravity' ? `adapters/${runtime}/workchord-agent-roles` : null
);

const serverBase = (server: string) => server.replace(/\/$/, '');

/**
 * Whether a server address can only be used on the machine that runs the server. A loopback host
 * (localhost, 127.0.0.0/8, ::1) names whichever machine resolves it, and 0.0.0.0 is a listening address,
 * not a destination; on a runtime host on another machine either one misses this WorkChord server.
 */
export const isLoopbackAddress = (server: string): boolean => {
    let host: string;
    try {
        host = new URL(server).hostname.toLowerCase();
    } catch {
        return false;
    }
    return host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' || host === '0.0.0.0' || /^127(\.\d{1,3}){3}$/.test(host);
};

/** A check the runtime host runs before starting: the server answers /health without a key. */
export const connectivityCheck = (server: string): string => `curl -fsS ${shellQuote(`${serverBase(server)}/health`)}`;

/** Shell setup for the runtime host: the key is read from the delivered file, never written here. */
export function runtimeSnippet(runtime: AgentRuntime, server: string, filename: string | null): string {
    const base = serverBase(server);
    const setup = [
        'set +x',
        `export WORKCHORD_BASE_URL=${shellQuote(base)}`,
        ...(filename === null ? [
            ': "${AGENT_API_KEY:?Load the registered agent key from the private runtime environment}"',
            'export AGENT_API_KEY',
        ] : [
            ': "${WORKCHORD_CREDENTIAL_DIR:?Set this to the private credential folder on the runtime host}"',
            `export AGENT_API_KEY="$(jq -er '.api_key' "$WORKCHORD_CREDENTIAL_DIR/${filename}")"`,
        ]),
    ];
    if (runtime === 'codex') return [
        `# Role skills: ${runtimeAdapterFolder('codex')} in the WorkChord repository.`,
        '# Add to ~/.codex/config.toml once:',
        '# [mcp_servers.workchord]',
        `# url = ${JSON.stringify(`${base}/api/mcp`)}`,
        '# bearer_token_env_var = "AGENT_API_KEY"',
        ...setup, 'codex',
    ].join('\n');
    if (runtime === 'claude-code') return [
        `# Role skills: ${runtimeAdapterFolder('claude-code')} in the WorkChord repository.`,
        ...setup, `claude --plugin-dir /path/to/WorkChord/${runtimeAdapterFolder('claude-code')}`,
    ].join('\n');
    if (runtime === 'pi') return [...setup, '# Start Pi with the local provider and model chosen above.', 'pi'].join('\n');
    return [
        ...(runtime === 'antigravity' ? [
            `# Role skills: copy the folders of ${runtimeAdapterFolder('antigravity')}/skills`,
            '# into <workspace>/.agents/skills (or ~/.gemini/config/skills for every workspace).',
        ] : []),
        ...setup,
        runtime === 'antigravity' ? '# Run this in the Antigravity agent terminal.' : "# Run this in the runtime's private terminal.",
        '# The installed role skill reads WORKCHORD_BASE_URL and AGENT_API_KEY.',
    ].join('\n');
}

/**
 * The model a member's handoff intends: the default binding's catalog key, with its name (from `catalogModelName`,
 * so it carries the effort) and provider when the catalog names it, null when it does not. It is configured intent,
 * not evidence of what the runtime runs, and the catalog alias is not necessarily the runtime's model identifier.
 */
export interface IntendedModel { key: string; name: string | null; provider: string | null }

/** One line of comment text: line breaks and other control characters become spaces, so a value cannot leave its comment. */
const commentText = (value: string) => Array.from(value, character => {
    const code = character.codePointAt(0) ?? 0;
    return code < 0x20 || (code >= 0x7f && code <= 0x9f) || code === 0x2028 || code === 0x2029 ? ' ' : character;
}).join('').replace(/ {2,}/g, ' ').trim();

/**
 * A runtime setup from `runtimeSnippet` with a comment that names the intended model, placed before the start
 * command. The commands themselves are unchanged: an alias is an administrator's label, so the snippet never
 * passes it to the runtime as a model identifier.
 */
export function withIntendedModel(runtime: AgentRuntime, snippet: string, model: IntendedModel | null): string {
    if (!model) return snippet;
    const key = commentText(model.key);
    const comment = model.name
        ? `# Intended model: ${commentText(model.name)}${model.provider ? ` · ${commentText(model.provider)}` : ''} · catalog key ${key}`
        : `# Intended model: catalog key ${key} (the catalog does not name it)`;
    const lines = snippet.split('\n');
    // Codex, Claude Code and Pi end with their start command; the others end with notes to run in the runtime.
    const startsLast = runtime === 'codex' || runtime === 'claude-code' || runtime === 'pi';
    lines.splice(startsLast ? lines.length - 1 : lines.length, 0, comment);
    return lines.join('\n');
}

/**
 * Which models a member's handoff binds, read from what the server holds where its handoff is known: the
 * handoff's model binding revisions list the enabled bindings. Without a handoff, the member's declared keys.
 * `defaultBound` is false when the server holds no enabled binding for the default, null when it is not known.
 */
export const handoffModels = (member: AgentTeamMemberSpec, memberStatus: AgentTeamMemberStatus | undefined) => {
    const revisions = memberStatus?.handoff?.model_binding_revisions;
    const bound = revisions ? Object.keys(revisions) : null;
    const defaultKey = member.default_model_binding_key;
    return {
        defaultKey,
        alternatives: (bound ?? member.model_binding_keys).filter(key => key !== defaultKey),
        defaultBound: bound ? bound.includes(defaultKey) : null,
    };
};

/** Steps of the guided connection, in order. */
export const CONNECT_STEPS = ['role', 'runtime', 'model', 'review', 'connect'] as const;
export const STEP_INDEX = { role: 0, runtime: 1, model: 2, review: 3, connect: 4 } as const;

type ConnectIssueReason = 'role' | 'runtime' | 'model' | 'sink' | 'teamChanged' | 'unavailable' | 'other'
    | 'applyUnconfirmed' | 'deliveryUncertain' | 'otherDeliveryUnconfirmed';
/** `member` names the agent a plan blocker is about, when the plan identifies one. */
export interface ConnectIssue {
    step: number;
    reason: ConnectIssueReason;
    code: string;
    member?: string;
    memberKey?: string;
    skillPackage?: Pick<AgentTeamSkillPackage, 'name' | 'version'>;
    /** The refused request, kept so that the page can say what happened in the reader's language. */
    error?: unknown;
    /** The one broken rule this issue is about, when the server listed them. */
    item?: RuleItem;
}

/** The server's codes for an unavailable or mismatched credential folder, with or without the validation prefix. */
const CREDENTIAL_FOLDER_CODE = /^(?:agent_team_)?credential_sink_(?:unavailable|reference_mismatch)$/;
const DELIVERY_UNCONFIRMED_CODE = /^(?:agent_team_)?credential_delivery_uncertain$/;

/** Places a server code beside the answer that caused it, with a plain-language reason. */
export function connectIssue(code: string, path = ''): ConnectIssue {
    const target = `${path} ${code}`;
    const safeCode = /^[a-zA-Z0-9_.-]{1,100}$/.test(code) ? code : 'request_failed';
    if (CREDENTIAL_FOLDER_CODE.test(code)) return { step: STEP_INDEX.review, reason: 'sink', code: safeCode };
    if (DELIVERY_UNCONFIRMED_CODE.test(code)) return { step: STEP_INDEX.review, reason: 'otherDeliveryUnconfirmed', code: safeCode };
    if (/^agent_team_(initial_controller_required|connect_pm_exists|skill_catalog_unavailable)$/.test(code)) {
        return { step: STEP_INDEX.role, reason: 'role', code: safeCode };
    }
    if (/revision|stale_plan|action_stale|digest|conflict/.test(target)) return { step: STEP_INDEX.review, reason: 'teamChanged', code: safeCode };
    if (/model|binding/.test(target)) return { step: STEP_INDEX.model, reason: 'model', code: safeCode };
    if (/runtime/.test(target)) return { step: STEP_INDEX.runtime, reason: 'runtime', code: safeCode };
    if (/role|profile|scope|package|assignment_mode/.test(target)) return { step: STEP_INDEX.role, reason: 'role', code: safeCode };
    return { step: STEP_INDEX.review, reason: 'other', code: safeCode };
}

/**
 * Whether a failed apply request may still have been carried out. Without a server
 * answer, on a timeout, a rate limit or a server error it may have run, so the same
 * request (same idempotency key) is retried to read its receipt. Any other 4xx answer
 * is a definite rejection: nothing was applied, and the change is reviewed again.
 */
export function applyOutcomeUnknown(error: unknown): boolean {
    const code = axios.isAxiosError(error) ? error.response?.status : undefined;
    return code === undefined || code === 408 || code === 429 || code >= 500;
}
