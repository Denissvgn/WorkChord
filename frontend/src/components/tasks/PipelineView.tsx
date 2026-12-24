import { TaskAssigneeDisplay } from './TaskAssigneeDisplay';
import { useListedDelivery } from './useTaskDeliveryFacts';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router-dom';
import { isGraphLimitError } from '../../utils/graphLimitError';
import { Calendar, Folder } from 'lucide-react';
import clsx from 'clsx';
import type { Task } from '../../types/task';
import { PIPELINE_COLUMNS } from '../../types/agent';
import { priorityChipClassName } from '../ui/tone';
import { AdminAccessGate } from '../settings/AdminAccessGate';
import { QueryErrorState, QueryLoadingState, QueryStaleState } from '../feedback/QueryState';
import { InlineEmptyState } from '../ui/InlineEmptyState';
import { Button } from '../common/Button';
import { NextStepEmptyState } from '../../features/firstRun/NextStepEmptyState';
import { firstRunPlanHref } from '../../features/firstRun/firstRunSteps';
import { useScopeLink } from '../../features/scope/useScopeLink';
import type { usePipelineBoard } from './usePipelineBoard';

/** Stages that wait on a planning decision rather than on an agent. */
const HUMAN_GATED_STAGES: ReadonlySet<string> = new Set(['needs_definition', 'ready_to_assign', 'recovery_required']);
/** The action a row offers in each stage; all open the task's detail with routing and recovery. */
const STAGE_ACTION_KEYS: Partial<Record<string, string>> = {
    needs_definition: 'agentPipeline.actions.define',
    ready_to_assign: 'agentPipeline.actions.assign',
    recovery_required: 'agentPipeline.actions.recover',
    verification_required: 'agentPipeline.actions.review',
};

export function PipelineView({ query, onOpenTask, hasActiveFilters = false, onClearFilters }: {
    query: ReturnType<typeof usePipelineBoard>;
    onOpenTask: (task: Task) => void;
    hasActiveFilters?: boolean;
    onClearFilters?: () => void;
}) {
    const scopeLink = useScopeLink();
    const { t } = useTranslation();
    const [, setParams] = useSearchParams();
    const { page, canRead, isPending, isError, isFetching, error, refresh } = query;
    const columns = PIPELINE_COLUMNS.map(id => ({
        id,
        title: t(`agentPipeline.columns.${id}.title`),
        description: t(`agentPipeline.columns.${id}.description`),
        count: page?.counts[id] ?? 0,
        tasks: page?.stage === id ? page.items : [],
    }));
    const activeStage = columns.find(column => column.id === page?.stage) ?? columns[0];
    // The pipeline read carries no review evidence; the iteration lists do.
    const listed = useListedDelivery(activeStage.tasks);
    const setStageParam = (stage: string) => setParams(previous => {
        const next = new URLSearchParams(previous);
        next.set('stage', stage);
        return next;
    }, { replace: true });
    const filteredTaskCount = columns.reduce(
        (count, column) => count + column.count,
        0,
    );
    // Nothing visible: the stage's list gives way to the empty state, with one action. Clear filters when filters hide
    // the work; otherwise (no agent work at all yet) the first-run step that brings work in. The stage strip stays.
    const showEmpty = page && filteredTaskCount === 0;
    const emptyState = !hasActiveFilters || !onClearFilters ? (
        <NextStepEmptyState
            title={t('agentPipeline.emptyTitle')}
            description={t('emptyStates.pipeline.body')}
            fallback={{ label: t('firstRun.steps.tasks.title'), to: scopeLink(firstRunPlanHref('work')) }}
        />
    ) : (
        <InlineEmptyState
            headingLevel={2}
            title={t('emptyStates.filtered.title')}
            description={t('emptyStates.filtered.body')}
            actions={<Button variant="secondary" onClick={onClearFilters}>{t('emptyStates.filtered.clear')}</Button>}
        />
    );
    if (!canRead) return <AdminAccessGate headingLevel={2} saveVariant="secondary" surface="pipeline"><span /></AdminAccessGate>;
    if (isGraphLimitError(error)) return (
        <QueryErrorState
            message={t('agentPipeline.collectionLimit')}
            isRetrying={isFetching}
            onRetry={() => { void refresh(); }}
        />
    );
    if (isPending && !page) return <QueryLoadingState message={t('agentPipeline.loading')} />;
    if (isError && !page) return <QueryErrorState error={error} message={t('agentPipeline.pipelineUnavailable')} onRetry={() => { void refresh(); }} />;

    return <div className="space-y-4" data-testid="pipeline-view">
        {isError && page && <QueryStaleState message={t('agentPipeline.staleWarning')} onRetry={() => { void refresh(); }} />}
        <p className="text-xs text-content-secondary" role="status">{t('agentPipeline.showingActiveTasks', { count: filteredTaskCount })}</p>
            {/* One strip, left to right: the stages a task moves through. */}
            <nav aria-label={t('agentPipeline.stagesLabel')} className="overflow-x-auto">
                <ol className="flex min-w-max gap-1 xl:grid xl:min-w-0 xl:grid-cols-8">
                    {columns.map((column, index) => (
                        <li key={column.id} className="flex items-stretch">
                            <Button
                                data-page-chrome-control="button" type="button"
                                aria-pressed={column.id === activeStage.id}
                                onClick={() => setStageParam(column.id)}
                                data-testid={`column-${column.id}`}
                                className={clsx(
                                    'flex min-h-16 w-full min-w-36 flex-col items-start gap-1 rounded-md border px-3 py-2 text-left text-sm focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus',
                                    column.id === activeStage.id ? 'border-action bg-action-muted' : 'border-border bg-surface-card hover:bg-surface-hover',
                                )}
                             variant="plain">
                                <span className="flex w-full items-center justify-between gap-2">
                                    <span className="font-semibold text-content-primary">{column.title}</span>
                                    <span className="tabular-nums text-content-secondary">{column.count}</span>
                                </span>
                                {HUMAN_GATED_STAGES.has(column.id) && (
                                    <span className="rounded-full bg-feedback-warning-muted px-2 py-0.5 text-xs text-feedback-warning-foreground">{t('agentPipeline.needsDecision')}</span>
                                )}
                            </Button>
                            {index < columns.length - 1 && <span aria-hidden="true" className="hidden self-center px-0.5 text-content-tertiary xl:hidden">›</span>}
                        </li>
                    ))}
                </ol>
            </nav>

            {showEmpty ? emptyState : (
            <section aria-labelledby="pipeline-stage-title" className="card card-pad space-y-3">
                <div>
                    <h2 id="pipeline-stage-title" className="text-base font-semibold">{t('agentPipeline.stageHeading', { stage: activeStage.title, count: activeStage.count })}</h2>
                    <p className="text-sm text-content-secondary">{activeStage.tasks.some(task => task.rework_handoff?.state === 'held')
                        ? t('agentPipeline.reworkRecoveryDescription') : activeStage.description}</p>
                    {HUMAN_GATED_STAGES.has(activeStage.id) && <p className="mt-1 text-sm text-feedback-warning-foreground">{t(`agentPipeline.decisionHelp.${activeStage.id}`)}</p>}
                </div>
                {activeStage.tasks.length === 0 ? (
                    <p className="text-sm text-content-secondary">{t('agentPipeline.noTasksInState')}</p>
                ) : (
                    <ul className="divide-y divide-border-subtle">
                        {activeStage.tasks.map(task => {
                            const hold = task.rework_handoff;
                            const reasons = hold?.reason_codes.length
                                ? hold.reason_codes.map(code => t(`agentPipeline.reworkReasons.${code}`, { defaultValue: code })).join(' · ')
                                : task.agent_readiness?.blockers?.join(' · ') || activeStage.description;
                            const effort = task.effort_days === null || task.effort_days === undefined
                                ? t('agentPipeline.estimateUnknown')
                                : t('agentPipeline.effort', { days: t('units.daysCompact', { count: task.effort_days }) });
                            return (
                                <li key={task.id} className="flex flex-wrap items-start justify-between gap-3 py-3">
                                    <div className="min-w-0 flex-1 space-y-1">
                                        <Button data-page-chrome-control="button" type="button" onClick={() => onOpenTask(task)} data-testid={`task-card-${task.id}`}
                                            aria-label={t('agentPipeline.inspectTask', { title: task.title, state: activeStage.title })}
                                            className="wrap-break-word text-left font-medium text-action hover:underline focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus" variant="plain">
                                            {t('agentPipeline.taskNumber', { id: task.id })} · {task.title}
                                        </Button>
                                        <p className="text-sm text-content-primary">{t('agentPipeline.reason', { reason: reasons })}</p>
                                        {task.merge_hold && (
                                            <p className="text-sm text-feedback-warning-foreground" data-testid={`merge-hold-${task.id}`}>
                                                {t('agentPipeline.mergeHold', {
                                                    pullRequest: task.merge_hold.external_key ?? task.merge_hold.pull_request ?? '',
                                                    reason: t(`agentPipeline.mergeHoldReasons.${task.merge_hold.reason}`, { defaultValue: task.merge_hold.message }),
                                                })}
                                            </p>
                                        )}
                                        {hold?.state === 'held' && (
                                            <p className="text-sm text-content-secondary">
                                                {hold.owner_actor_id === null
                                                    ? t('agentPipeline.reworkPm')
                                                    : t('agentPipeline.reworkPmActor', { id: hold.owner_actor_id })}
                                            </p>
                                        )}
                                        {activeStage.id === 'active_outside_run' && (
                                            <p className="text-sm text-content-secondary">
                                                {task.assignee ? t('agentPipeline.nextAccountable', { name: task.assignee.name }) : t('agentPipeline.noCapacityOwner')}
                                            </p>
                                        )}
                                        <p className="flex flex-wrap gap-x-3 text-xs text-content-secondary">
                                            {task.project && <span className="inline-flex items-center gap-1"><Folder aria-hidden="true" className="h-3.5 w-3.5" />{task.project.name}</span>}
                                            <span className="inline-flex items-center gap-1"><Calendar aria-hidden="true" className="h-3.5 w-3.5" />{effort}</span>
                                            <TaskAssigneeDisplay task={task} iterationId={task.iteration_id} listed={listed(task)} />
                                            {task.priority === 1 && <span className={`rounded px-1 ${priorityChipClassName(task.priority)}`}>{t('agentPipeline.urgent')}</span>}
                                        </p>
                                    </div>
                                    <div className="flex shrink-0 flex-wrap gap-2">
                                        <Button data-page-chrome-control="button" type="button"  onClick={() => onOpenTask(task)} variant="secondary" size="sm">{t('agentPipeline.openTask')}</Button>
                                        <Button data-page-chrome-control="button" type="button"  onClick={() => onOpenTask(task)} variant="secondary" size="sm">
                                            {t(STAGE_ACTION_KEYS[activeStage.id] ?? 'agentPipeline.inspect')}
                                        </Button>
                                    </div>
                                </li>
                            );
                        })}
                    </ul>
                )}
                {(query.hasNextPage || query.hasLoadedAdditionalPages) && (
                    <div className="flex flex-wrap gap-2">
                        {query.hasNextPage && (
                            <Button variant="secondary" size="sm" isLoading={query.isFetchingNextPage} disabled={isFetching}
                                onClick={() => { void query.fetchNextPage(); }}>
                                {t('agentPipeline.loadMore')}
                            </Button>
                        )}
                        {query.hasLoadedAdditionalPages && (
                            <Button variant="plain" size="sm" disabled={isFetching}
                                onClick={() => { void refresh(); }}>{t('agentPipeline.refresh')}</Button>
                        )}
                    </div>
                )}
            </section>
            )}
    </div>;
}
