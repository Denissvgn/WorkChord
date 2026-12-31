import { Fragment, useId, useState } from 'react';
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
import { narrowRowIndent, narrowTouchSquareClassName, useNarrowTaskRows } from './useNarrowTaskRows';

import { Button } from '../../components/common/Button';
/** At least 44 px both ways, over the small button sizes. */
const touchSizeClassName = 'min-h-[44px] min-w-[44px]';
/** The Needs definition chip on a narrow row: it wraps, takes a 44 px touch and opens its list across the row. */
const narrowReasonsChipClassName = 'static! min-w-0 shrink! [&>button]:relative [&>button]:max-w-full [&>button]:wrap-anywhere [&>button]:whitespace-normal [&>button]:text-left [&>button]:before:absolute [&>button]:before:inset-x-0 [&>button]:before:-inset-y-3';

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
    /** Where submitted work stands on its way to deployment: under the title, or the last line of a narrow row. */
    delivery?: ReactNode;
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
 * One task row for the list, My Work and the project task tree. At rest it holds the
 * status, the title and the assignee; the selection checkbox is always shown, and the drag handle and
 * the menu appear on hover and focus. It is 44 px tall on one line. Below 640 px the title takes the
 * first line, after the checkbox and the expander, and the rest moves under it. The order of the
 * controls in the page follows what is seen at either width.
 */
export const TaskRow = ({
    id, title, titleText, status, state: shownState, successor, statusLocked = false, priority, chip, delivery, meta, reasons, assignee, assigneeOptions, onAssign, effort,
    level = 0, lead, handle, revealed = false, onOpen, onStatusChange, menuItems, selected = false, onToggleSelect, selectDisabledReason, dispatch, reviewer,
    overdue = false, deferred = false, readOnlyReason, className,
}: TaskRowProps) => {
    const { t } = useTranslation();
    const [hovered, setHovered] = useState(false);
    const [focused, setFocused] = useState(false);
    const selectReasonId = useId();
    const narrow = useNarrowTaskRows();
    // The checkbox is always shown, so selecting never means hunting for it; the menu stays on hover and focus.
    const menuShown = hovered || focused || revealed;
    // A read-only session can select nothing to change, so its reason replaces any other.
    const selectReason = readOnlyReason ?? selectDisabledReason;
    const selectable = onToggleSelect !== undefined && selectReason == null;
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

    const titleWithDelivery = (button: ReactNode) => (narrow || !delivery ? button : (
        <span className="flex min-w-0 flex-1 flex-col items-start justify-center">{button}{delivery}</span>
    ));

    const parts = {
        // The slot keeps its width for rows that cannot be selected, so the columns line up.
        // A disabled checkbox gets no pointer events, so the slot carries the tooltip too.
        // The slot is a label, so on a narrow row the whole 44 px square ticks the box.
        // A label has its own cursor, so it says which one: the pointer only where a touch ticks the box.
        select: (
            <label className={clsx('flex shrink-0 items-center justify-center', narrow ? narrowTouchSquareClassName : 'h-5 w-5', narrow && selectable ? 'cursor-pointer' : 'cursor-auto')} title={selectReason}>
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
            </label>
        ),
        corner: level > 0 && <CornerDownRight aria-hidden="true" className="h-4 w-4 shrink-0 text-content-tertiary" />,
        handle: handle !== undefined && (
            <span data-drag-slot="" className={clsx('flex shrink-0 items-center justify-center', narrow ? narrowTouchSquareClassName : 'h-6 w-6')}>{menuShown && handle}</span>
        ),
        lead,
        status: transitions.length > 0 && onStatusChange && readOnlyReason ? (
            <DisabledControl reason={readOnlyReason} className="shrink-0">
                {props => (
                    <Button {...props} type="button" variant="ghost" size="sm" iconOnly
                        aria-label={`${t('taskList.taskStatus', { status: statusName })}: ${title}`}
                        className={clsx(stateTextClassName[state], narrow && touchSizeClassName)}>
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
                triggerClassName={clsx(stateTextClassName[state], narrow && touchSizeClassName)}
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
            <span className={clsx('flex shrink-0 items-center justify-center', narrow ? narrowTouchSquareClassName : 'h-8 w-8', stateTextClassName[state])}
                title={t('taskList.taskStatus', { status: statusName })}>
                {statusIcon}
                <span className="sr-only">{t('taskList.taskStatus', { status: statusName })}</span>
            </span>
        ),
        priority: priority != null && (
            <span className="shrink-0 text-xs tabular-nums text-content-tertiary" title={t('taskList.priorityTitle', { priority })}>
                P{priority}
            </span>
        ),
        title: titleWithDelivery((
            <Button
                data-page-chrome-control="button"
                type="button"
                onClick={onOpen}
                title={title}
                className={clsx(
                    'min-w-0 text-left font-medium hover:text-action hover:underline focus:outline-hidden focus-visible:ring-2 focus-visible:ring-focus',
                    // With very large text the controls leave too little beside them: the title takes a whole line then.
                    narrow ? 'min-h-[44px] grow basis-[7em] py-0.5' : delivery ? 'max-w-full truncate leading-5' : 'flex-1 truncate',
                    (status === 'closed' || isEndedState(state)) && 'text-content-secondary line-through',
                )}
                variant="plain">
                {/* Two lines of words; the whole title stays the button's name and opens with the task. */}
                {narrow ? <span data-title-text="" className="line-clamp-2 wrap-anywhere">{titleText ?? title}</span> : titleText ?? title}
            </Button>
        )),
        // Ends the first line of a narrow row.
        lineBreak: <span aria-hidden="true" className="h-0 w-full" />,
        state: stopped && <span data-task-state={state} className={clsx(narrow ? 'min-w-0 wrap-anywhere' : 'shrink-0', 'rounded-full px-2 py-0.5 text-xs font-semibold', pillToneClassName[STATE_TONE[state]])}>{statusName}</span>,
        successor: state === 'superseded' && successor && (
            <Button type="button" variant="ghost" size="sm" className={narrow ? 'h-auto! min-h-[44px] min-w-0 whitespace-normal! text-left' : 'shrink-0'} onClick={successor.onOpen}>{t('stoppedWork.supersededBy', { id: successor.id })}</Button>
        ),
        meta: meta && <span className="hidden min-w-0 max-w-[16rem] shrink truncate text-xs text-content-secondary lg:block">{meta}</span>,
        reasons: reasons && reasons.length > 0 && (
            <span data-task-reasons="" title={reasons.join('; ')} className="hidden w-44 shrink-0 flex-col justify-center text-wc-micro leading-3.5 text-content-secondary md:flex">
                {reasons.map(reason => <span key={reason} className="block truncate">{reason}</span>)}
            </span>
        ),
        // A narrow row has room to show the state on its second line. A one-line row keeps the classes that
        // leave a state to assistive technology alone below the `sm` width, which very large text can reach.
        chip: chip && (
            <TaskStateChipBadge
                chip={chip}
                wraps={narrow}
                className={narrow
                    // The reasons list opens across the row, and the chip takes a 44 px touch.
                    ? chip.kind === 'needsDefinition' ? narrowReasonsChipClassName : 'min-w-0 wrap-anywhere'
                    : chip.kind === 'needsDefinition' ? 'hidden sm:inline' : 'max-sm:sr-only sm:inline'}
            />
        ),
        assignee: assignee !== undefined && (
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
        ),
        reviewer: reviewer !== undefined && (
            <span data-reviewer-cell="" className="hidden w-32 shrink-0 text-xs text-content-secondary lg:block">
                {reviewer && (
                    <span className="block truncate" title={reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyoneTitle')}>
                        {reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyone')}
                    </span>
                )}
            </span>
        ),
        effort: effort !== undefined && <EffortValue effort={effort} className={narrow ? 'shrink-0' : 'min-w-12 shrink-0 text-right'} />,
        // The slot keeps its width, so the row does not shift when the menu appears.
        menu: (
            <span className={clsx('flex shrink-0 items-center justify-center', narrow ? `${narrowTouchSquareClassName} ml-auto` : 'h-8 w-8')}>
                {menuShown && <OverflowMenu label={t('taskList.taskActions', { title })} items={menuItems} alwaysMenu triggerVariant="ghost" triggerSize="sm" triggerIconOnly triggerClassName={narrow ? touchSizeClassName : undefined} />}
            </span>
        ),
    };
    // What follows the title. A narrow row wraps it, the priority included, within the free width beside the
    // controls, so it does not push them to a line of their own; on one line the group adds no box. A drag
    // handle takes another 44 px, so the group asks for less there.
    const after = ['state', 'successor', 'meta', 'reasons', 'chip', 'assignee', 'reviewer', 'effort'] as const;
    const grouped = narrow ? ['priority', ...after] as const : after;
    const details = (
        <span className={narrow ? clsx('flex min-w-0 grow flex-wrap items-center gap-x-1', handle === undefined ? 'basis-[6em]' : 'basis-[3.5em]') : 'contents'}>
            {grouped.map(part => <Fragment key={part}>{parts[part]}</Fragment>)}
        </span>
    );
    // A narrow row ends with the delivery line, on one line across the row; a one-line row has it under the title.
    const all = { ...parts, details, deliveryLine: delivery && <span className="-mt-1.5 w-full min-w-0 pb-1 pl-2">{delivery}</span> };
    const order: (keyof typeof all)[] = narrow
        ? ['select', 'lead', 'title', 'lineBreak', 'status', 'details', 'handle', 'menu', 'deliveryLine']
        : ['select', 'corner', 'handle', 'lead', 'status', 'priority', 'title', 'details', 'menu'];

    return (
        <div
            data-task-row={id}
            className={clsx(
                'relative flex items-center border-b border-border-subtle bg-surface-card pr-2 hover:bg-surface-hover',
                narrow ? 'flex-wrap gap-x-1' : 'h-11 gap-2',
                overdue && 'border-l-4 border-l-feedback-danger-border',
                deferred && 'bg-surface-muted opacity-75',
                selected && 'bg-action-muted',
                className,
            )}
            style={{ paddingLeft: narrow ? narrowRowIndent(level) : 8 + level * 24 }}
            onMouseEnter={() => setHovered(true)}
            onMouseLeave={() => setHovered(false)}
            onFocus={() => setFocused(true)}
            onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setFocused(false); }}
        >
            {/* Keyed by part, so a change of width moves a control, with its focus and open menu, and does not make a new one. */}
            {order.map(part => <Fragment key={part}>{all[part]}</Fragment>)}
        </div>
    );
};
