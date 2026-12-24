import { useId, useState } from 'react';
import type { ReactNode } from 'react';
import clsx from 'clsx';
import { ArrowRightCircle, CheckCircle2, Circle, CornerDownRight, PauseCircle, XCircle } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { OverflowMenu } from '../ui/OverflowMenu';
import type { OverflowMenuItem } from '../ui/OverflowMenu';
import { pillToneClassName, STATE_TONE, stateTextClassName } from '../ui/tone';
import { isEndedState, isStoppedState } from '../../utils/taskState';
import { canTransition, TASK_TRANSITIONS } from '../../features/taskTransitions';
import { isDone } from './taskStateChip';
import type { AgentDispatchState } from '../../features/agentDispatch';
import type { TaskStateChip } from './taskStateChip';
import type { TaskDisplayedState, TaskStatus } from '../../types/task';
import { AgentDispatchLine, AssigneeKindIcon, EffortValue, TaskStateChipBadge } from './taskRowParts';
import { AssigneeSelect } from './AssigneeSelect';
import { DisabledControl } from '../common/DisabledControl';

import { Button } from '../../components/common/Button';
export interface TaskRowAssigneeOption { id: number; name: string; kind?: 'human' | 'agent' | 'hybrid'; profileId?: number | null; agentConnected?: boolean }

export interface TaskRowProps {
    id: number;
    title: string;
    /** Text shown as the title when it differs from the plain title, such as "#12 · Title". */
    titleText?: string;
    status: TaskStatus;
    /** What the task is shown as when that is not its status: postponed, canceled or superseded work. */
    state?: TaskDisplayedState;
    /** For superseded work, the task that delivers it instead, and how to open it. */
    successor?: { id: number; onOpen: () => void } | null;
    /** Composite tasks take their status from their children, so it is not changed here. */
    statusLocked?: boolean;
    priority?: number | null;
    chip?: TaskStateChip | null;
    /** Secondary text after the title, such as the project and iteration. */
    meta?: ReactNode;
    /** Why the row needs attention, one short line per reason, shown beside the title from 768 px. */
    reasons?: string[];
    /**
     * The assignee column is left out when this is undefined. `kind` comes from the task and
     * sets the icon until the assignee options have the row.
     */
    assignee?: { id?: number; name: string; kind?: TaskRowAssigneeOption['kind'] | null } | null;
    assigneeOptions?: TaskRowAssigneeOption[];
    onAssign?: (assigneeId: number | null) => void;
    /** Days; `undefined` leaves the column out and `null` shows an unknown estimate. */
    effort?: number | null;
    level?: number;
    /** Hierarchy controls shown before the status, such as an expander. */
    lead?: ReactNode;
    /** A drag handle, shown with the menu on hover and focus. */
    handle?: ReactNode;
    /** Keeps the handle and the menu shown, such as while the row is dragged. */
    revealed?: boolean;
    onOpen: () => void;
    onStatusChange?: (status: TaskStatus) => void;
    menuItems: OverflowMenuItem[];
    selected?: boolean;
    /** Leaves out the checkbox when there is neither a toggle nor a reason it is off. */
    onToggleSelect?: (options: { shiftKey: boolean }) => void;
    /**
     * Why this row cannot be selected, or cannot join the current selection; the checkbox stays
     * visible but off, and the reason is its tooltip and accessible description.
     */
    selectDisabledReason?: string;
    /** For an agent assignee, the status line under the name that says where its work stands. */
    dispatch?: AgentDispatchState | null;
    /**
     * The Reviewer beside the assignee: a name, or `{ name: null }` when any authorized person
     * reviews. `null` keeps the cell empty so columns line up; `undefined` leaves it out.
     */
    reviewer?: { name: string | null } | null;
    overdue?: boolean;
    deferred?: boolean;
    /**
     * Why this row's inline edits are off, such as a read-only session (`useReadOnly().reason`): the
     * status, assignee and selection controls stay in place, disabled, and say why.
     */
    readOnlyReason?: string | null;
    className?: string;
}

/**
 * One 44 px task row for the list, My Work and the project task tree. At rest it holds the
 * status, the title and the assignee; the selection checkbox is always shown, and the drag handle and
 * the menu appear on hover and focus.
 */
export const TaskRow = ({
    id, title, titleText, status, state: shownState, successor, statusLocked = false, priority, chip, meta, reasons, assignee, assigneeOptions, onAssign, effort,
    level = 0, lead, handle, revealed = false, onOpen, onStatusChange, menuItems, selected = false, onToggleSelect, selectDisabledReason, dispatch, reviewer,
    overdue = false, deferred = false, readOnlyReason, className,
}: TaskRowProps) => {
    const { t } = useTranslation();
    const [hovered, setHovered] = useState(false);
    const [focused, setFocused] = useState(false);
    const selectReasonId = useId();
    // The checkbox is always shown, so selecting never means hunting for it; the menu stays on hover and focus.
    const menuShown = hovered || focused || revealed;
    // A read-only session can select nothing to change, so its reason replaces any other.
    const selectReason = readOnlyReason ?? selectDisabledReason;
    const state = shownState ?? status;
    const stopped = isStoppedState(state);
    const statusName = t(`statuses.${state}`, { defaultValue: state });
    const transitions = statusLocked || stopped ? [] : TASK_TRANSITIONS[status] ?? [];
    // Each stopped state has its own icon and a written label, so the state never rests on colour alone.
    const statusIcon = state === 'postponed' ? <PauseCircle aria-hidden="true" className="h-4 w-4" />
        : state === 'canceled' ? <XCircle aria-hidden="true" className="h-4 w-4" />
            : state === 'superseded' ? <ArrowRightCircle aria-hidden="true" className="h-4 w-4" />
                : isDone(status) ? <CheckCircle2 aria-hidden="true" className="h-4 w-4" /> : <Circle aria-hidden="true" className="h-4 w-4" />;
    const assigneeKind = assigneeOptions?.find(option => option.id === assignee?.id)?.kind ?? assignee?.kind ?? undefined;
    const assigneeName = assignee?.name ?? t('common.unassigned');
    const options = assignee && assignee.id !== undefined && !assigneeOptions?.some(option => option.id === assignee.id)
        ? [{ id: assignee.id, name: assignee.name }, ...(assigneeOptions ?? [])]
        : assigneeOptions ?? [];

    return (
        <div
            data-task-row={id}
            className={clsx(
                'relative flex h-11 items-center gap-2 border-b border-border-subtle bg-surface-card pr-2 hover:bg-surface-hover',
                overdue && 'border-l-4 border-l-feedback-danger-border',
                deferred && 'bg-surface-muted opacity-75',
                selected && 'bg-action-muted',
                className,
            )}
            style={{ paddingLeft: 8 + level * 24 }}
            onMouseEnter={() => setHovered(true)}
            onMouseLeave={() => setHovered(false)}
            onFocus={() => setFocused(true)}
            onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setFocused(false); }}
        >
            {/* The slot keeps its width for rows that cannot be selected, so the columns line up. */}
            {/* A disabled checkbox gets no pointer events, so the slot carries the tooltip too. */}
            <span className="flex h-5 w-5 shrink-0 items-center justify-center" title={selectReason}>
                {(onToggleSelect || selectDisabledReason !== undefined) && (
                    <input
                        type="checkbox"
                        checked={selected}
                        disabled={selectReason != null}
                        title={selectReason ?? undefined}
                        aria-describedby={selectReason != null ? selectReasonId : undefined}
                        onChange={() => undefined}
                        onClick={event => onToggleSelect?.({ shiftKey: event.shiftKey })}
                        aria-label={t('taskList.selectTask', { title })}
                        className="h-4 w-4 cursor-pointer rounded border-border-strong text-action focus:ring-focus disabled:cursor-not-allowed"
                    />
                )}
                {selectReason != null && <span id={selectReasonId} className="sr-only">{selectReason}</span>}
            </span>

            {level > 0 && <CornerDownRight aria-hidden="true" className="h-4 w-4 shrink-0 text-content-tertiary" />}
            {handle !== undefined && <span data-drag-slot="" className="flex h-6 w-6 shrink-0 items-center justify-center">{menuShown && handle}</span>}
            {lead}

            {transitions.length > 0 && onStatusChange && readOnlyReason ? (
                <DisabledControl reason={readOnlyReason} className="shrink-0">
                    {props => (
                        <Button {...props} type="button" variant="ghost" size="sm" iconOnly
                            aria-label={`${t('taskList.taskStatus', { status: statusName })}: ${title}`}
                            className={stateTextClassName[state]}>
                            {statusIcon}
                        </Button>
                    )}
                </DisabledControl>
            ) : transitions.length > 0 && onStatusChange ? (
                <OverflowMenu
                    alwaysMenu
                    align="start"
                    label={`${t('taskList.taskStatus', { status: statusName })}: ${title}`}
                    className="shrink-0"
                    triggerClassName={stateTextClassName[state]}
                    triggerVariant="ghost"
                    triggerSize="sm"
                    triggerIconOnly
                    trigger={statusIcon}
                    items={transitions.filter(next => canTransition(status, next)).map(next => ({
                        label: t(`statuses.${next}`, { defaultValue: next }),
                        onSelect: () => onStatusChange(next),
                    }))}
                />
            ) : (
                <span className={clsx('flex h-8 w-8 shrink-0 items-center justify-center', stateTextClassName[state])}
                    title={t('taskList.taskStatus', { status: statusName })}>
                    {statusIcon}
                    <span className="sr-only">{t('taskList.taskStatus', { status: statusName })}</span>
                </span>
            )}

            {priority != null && (
                <span className="shrink-0 text-xs tabular-nums text-content-tertiary" title={t('taskList.priorityTitle', { priority })}>
                    P{priority}
                </span>
            )}

            <Button
                data-page-chrome-control="button"
                type="button"
                onClick={onOpen}
                title={title}
                className={clsx(
                    'min-w-0 flex-1 truncate text-left font-medium hover:text-action hover:underline focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus',
                    (status === 'closed' || isEndedState(state)) && 'text-content-secondary line-through',
                )}
             variant="plain">
                {titleText ?? title}
            </Button>

            {stopped && <span data-task-state={state} className={clsx('shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold', pillToneClassName[STATE_TONE[state]])}>{statusName}</span>}
            {state === 'superseded' && successor && (
                <Button type="button" variant="ghost" size="sm" className="shrink-0" onClick={successor.onOpen}>{t('stoppedWork.supersededBy', { id: successor.id })}</Button>
            )}

            {meta && <span className="hidden min-w-0 max-w-[16rem] shrink truncate text-xs text-content-secondary lg:block">{meta}</span>}

            {reasons && reasons.length > 0 && (
                <span data-task-reasons="" title={reasons.join('; ')} className="hidden w-44 shrink-0 flex-col justify-center text-wc-micro leading-3.5 text-content-secondary md:flex">
                    {reasons.map(reason => <span key={reason} className="block truncate">{reason}</span>)}
                </span>
            )}

            {/* Narrow rows leave the room to the title; the state stays readable to assistive technology. */}
            {chip && <TaskStateChipBadge chip={chip} className={chip.kind === 'needsDefinition' ? 'hidden sm:inline' : 'max-sm:sr-only sm:inline'} />}

            {assignee !== undefined && (
                // Two tight lines, 16 px and 14 px, so the row stays 44 px: the name, then the agent status under it.
                <span data-assignee-cell="" className="hidden w-40 shrink-0 flex-col justify-center text-xs text-content-secondary md:flex">
                    <span className={clsx('flex min-w-0 items-center gap-1', dispatch && 'h-4')}>
                        <AssigneeKindIcon kind={assigneeKind} className="h-3.5 w-3.5" />
                        {onAssign ? (
                            <DisabledControl reason={readOnlyReason} className="min-w-0 flex-1">
                                {props => (
                                    <AssigneeSelect data-page-chrome-control="select"
                                        aria-label={`${t('taskList.assignee')}: ${title}`}
                                        {...props}
                                        title={props.title ?? assigneeName}
                                        value={assignee?.id}
                                        options={options}
                                        emptyLabel={t('common.unassigned')}
                                        onChange={onAssign}
                                        className={clsx(
                                            'min-w-0 flex-1 cursor-pointer appearance-none truncate rounded border-0 bg-transparent px-1 py-0 text-xs text-content-secondary hover:bg-surface-subtle focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus disabled:cursor-not-allowed disabled:hover:bg-transparent',
                                            dispatch ? 'h-4 leading-4' : 'h-8',
                                        )}
                                    />
                                )}
                            </DisabledControl>
                        ) : (
                            <span className="min-w-0 flex-1 truncate leading-4" title={assigneeName}>
                                <span className="sr-only">{t('taskList.assignee')}: </span>{assigneeName}
                            </span>
                        )}
                    </span>
                    {dispatch && <AgentDispatchLine dispatch={dispatch} className="block h-3.5 truncate pl-4.5 text-wc-micro text-content-tertiary" />}
                </span>
            )}

            {reviewer !== undefined && (
                <span data-reviewer-cell="" className="hidden w-32 shrink-0 text-xs text-content-secondary lg:block">
                    {reviewer && (
                        <span className="block truncate" title={reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyoneTitle')}>
                            {reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyone')}
                        </span>
                    )}
                </span>
            )}

            {effort !== undefined && <EffortValue effort={effort} className="w-12 shrink-0 text-right" />}

            {/* The slot keeps its width, so the row does not shift when the menu appears. */}
            <span className="flex h-8 w-8 shrink-0 items-center justify-center">
                {menuShown && <OverflowMenu label={t('taskList.taskActions', { title })} items={menuItems} alwaysMenu triggerVariant="ghost" triggerSize="sm" triggerIconOnly />}
            </span>
        </div>
    );
};
