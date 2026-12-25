import { useRef, useState } from 'react';
import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import type { TFunction } from 'i18next';
import { Link } from 'react-router-dom';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { taskReturnHref } from '../../navigation/teamRecords';
import { taskService } from '../../services/taskService';
import type { ModelTask, TaskModelOption, TaskModelOptions, TaskRouting } from '../../types/task';
import { getApiErrorStatus } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Select } from '../common/Select';
import { QueryEmptyState, QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { RoutingCheckNotice } from '../tasks/RoutingCheckNotice';
import { ModelCardsView } from './ModelCardsView';
import { QuotaReading } from '../capacity/QuotaReading';
import { taskCardDomain } from './modelCardsModel';

const reasonText = (t: TFunction, reason: string, key = '') => t([
    `modelChoice.reasons.${reason}`, `taskReassign.issues.${reason}`,
], { defaultValue: t('modelChoice.unavailableReason', { reason }), key, publisher: '' });

const optionKey = (option: TaskModelOption) => `${option.actor_id}:${option.binding_id}`;
const optionLabel = (t: TFunction, option: TaskModelOption) => t('modelChoice.option', {
    model: option.model, effort: t(`modelAdministration.effort_${option.effort}`, { defaultValue: option.effort }),
    agent: option.actor_name, binding: option.binding_id,
});

const returnTo = (task: ModelTask) => taskReturnHref(new URLSearchParams({
    fromTask: String(task.task_id),
    project: task.project_id === null ? 'all' : String(task.project_id),
    iteration: task.iteration_id === null ? 'backlog' : String(task.iteration_id),
})) ?? '/tasks';

const accessMessage = (t: TFunction, error: unknown) =>
    [401, 403].includes(getApiErrorStatus(error) ?? 0) ? t('modelChoice.access') : undefined;

const ModelChoiceEditor = ({ taskId }: { taskId: number }) => {
    const { t, i18n } = useTranslation();
    const { readOnly, reason: readOnlyReason } = useReadOnly();
    const { hasAgentKey } = useAgentAccess();
    const client = useQueryClient();
    const [staged, setStaged] = useState<TaskModelOption | null>(null);
    const [savedTask, setSavedTask] = useState<ModelTask | null>(null);
    const [compare, setCompare] = useState(false);
    const bindingSelect = useRef<HTMLSelectElement>(null);

    // feedback-policy: query loading,error,retry,empty - reasons explain tasks without eligible options.
    const optionsQuery = useInfiniteQuery({
        queryKey: ['tasks', 'model-choice', taskId, hasAgentKey],
        queryFn: async ({ signal, pageParam }) => ({ ...await taskService.taskModelOptions(taskId, pageParam, signal), receivedAt: Date.now() }),
        initialPageParam: 0,
        getNextPageParam: page => page.next_after_binding_id ?? undefined,
        retry: protectedQueryRetry,
    });
    const data = optionsQuery.data?.pages[0];
    const pageChanged = optionsQuery.data?.pages.some(page => page.version !== data?.version || page.team_id !== data?.team_id || page.team_source !== data?.team_source);
    const options = optionsQuery.data?.pages.flatMap(page => page.options) ?? [];
    const current = staged && options.find(option => optionKey(option) === optionKey(staged) && option.revision === staged.revision);
    const eligible = current?.reason === null ? current : null;

    // feedback-policy: query loading,error,retry,empty - required to compare a task's domain or check a staged choice.
    const detail = useQuery({
        queryKey: ['tasks', 'model-choice-detail', taskId, data?.version, hasAgentKey],
        queryFn: ({ signal }) => taskService.getDetail(taskId, {}, signal, hasAgentKey),
        enabled: !savedTask && (compare || eligible !== null),
        retry: protectedQueryRetry,
    });
    const loadedTask = detail.isSuccess ? detail.data.task : undefined;
    const matchesVersion = data?.version === loadedTask?.version;
    const brief = matchesVersion ? loadedTask?.brief : null;
    const proposed: TaskRouting | null = eligible && brief ? {
        schema_version: 1, escalation: [], escalate_after_failed_runs: 2, ...brief.routing,
        first_rung: { catalog_key: eligible.catalog_key },
    } : null;

    // feedback-policy: query loading,error,retry,empty - a clear routing check allows save; reviewer warnings stay visible.
    const check = useQuery({
        queryKey: ['tasks', 'model-choice-check', taskId, eligible?.revision],
        queryFn: ({ signal }) => taskService.routingCheck(taskId, eligible?.assignee_id, proposed, { signal, agentCredential: hasAgentKey }),
        enabled: !savedTask && proposed !== null,
        retry: protectedQueryRetry,
    });

    // feedback-policy: mutation pending,inline - a competing edit requires a fresh review before another choice.
    const save = useMutation({
        mutationFn: ({ task, option }: { task: TaskModelOptions; option: TaskModelOption }) => taskService.saveTaskModel(task.task_id, {
            expected_version: task.version, actor_id: option.actor_id, binding_id: option.binding_id,
            assignee_id: option.assignee_id, revision: option.revision,
        }),
        onSuccess: async (_saved, { task }) => {
            setSavedTask(task);
            await Promise.all([
                client.invalidateQueries({ queryKey: ['tasks'] }),
                client.invalidateQueries({ queryKey: ['workload'] }),
            ]);
        },
        onError: async error => {
            if (getApiErrorStatus(error) === 409) {
                setStaged(null);
                await optionsQuery.refetch();
            }
        },
    });
    const stage = (option: TaskModelOption | null) => {
        setStaged(option);
        save.reset();
    };

    if (savedTask) return <div role="status" className="space-y-2 rounded-md border border-border p-3">
        <p>{t('modelChoice.saved', { title: savedTask.title })}</p>
        <Link className="text-action underline" to={returnTo(savedTask)}>{t('modelChoice.returnSaved')}</Link>
    </div>;
    if (optionsQuery.isError && !optionsQuery.isFetchNextPageError) return <QueryErrorState error={optionsQuery.error} fallback={t('modelChoice.optionsFailed')}
        message={accessMessage(t, optionsQuery.error)} onRetry={() => void optionsQuery.refetch()} isRetrying={optionsQuery.isFetching} />;
    if (!data) return <QueryLoadingState message={t('modelChoice.loadingOptions')} />;
    if (pageChanged) return <QueryErrorState message={t('modelChoice.choiceChanged')}
        retryLabel={t('modelChoice.refreshOptions')} onRetry={() => { stage(null); void optionsQuery.refetch(); }} isRetrying={optionsQuery.isFetching} />;

    const reviewing = compare || eligible !== null;
    const blockedByCheck = check.data?.conflict_mode === 'refuse' && !check.data.consistent;
    const canSave = !readOnly && eligible !== null && proposed !== null && detail.isSuccess && !detail.isFetching && check.isSuccess
        && !blockedByCheck && !check.isFetching && !optionsQuery.isFetching && !save.isPending && !save.isError;
    return <section className="space-y-3 rounded-md border border-border p-3" aria-label={data.title}>
        <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h3 className="font-semibold">{data.title}</h3>
            <Link className="text-sm text-action underline" to={returnTo(data)}>{t('modelChoice.openTask')}</Link>
        </div>
        {data.project_id !== null && <p className="text-sm text-content-secondary">
            {loadedTask?.project?.name ?? t('modelChoice.project', { id: data.project_id })}
            {data.team_id != null && <> · {t([
                `modelChoice.teamSource.${data.team_source}`, 'modelChoice.teamSource.unspecified',
            ], { id: data.team_id })}</>}
        </p>}
        {readOnlyReason && <p className="text-sm text-content-secondary">{readOnlyReason}</p>}
        {data.reason && <p role="status">{reasonText(t, data.reason)}</p>}
        {data.planned_binding_id != null && <p>{t('modelChoice.savedPair', {
            key: data.planned_catalog_key, actor: data.planned_actor_id, binding: data.planned_binding_id,
        })}</p>}
        {data.planned_stale && <p role="alert">{t('modelChoice.stalePair')}</p>}
        {save.isError && <QueryErrorState error={save.error} fallback={t('modelChoice.saveFailed')}
            title={t('modelChoice.saveFailed')} onRetry={() => { stage(null); void optionsQuery.refetch(); }} retryLabel={t('modelChoice.refreshOptions')} />}
        {optionsQuery.isFetchNextPageError && <QueryErrorState error={optionsQuery.error} fallback={t('modelChoice.optionsFailed')}
            onRetry={() => void optionsQuery.fetchNextPage()} isRetrying={optionsQuery.isFetching} />}
        {optionsQuery.hasNextPage && <Button type="button" variant="secondary" isLoading={optionsQuery.isFetchingNextPage}
            onClick={() => void optionsQuery.fetchNextPage()}>{t('modelChoice.moreBindings')}</Button>}
        {options.length > 0 && <>
            <Select ref={bindingSelect} label={t('modelChoice.binding')} value={current ? optionKey(current) : ''} disabled={save.isPending} onChange={event => {
                stage(options.find(option => optionKey(option) === event.target.value) ?? null);
            }}>
                <option value="">{t('modelChoice.selectBinding')}</option>
                {options.map(option => <option key={optionKey(option)} value={optionKey(option)}>
                    {optionLabel(t, option)}{option.reason && ` · ${reasonText(t, option.reason, option.catalog_key)}`}
                </option>)}
            </Select>
            {staged && !current && <p role="status">{t('modelChoice.choiceChanged')}</p>}
            {current && <div className="space-y-1 text-sm" role="status">
                <p>{optionLabel(t, current)}</p>
                <p>{current.quota_mode
                    ? t('modelChoice.quota', { mode: t(`modelChoice.quotaModes.${current.quota_mode}`, { defaultValue: current.quota_mode }) })
                    : t('modelChoice.quotaUnknown')}</p>
                <p>{current.available_hours !== null
                    ? t('modelCards.capacityHours', { hours: new Intl.NumberFormat(i18n.language, { maximumFractionDigits: 1 }).format(current.available_hours) })
                    : t('modelCards.capacityUnknown')}</p>
                {current.reason && <p className="text-feedback-warning-foreground">{reasonText(t, current.reason, current.catalog_key)}</p>}
            </div>}
            {current && <QuotaReading observation={current.observation} subject={`${current.actor_name} · ${current.model}`}
                receivedAt={optionsQuery.data?.pages.find(page => page.options.includes(current))?.receivedAt ?? optionsQuery.dataUpdatedAt} />}
            {reviewing && detail.isPending && <QueryLoadingState message={t('modelChoice.loadingTask')} />}
            {reviewing && detail.isError && <QueryErrorState error={detail.error} fallback={t('modelChoice.taskFailed')}
                onRetry={() => void detail.refetch()} isRetrying={detail.isFetching} />}
            {reviewing && loadedTask && (!matchesVersion || !loadedTask.brief) && !detail.isError && (
                <QueryErrorState message={t('modelChoice.choiceChanged')} onRetry={() => { stage(null); void optionsQuery.refetch(); }}
                    retryLabel={t('modelChoice.refreshOptions')} />
            )}
            {proposed && check.isPending && <QueryLoadingState message={t('taskReassign.checking')} />}
            {proposed && check.isError && <QueryErrorState error={check.error} fallback={t('taskReassign.checkFailed')}
                onRetry={() => void check.refetch()} isRetrying={check.isFetching} />}
            {current && proposed && check.isSuccess && <RoutingCheckNotice check={check.data} assigneeName={current.actor_name} showSuggestion={false} />}
            {eligible && <div className="space-y-2">
                <p className="text-sm text-content-secondary">{t(data.assignee_id === null ? 'modelChoice.willAssign' : 'modelChoice.willSave', { agent: eligible.actor_name })}</p>
                <Button type="button" disabled={!canSave} isLoading={save.isPending} onClick={() => {
                    if (canSave && eligible) save.mutate({ task: data, option: eligible });
                }}>{t('modelChoice.save')}</Button>
            </div>}
            <Button type="button" variant="secondary" aria-expanded={compare} onClick={() => setCompare(open => !open)}>
                {t('modelChoice.compare')}
            </Button>
            {compare && loadedTask && matchesVersion && <ModelCardsView key={taskCardDomain(loadedTask)} showBindings={false}
                initialDomain={taskCardDomain(loadedTask)} defaultState="active" cardActions={card => {
                    if (card.state === 'retired') return <p className="text-sm">{t('modelCards.retiredNotChoosable')}</p>;
                    const matching = options.filter(option => card.catalog_keys.includes(option.catalog_key));
                    const choices = matching.filter(option => !option.reason);
                    if (choices.length === 0) return <p className="text-sm text-content-secondary">
                        {t(card.catalog_keys.length > 0 ? 'modelChoice.noCardBinding' : 'modelChoice.unlinkedCard')}
                    </p>;
                    return <ul className="flex flex-wrap gap-2">
                        {choices.map(option => <li key={optionKey(option)}>
                            <Button type="button" size="sm" variant="secondary" disabled={save.isPending}
                                aria-pressed={option.revision === current?.revision} onClick={() => {
                                    stage(option);
                                    bindingSelect.current?.focus();
                                }}>
                                {t('modelChoice.chooseBinding', { option: optionLabel(t, option) })}
                            </Button>
                        </li>)}
                    </ul>;
                }} />}
        </>}
    </section>;
};

export const TaskModelPicker = ({ taskId, projectId, onSelect }: {
    taskId?: number; projectId?: number; onSelect: (id?: number) => void;
}) => {
    const { t } = useTranslation();
    const { hasAgentKey } = useAgentAccess();

    // feedback-policy: query loading,error,retry,empty - additional pages may contain work even when the current page is empty.
    const queue = useInfiniteQuery({
        queryKey: ['tasks', 'needs-model', projectId, hasAgentKey],
        queryFn: ({ signal, pageParam }) => taskService.tasksNeedingModel({ project_id: projectId, after_id: pageParam }, signal),
        initialPageParam: 0,
        getNextPageParam: page => page.next_after_id ?? undefined,
        retry: protectedQueryRetry,
    });
    const tasks = queue.data?.pages.flatMap(page => page.items) ?? [];
    const selected = tasks.find(task => task.task_id === taskId);
    return <section className="space-y-3" aria-label={t('modelChoice.queue')}>
        {queue.isPending && <QueryLoadingState message={t('modelChoice.loadingQueue')} />}
        {queue.isError && <QueryErrorState error={queue.error} fallback={t('modelChoice.queueFailed')} message={accessMessage(t, queue.error)}
            isRetrying={queue.isFetching} onRetry={() => void (queue.isFetchNextPageError ? queue.fetchNextPage() : queue.refetch())} />}
        {queue.isSuccess && tasks.length === 0 && !queue.hasNextPage && <QueryEmptyState title={t('modelChoice.emptyQueue')} />}
        {(tasks.length > 0 || taskId !== undefined) && <Select label={t('modelChoice.task')} value={taskId ?? ''}
            onChange={event => onSelect(event.target.value ? Number(event.target.value) : undefined)}>
            <option value="">{t('modelChoice.selectTask')}</option>
            {taskId !== undefined && !selected && <option value={taskId}>{taskId > 0
                ? t('modelChoice.taskNumber', { id: taskId }) : t('teamPage.recordUnavailable')}</option>}
            {tasks.map(task => <option key={task.task_id} value={task.task_id}>
                {task.title}{task.reason && ` · ${reasonText(t, task.reason)}`}
            </option>)}
        </Select>}
        {queue.hasNextPage && <Button type="button" variant="secondary" isLoading={queue.isFetchingNextPage} onClick={() => void queue.fetchNextPage()}>
            {t('modelChoice.moreTasks')}
        </Button>}
        {taskId !== undefined && (taskId > 0
            ? <ModelChoiceEditor key={taskId} taskId={taskId} />
            : <p role="status">{t('teamPage.recordUnavailable')}</p>)}
    </section>;
};
