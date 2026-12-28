import { useLayoutEffect, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { Bot, UserRound } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { QueryErrorState } from '../feedback/QueryState';
import { taskService } from '../../services/taskService';
import { teamService } from '../../services/teamService';
import { assignmentOptions } from '../../features/planningMasters/assignmentOptions';
import { iterationService } from '../../services/iterationService';
import { planningIssueTasksHref, taskMatchesPlanningIssue } from '../../features/planningMasters/planningTaskIssues';
import { useScopeLink } from '../../features/scope/useScopeLink';
import type { Task, TaskBulkOperationRequest, TaskBulkOperationResponse } from '../../types/task';
import type { MemberWorkload, TeamMember } from '../../types/team';
import { effortDayCount, formatDecimal } from '../../utils/workNumbers';
import { getApiErrorMessage } from '../../utils/apiError';
import { resultsNeedingRouting, routingChangeItems, routingNeedsResolution, type RoutingChangeItem } from '../../utils/routingCheck';
import { RoutingResultsList } from '../tasks/RoutingCheckNotice';
import { PlanOwnerApprovals } from './PlanOwnerApprovals';

import { Select } from '../../components/common/Select';
interface Props { iterationId: number; iterationRevision?: number; tasks: Task[]; members: TeamMember[]; unassignedCount: number; effortCount: number; agentDefinition?: ReactNode }
interface RowLoad { member: TeamMember; current: number; capacity: number; added: number; unknown: boolean }
interface Batch { request: TaskBulkOperationRequest; response: TaskBulkOperationResponse; items: RoutingChangeItem[]; canKeep: boolean }
const effortHours = (task: Task) => task.effort_hours ?? (task.effort_days ?? 0) * (task.nominal_day_hours ?? 8);
const workloadSignature = (workloads: MemberWorkload[]) => workloads.map(workload => [workload.team_member_id, workload.allocated_hours, workload.allocated_days,
    workload.capacity_hours, workload.capacity_days, workload.nominal_day_hours]);

export const PlanBlockersSection = ({ iterationId, iterationRevision, tasks, members, unassignedCount, effortCount, agentDefinition }: Props) => {
    const { t, i18n } = useTranslation();
    const scopeLink = useScopeLink();
    const client = useQueryClient();
    const readOnly = useReadOnly();
    const unassigned = useMemo(() => tasks.filter(task => taskMatchesPlanningIssue(task, 'unassigned')), [tasks]);
    const missingEffort = tasks.filter(task => taskMatchesPlanningIssue(task, 'missing-effort'));
    const [choices, setChoices] = useState<Record<string, number>>({});
    const [preview, setPreview] = useState<{ signature: string; observedRevision?: number; batches: Batch[]; loads: RowLoad[] } | null>(null);
    const [pending, setPending] = useState(false);
    const [message, setMessage] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);
    const refresh = async () => {
        await Promise.all(['tasks', 'planning-navigation-summary', 'plan-assignment', 'workload', 'gantt', 'projectSummary'].map(key => client.invalidateQueries({ queryKey: [key] })));
    };
    // feedback-policy: query loading,error,retry,empty - assignment controls wait for complete recommendations and workloads; errors offer retry.
    const query = assignmentOptions(iterationId, unassigned, members);
    const options = useQuery({ ...query,
        enabled: unassigned.length > 0,
    });
    const groups = useMemo(() => {
        const byLabel = new Map<string, { key: string; label: string; tasks: Task[]; recommended?: number }>();
        for (const task of unassigned) {
            const labels = (options.data?.labels ?? []).filter(label => task.tags.includes(label.slug)).sort((a, b) => a.slug.localeCompare(b.slug));
            const key = JSON.stringify(labels.map(label => label.slug));
            const group = byLabel.get(key) ?? { key, label: labels.map(label => label.name).join(' + ') || t('planWork.noCapability'), tasks: [] };
            group.tasks.push(task); byLabel.set(key, group);
        }
        for (const group of byLabel.values()) {
            const scores = new Map<number, number>();
            for (const task of group.tasks) {
                for (const row of options.data?.recommendations.find(item => item.id === task.id)?.rows ?? []) {
                    if (members.some(member => member.id === row.team_member_id)) scores.set(row.team_member_id, (scores.get(row.team_member_id) ?? 0) + row.score);
                }
            }
            group.recommended = [...scores.entries()].sort((a, b) => b[1] - a[1])[0]?.[0];
        }
        return [...byLabel.values()];
    }, [unassigned, options.data, members, t]);
    const selectedRow = (group: typeof groups[number]) => choices[group.key] ?? group.recommended;
    const assignments = groups.map(group => ({ row: selectedRow(group), tasks: group.tasks }));
    const assignmentSignature = assignments.map(group => [group.row, group.tasks.map(task => [task.id, task.version, effortHours(task)])]);
    const assignmentIdentity = JSON.stringify([iterationId, assignmentSignature]);
    const liveInputs = useRef({ assignmentIdentity, iterationRevision, generation: 0, execution: 0, mounted: true });
    useLayoutEffect(() => {
        const live = liveInputs.current;
        if (live.assignmentIdentity !== assignmentIdentity || live.iterationRevision !== iterationRevision) {
            live.generation++;
            live.assignmentIdentity = assignmentIdentity;
            live.iterationRevision = iterationRevision;
        }
    }, [assignmentIdentity, iterationRevision]);
    useLayoutEffect(() => {
        const live = liveInputs.current;
        live.mounted = true;
        return () => { live.mounted = false; };
    }, []);
    const signatureFor = (workloads: MemberWorkload[]) => JSON.stringify([assignmentSignature,
        workloadSignature(workloads.filter(workload => assignments.some(group => group.row === workload.team_member_id)))]);
    const signature = options.data && signatureFor(options.data.workloads);
    const currentPreview = preview && preview.signature === signature && (preview.observedRevision === iterationRevision || preview.batches[0]?.response.input_revisions?.[iterationId] === iterationRevision) ? preview : null;
    // Once observed inputs invalidate a preview, a later reversion cannot revive its dry run.
    if (preview && !currentPreview) setPreview(null);
    const rowLoads = members.flatMap(member => {
        const assigned = assignments.filter(group => group.row === member.id).flatMap(group => group.tasks);
        if (!assigned.length) return [];
        const workload = options.data?.workloads.find(row => row.team_member_id === member.id);
        const day = workload?.nominal_day_hours ?? 8;
        const current = workload?.allocated_hours ?? (workload?.allocated_days ?? 0) * day;
        const capacity = workload?.capacity_hours ?? (workload?.capacity_days ?? 0) * day;
        return [{ member, current, capacity, added: assigned.reduce((sum, task) => sum + effortHours(task), 0), unknown: assigned.some(task => !(task.effort_days && task.effort_days > 0)) }];
    });
    const previewAssignments = async () => {
        setPending(true); setError(null); setMessage(null); setPreview(null);
        const generation = liveInputs.current.generation;
        const execution = ++liveInputs.current.execution;
        const ownsExecution = () => liveInputs.current.mounted && liveInputs.current.execution === execution;
        const isCurrent = () => ownsExecution() && liveInputs.current.generation === generation;
        try {
            const revision = (await iterationService.getById(iterationId)).revision;
            if (!isCurrent()) return;
            if (revision === undefined || (iterationRevision !== undefined && revision < iterationRevision)) throw new Error(t('planWork.refreshRequired'));
            const workloads = await Promise.all(rowLoads.map(load => teamService.getWorkload(load.member.id)));
            if (!isCurrent()) return;
            const loads = rowLoads.map(load => {
                const workload = workloads.find(row => row.team_member_id === load.member.id)!;
                const day = workload.nominal_day_hours ?? 8;
                return { ...load, current: workload.allocated_hours ?? workload.allocated_days * day,
                    capacity: workload.capacity_hours ?? workload.capacity_days * day };
            });
            const batches: Batch[] = [];
            for (const load of rowLoads) {
                const selected = assignments.filter(group => group.row === load.member.id).flatMap(group => group.tasks);
                const request: TaskBulkOperationRequest = { task_ids: selected.map(task => task.id), action: 'set_assignee', payload: { assignee_id: load.member.id }, dry_run: true,
                    expected_versions: Object.fromEntries(selected.map(task => [task.id, task.version])), expected_revisions: { [iterationId]: revision } };
                const response = await taskService.runBulkOperation(request);
                if (!isCurrent()) return;
                // A reviewer that no longer fits the new assignee is a choice to make in the preview, not a failure.
                const settled = (result: TaskBulkOperationResponse['results'][number]) => result.outcome === 'would_update'
                    || (result.outcome === 'failed' && routingNeedsResolution(result.routing_check));
                if (response.results.length !== selected.length || response.results.some(result => !settled(result))
                    || response.input_revisions?.[iterationId] !== revision || selected.some(task => response.task_versions?.[task.id] !== task.version)) {
                    throw new Error(response.results.find(result => result.error)?.error || t('planWork.refreshRequired'));
                }
                const needing = resultsNeedingRouting(response.results);
                // Using the suggested routing can rewrite more tasks than the ones that conflict, so list what it would change.
                const suggested = needing.length > 0
                    ? await taskService.runBulkOperation({ ...request, payload: { ...request.payload, routing_resolution: 'apply_suggestion' } })
                    : null;
                if (!isCurrent()) return;
                batches.push({ request, response, items: suggested ? routingChangeItems(needing, suggested.results) : [],
                    canKeep: needing.every(result => result.routing_check?.conflict_mode === 'warn') });
            }
            if (!isCurrent()) return;
            const initialWorkloads = options.data!.workloads;
            const previewWorkloads = initialWorkloads.map(row => workloads.find(fresh => fresh.team_member_id === row.team_member_id) ?? row);
            client.setQueryData<Awaited<ReturnType<typeof query.queryFn>>>(query.queryKey, current => {
                if (!current || !isCurrent()) return current;
                return { ...current, workloads: current.workloads.map(row => {
                    const initial = initialWorkloads.find(item => item.team_member_id === row.team_member_id);
                    const fresh = workloads.find(item => item.team_member_id === row.team_member_id);
                    if (!initial || !fresh) return row;
                    return JSON.stringify(workloadSignature([row])) === JSON.stringify(workloadSignature([initial])) ? fresh : row;
                }) };
            });
            if (isCurrent()) setPreview({ signature: signatureFor(previewWorkloads), observedRevision: iterationRevision, batches, loads });
        } catch (err) { if (isCurrent()) setError(getApiErrorMessage(err, t('planWork.refreshRequired'))); }
        finally { if (ownsExecution()) setPending(false); }
    };
    const routingItems = currentPreview ? currentPreview.batches.flatMap(batch => batch.items) : [];
    const routingCanKeep = currentPreview ? currentPreview.batches.every(batch => batch.canKeep) : false;
    const taskTitles = new Map(tasks.map(task => [task.id, task.title]));
    const apply = async (resolution?: 'apply_suggestion') => {
        if (!currentPreview) return;
        setPending(true); setError(null); setMessage(null);
        let applied = 0;
        try {
            let revisions = currentPreview.batches[0].response.input_revisions;
            for (const batch of currentPreview.batches) {
                const request = resolution && batch.items.length > 0 ? { ...batch.request, payload: { ...batch.request.payload, routing_resolution: resolution } } : batch.request;
                const response = await taskService.runBulkOperation({ ...request, dry_run: false,
                    expected_versions: batch.response.task_versions, expected_revisions: revisions });
                applied += response.results.filter(result => result.outcome === 'updated').length;
                if (response.failed_count || response.results.some(result => result.outcome !== 'updated')) throw new Error(t('planWork.refreshRequired'));
                const revision = response.results[0]?.task?.iteration_revision;
                if (revision === undefined) throw new Error(t('planWork.refreshRequired'));
                revisions = { [iterationId]: revision };
            }
            setMessage(t('planWork.assigned', { count: applied }));
        } catch (err) { setError(t('planWork.assignFailed', { count: applied }) + ' ' + getApiErrorMessage(err, t('planWork.refreshRequired'))); }
        finally { setPreview(null); await refresh(); setPending(false); }
    };
    const tasksLink = (issue: 'unassigned' | 'missing-effort') => scopeLink(planningIssueTasksHref({ issue, iterationId, returnStepId: 'blockers' }));
    const hours = (value: number) => t('capacity.hourValue', { hours: formatDecimal(value, i18n.language) });
    return <div className="space-y-6">
        <section aria-labelledby="plan-needs-assignee" className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3"><h3 id="plan-needs-assignee" className="font-semibold">{t('planWork.needsAssignee', { count: unassignedCount })}</h3>
                <Link className="text-action underline" to={tasksLink('unassigned')}>{t('planWork.editSelection')}</Link></div>
            {options.isLoading && <p role="status">{t('common.loading')}</p>}
            {options.isError && <QueryErrorState error={options.error} onRetry={() => void options.refetch()} />}
            {!unassigned.length && <p className="text-content-secondary">{t('planWork.noAssigneeGaps')}</p>}
            {options.isSuccess && groups.map(group => {
                const row = members.find(member => member.id === selectedRow(group));
                const recommended = members.find(member => member.id === group.recommended);
                const workload = options.data.workloads.find(load => load.team_member_id === row?.id);
                return <div key={group.key} className="border-b border-border py-3 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-3"><div className="min-w-0"><h4 className="font-medium">{group.label} · {t('planWork.taskCount', { count: group.tasks.length })}</h4>
                        <p className="text-sm text-content-secondary">{recommended ? t('planWork.recommended', { name: recommended.name }) : t('planWork.chooseRow')}</p></div>
                        <label className="flex items-center gap-2">{row?.profile?.profile_kind === 'agent' ? <Bot size={16} aria-label={t('capacity.agent')} /> : <UserRound size={16} aria-label={t('capacity.person')} />}
                            <span className="sr-only">{t('planWork.assigneeFor', { label: group.label })}</span>
                            <DisabledControl reason={readOnly.reason} disabled={pending}>
                                {props => <Select {...props} className="input" value={selectedRow(group) ?? ''} onChange={event => { setChoices(values => ({ ...values, [group.key]: Number(event.target.value) })); setPreview(null); }}>
                                    <option value="" disabled>{t('planWork.chooseRow')}</option>{members.map(member => <option value={member.id} key={member.id}>{member.name}</option>)}
                                </Select>}
                            </DisabledControl></label></div>
                    {workload && <p className="text-sm text-content-secondary">{t('planWork.currentLoad', { hours: hours(workload.allocated_hours ?? workload.allocated_days * (workload.nominal_day_hours ?? 8)), capacity: hours(workload.capacity_hours ?? workload.capacity_days * (workload.nominal_day_hours ?? 8)) })}</p>}
                    <details><summary className="cursor-pointer text-sm text-action">{t('planWork.showTasks')}</summary><ul className="mt-2 space-y-1">{group.tasks.map(task => <li key={task.id}>{task.title}</li>)}</ul></details>
                </div>;
            })}
            {currentPreview && <div className="space-y-3" role="region" aria-label={t('planWork.preview')}>
                <h4 className="font-semibold">{t('planWork.preview')}</h4>
                <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead><tr>{['row', 'current', 'added', 'result', 'capacity'].map(key => <th key={key} className="px-2 py-2">{t(`planWork.${key}`)}</th>)}</tr></thead>
                    <tbody>{currentPreview.loads.map(load => <tr key={load.member.id} className={load.current + load.added > load.capacity ? 'bg-feedback-warning-muted text-feedback-warning-foreground' : ''}>
                        <th scope="row" className="px-2 py-3">{load.member.name}</th><td className="px-2 py-3">{hours(load.current)}</td><td className="px-2 py-3">{hours(load.added)}</td><td className="px-2 py-3">{hours(load.current + load.added)}
                            {load.current + load.added > load.capacity && <strong className="block">{t('planWork.overCapacity')}</strong>}{load.unknown && <span className="block">{t('planWork.unknownEffort')}</span>}</td><td className="px-2 py-3">{hours(load.capacity)}</td>
                    </tr>)}</tbody></table></div>
                {routingItems.length > 0 && <div role="region" aria-label={t('taskReassign.bulkTitle', { count: routingItems.length })} className="space-y-2 rounded-md border border-feedback-warning-border bg-feedback-warning-muted px-3 py-2 text-feedback-warning-foreground">
                    <p className="text-sm font-semibold">{t('taskReassign.bulkTitle', { count: routingItems.length })}</p>
                    <RoutingResultsList items={routingItems} titleOf={taskId => taskTitles.get(taskId) ?? t('surfaces.taskBulk.taskNumber', { id: taskId })} />
                    <p className="text-sm">{t('taskReassign.bulkHelp')}</p>
                    {routingItems.some(item => !item.after) && <p className="text-sm font-medium">{t('taskReassign.bulkNoSuggestion')}</p>}
                </div>}
                {currentPreview.batches.flatMap(batch => batch.response.results.flatMap(result => result.warnings.map((warning, index) => <p key={`${result.task_id}-${index}`} className="text-sm">{warning}</p>)))}
            </div>}
            {/* The preview is a dry run the server still takes as a write, so a read-only session cannot ask for it; Assign follows it. */}
            {unassigned.length > 0 && <div className="flex flex-wrap gap-2"><DisabledControl reason={readOnly.reason}
                disabled={pending || !options.isSuccess || options.isFetching || assignments.some(group => !members.some(member => member.id === group.row))}>
                {props => <Button {...props} variant="secondary" onClick={() => void previewAssignments()}>{t('planWork.preview')}</Button>}
            </DisabledControl>
                {currentPreview && routingItems.length > 0 && <Button disabled={pending || options.isFetching || routingItems.some(item => !item.after)} onClick={() => void apply('apply_suggestion')}>{t('taskReassign.planAssignWithSuggestions', { count: unassigned.length })}</Button>}
                {currentPreview && routingItems.length > 0 && routingCanKeep
                    && <Button variant="secondary" disabled={pending || options.isFetching} onClick={() => void apply()}>{t('taskReassign.planAssignKeepReviewers', { count: unassigned.length })}</Button>}
                {currentPreview && routingItems.length === 0 && <Button disabled={pending || options.isFetching} onClick={() => void apply()}>{t('planWork.assign', { count: unassigned.length })}</Button>}</div>}
            <p role="status" className="sr-only">{routingItems.length > 0 ? `${t('taskReassign.bulkTitle', { count: routingItems.length })}. ${t('taskReassign.bulkHelp')}` : ''}</p>
            {message && <p role="status">{message}</p>}{error && <p role="alert" className="text-feedback-danger-foreground">{error}</p>}
        </section>
        <section aria-labelledby="plan-needs-effort" className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3"><h3 id="plan-needs-effort" className="font-semibold">{t('planWork.needsEffort', { count: effortCount })}</h3>
                <Link className="text-action underline" to={tasksLink('missing-effort')}>{t('planWork.editSelection')}</Link></div>
            {!missingEffort.length && <p className="text-content-secondary">{t('planWork.noEffortGaps')}</p>}
            <ul className="divide-y divide-border">{missingEffort.map(task => <EffortRow key={`${task.id}-${task.version}`} task={task} disabled={pending} readOnlyReason={readOnly.reason} onSaved={async () => { setPreview(null); await refresh(); }} />)}</ul>
        </section>
        {agentDefinition}
        <PlanOwnerApprovals iterationId={iterationId} />
    </div>;
};

const EffortRow = ({ task, disabled, readOnlyReason, onSaved }: { task: Task; disabled: boolean; readOnlyReason: string | null; onSaved: () => Promise<void> }) => {
    const { t, i18n } = useTranslation();
    const [value, setValue] = useState('');
    const [pending, setPending] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const hours = Number(value);
    const days = effortDayCount(hours / (task.nominal_day_hours ?? 8), i18n.language);
    const save = async () => {
        setPending(true); setError(null);
        try {
            const iteration = await iterationService.getById(task.iteration_id!);
            if (iteration.revision === undefined) throw new Error(t('planWork.refreshRequired'));
            await taskService.update(task.id, { effort_hours: hours, expected_version: task.version, expected_revision: iteration.revision });
            await onSaved();
        } catch (err) { setError(getApiErrorMessage(err, t('planWork.refreshRequired'))); }
        finally { setPending(false); }
    };
    return <li className="py-3"><form className="flex flex-wrap items-center gap-3" onSubmit={event => { event.preventDefault(); void save(); }}>
        <label className="min-w-0 flex-1" htmlFor={`plan-effort-${task.id}`}>{task.title}<span className="block text-sm text-content-secondary">{t('planWork.effortHours')}</span></label>
        <div><DisabledControl reason={readOnlyReason} disabled={disabled || pending}>
            {props => <input {...props} id={`plan-effort-${task.id}`} className="input w-28" type="number" min="0.01" step="any" required value={value} onChange={event => setValue(event.target.value)}
                aria-describedby={[props['aria-describedby'], `plan-days-${task.id}`].filter(Boolean).join(' ')} />}
        </DisabledControl>
            <p id={`plan-days-${task.id}`} className="text-xs text-content-secondary">{t('planWork.days', { count: days?.count ?? 0, days: days?.text ?? '', hours: formatDecimal(task.nominal_day_hours ?? 8, i18n.language, 2) })}</p></div>
        <DisabledControl reason={readOnlyReason} disabled={disabled || pending || !Number.isFinite(hours) || hours <= 0}>
            {props => <Button {...props} type="submit" variant="secondary">{t('actions.save')}</Button>}
        </DisabledControl>
    </form>{error && <p role="alert" className="text-feedback-danger-foreground">{error}</p>}</li>;
};
