import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus } from '../../types/agent';
import { REPO_BLOB_URL, RUNTIME_PRODUCT_NAMES, SETUP_GUIDE_URL, credentialFilename, memberConnection, runtimeAdapterFolder, runtimeOfMember, runtimeSnippet, type MemberConnectionState } from '../../features/agentTeamSetup/connectAgent';
import { connectivityCheck, isLoopbackAddress } from '../../features/agentTeamSetup/connectAgent';
import { formatDateTime, formatDateTimeWithSeconds } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { MemberConnectionSummary } from './ConnectionState';
import { CopyableBlock } from './CopyableBlock';
import { RuntimeIdentity } from './RuntimeIdentity';
import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import type { AgentModelCatalogEntry, ModelEffort } from '../../types/agent';
import { handoffModels, withIntendedModel, type AgentRuntime, type IntendedModel } from '../../features/agentTeamSetup/connectAgent';
import { catalogModelName } from './directoryModel';

const P = 'agentTeamSetup.connect';
const GUIDE_START = `${SETUP_GUIDE_URL}#start-and-acknowledge-runtimes`;
const GUIDE_INSTANCE = `${SETUP_GUIDE_URL}#identify-the-runtime-instance`;

const ExternalLink = ({ href, children }: { href: string; children: string }) => (
    <a href={href} target="_blank" rel="noreferrer" className="underline">{children}</a>
);

/**
 * Which host can use the server address in the configuration, and a keyless check to run on the runtime host
 * before starting. The address is the one the team manifest records; a loopback one works only beside the server.
 */
const ServerAddress = ({ server, actor }: { server: string; actor: string }) => {
    const { t } = useTranslation();
    const loopback = isLoopbackAddress(server);
    const checkLabel = t(`${P}.serverAddress.checkLabel`);
    return <div data-server-address={loopback ? 'loopback' : 'named'} className="space-y-1">
        <p>{t(`${P}.serverAddress.${loopback ? 'loopback' : 'named'}`)} <span className="break-all font-mono text-xs">{server}</span></p>
        <p className={loopback ? 'font-medium' : 'text-content-secondary'}>{t(`${P}.serverAddress.${loopback ? 'loopbackRemote' : 'namedRemote'}`)}</p>
        <p className="text-content-secondary">{t(`${P}.serverAddress.checkNote`)}</p>
        <CopyableBlock text={connectivityCheck(server)} label={checkLabel} actor={actor} />
    </div>;
};

/** The credential file name for a member, from its public reference; null until the digest is ready. */
const useCredentialFilename = (member: AgentTeamMemberSpec) => {
    const { credential_ref: ref, actor_key: key } = member;
    const [named, setNamed] = useState<{ ref: string; key: string; filename: string } | null>(null);
    useEffect(() => {
        let live = true;
        void credentialFilename({ credential_ref: ref, actor_key: key }).then(filename => { if (live) setNamed({ ref, key, filename }); });
        return () => { live = false; };
    }, [ref, key]);
    // A name computed for another member is never shown for this one.
    return named && named.ref === ref && named.key === key ? named.filename : null;
};

const M = `${P}.handoffModel`;

/**
 * The model this member's handoff intends, read from the catalog as it is now: the default binding with its
 * reasoning effort, the other models bound to the member, and where the runtime selects the model. It is
 * configured intent; WorkChord has no independent evidence of the model a runtime runs.
 */
const useHandoffModel = (member: AgentTeamMemberSpec, memberStatus: AgentTeamMemberStatus | undefined) => {
    const { t, i18n } = useTranslation();
    // feedback-policy: query loading,error,retry,empty - a model the catalog cannot name is shown by its stable key, with a note.
    // Connect has read the same catalog already; this view does not read it again when it opens there.
    const catalog = useQuery({ queryKey: ['agent-model-catalog', false], queryFn: () => agentService.getModelCatalog(), retry: false, refetchOnMount: false });
    const models = handoffModels(member, memberStatus);
    const entryOf = (key: string): AgentModelCatalogEntry | null => catalog.data?.find(entry => entry.key === key) ?? null;
    const effortLabel = (effort: ModelEffort) => t(`modelAdministration.effort_${effort}`);
    const nameOf = (key: string) => { const entry = entryOf(key); return entry ? catalogModelName(entry, effortLabel) : key; };
    const entry = entryOf(models.defaultKey);
    const name = nameOf(models.defaultKey);
    // The snippet's comment sits in a shell snippet, so all of it is English, including the effort label in the name.
    const englishEffort = (effort: ModelEffort) => i18n.getFixedT('en')(`modelAdministration.effort_${effort}`);
    const intended: IntendedModel = { key: models.defaultKey, name: entry ? catalogModelName(entry, englishEffort) : null, provider: entry?.provider ?? null };
    return { ...models, entry, intended, name, alternativeNames: models.alternatives.map(nameOf), effortLabel };
};

const HandoffModel = ({ model, runtime, memberStatus }: {
    model: ReturnType<typeof useHandoffModel>; runtime: AgentRuntime; memberStatus: AgentTeamMemberStatus | undefined;
}) => {
    const { t } = useTranslation();
    const { entry } = model;
    const effort = !entry ? t(`${M}.effortUnresolved`) : entry.effort === 'unknown' ? t(`${M}.effortUnrecorded`) : model.effortLabel(entry.effort);
    return <>
        <div data-handoff-model={model.defaultBound === false ? 'unbound' : 'intended'}>
            <dt className="text-content-secondary">{t(`${M}.intended`)}</dt>
            <dd className="font-medium wrap-break-word">{entry ? t(`${P}.modelOption`, { name: model.name, provider: entry.provider }) : model.defaultKey}</dd>
            <dd className="text-xs text-content-secondary wrap-break-word">{entry ? t(`${P}.modelKey`, { key: entry.key }) : t(`${M}.unresolved`)}</dd>
            <dd>{t(`${M}.effort`, { effort })}</dd>
            {model.alternativeNames.length > 0 && <dd className="wrap-break-word">{t(`${M}.alternatives`, { models: model.alternativeNames.join(', ') })}</dd>}
            {model.defaultBound === false && <dd className="font-medium">{t(`${M}.unbound`)}</dd>}
            <dd className="text-content-secondary">{t(`${M}.select.${runtime}`)}</dd>
        </div>
        <div data-model-evidence={memberStatus ? 'not_attested' : 'unavailable'}>
            <dt className="text-content-secondary">{t('agentTeamSetup.modelAttestation')}</dt>
            <dd>{memberStatus ? t('agentTeamSetup.notIndependentlyAttested') : t(`${M}.evidenceUnavailable`)}</dd>
        </div>
    </>;
};

type CheckOutcome = 'waiting' | 'connected' | 'failed';
/** The last check that completed, as the page reports it: when, and what it observed. */
interface CheckResult { seq: number; outcome: CheckOutcome; state: MemberConnectionState; at: number; manual: boolean }

/**
 * Result feedback for Check connection. A check the person asked for always reports its result; a background
 * poll reports one only when its outcome or state changed, so an unchanged result is not announced again.
 * `checkedAt` is the time the last server read completed, successful or not; `checking` is true while a read is
 * in flight. A read that finishes before its in-flight state was seen still completes the request, because
 * its completion time moved.
 */
const useCheckFeedback = (checking: boolean, checkedAt: number | undefined, failed: boolean, state: MemberConnectionState) => {
    const [asked, setAsked] = useState(false);
    const [result, setResult] = useState<CheckResult | null>(null);
    const askedRef = useRef(false);
    const baseline = useRef<number | undefined>(undefined);
    const sawChecking = useRef(false);

    useEffect(() => {
        if (checking) { sawChecking.current = true; return; }
        const completed = sawChecking.current || (askedRef.current && checkedAt !== baseline.current);
        if (!completed) return;
        const manual = askedRef.current;
        sawChecking.current = false;
        askedRef.current = false;
        setAsked(false);
        const outcome: CheckOutcome = failed ? 'failed' : state === 'connected' ? 'connected' : 'waiting';
        setResult(previous => {
            if (!manual && previous && previous.outcome === outcome && previous.state === state) return previous;
            return { seq: (previous?.seq ?? 0) + 1, outcome, state, at: checkedAt ?? Date.now(), manual };
        });
    }, [checking, checkedAt, failed, state]);

    const request = () => { askedRef.current = true; baseline.current = checkedAt; setAsked(true); };
    return { request, asked, result };
};

/**
 * What the Connect steps show once a member exists: the credential file, the skill package, the runtime
 * snippet, the handoff and the shared connection state. Connect and the agent's drawer render this same view.
 */
export const ConnectionSteps = ({ manifest, member, memberStatus, checking = false, reading = false, checkedAt, checkFailed = false, onCheck }: {
    manifest: Pick<AgentTeamMaster, 'server_url' | 'credential_sink_ref'>;
    member: AgentTeamMemberSpec;
    /** The member's entry in the team status; undefined when the status could not be read. */
    memberStatus: AgentTeamMemberStatus | undefined;
    checking?: boolean;
    /** The status is being read for a member it does not include yet, as right after the member was created. */
    reading?: boolean;
    /** When the last server read completed, in milliseconds; the last server check, not the runtime's own contact. */
    checkedAt?: number;
    /** The last server read failed. */
    checkFailed?: boolean;
    onCheck: () => void;
}) => {
    const { t, i18n } = useTranslation();
    const runtime = runtimeOfMember(member);
    const runtimeName = RUNTIME_PRODUCT_NAMES[runtime] ?? t(`${P}.runtimes.${runtime}`);
    const snippetTitle = runtime === 'other' ? t(`${P}.manualSetup`) : t(`${P}.snippetLabel`, { runtime: runtimeName });
    const filename = useCredentialFilename(member);
    const registered = memberStatus?.credential_delivery_state === 'not_required';
    const adapter = runtimeAdapterFolder(runtime);
    const connection = memberConnection(memberStatus);
    const model = useHandoffModel(member, memberStatus);
    const connected = connection.state === 'connected';
    // A member only the operator can recover (an unconfirmed key delivery, a disabled member) is not offered a check:
    // checking again cannot change it, and the state above names the recovery instead.
    const needsOperator = connection.action === 'advanced';
    const feedback = useCheckFeedback(checking, checkedAt, checkFailed, connection.state);
    const liveChecking = feedback.asked && checking;
    const { result } = feedback;
    const liveRef = useRef<HTMLParagraphElement>(null);
    // A check that found the member connected removes its button, so the focus moves to the result it left.
    useEffect(() => {
        if (result?.manual && connected) liveRef.current?.focus();
    }, [result, connected]);
    const resultText = (checked: CheckResult) => {
        const time = formatDateTimeWithSeconds(new Date(checked.at), i18n.language);
        if (checked.outcome === 'failed') return t(`${P}.checkResult.failed`, { time });
        if (checked.outcome === 'connected') return t(`${P}.checkResult.connected`, { time });
        return t(`${P}.checkResult.waiting`, { time, state: t(`agentTeamSetup.connectionState.states.${checked.state}`) });
    };

    return <>
        {reading && !memberStatus
            ? <p role="status" className="font-medium" data-connection-state="reading">{t('agentTeamSetup.connectionState.reading')}</p>
            : <MemberConnectionSummary connection={connection} announce />}
        <dl className="space-y-3 text-sm">
            {!registered && <>
                <div><dt className="text-content-secondary">{t(`${P}.sinkRef`)}</dt><dd className="break-all font-mono">{manifest.credential_sink_ref}</dd></div>
                <div><dt className="text-content-secondary">{t(`${P}.sinkFile`)}</dt><dd className="break-all font-mono">{filename ?? ''}</dd></div>
            </>}
            <div>
                <dt className="text-content-secondary">{t(`${P}.packageToInstall`)}</dt>
                <dd>{t(`${P}.packageName`, { name: member.skill_package.name, version: member.skill_package.version })}</dd>
                <dd className="break-all font-mono text-xs">{t(`${P}.packageDigest`, { digest: member.skill_package.sha256 })}</dd>
            </div>
            <HandoffModel model={model} runtime={runtime} memberStatus={memberStatus} />
            {memberStatus?.configured && <RuntimeIdentity identity={memberStatus.runtime_identity} acknowledgementState={memberStatus.acknowledgement_state} />}
        </dl>
        <ol aria-label={t(`${P}.startupLabel`, { name: member.display_name })} className="list-decimal space-y-3 pl-5 text-sm">
            <li>
                <p className="font-medium">{t(`${P}.startup.credentialTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <p className="text-content-secondary">{t(`${P}.${registered ? 'registeredHostNote' : 'hostNote'}`)}</p>
            </li>
            <li>
                <p className="font-medium">{t(`${P}.startup.installTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <p>{t(`${P}.installNote`, { name: member.skill_package.name, version: member.skill_package.version })}</p>
                <p>
                    {adapter && <><ExternalLink href={`${REPO_BLOB_URL}/${adapter}`}>{t(`${P}.adapterLink`, { runtime: runtimeName })}</ExternalLink>
                        <span className="break-all font-mono text-xs text-content-secondary"> {adapter}</span> · </>}
                    <ExternalLink href={GUIDE_START}>{t(`${P}.startGuide`)}</ExternalLink>
                </p>
            </li>
            <li>
                <p className="font-medium">{t(`${P}.startup.startTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <ServerAddress server={manifest.server_url} actor={member.display_name} />
                <p className="font-medium">{snippetTitle}</p>
                {registered || filename
                    ? <CopyableBlock text={withIntendedModel(runtime, runtimeSnippet(runtime, manifest.server_url, registered ? null : filename), model.intended)} label={snippetTitle} actor={member.display_name} />
                    : <pre aria-label={snippetTitle} className="max-w-full overflow-x-auto rounded-md border border-border bg-surface-muted p-3 text-xs"><code></code></pre>}
            </li>
            <li>
                <p className="font-medium">{t(`${P}.startup.acknowledgeTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <p>{t(`${P}.acknowledgeNote`)}</p>
                <p data-model-verify>{t(`${M}.verify`, { model: model.name })} {t(`${M}.intentNote`)}</p>
                {memberStatus?.handoff && <p>{t(`${P}.instanceId`)} <span className="break-all font-mono text-xs">{memberStatus.handoff.runtime_instance_id}</span></p>}
                <p><ExternalLink href={GUIDE_INSTANCE}>{t(`${P}.instanceGuide`)}</ExternalLink></p>
            </li>
            <li>
                <p className="font-medium">{t(`${P}.startup.afterTitle`)}</p>
                {!needsOperator && <p>{t(`${P}.afterNote`)}</p>}
                {(liveChecking || result) && <p ref={liveRef} tabIndex={-1} role="status" className="font-medium" data-check-seq={result?.seq}>
                    {liveChecking || !result ? t(`${P}.checkResult.checking`) : resultText(result)}
                </p>}
                <div className="space-y-1 text-sm text-content-secondary">
                    <p>{checkedAt === undefined
                        ? t(`${P}.checkTimes.notChecked`)
                        : t(`${P}.checkTimes.serverCheck`, { time: formatDateTimeWithSeconds(new Date(checkedAt), i18n.language) })}</p>
                    {memberStatus && <p>{memberStatus.last_seen_at
                        ? t(`${P}.checkTimes.runtimeContact`, { time: formatDateTime(memberStatus.last_seen_at, i18n.language) })
                        : t(`${P}.checkTimes.noRuntimeContact`)}</p>}
                </div>
                {!connected && !needsOperator && <Button variant="secondary" className="max-sm:h-auto max-sm:min-h-11" disabled={checking} onClick={() => { feedback.request(); onCheck(); }}>{t(`${P}.checkConnection`)}</Button>}
            </li>
        </ol>
        {memberStatus?.handoff && <details>
            <summary className="cursor-pointer text-sm">{t(`${P}.handoff`)}</summary>
            <p className="mt-2 text-xs text-content-secondary">{t(`${P}.handoffDetail`)}</p>
            <CopyableBlock className="mt-2" text={JSON.stringify(memberStatus.handoff, null, 2)} label={t(`${P}.handoff`)} actor={member.display_name} />
        </details>}
    </>;
};
