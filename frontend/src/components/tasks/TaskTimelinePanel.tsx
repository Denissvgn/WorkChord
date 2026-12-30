import { TechnicalDetails } from '../common/TechnicalDetails';
import { describeFailedRead, type RefusalDetails } from '../../utils/describeRefusal';
import { githubErrorSentences } from '../../utils/refusalSentences';
import i18n from '../../i18n/i18n';
import { useState, type KeyboardEvent } from 'react';
import { useTranslation } from 'react-i18next';
import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Activity, Bot, CircleDot, GitBranch, History, Link as LinkIcon, Plus, RefreshCw, Trash2, X } from 'lucide-react';
import { taskService } from '../../services/taskService';
import type { ExternalLink, Task } from '../../types/task';
import { getApiErrorMessage, isGitHubReadsOff } from '../../utils/apiError';
import { QueryErrorState } from '../feedback/QueryState';
import { GitHubReadsOffNote } from './GitHubReadsOffNote';
import { safeExternalHref } from '../../utils/safeUrl';
import clsx from 'clsx';
import { RequestSourceLinksPanel } from '../requestSources/RequestSourceLinksPanel';
import { formatDateTime } from '../../utils/formatDate';
import { useProjectEditAccess } from '../../features/identity/useProjectEditAccess';
import { useReadOnly } from '../../features/identity/useReadOnly';

import { Button } from '../../components/common/Button';
import { formatDecimal } from '../../utils/workNumbers';
const t = i18n.t.bind(i18n);

interface TaskTimelinePanelProps {
    task: Task;
}

const itemLabels: Record<string, string> = {
    task_created: 'surfaces.taskTimeline.events.taskCreated',
    task_updated: 'surfaces.taskTimeline.events.taskUpdated',
    task_claimed: 'surfaces.taskTimeline.events.taskClaimed',
    task_claim_renewed: 'surfaces.taskTimeline.events.claimRenewed',
    task_claim_released: 'surfaces.taskTimeline.events.claimReleased',
    status_changed: 'surfaces.taskTimeline.events.statusChanged',
    agent_run_started: 'surfaces.taskTimeline.events.runStarted',
    agent_run_finished: 'surfaces.taskTimeline.events.runFinished',
    github_pr_opened: 'surfaces.taskTimeline.events.githubPrOpened',
    github_pr_edited: 'surfaces.taskTimeline.events.githubPrUpdated',
    github_pr_reopened: 'surfaces.taskTimeline.events.githubPrReopened',
    github_pr_synchronize: 'surfaces.taskTimeline.events.githubPrUpdated',
    github_pr_ready_for_review: 'surfaces.taskTimeline.events.githubPrReady',
    github_pr_converted_to_draft: 'surfaces.taskTimeline.events.githubPrDraft',
    github_pr_closed: 'surfaces.taskTimeline.events.githubPrClosed',
    github_pr_merged: 'surfaces.taskTimeline.events.githubPrMerged',
    github_status_automation_failed: 'surfaces.taskTimeline.events.githubAutomationFailed',
    owner_acceptance_override: 'surfaces.taskTimeline.events.ownerAcceptanceOverride',
    closed_acceptance_recorded: 'surfaces.taskTimeline.events.closedAcceptanceRecorded',
    owner_approval_recorded: 'surfaces.taskTimeline.events.ownerApprovalRecorded',
    started_on_accepted_prerequisites: 'surfaces.taskTimeline.events.startedOnAcceptedPrerequisites',
    release_shipped: 'surfaces.taskTimeline.events.releaseShipped',
    'agent.progress': 'surfaces.taskTimeline.events.agentProgress',
    'agent.checkpoint': 'surfaces.taskTimeline.events.agentCheckpoint',
    'agent.recovery_released': 'surfaces.taskTimeline.events.agentReleased',
    'agent.retained_estimate': 'surfaces.taskTimeline.events.retainedEstimate',
    'agent.blocker': 'surfaces.taskTimeline.events.agentBlocker',
    'delivery.stages_recorded': 'surfaces.taskTimeline.events.deliveryStages',
};

// Where recorded delivery times came from and how many: the server sends only these numbers.
const deliveryStagesText = (payload: Record<string, unknown>): string => {
    const number = (name: string) => (typeof payload[name] === 'number' ? payload[name] : 0);
    const [count, voided] = [number('count'), number('voided')];
    if (payload.origin === 'github') {
        return count ? t('surfaces.taskTimeline.deliveryStages.github', { count }) : t('surfaces.taskTimeline.deliveryStages.githubNone');
    }
    return [
        count ? t('surfaces.taskTimeline.deliveryStages.reported', { count }) : '',
        voided ? t('surfaces.taskTimeline.deliveryStages.voided', { count: voided }) : '',
    ].filter(Boolean).join(' ');
};

// The first readable sentence an agent event carries, in the order agents are told to write them.
const eventText = (payload: Record<string, unknown>, eventType?: string): string | null => {
    if (eventType === 'agent.retained_estimate' && typeof payload.remaining_hours === 'number' && typeof payload.run_id === 'number') {
        return t('agentDispatch.estimateEvent', { hours: formatDecimal(payload.remaining_hours, i18n.language, 2), run: payload.run_id });
    }
    if (eventType === 'delivery.stages_recorded') return deliveryStagesText(payload);
    // An owner override's or a recorded acceptance's reason is its explanation; other events' reasons are not shown here.
    const fields = eventType === 'owner_acceptance_override' || eventType === 'closed_acceptance_recorded' ? ['reason'] : ['summary', 'blocker', 'message', 'completed', 'next_step'];
    for (const field of fields) {
        const value = payload[field];
        if (typeof value === 'string' && value.trim()) return value;
    }
    return null;
};

/** agdash links name a session observed on one computer; a loopback address opens only there. */
const AGDASH = 'agdash';
const LOOPBACK_HOSTS = new Set(['localhost', '127.0.0.1', '[::1]', '::1']);
const opensLocally = (link: ExternalLink) => {
    if (link.provider !== AGDASH || !link.url) return false;
    try {
        const host = new URL(link.url).hostname;
        return LOOPBACK_HOSTS.has(host) || host.startsWith('127.');
    } catch {
        return false;
    }
};

const providerLabel = (provider: string) => provider === AGDASH ? t('surfaces.taskTimeline.agdashSession') : (
    provider
        .split(/[_\s-]+/)
        .filter(Boolean)
        .map(part => part.charAt(0).toUpperCase() + part.slice(1))
        .join(' ') || t('surfaces.taskTimeline.external')
);

const linkLabel = (link: ExternalLink) => (
    link.title || link.external_key || link.url || providerLabel(link.provider)
);

const githubUrlPattern = /^(https?:\/\/)?(www\.)?github\.com\/[^/\s]+\/[^/\s]+\/(?:(pull|issues)\/\d+(?:[/?#].*)?|tree\/[^?\s#]+(?:[/?#].*)?)$/i;

const metadataString = (link: ExternalLink, key: string) => {
    const value = link.metadata_json?.[key];
    return typeof value === 'string' ? value : null;
};

const metadataNumber = (link: ExternalLink, key: string) => {
    const value = link.metadata_json?.[key];
    if (typeof value === 'number') return value;
    if (typeof value === 'string' && /^\d+$/.test(value)) return Number(value);
    return null;
};

const githubTypeLabel = (type: string | null) => {
    if (type === 'pull_request') return 'PR';
    if (type === 'issue') return t('surfaces.taskTimeline.issue');
    if (type === 'branch') return t('surfaces.taskTimeline.branch');
    return null;
};

const githubDetails = (link: ExternalLink) => {
    if (link.provider !== 'github') return null;

    const repo = metadataString(link, 'repo_full_name');
    const type = githubTypeLabel(metadataString(link, 'github_type'));
    const number = metadataNumber(link, 'number');
    const branch = metadataString(link, 'branch');
    const target = number !== null ? `#${number}` : branch;
    return [repo, type, target].filter(Boolean).join(' · ');
};

const isRefreshableGitHubPr = (link: ExternalLink) => (
    !link.is_legacy
    && Boolean(link.id)
    && link.provider === 'github'
    && metadataString(link, 'github_type') === 'pull_request'
);

const linkTooltip = (link: ExternalLink) => {
    const parts = [linkLabel(link), githubDetails(link)];
    const refreshedAt = metadataString(link, 'status_refreshed_at');
    const refreshError = metadataString(link, 'status_refresh_error');
    if (refreshedAt) parts.push(t('surfaces.taskTimeline.refreshedAt', { date: formatDateTime(refreshedAt) }));
    // What happened only: a tooltip cannot know whether this server still reads GitHub, so it advises nothing.
    if (refreshError) {
        const { what } = githubErrorSentences(metadataString(link, 'status_refresh_error_code'));
        parts.push(t('surfaces.taskTimeline.refreshError', { error: what }));
    }
    if (opensLocally(link)) parts.push(t('surfaces.taskTimeline.agdashLocal'));
    return parts.filter(Boolean).join('\n');
};

export const TaskTimelinePanel = ({ task }: TaskTimelinePanelProps) => {
    useTranslation();
    const [nowMs] = useState(() => Date.now());
    const [githubUrl, setGithubUrl] = useState('');
    const [linkError, setLinkFailure] = useState<{ message: string; details?: RefusalDetails | null } | null>(null);
    const setLinkError = (message: string | null, details?: RefusalDetails | null) => setLinkFailure(message === null ? null : { message, details });
    const [deletingLinkId, setDeletingLinkId] = useState<number | null>(null);
    const [refreshingLinkId, setRefreshingLinkId] = useState<number | null>(null);
    const queryClient = useQueryClient();
    const { canEdit } = useProjectEditAccess(task.project_id);
    const readOnly = useReadOnly();

    // feedback-policy: query loading,error,retry,empty - explicit history loading and retry.
    const timelineQuery = useInfiniteQuery({
        queryKey: ['task-timeline', task.id],
        initialPageParam: undefined as string | undefined,
        queryFn: ({ pageParam }) => taskService.getTimelinePage(task.id, pageParam),
        getNextPageParam: page => page.has_more ? page.next_cursor ?? undefined : undefined,
    });
    const linksQuery = useQuery({
        queryKey: ['task-external-links', task.id],
        staleTime: 0,
        queryFn: () => taskService.getExternalLinks(task.id),
        initialData: task.external_links,
    });
    const timelineData = timelineQuery.data ? { items: timelineQuery.data.pages.flatMap(page => page.items) } : undefined;
    const isLoading = timelineQuery.isLoading;
    const externalLinks = linksQuery.isError ? [] : linksQuery.data ?? task.external_links;
    const linksAreFetching = linksQuery.isFetching;

    const invalidateLinks = () => {
        queryClient.invalidateQueries({ queryKey: ['task-external-links', task.id] });
        queryClient.invalidateQueries({ queryKey: ['task-timeline', task.id] });
        queryClient.invalidateQueries({ queryKey: ['github-reconciliation', task.id] });
        handleRequestLinksChanged();
    };

    const createGitHubLinkMutation = useMutation({
        mutationFn: (url: string) => taskService.createGitHubExternalLink(task.id, { url }),
        onSuccess: () => {
            setGithubUrl('');
            setLinkError(null);
            invalidateLinks();
        },
        onError: (error: unknown) => {
            setLinkError(getApiErrorMessage(error, t('surfaces.taskTimeline.failedToLinkGitHub')));
        },
    });

    const deleteLinkMutation = useMutation({
        mutationFn: (linkId: number) => taskService.deleteExternalLink(linkId),
        onSuccess: () => {
            setLinkError(null);
            invalidateLinks();
        },
        onError: (error: unknown) => {
            setLinkError(getApiErrorMessage(error, t('surfaces.taskTimeline.failedToDeleteLink')));
        },
    });

    const refreshGitHubLinkMutation = useMutation({
        mutationFn: (linkId: number) => taskService.refreshGitHubExternalLink(linkId),
        onSuccess: () => {
            setLinkError(null);
            invalidateLinks();
        },
        onError: (error: unknown) => {
            // Reads that are not configured are explained below the field, not reported as a failure.
            if (isGitHubReadsOff(error)) { setLinkError(null); return; }
            const refusal = describeFailedRead(error, t('surfaces.taskTimeline.failedToRefreshGitHub'));
            setLinkError(refusal.message, refusal.details);
        },
    });

    const claimIsStale = task.claim_expires_at
        ? new Date(task.claim_expires_at).getTime() < nowMs
        : false;

    const handleGitHubLink = () => {
        const trimmedUrl = githubUrl.trim();

        if (!trimmedUrl) {
            setLinkError(t('surfaces.taskTimeline.enterGitHubUrl'));
            return;
        }

        if (!githubUrlPattern.test(trimmedUrl)) {
            setLinkError(t('surfaces.taskTimeline.pasteGitHubPRIssueOrBranchURL'));
            return;
        }

        createGitHubLinkMutation.mutate(trimmedUrl);
    };

    const handleGitHubLinkKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
        if (event.key !== 'Enter' || event.nativeEvent.isComposing) return;

        event.preventDefault();
        if (createGitHubLinkMutation.isPending || !githubUrl.trim()) return;
        handleGitHubLink();
    };

    const handleDeleteLink = (linkId: number) => {
        setDeletingLinkId(linkId);
        deleteLinkMutation.mutate(linkId, {
            onSettled: () => setDeletingLinkId(null),
        });
    };

    const handleRefreshLink = (linkId: number) => {
        setRefreshingLinkId(linkId);
        refreshGitHubLinkMutation.mutate(linkId, {
            onSettled: () => setRefreshingLinkId(null),
        });
    };

    const handleRequestLinksChanged = () => {
        queryClient.invalidateQueries({ queryKey: ['tasks'] });
        queryClient.invalidateQueries({ queryKey: ['tasks', task.iteration_id] });
        queryClient.invalidateQueries({ queryKey: ['task', task.id] });
        if (task.project_id) {
            queryClient.invalidateQueries({ queryKey: ['projectSummary', task.project_id] });
            queryClient.invalidateQueries({ queryKey: ['projectTasks', task.project_id] });
        }
    };

    return (
        <div className="border border-border rounded-lg p-4 bg-surface-muted space-y-4">
            <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-sm font-medium text-content-primary">
                    <History className="w-4 h-4 text-content-secondary" />
                    {t('surfaces.taskTimeline.timeline')}
                    <span className="rounded-full border border-border bg-surface-subtle px-2 py-0.5 text-wc-micro font-medium text-content-secondary">
                        {task.request_count ?? 0} {t('surfaces.taskTimeline.requests')}
                    </span>
                </div>
                <span className="text-xs text-content-secondary">v{task.version}</span>
            </div>

            {timelineQuery.isError && (
                <QueryErrorState error={timelineQuery.error} onRetry={() => void timelineQuery.refetch()} />
            )}
            {linksQuery.isError && (
                <QueryErrorState error={linksQuery.error} onRetry={() => void linksQuery.refetch()} />
            )}

            <div className="space-y-3">
                {task.claimed_by && (
                    <span className={clsx(
                        "inline-flex items-center gap-1 px-2 py-1 rounded-full border",
                        claimIsStale
                            ? "bg-feedback-warning-muted text-feedback-warning-foreground border-feedback-warning-border"
                            : "border-border bg-surface-subtle text-content-secondary"
                    )}>
                        <Bot className="w-3 h-3" />
                        {claimIsStale ? t('surfaces.taskTimeline.staleClaim') : t('surfaces.taskTimeline.claimed')}: {task.claimed_by.display_name}
                    </span>
                )}

                <RequestSourceLinksPanel
                    targetType="task"
                    targetId={task.id}
                    initialCount={task.request_count ?? 0}
                    title={t('surfaces.taskTimeline.requestSources')}
                    compact
                    onChanged={handleRequestLinksChanged}
                    readOnlyReason={readOnly.reason}
                />

                <div className="rounded-md border border-border bg-surface-card p-3">
                    <div className="mb-2 flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2 text-xs font-semibold uppercase text-content-secondary">
                            <LinkIcon className="h-3.5 w-3.5" />
                            {t('surfaces.taskTimeline.externalLinks')}
                        </div>
                        {linksAreFetching && (
                            <span className="text-wc-micro text-content-tertiary">{t('surfaces.taskTimeline.refreshing')}</span>
                        )}
                    </div>

                    {canEdit && <div className="mb-3 flex flex-col gap-2 sm:flex-row">
                        <input
                            type="text"
                            aria-label={t('surfaces.taskTimeline.pasteGitHubPRIssueOrBranchURL')}
                            value={githubUrl}
                            onKeyDown={handleGitHubLinkKeyDown}
                            onChange={event => {
                                setGithubUrl(event.target.value);
                                if (linkError) setLinkError(null);
                            }}
                            placeholder={t('surfaces.taskTimeline.pasteGitHubPRIssueOrBranchURL')}
                            className="min-w-0 flex-1 rounded-md border border-border-strong px-3 py-1.5 text-xs text-content-primary shadow-xs focus:border-action focus:outline-hidden focus:ring-1 focus:ring-focus"
                        />
                        <Button
                            type="button"
                            onClick={handleGitHubLink}
                            isLoading={createGitHubLinkMutation.isPending}
                            disabled={createGitHubLinkMutation.isPending || !githubUrl.trim()}
                            className="inline-flex items-center justify-center gap-1 rounded-md bg-action px-3 py-1.5 text-xs font-medium text-content-emphasis transition hover:bg-action-hover disabled:cursor-not-allowed disabled:opacity-50"
                         variant="secondary">
                            <Plus className="h-3.5 w-3.5" />
                            {t('surfaces.taskTimeline.link')}
                        </Button>
                    </div>}

                    {isGitHubReadsOff(refreshGitHubLinkMutation.error) && <div className="mb-3"><GitHubReadsOffNote error={refreshGitHubLinkMutation.error} /></div>}
                    {linkError && (
                        <div role="alert" className="mb-3 flex items-start justify-between gap-2 rounded-md border border-feedback-danger-border bg-feedback-danger-muted px-3 py-2 text-xs text-feedback-danger-foreground">
                            <div className="min-w-0 space-y-1">
                                <span>{linkError.message}</span>
                                <TechnicalDetails details={linkError.details} />
                            </div>
                            <Button
                                type="button"
                                onClick={() => setLinkError(null)}
                                className="shrink-0 rounded p-0.5 text-feedback-danger hover:bg-feedback-danger-muted-hover"
                                aria-label={t('surfaces.taskTimeline.dismissExternalLinkError')} title={t('surfaces.taskTimeline.dismissExternalLinkError')}
                             variant="secondary">
                                <X className="h-3.5 w-3.5" />
                            </Button>
                        </div>
                    )}

                    {externalLinks.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                            {externalLinks.map((link, index) => {
                                const label = linkLabel(link);
                                const details = githubDetails(link);
                                const refreshError = metadataString(link, 'status_refresh_error');
                                const content = (
                                    <>
                                        {link.provider === AGDASH
                                            ? <Activity aria-hidden="true" className="h-3 w-3 shrink-0 text-content-secondary" />
                                            : <GitBranch className="h-3 w-3 shrink-0 text-content-secondary" />}
                                        <span className="truncate">{label}</span>
                                        <span className="shrink-0 text-content-tertiary">
                                            {details || providerLabel(link.provider)}
                                        </span>
                                        {link.status && (
                                            <span className="shrink-0 rounded-full border border-border bg-surface-subtle px-1.5 py-0.5 text-wc-micro font-medium text-content-secondary">
                                                {link.status}
                                            </span>
                                        )}
                                        {refreshError && (
                                            <span className="shrink-0 rounded-full bg-feedback-danger-muted px-1.5 py-0.5 text-wc-micro font-medium text-feedback-danger-foreground">
                                                {t('surfaces.taskTimeline.refreshFailed')}
                                            </span>
                                        )}
                                        {link.is_legacy && (
                                            <span className="shrink-0 rounded-full bg-feedback-warning-muted px-1.5 py-0.5 text-wc-micro font-medium text-feedback-warning-foreground">
                                                {t('surfaces.taskTimeline.legacy')}
                                            </span>
                                        )}
                                    </>
                                );

                                return (
                                    <span
                                        key={`${link.id ?? 'legacy'}-${index}`}
                                        className="inline-flex max-w-full items-center overflow-hidden rounded-full border border-border bg-surface-muted text-xs text-content-primary"
                                    >
                                        {link.url ? (
                                            <a
                                                href={safeExternalHref(link.url)}
                                                target="_blank"
                                                rel="noreferrer"
                                                title={linkTooltip(link)}
                                                className="inline-flex min-w-0 max-w-[320px] items-center gap-1 px-2 py-1 hover:text-action"
                                            >
                                                {content}
                                            </a>
                                        ) : (
                                            <span
                                                className="inline-flex min-w-0 max-w-[320px] items-center gap-1 px-2 py-1"
                                                title={linkTooltip(link)}
                                            >
                                                {content}
                                            </span>
                                        )}
                                        {canEdit && isRefreshableGitHubPr(link) && (
                                            <Button
                                                type="button"
                                                onClick={() => handleRefreshLink(link.id!)}
                                                disabled={refreshGitHubLinkMutation.isPending}
                                                className="task-link-icon-action inline-flex shrink-0 items-center justify-center border-l border-border text-content-tertiary hover:bg-action-muted hover:text-action disabled:cursor-not-allowed disabled:opacity-50"
                                                aria-label={t('surfaces.taskTimeline.refreshNamedLink', { label })}
                                                title={t('surfaces.taskTimeline.refreshGitHubStatus')}
                                             variant="secondary">
                                                <RefreshCw className={clsx(
                                                    "h-3 w-3",
                                                    refreshingLinkId === link.id && "animate-spin"
                                                )} />
                                            </Button>
                                        )}
                                        {canEdit && !link.is_legacy && link.id && (
                                            <Button
                                                type="button"
                                                onClick={() => handleDeleteLink(link.id!)}
                                                disabled={deleteLinkMutation.isPending}
                                                className="task-link-icon-action inline-flex shrink-0 items-center justify-center border-l border-border text-content-tertiary hover:bg-feedback-danger-muted hover:text-feedback-danger-foreground disabled:cursor-not-allowed disabled:opacity-50"
                                                aria-label={t('surfaces.taskTimeline.deleteNamedLink', { label })}
                                                title={t('surfaces.taskTimeline.deleteLink')}
                                             variant="secondary">
                                                <Trash2 className={clsx(
                                                    "h-3 w-3",
                                                    deletingLinkId === link.id && "opacity-50"
                                                )} />
                                            </Button>
                                        )}
                                    </span>
                                );
                            })}
                        </div>
                    ) : !linksQuery.isError ? (
                        <div className="text-xs text-content-secondary">{t('surfaces.taskTimeline.noExternalLinksYet')}</div>
                    ) : null}
                </div>
            </div>

            {timelineQuery.isError ? null : isLoading ? (
                <div className="text-sm text-content-secondary">{t('surfaces.taskTimeline.loadingTimeline')}</div>
            ) : timelineData && timelineData.items.length > 0 ? (
                <div className="space-y-3 max-h-72 overflow-y-auto pr-1">
                    {timelineData.items.map((item, index) => {
                        const artifactLinks = Array.isArray(item.payload.artifact_links)
                            ? item.payload.artifact_links as string[]
                            : [];
                        const artifactLabel = typeof item.payload.artifact_label === 'string'
                            ? item.payload.artifact_label
                            : t('common.artifact');
                        const title = itemLabels[item.title] ? t(itemLabels[item.title]) : item.title;
                        const summary = eventText(item.payload, item.title);

                        return (
                            <div key={`${item.item_type}-${item.timestamp}-${index}`} className="flex gap-3">
                                <div className="pt-1">
                                    <CircleDot className={clsx(
                                        "w-3.5 h-3.5",
                                        item.actor_type === 'agent' ? "text-action" : "text-content-tertiary"
                                    )} />
                                </div>
                                <div className="min-w-0 flex-1">
                                    <div className="flex items-baseline justify-between gap-2">
                                        <span className="min-w-0 break-words text-sm font-medium text-content-primary">{title}</span>
                                        <span className="text-wc-micro text-content-secondary shrink-0">
                                            {formatDateTime(item.timestamp)}
                                        </span>
                                    </div>
                                    <div className="text-xs text-content-secondary mt-0.5">
                                        {item.actor_name || item.actor_type || t('common.system')}
                                        {item.payload?.local_profile_id != null && <span> · {t('identity.localNotVerified')}</span>}
                                        {item.trace_id && <span> - {item.trace_id}</span>}
                                    </div>
                                    {summary && <p className="text-xs text-content-primary mt-1">{summary}</p>}
                                    {artifactLinks.length > 0 && (
                                        <div className="flex flex-wrap gap-1 mt-2">
                                            {artifactLinks.map((link) => (
                                                <a
                                                    key={link}
                                                    href={safeExternalHref(link)}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    className="text-xs text-action bg-action-muted px-2 py-0.5 rounded border border-action"
                                                >
                                                    {artifactLabel}
                                                </a>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </div>
            ) : (
                <div className="text-sm text-content-secondary">{t('surfaces.taskTimeline.noEventsYet')}</div>
            )}
            {timelineQuery.hasNextPage && <Button type="button"  disabled={timelineQuery.isFetchingNextPage}
                onClick={() => void timelineQuery.fetchNextPage()} variant="secondary">{t('teamwork.loadMore')}</Button>}
        </div>
    );
};
