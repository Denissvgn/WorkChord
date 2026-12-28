import clsx from 'clsx';
import { useTranslation } from 'react-i18next';
import type { TFunction } from 'i18next';
import type { Task } from '../../types/task';
import type { AgentTeamRole } from '../../types/agent';
import { RUNTIME_PRODUCT_NAMES, type AgentRuntime } from '../../features/agentTeamSetup/connectAgent';
import type { Candidate, RoleWait, RuntimeState, WaitingStep } from '../../features/agentTeamSetup/waitingWork';
import { formatDateTime } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { TeamRecordLink } from '../team/TeamRecordLink';
import { useWaitingWork } from './useWaitingWork';

const P = 'waitingWork';
const ROLE_KEY: Record<AgentTeamRole, string> = { pm: 'pm', worker: 'worker', verifier: 'reviewer' };
/** States a person has to act on; the others resolve by themselves or are simply not known. */
const ACTIONABLE = new Set<RuntimeState>(['stale', 'unseen', 'unacknowledged', 'notReady', 'unsupported', 'setup', 'missing']);
/** States whose wording is this view's own; the others use the team view's connection states. */
const OWN_WORDS = new Set<RuntimeState>(['busy', 'notReady', 'unsupported', 'missing']);

const unreadStep = (step: WaitingStep) => step === 'unread' || step === 'reviewUnread';

/** Without the assignments, the work an agent holds may be this task, so it is not called other work. */
const wording = (state: RuntimeState, step: WaitingStep) => (state === 'busy' && unreadStep(step) ? 'hasWork' : state);

const stateText = (candidate: Candidate, step: WaitingStep, t: TFunction) => {
    if (OWN_WORDS.has(candidate.state)) return t(`${P}.state.${wording(candidate.state, step)}`);
    return candidate.connection ? t(`agentTeamSetup.connectionState.states.${candidate.connection}`) : t(`${P}.state.unknown`);
};

const runtimeName = (runtime: AgentRuntime, t: TFunction) => (runtime === 'other'
    ? t(`${P}.runtimeNotIdentified`)
    : RUNTIME_PRODUCT_NAMES[runtime] ?? t(`agentTeamSetup.connect.runtimes.${runtime}`));

/** Who moves next when every role this step needs has current contact. */
const readyText = (step: WaitingStep, roles: RoleWait[], t: TFunction, awaitsApproval: boolean) => {
    // A worker cannot begin work whose start an owner's approval holds.
    if (step === 'execution' && awaitsApproval) return t('ownerApproval.waitingNext');
    if (unreadStep(step)) return t(`${P}.ready.${step}`);
    const role: AgentTeamRole = step === 'execution' ? 'worker' : step === 'review' ? 'verifier' : 'pm';
    const name = roles.find(item => item.role === role)?.candidates.find(item => item.state === 'connected')?.name;
    return name ? t(`${P}.ready.${step}`, { name }) : t(`${P}.ready.${step}NoName`);
};

/** The one next action for a role that cannot do its part, from the agent nearest to being able to. */
const RoleNext = ({ role, step, t }: { role: RoleWait; step: WaitingStep; t: TFunction }) => {
    const nearest = role.candidates.find(item => item.state === role.state);
    const key = nearest ? wording(role.state, step) : role.state === 'missing' ? 'missing' : 'unknownRole';
    return <p>{t(`${P}.next.${key}`, { name: nearest?.name })}</p>;
};

/**
 * Why agent work on this task is waiting, which role it waits for and who acts next. It only reads:
 * sending, starting and connecting stay where they already are.
 */
export const WaitingWorkNotice = ({ task, agentAssignee, assigneeProfileId, awaitsApproval = false }: {
    task: Task; agentAssignee: boolean; assigneeProfileId: number | null | undefined;
    /** An owner's approval that is not recorded holds the start of this task. */
    awaitsApproval?: boolean;
}) => {
    const { t, i18n } = useTranslation();
    const { work, unreadable, retryAssignments } = useWaitingWork(task, { agent: agentAssignee, profileId: assigneeProfileId });

    if (unreadable) {
        return (
            <aside aria-label={t(`${P}.title`)} className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border bg-surface-subtle p-3 text-sm">
                {unreadable === 'refused' ? <p>{t(`${P}.assignmentsRefused`)}</p> : (
                    <>
                        <p role="alert">{t(`${P}.assignmentsFailed`)}</p>
                        <Button type="button" variant="secondary" size="sm" onClick={retryAssignments}>{t('queryFeedback.retry')}</Button>
                    </>
                )}
            </aside>
        );
    }
    if (!work) return null;

    const waiting = work.roles.filter(role => role.state !== 'connected');
    const contactKnown = work.roles.some(role => role.candidates.some(item => item.state === 'connected' || item.state === 'busy'));

    return (
        <aside aria-labelledby={`waiting-${task.id}`} data-waiting-step={work.step}
            className="flex min-w-0 flex-col gap-2 break-words rounded-md border border-border bg-surface-subtle p-3 text-sm">
            <div>
                <h3 id={`waiting-${task.id}`} className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t(`${P}.title`)}</h3>
                <p className="font-semibold text-content-primary">{t(`${P}.step.${work.step}`)}</p>
            </div>
            {work.contact === 'reading' && <p role="status">{t(`${P}.reading`)}</p>}
            {(work.contact === 'restricted' || work.contact === 'failed') && (
                <>
                    {work.assigned && <p>{t(`${P}.assigned`, { name: work.assigned.name, role: t(`teamPage.roles.${ROLE_KEY[work.assigned.role]}`) })}</p>}
                    <p>{t(`${P}.${work.contact}`)}</p>
                    {work.contact === 'failed' && (
                        <Button type="button" variant="secondary" size="sm" className="self-start" onClick={work.retry}>{t('queryFeedback.retry')}</Button>
                    )}
                </>
            )}
            {work.contact === 'ready' && (
                <>
                    {waiting.length > 0
                        ? <p data-testid="waiting-roles">{t(`${P}.attention`, { roles: waiting.map(role => t(`teamPage.roles.${ROLE_KEY[role.role]}`)).join(', ') })}</p>
                        : <p data-testid="waiting-next">{readyText(work.step, work.roles, t, awaitsApproval)}</p>}
                    <ul className="flex flex-col divide-y divide-border-subtle">
                        {work.roles.map(role => (
                            <li key={role.role} data-waiting-role={role.role} data-role-state={role.state} className="flex flex-col gap-1.5 py-2">
                                <p className="font-semibold text-content-primary">{t(`teamPage.roles.${ROLE_KEY[role.role]}`)}</p>
                                {role.candidates.length === 0 && (
                                    <p className={clsx(ACTIONABLE.has(role.state) && 'text-feedback-warning-foreground')}>
                                        {t(`${P}.state.${role.state === 'missing' ? 'missing' : 'unknown'}`)}
                                    </p>
                                )}
                                {role.candidates.map(candidate => (
                                    <div key={`${candidate.teamKey}-${candidate.actorId}`} data-runtime-state={candidate.state} className="flex flex-col">
                                        <p>
                                            {candidate.actorId
                                                ? <TeamRecordLink taskId={task.id} target={{ tab: 'members', actorId: candidate.actorId }}>{candidate.name}</TeamRecordLink>
                                                : candidate.name}
                                            <span className="text-content-secondary"> · {runtimeName(candidate.runtime, t)}{candidate.teamName ? ` · ${candidate.teamName}` : ''}</span>
                                        </p>
                                        <p className={clsx(ACTIONABLE.has(candidate.state) && 'text-feedback-warning-foreground')}>{stateText(candidate, work.step, t)}</p>
                                        <p className="text-content-secondary">
                                            {candidate.lastSeen
                                                ? t(`${P}.lastContact`, { time: formatDateTime(candidate.lastSeen, i18n.language) })
                                                : t(`${P}.noContact`)}
                                        </p>
                                    </div>
                                ))}
                                {role.state !== 'connected' && <RoleNext role={role} step={work.step} t={t} />}
                                {role.candidates.length === 0 && (
                                    <p>
                                        <TeamRecordLink taskId={task.id}
                                            target={role.profileId ? { tab: 'members', profileId: role.profileId } : { tab: 'teams' }}>
                                            {t(`${P}.openTeam`)}
                                        </TeamRecordLink>
                                    </p>
                                )}
                            </li>
                        ))}
                    </ul>
                    {contactKnown && <p className="text-xs text-content-secondary">{t(`${P}.contactNote`)}</p>}
                </>
            )}
        </aside>
    );
};
