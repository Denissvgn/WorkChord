import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus } from '../../types/agent';
import { REPO_BLOB_URL, RUNTIME_PRODUCT_NAMES, SETUP_GUIDE_URL, credentialFilename, memberConnection, runtimeAdapterFolder, runtimeOfMember, runtimeSnippet, type MemberConnectionState } from '../../features/agentTeamSetup/connectAgent';
import { connectivityCheck, isLoopbackAddress } from '../../features/agentTeamSetup/connectAgent';
import { formatDateTime, formatDateTimeWithSeconds } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { MemberConnectionSummary } from './ConnectionState';
import { RuntimeIdentity } from './RuntimeIdentity';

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
const ServerAddress = ({ server }: { server: string }) => {
    const { t } = useTranslation();
    const loopback = isLoopbackAddress(server);
    const checkLabel = t(`${P}.serverAddress.checkLabel`);
    return <div data-server-address={loopback ? 'loopback' : 'named'} className="space-y-1">
        <p>{t(`${P}.serverAddress.${loopback ? 'loopback' : 'named'}`)} <span className="break-all font-mono text-xs">{server}</span></p>
        <p className={loopback ? 'font-medium' : 'text-content-secondary'}>{t(`${P}.serverAddress.${loopback ? 'loopbackRemote' : 'namedRemote'}`)}</p>
        <p className="text-content-secondary">{t(`${P}.serverAddress.checkNote`)}</p>
        <pre aria-label={checkLabel} className="overflow-x-auto rounded-md border border-border bg-surface-muted p-2 text-xs"><code>{connectivityCheck(server)}</code></pre>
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
    manifest: AgentTeamMaster;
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
    const adapter = runtimeAdapterFolder(runtime);
    const connection = memberConnection(memberStatus);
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
            <div><dt className="text-content-secondary">{t(`${P}.sinkRef`)}</dt><dd className="break-all font-mono">{manifest.credential_sink_ref}</dd></div>
            <div><dt className="text-content-secondary">{t(`${P}.sinkFile`)}</dt><dd className="break-all font-mono">{filename ?? ''}</dd></div>
            <div>
                <dt className="text-content-secondary">{t(`${P}.packageToInstall`)}</dt>
                <dd>{t(`${P}.packageName`, { name: member.skill_package.name, version: member.skill_package.version })}</dd>
                <dd className="break-all font-mono text-xs">{t(`${P}.packageDigest`, { digest: member.skill_package.sha256 })}</dd>
            </div>
            {memberStatus?.configured && <RuntimeIdentity identity={memberStatus.runtime_identity} acknowledgementState={memberStatus.acknowledgement_state} />}
        </dl>
        <ol aria-label={t(`${P}.startupLabel`, { name: member.display_name })} className="list-decimal space-y-3 pl-5 text-sm">
            <li>
                <p className="font-medium">{t(`${P}.startup.credentialTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <p className="text-content-secondary">{t(`${P}.hostNote`)}</p>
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
                <ServerAddress server={manifest.server_url} />
                <p className="font-medium">{snippetTitle}</p>
                <pre aria-label={snippetTitle} className="overflow-x-auto rounded-md border border-border bg-surface-muted p-4 text-xs">
                    <code>{filename ? runtimeSnippet(runtime, manifest.server_url, filename) : ''}</code>
                </pre>
            </li>
            <li>
                <p className="font-medium">{t(`${P}.startup.acknowledgeTitle`)} <span className="font-normal text-content-secondary">{t(`${P}.onHost`)}</span></p>
                <p>{t(`${P}.acknowledgeNote`)}</p>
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
                {!connected && !needsOperator && <Button variant="secondary" disabled={checking} onClick={() => { feedback.request(); onCheck(); }}>{t(`${P}.checkConnection`)}</Button>}
            </li>
        </ol>
        {memberStatus?.handoff && <details>
            <summary className="cursor-pointer text-sm">{t(`${P}.handoff`)}</summary>
            <p className="mt-2 text-xs text-content-secondary">{t(`${P}.handoffDetail`)}</p>
            <pre className="mt-2 overflow-x-auto rounded-md border border-border p-3 text-xs">{JSON.stringify(memberStatus.handoff, null, 2)}</pre>
        </details>}
    </>;
};
