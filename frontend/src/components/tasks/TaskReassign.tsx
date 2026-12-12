import { StaffingRosterStatus } from '../capacity/StaffingRoster';
import { useStaffingRoster } from '../capacity/useStaffingRoster';
import { useEffect, useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import type { RoutingCheck, TaskBrief, TaskRoutingResolution, Task, TaskRouting } from '../../types/task';
import { taskService } from '../../services/taskService';
import { getApiErrorMessage } from '../../utils/apiError';
import { routingCheckFromError, routingNeedsResolution, routingShape } from '../../utils/routingCheck';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { DisabledReason } from '../common/DisabledReason';
import { Modal } from '../common/Modal';
import { ModelCardsView, type ModelCardChoice } from '../team/ModelCardsView';
import { taskCardDomain } from '../team/modelCardsModel';
import { QueryErrorState } from '../feedback/QueryState';
import { useToast } from '../feedback/toast';
import { AssigneeSelect } from './AssigneeSelect';
import { RoutingCheckNotice } from './RoutingCheckNotice';
import { useAssigneeOptions } from './useTaskRowEdits';

/**
 * Reassigns one task from its page. Before anything is saved the server checks the task's
 * routing against the chosen assignee and the project's review policy, so a conflict and the
 * suggested reviewer are shown first; the person then reassigns with the suggestion, or, where
 * the project only warns, without it.
 */
export const TaskReassign = ({ task, disabled = false, readOnlyReason, focusOnMount = false, onTaskUpdated, onPending, onSaved }: {
    task: Task;
    disabled?: boolean;
    /** Why this session may reassign nothing (a read-only session); the assignee choice and the picker say it. */
    readOnlyReason?: string | null;
    onTaskUpdated: (task: Task) => void;
    onPending: (pending: boolean) => void;
    /** Put focus on the assignee control when this mounts, after a save that replaced the view. */
    focusOnMount?: boolean;
    /** The reassignment was saved; called before the updated task is handed on. */
    onSaved?: (updated: Task) => void;
}) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const toast = useToast();
    const { options: allOptions, error: optionsError, refetch: refetchOptions } = useAssigneeOptions(task.iteration_id);
    const scoped = task.project_id != null && task.iteration_id != null;
    const roster = useStaffingRoster(task.project_id, scoped);
    const restricted = scoped && (roster.project.data?.effective_team_id != null || roster.directory.data?.required);
    const profiles = new Set(roster.actors.map(actor => actor.profile_id));
    const options = restricted ? allOptions.filter(option => profiles.has(option.profileId ?? null)) : allOptions;
    const formRef = useRef<HTMLFormElement>(null);
    useEffect(() => {
        if (focusOnMount && (!scoped || roster.ready)) formRef.current?.querySelector('select')?.focus();
    }, [focusOnMount, scoped, roster.ready]);
    const scope = `${task.id}:${task.project_id}:${roster.project.data?.team_revision}`;
    const [pickedScope, setPickedScope] = useState(scope);
    const [choice, setChoice] = useState<number | null | undefined>(undefined);
    const [refused, setRefused] = useState<RoutingCheck | null>(null);
    // A model and agent chosen by capability stay here, unsaved, until the person saves.
    const [staged, setStaged] = useState<ModelCardChoice | null>(null);
    const [pickerOpen, setPickerOpen] = useState(false);
    const [pickerNote, setPickerNote] = useState<string | null>(null);
    const assigneeChanging = choice !== undefined && choice !== (task.assignee?.id ?? null);
    const rungChanging = staged !== null && task.brief != null && staged.catalogKey !== task.brief.routing?.first_rung?.catalog_key;
    const changing = assigneeChanging || rungChanging;
    const assigneeToCheck = assigneeChanging && choice !== null ? choice : null;
    // The routing a staged model and agent would save: the same one the preview sends and the save writes.
    const stagedRouting = useMemo<TaskRouting | null>(() => {
        if (!rungChanging || !staged || !task.brief) return null;
        const entry = staged.binding.model_catalog;
        const previous = task.brief.routing?.first_rung;
        return {
            escalation: [], escalate_after_failed_runs: 2, ...task.brief.routing, schema_version: 1,
            first_rung: {
                catalog_key: staged.catalogKey, effort: entry?.effort ?? null, configured_model_alias: entry?.configured_model_alias ?? null,
                // The roster carries no runtime kind, so the previous harness is kept only when the agent stays the same.
                harness: (choice === (task.assignee?.id ?? null) && previous?.harness) || staged.actor.display_name || staged.actor.name,
            },
        };
    }, [rungChanging, staged, task.brief, task.assignee?.id, choice]);
    // Managed projects choose an exact binding through the Models link in TaskReadView.
    const actorAllowed = !staged || !restricted;
    const choiceAllowed = (choice == null || options.some(option => option.id === choice)) && actorAllowed && pickedScope === scope;
    const checkEnabled = choiceAllowed && (assigneeToCheck !== null || stagedRouting !== null);
    // feedback-policy: query loading,error,retry,empty - saving waits for the routing check; a failed check offers retry.
    // The staged routing and the chosen assignee are checked together, without saving either.
    const check = useQuery({
        queryKey: ['tasks', 'routing-check', task.id, task.version, assigneeToCheck, stagedRouting ? routingShape(stagedRouting) : null],
        queryFn: () => taskService.routingCheck(task.id, assigneeToCheck, stagedRouting),
        enabled: checkEnabled,
    });
    const activeCheck = refused ?? (checkEnabled ? check.data ?? null : null);
    const needsResolution = routingNeedsResolution(activeCheck);
    const chosenName = options.find(option => option.id === choice)?.name ?? t('common.unassigned');

    // feedback-policy: mutation pending,inline - the result is announced here and the refused change keeps its conflict on screen.
    const save = useMutation({
        mutationFn: ({ resolution }: { resolution: TaskRoutingResolution; shown: TaskRouting | null }) => {
            // One request: the server applies the brief, sets the assignee, then checks the routing once.
            const brief: TaskBrief | undefined = stagedRouting && task.brief ? { ...task.brief, routing: stagedRouting } : undefined;
            return taskService.update(task.id, {
                ...(brief ? { brief } : {}),
                ...(assigneeChanging ? { assignee_id: choice ?? null } : {}),
                expected_version: task.version, routing_resolution: resolution,
            });
        },
        onMutate: () => onPending(true),
        onSuccess: (updated, { resolution, shown }) => {
            setChoice(undefined);
            setStaged(null);
            setRefused(null);
            onSaved?.(updated);
            onTaskUpdated(updated);
            void queryClient.invalidateQueries({ queryKey: ['tasks'] });
            void queryClient.invalidateQueries({ queryKey: ['workload'] });
            toast.success(t(assigneeChanging ? 'taskReassign.reassigned' : 'taskReassign.routingSaved', { title: updated.title }));
            // What was saved is what the server made of the suggestion; say so when it is not what was shown.
            if (resolution === 'apply_suggestion' && shown && routingShape(updated.brief?.routing) !== routingShape(shown)) {
                toast.info(t('taskReassign.savedDiffers', { title: updated.title }));
            }
        },
        onError: error => setRefused(routingCheckFromError(error)),
        onSettled: () => onPending(false),
    });

    const choose = (next: number | null | undefined) => {
        setChoice(next);
        setPickedScope(scope);
        if (next === undefined) setStaged(null);
        setPickerNote(null);
        setRefused(null);
        save.reset();
    };
    const takeChoice = (picked: ModelCardChoice) => {
        const option = options.find(item => item.profileId !== null && item.profileId === picked.actor.profile_id);
        setPickerOpen(false);
        save.reset();
        setRefused(null);
        if (restricted && !roster.actors.some(actor => actor.kind === 'agent' && actor.id === picked.actor.id)) {
            setStaged(null);
            setPickerNote(t('operatingTeams.rosterRequired'));
            return;
        }
        if (!option) {
            setStaged(null);
            setPickerNote(t('taskReassign.agentNotInIteration', { agent: picked.actor.display_name || picked.actor.name }));
            return;
        }
        setPickerNote(null);
        setPickedScope(scope);
        setStaged(picked);
        setChoice(option.id);
    };
    const waiting = checkEnabled && !refused && (check.isLoading || check.isError);
    const canSave = changing && choiceAllowed && (choice === null || !scoped || roster.ready) && !waiting && !disabled && !save.isPending;
    const refuses = needsResolution && activeCheck.conflict_mode === 'refuse';
    const suggestion = needsResolution && Boolean(activeCheck.suggestion);
    const refusedMessage = save.isError && !refused ? getApiErrorMessage(save.error, t('taskReassign.reassignFailed')) : null;

    return (
        <form ref={formRef} className="flex flex-col gap-3" aria-label={t('taskReassign.reassignForm')}
            onSubmit={event => { event.preventDefault(); if (canSave && !needsResolution) save.mutate({ resolution: 'check', shown: null }); }}>
            <div className="flex flex-wrap items-end gap-3">
                <label className="flex flex-col gap-1 text-xs text-content-secondary">
                    {t('taskReassign.reassignTo')}
                    <AssigneeSelect aria-label={t('taskReassign.reassignTo')} value={choice === undefined ? task.assignee?.id ?? null : choice}
                        options={options} emptyLabel={t('common.unassigned')} disabled={disabled || Boolean(readOnlyReason) || save.isPending || task.iteration_id === null || (scoped && !roster.ready)}
                        title={readOnlyReason ?? undefined}
                        className="h-9 min-w-48 rounded-md border border-border-strong bg-surface-card px-2 text-sm text-content-primary focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus"
                        onChange={choose} />
                </label>
            </div>
            {staged && task.brief && (
                <p role="status" className="text-sm text-content-primary">
                    {t('taskReassign.stagedChoice', { model: staged.card.name, agent: staged.actor.display_name || staged.actor.name })}
                    {' '}<span className="text-content-secondary">{t('taskReassign.stagedUnsaved')}</span>
                </p>
            )}
            {pickerNote && <p role="alert" className="text-sm text-feedback-danger-foreground">{pickerNote}</p>}
            <Modal open={pickerOpen && !restricted} onClose={() => setPickerOpen(false)} closeLabel={t('actions.close')} title={t('taskReassign.chooseByCapability')} description={t('taskReassign.chooseByCapabilityHelp')} className="max-w-5xl" footerCommits={false}>
                <ModelCardsView initialDomain={taskCardDomain(task)} onChoose={takeChoice} />
            </Modal>
            {/* Mounted before it has text, so a conflict that appears is announced. */}
            <p role="status" className="sr-only">{needsResolution && changing ? t('taskReassign.conflictStatus', { name: chosenName }) : ''}</p>
            {changing && !choiceAllowed && <p role="alert" className="text-sm text-feedback-danger-foreground">{t('operatingTeams.rosterRequired')}</p>}
            {optionsError != null && <QueryErrorState error={optionsError} fallback={t('queryFeedback.optionLoadFailed')} onRetry={() => void refetchOptions()} />}
            {checkEnabled && !refused && check.isLoading && <p role="status" className="text-sm text-content-secondary">{t('taskReassign.checking')}</p>}
            {checkEnabled && !refused && check.isError && (
                <QueryErrorState error={check.error} fallback={t('taskReassign.checkFailed')} onRetry={() => void check.refetch()} />
            )}
            {activeCheck && changing && <RoutingCheckNotice check={activeCheck} assigneeName={chosenName} />}
            {changing && (
                <div className="flex flex-wrap items-center gap-2">
                    {!needsResolution && !waiting && <Button type="submit" size="sm" disabled={!canSave} isLoading={save.isPending}>{t(rungChanging ? 'taskReassign.saveChoice' : 'taskReassign.reassign')}</Button>}
                    {needsResolution && suggestion && <Button type="button" size="sm" disabled={!canSave} isLoading={save.isPending} onClick={() => save.mutate({ resolution: 'apply_suggestion', shown: activeCheck?.suggestion ?? null })}>{t('taskReassign.reassignWithSuggestion')}</Button>}
                    {needsResolution && !refuses && <Button type="button" size="sm" variant="secondary" disabled={!canSave} onClick={() => save.mutate({ resolution: 'check', shown: null })}>{t('taskReassign.reassignAnyway')}</Button>}
                    <Button type="button" size="sm" variant="ghost" disabled={save.isPending} onClick={() => choose(undefined)}>{t('actions.cancel')}</Button>
                </div>
            )}
            {!restricted && <div>
                <DisabledControl reason={readOnlyReason} disabled={disabled || save.isPending || task.iteration_id === null || (scoped && !roster.ready)}>
                    {props => <Button {...props} type="button" size="sm" variant="secondary" onClick={() => setPickerOpen(true)}>{t('taskReassign.chooseByCapability')}</Button>}
                </DisabledControl>
                <DisabledReason reason={readOnlyReason} className="mt-1" />
            </div>}
            {refusedMessage && <p role="alert" className="text-sm text-feedback-danger-foreground">{refusedMessage}</p>}
            {scoped && <StaffingRosterStatus roster={roster} />}
        </form>
    );
};
