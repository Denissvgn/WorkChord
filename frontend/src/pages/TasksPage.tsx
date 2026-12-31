import { AdminLockedSurface } from '../components/admin/AdminLockedSurface';
import { useKeylessReader } from '../hooks/useAdminAccess';
import { useAdminView } from '../hooks/useAdminView';
import { useAgentAccess } from '../hooks/useAgentAccess';
import { ButtonLink } from '../components/common/ButtonLink';
import { filtersFromSavedView, sortKeyFromSavedView } from '../features/savedViews/taskViewState';
import {
    activeFilterCount as countActiveFilters,
    applyFilterChange,
    filtersFromSearchParams,
    groupByStatusFromSearchParams,
    searchParamsNameView,
    sortKeyFromSearchParams,
    TASK_CLEARED_VIEW_PARAM,
    TASK_FILTER_PARAMS,
    TASK_GROUP_PARAM,
    TASK_SORT_PARAM,
    writeClearedViewMarker,
    writeFiltersToSearchParams,
    writeSortKeyToSearchParams,
} from '../features/savedViews/taskViewParams';
import { PipelineView } from '../components/tasks/PipelineView';
import { PipelineTaskEvidence } from '../components/tasks/PipelineTaskEvidence';
import { AtRiskTaskReasons } from '../components/tasks/AtRiskTaskReasons';
import { usePipelineBoard } from '../components/tasks/usePipelineBoard';
import { BacklogPanel } from '../components/tasks/BacklogPanel';
import { useCallback, useEffect, useId, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react';
import type { ReactNode } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useLocation, useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
    AlertTriangle,
    Bot,
    FileText,
    ListFilter,
    LayoutGrid,
    List,
    Maximize2,
    Minimize2,
    Plus,
    Search,
    Upload,
    Waypoints,
    X,
} from 'lucide-react';
import { Button } from '../components/common/Button';
import { Input } from '../components/common/Input';
import { FullscreenWorkspace } from '../components/common/FullscreenWorkspace';
import { QueryErrorState, QueryLoadingState } from '../components/feedback/QueryState';
import { TaskList } from '../components/tasks/TaskList';
import { DeliveryTimesBlock } from '../components/delivery/DeliveryTimesBlock';
import type { SortKey, TaskMode } from '../components/tasks/TaskList';
import { KanbanBoard } from '../components/tasks/KanbanBoard/KanbanBoard';
import { GuardedTaskDrawer } from '../components/tasks/GuardedTaskDrawer';
import { TaskEditorDrawer } from '../components/tasks/TaskEditorDrawer';
import { TASK_FIELD_PARAM } from '../components/tasks/taskStateChip';
import { QuickCapture } from '../components/tasks/QuickCapture';
import { DisabledControl } from '../components/common/DisabledControl';
import { useReadOnly } from '../features/identity/useReadOnly';
import { ImportTasksModal } from '../components/tasks/ImportTasksModal';
import { TaskFiltersBar } from '../components/tasks/TaskFiltersBar';
import { TaskTextEditorModal } from '../components/tasks/TaskTextEditorModal';
import { TaskViewOptions } from '../components/tasks/TaskViewOptions';
import { TASK_PART_PARAM } from '../components/tasks/TaskReadView';
import type { Task } from '../types/task';
import type { TaskFilters } from '../components/tasks/TaskFiltersBar';
import { SavedViewPicker } from '../components/tasks/SavedViewsControl';
import { useSavedViewManager } from '../components/tasks/useSavedViewManager';
import { defaultFilters } from '../utils/taskFilterDefaults';
import { iterationService } from '../services/iterationService';
import { useWorkScope } from '../features/scope/useWorkScope';
import { parseScope } from '../navigation/scopeParams';
import { urlNamesIteration } from '../features/scope/namedIteration';
import { useLinkScope, useScopeLink } from '../features/scope/useScopeLink';
import { useChangeSearchParams, usePageAddress } from '../navigation/useCurrentAddress';
import { firstRunPlanHref } from '../features/firstRun/firstRunSteps';
import { useFirstRunProgress } from '../features/firstRun/useFirstRunProgress';
import { NextStepEmptyState } from '../features/firstRun/NextStepEmptyState';
import { resolveWorkScope, type ScopeIteration as ScopeIterationValue } from '../features/scope/workScope';
import { PageHeader, PageLayout, PageToolbar, ViewSwitch } from '../components/ui';
import type { SavedView } from '../types/savedView';
import { savedViewService } from '../services/savedViewService';
import { savedViewDisplay } from '../i18n/seedDisplay';
import clsx from 'clsx';
import { PlanReturnBar } from '../components/planning/PlanReturnBar';
import { OverviewTaskReturnBar } from '../components/overview/OverviewTaskReturnBar';
import { taskService } from '../services/taskService';
import {
    OVERVIEW_TASK_ORIGIN,
    OVERVIEW_TASK_ORIGIN_PARAM,
    OVERVIEW_TASK_PARAM,
    OVERVIEW_TASK_RETURN_PARAM,
    OVERVIEW_TASK_THREAD_PARAM,
    overviewTaskThreadSource,
    positiveTaskId,
} from '../features/overview/overviewTaskThread';
import {
    PLANNING_ITERATION_PARAM,
    PLANNING_TASK_ISSUE_PARAM,
    parsePlanningIterationId,
    parsePlanningTaskIssue,
} from '../features/planningMasters/planningTaskIssues';
import { PLANNING_RETURN_STEP_PARAM } from '../features/planningMasters/planningReturn';

type ViewMode = 'list' | 'board' | 'pipeline';
type MobilePanel = 'search' | 'filters';
const VIEW_PARAM = 'view';
const SEARCH_PARAM = 'q';
const PHONE_QUERY = '(max-width: 639px)';

const isPhoneWidth = () => window.matchMedia?.(PHONE_QUERY).matches ?? false;

const viewModeFromParam = (value: string | null): ViewMode => (
    value === 'board' || value === 'pipeline' ? value : 'list'
);

/** Conditions another page applied on the way here, such as Plan handing over its scheduling gaps. */
const handedOverFilters = (params: URLSearchParams): Partial<TaskFilters> => {
    const planningIssue = parsePlanningTaskIssue(params.get(PLANNING_TASK_ISSUE_PARAM));
    const fromPlan = params.has(PLANNING_RETURN_STEP_PARAM) || params.has(PLANNING_ITERATION_PARAM);
    return planningIssue && fromPlan ? { planningIssue } : {};
};

/** What the page shows of one iteration: a choice of another one starts without it. */
const deleteIterationContext = (params: URLSearchParams) => {
    Object.values(TASK_FILTER_PARAMS).forEach(param => params.delete(param));
    [TASK_SORT_PARAM, TASK_CLEARED_VIEW_PARAM, VIEW_PARAM, SEARCH_PARAM, PLANNING_ITERATION_PARAM]
        .forEach(param => params.delete(param));
};

/** Shows the view's filters and order in `params`, or no filters for All tasks. */
const writeViewToSearchParams = (params: URLSearchParams, view: SavedView | null) => {
    writeFiltersToSearchParams(params, view ? filtersFromSavedView(view) : defaultFilters);
    writeSortKeyToSearchParams(params, (view && sortKeyFromSavedView(view)) ?? 'priority');
    params.delete(TASK_CLEARED_VIEW_PARAM);
    if (view) params.set(VIEW_PARAM, String(view.id));
    else params.delete(VIEW_PARAM);
    return params;
};

const TasksPage = () => {
    const adminView = useAdminView();
    const reader = useKeylessReader();
    const { hasAgentKey } = useAgentAccess();
    // What the page shows comes from the rendered address; every change goes through changeSearchParams.
    const [searchParams] = useSearchParams();
    const changeSearchParams = useChangeSearchParams();
    // An effect that an answer or a frame can start late asks first whether the page has been left.
    const page = usePageAddress();
    const { search: locationSearch } = useLocation();
    const { project, iteration, setIteration } = useWorkScope();
    const selectedIterationId = typeof iteration === 'number' ? iteration : 0;
    const isBacklog = iteration === 'backlog';
    const scopeLink = useScopeLink();
    const linkedScope = useLinkScope();
    // Older links open the backlog with ?scope=backlog; the scope now says so with iteration=backlog.
    const legacyBacklogRequested = searchParams.get('scope') === 'backlog';
    const isBacklogView = isBacklog || legacyBacklogRequested;
    const [isCreating, setIsCreating] = useState(false);
    const newTaskButtonRef = useRef<HTMLButtonElement>(null);
    // The list draws only the rows near the viewport of the box that scrolls it, so it is handed that box.
    const [listScrollBox, setListScrollBox] = useState<HTMLDivElement | null>(null);
    const savedViewTriggerRef = useRef<HTMLButtonElement>(null);
    const saveViewActionRef = useRef<HTMLButtonElement>(null);
    const [createTitle, setCreateTitle] = useState('');
    const [isImporting, setIsImporting] = useState(false);
    const [isTextEditorOpen, setIsTextEditorOpen] = useState(false);
    // The view, its filters, order, grouping, search and layout all live in the URL.
    const filters = useMemo(() => filtersFromSearchParams(searchParams), [searchParams]);
    const sortKey = useMemo(() => sortKeyFromSearchParams(searchParams), [searchParams]);
    const groupByStatus = groupByStatusFromSearchParams(searchParams);
    const searchText = searchParams.get(SEARCH_PARAM) ?? '';
    const [systemFilters] = useState(() => handedOverFilters(searchParams));
    const appliedRequestedViewIdRef = useRef<number | null>(null);
    const appliedPlanningIterationRef = useRef<string | null>(null);
    // The iteration this page chose itself; a scope change to it keeps the filters and view.
    const appliedScopeChangeRef = useRef<ScopeIterationValue | null>(null);
    const shownIterationRef = useRef<ScopeIterationValue | undefined>(iteration);
    // The task opened by the URL, and whether it may still move the scope to its iteration.
    const taskScopeMoveRef = useRef<{ taskId: number; pending: boolean } | null>(null);
    const overviewReturnActionRef = useRef<HTMLAnchorElement>(null);
    const [mobilePanel, setMobilePanel] = useState<MobilePanel | null>(null);
    const searchPanelId = useId();
    const filterPanelId = useId();
    const searchPanelRef = useRef<HTMLDivElement>(null);
    const searchInputRef = useRef<HTMLInputElement>(null);
    const searchToggleRef = useRef<HTMLButtonElement>(null);
    const filterToggleRef = useRef<HTMLButtonElement>(null);
    const filterPanelRef = useRef<HTMLDivElement>(null);
    const filterActionFocus = useRef<HTMLButtonElement | null>(null);
    const toolbarResizeFocus = useRef<{ element: Element; search: boolean; filterLabel: string | null } | null>(null);
    const subscribeToPhoneWidth = useCallback((onChange: () => void) => {
        const query = window.matchMedia?.(PHONE_QUERY);
        if (!query) return () => undefined;
        const handleChange = () => {
            // Read focus before React swaps the toolbar controls or hides the focused panel.
            const element = document.activeElement;
            const search = element === searchToggleRef.current || element === searchInputRef.current;
            toolbarResizeFocus.current = element && (search || element === filterToggleRef.current || filterPanelRef.current?.contains(element))
                ? { element, search, filterLabel: element.matches('select, input') ? element.getAttribute('aria-label') : null }
                : null;
            if (query.matches && element && element === saveViewActionRef.current) savedViewTriggerRef.current?.focus();
            if (!query.matches) setMobilePanel(null);
            onChange();
        };
        query.addEventListener('change', handleChange);
        return () => query.removeEventListener('change', handleChange);
    }, []);
    const phoneWidth = useSyncExternalStore(subscribeToPhoneWidth, isPhoneWidth, () => false);
    const [filterOptionsFeedbackHost, setFilterOptionsFeedbackHost] = useState<HTMLDivElement | null>(null);
    const [toolbarSelectionHost, setSelectionBarHost] = useState<HTMLElement | null>(null);
    const [fullscreenSelectionHost, setFullscreenSelectionHost] = useState<HTMLElement | null>(null);
    const requestedTaskId = positiveTaskId(searchParams.get(OVERVIEW_TASK_PARAM));
    const returnTaskId = positiveTaskId(
        searchParams.get(OVERVIEW_TASK_RETURN_PARAM),
    ) ?? requestedTaskId;
    const taskThreadSource = overviewTaskThreadSource(
        searchParams.get(OVERVIEW_TASK_THREAD_PARAM),
    );
    const isFromOverview = (
        searchParams.get(OVERVIEW_TASK_ORIGIN_PARAM) === OVERVIEW_TASK_ORIGIN
    );
    // The return bar names the task Overview opened; it is not scope, so it never moves the scope.
    const focusedTaskContextId = requestedTaskId
        ?? (isFromOverview ? returnTaskId : null);
    const iterationNamedByUrl = urlNamesIteration(locationSearch) || legacyBacklogRequested;
    const requestedSavedViewId = Number(searchParams.get(VIEW_PARAM)) || null;
    const createTaskRequested = searchParams.get('create') === '1';
    const filtersRequested = searchParams.get('panel') === 'filters';
    const isFullScreen = searchParams.get('fullscreen') === '1';
    // The toolbar sits outside the full-screen dialog, so full-screen mode needs its own host inside it.
    const selectionBarHost = isFullScreen ? fullscreenSelectionHost : toolbarSelectionHost;
    const viewMode = viewModeFromParam(searchParams.get('layout'));
    const agentFilter = searchParams.get('agent') ?? '';
    const pipelineQuery = usePipelineBoard(viewMode === 'pipeline', {
        project, iteration, stage: searchParams.get('stage'), search: searchText, agent: agentFilter, filters,
    });
    const requestedTaskMode = searchParams.get('mode');
    const rawPlanningIssue = searchParams.get(PLANNING_TASK_ISSUE_PARAM);
    const requestedPlanningIssue = parsePlanningTaskIssue(rawPlanningIssue);
    const rawPlanningIterationId = searchParams.get(PLANNING_ITERATION_PARAM);
    const requestedPlanningIterationId = parsePlanningIterationId(
        rawPlanningIterationId,
    );
    const taskMode: TaskMode | null = requestedTaskMode === 'bulk' || requestedTaskMode === 'merge'
        ? requestedTaskMode
        : null;
    // On the Backlog a new task goes to the scope's project with no iteration; All projects names no project.
    const backlogProjectId = isBacklogView && typeof project === 'number' ? project : null;
    const canCreateTask = isBacklogView ? backlogProjectId !== null : selectedIterationId > 0;
    const readOnly = useReadOnly();
    // A read-only session never gets the create form, not even from a link (?create=1): the page says why instead.
    const isCreateModalOpen = requestedTaskId === null && !readOnly.readOnly
        && (isCreating || (createTaskRequested && canCreateTask));
    const createRefused = readOnly.readOnly && requestedTaskId === null && createTaskRequested;
    const queryClient = useQueryClient();
    const { t } = useTranslation();
    const activeFilterCount = countActiveFilters(filters);
    const toolbarFilterCount = activeFilterCount + Number(viewMode === 'pipeline' && agentFilter !== '');

    const closeMobilePanel = useCallback((panel: MobilePanel) => {
        setMobilePanel(null);
        (panel === 'search' ? searchToggleRef : filterToggleRef).current?.focus();
    }, []);

    const toggleMobilePanel = (panel: MobilePanel) => {
        if (mobilePanel === panel) closeMobilePanel(panel);
        else setMobilePanel(panel);
    };

    const updateSearchParams = useCallback((change: (next: URLSearchParams) => void) => {
        changeSearchParams(change, { replace: true });
    }, [changeSearchParams]);

    const setTaskContextParam = useCallback((key: string, value: string | null) => {
        updateSearchParams(next => {
            if (value === null) next.delete(key);
            else next.set(key, value);
        });
    }, [updateSearchParams]);

    const changeViewMode = useCallback((layout: ViewMode) => {
        setTaskContextParam('layout', layout === 'list' ? null : layout);
    }, [setTaskContextParam]);

    const enterFullscreen = useCallback(() => {
        setTaskContextParam('fullscreen', '1');
    }, [setTaskContextParam]);

    const exitFullscreen = useCallback(() => {
        setTaskContextParam('fullscreen', null);
    }, [setTaskContextParam]);

    const { data: iterations, isLoading: iterationsLoading, error: iterationsError, refetch: refetchIterations } = useQuery({
        queryKey: ['iterations'],
        queryFn: iterationService.getAll,
    });
    // feedback-policy: query loading,error,retry,empty - URL context stays
    // explicit while the task drawer owns loading, retry, and empty handling.
    const focusedTaskQuery = useQuery({
        queryKey: ['task', focusedTaskContextId],
        queryFn: () => taskService.getById(focusedTaskContextId as number),
        enabled: focusedTaskContextId !== null,
    });
    // feedback-policy: query loading,error,retry,empty - URL context stays explicit; the drawer owns retry and empty management.
    const {
        data: savedViews = [],
        isLoading: savedViewsLoading,
        error: savedViewsError,
    } = useQuery({
        queryKey: ['saved-views', 'tasks'],
        queryFn: () => savedViewService.getAll({ view_type: 'tasks' }),
    });
    const requestedSavedView = useMemo(
        () => savedViews.find(view => view.id === requestedSavedViewId) ?? null,
        [requestedSavedViewId, savedViews],
    );
    const requestedSavedViewMissing = Boolean(
        requestedSavedViewId
        && !savedViewsLoading
        && !savedViewsError
        && (!requestedSavedView || !requestedSavedView.is_valid),
    );
    const requestedSavedViewLoadFailed = Boolean(
        requestedSavedViewId && savedViewsError,
    );

    // A person's choice of what the list shows. Another iteration chosen before it, and not yet shown, starts clean
    // first; the effect that does this when the page shows the iteration would take the choice away too.
    const chooseListContext = useCallback((change: (next: URLSearchParams) => void) => {
        updateSearchParams(next => {
            const chosen = parseScope(next.toString()).iteration;
            if (chosen !== undefined && chosen !== shownIterationRef.current && chosen !== appliedScopeChangeRef.current) {
                appliedScopeChangeRef.current = chosen;
                deleteIterationContext(next);
            }
            change(next);
        });
    }, [updateSearchParams]);

    // The filter controls hand over every filter as the screen has them; only what was changed is written.
    const changeFilters = useCallback((nextFilters: TaskFilters) => {
        chooseListContext(next => {
            const changed = applyFilterChange(filtersFromSearchParams(next), filters, nextFilters);
            writeClearedViewMarker(writeFiltersToSearchParams(next, changed), next.has(VIEW_PARAM));
        });
    }, [chooseListContext, filters]);

    const clearFilters = () => chooseListContext(next => {
        writeClearedViewMarker(writeFiltersToSearchParams(next, defaultFilters), next.has(VIEW_PARAM));
        if (viewMode === 'pipeline') next.delete('agent');
    });

    const changeSortKey = useCallback((nextSortKey: SortKey) => {
        chooseListContext(next => writeClearedViewMarker(writeSortKeyToSearchParams(next, nextSortKey), next.has(VIEW_PARAM)));
    }, [chooseListContext]);

    const changeGrouping = useCallback((grouped: boolean) => {
        setTaskContextParam(TASK_GROUP_PARAM, grouped ? null : 'none');
    }, [setTaskContextParam]);

    const changeSearch = useCallback((value: string) => {
        chooseListContext(next => {
            if (value) next.set(SEARCH_PARAM, value.slice(0, 200));
            else next.delete(SEARCH_PARAM);
        });
    }, [chooseListContext]);

    const showSavedView = useCallback((view: SavedView | null) => {
        appliedRequestedViewIdRef.current = view?.id ?? null;
        chooseListContext(next => writeViewToSearchParams(next, view));
    }, [chooseListContext]);

    const clearViewContext = useCallback(() => {
        showSavedView(null);
    }, [showSavedView]);

    // The empty list's Clear filters removes every condition that hides tasks: the view's filters and the search.
    const clearListConditions = useCallback(() => {
        appliedRequestedViewIdRef.current = null;
        updateSearchParams(next => {
            writeViewToSearchParams(next, null);
            next.delete(SEARCH_PARAM);
        });
    }, [updateSearchParams]);
    // The list, board and pipeline share the same search and filters; the pipeline also has its agent choice.
    const listHasActiveFilters = activeFilterCount > 0 || searchText !== '';

    const savedViewManager = useSavedViewManager({
        filters,
        sortKey,
        systemFilters,
        selectedViewId: requestedSavedView?.is_valid ? requestedSavedView.id : null,
        onSelectedViewIdChange: viewId => {
            // A view just saved, duplicated or updated already shows these filters; only its name changes.
            if (viewId === null) {
                clearViewContext();
                return;
            }
            appliedRequestedViewIdRef.current = viewId;
            setTaskContextParam(VIEW_PARAM, String(viewId));
        },
        onApplyView: showSavedView,
    });

    // A link that names an iteration for planning opens the scope on it once; the scope bar then
    // changes it freely. A name that matches no iteration is dropped from the URL.
    useEffect(() => {
        if (page.left() || !iterations || iterations.length === 0) return;
        if (rawPlanningIterationId === null) {
            appliedPlanningIterationRef.current = null;
            return;
        }
        if (appliedPlanningIterationRef.current === rawPlanningIterationId) return;
        appliedPlanningIterationRef.current = rawPlanningIterationId;

        const requestedIterationExists = (
            requestedPlanningIterationId !== null
            && iterations.some(item => item.id === requestedPlanningIterationId)
        );
        if (requestedIterationExists) {
            if (selectedIterationId !== requestedPlanningIterationId) {
                appliedScopeChangeRef.current = requestedPlanningIterationId;
                setIteration(requestedPlanningIterationId);
            }
            return;
        }

        updateSearchParams(next => {
            next.delete(PLANNING_ITERATION_PARAM);
            next.delete(PLANNING_TASK_ISSUE_PARAM);
        });
    }, [
        iterations,
        page,
        rawPlanningIterationId,
        requestedPlanningIterationId,
        selectedIterationId,
        setIteration,
        updateSearchParams,
    ]);

    useEffect(() => {
        if (!legacyBacklogRequested) return;
        updateSearchParams(next => {
            next.delete('scope');
            next.set('iteration', 'backlog');
        });
    }, [legacyBacklogRequested, updateSearchParams]);

    // Leaving the backlog opens the project's default iteration, else the default across projects.
    const iterationTasksScope = useMemo(() => {
        if (!iterations || iterations.length === 0) return undefined;
        const inProject = resolveWorkScope({ project: linkedScope.project }, {}, iterations);
        return inProject.iteration === 'backlog' ? resolveWorkScope({}, {}, iterations) : inProject;
    }, [iterations, linkedScope.project]);

    // A planning issue the page does not know is dropped from the URL.
    useEffect(() => {
        if (rawPlanningIssue === null || requestedPlanningIssue !== null) return;
        setTaskContextParam(PLANNING_TASK_ISSUE_PARAM, null);
    }, [rawPlanningIssue, requestedPlanningIssue, setTaskContextParam]);

    useLayoutEffect(() => {
        const previous = toolbarResizeFocus.current;
        toolbarResizeFocus.current = null;
        if (!previous) return;
        const active = document.activeElement;
        if (active && active !== document.body && (active !== previous.element || !active.closest('[hidden]'))) return;

        if (phoneWidth) {
            filterToggleRef.current?.focus();
            return;
        }
        if (previous.search) {
            searchInputRef.current?.focus();
            return;
        }
        const panel = filterPanelRef.current;
        if (!panel) return;
        const fields = Array.from(panel.querySelectorAll<HTMLElement>('select, input'));
        const equivalent = fields.find(field => field.getAttribute('aria-label') === previous.filterLabel);
        const more = previous.filterLabel ? panel.querySelector<HTMLElement>('.wc-filter-more > button') : null;
        (equivalent ?? more ?? fields[0])?.focus();
    }, [phoneWidth]);

    useLayoutEffect(() => {
        const previous = filterActionFocus.current;
        filterActionFocus.current = null;
        if (phoneWidth && mobilePanel === 'filters' && previous && !previous.isConnected
            && document.activeElement === document.body) {
            filterToggleRef.current?.focus();
        }
    }, [locationSearch, mobilePanel, phoneWidth]);

    useEffect(() => {
        if (phoneWidth && mobilePanel === 'search') searchInputRef.current?.focus();
    }, [phoneWidth, mobilePanel]);

    useEffect(() => {
        if (!phoneWidth || !mobilePanel) return;
        const panel = (mobilePanel === 'search' ? searchPanelRef : filterPanelRef).current;
        const toggle = (mobilePanel === 'search' ? searchToggleRef : filterToggleRef).current;
        const handleEscape = (event: KeyboardEvent) => {
            if (event.key !== 'Escape' || event.defaultPrevented || !(event.target instanceof Node)) return;
            if (event.target !== toggle && !panel?.contains(event.target)) return;
            event.preventDefault();
            event.stopPropagation();
            closeMobilePanel(mobilePanel);
        };
        document.addEventListener('keydown', handleEscape);
        return () => document.removeEventListener('keydown', handleEscape);
    }, [closeMobilePanel, mobilePanel, phoneWidth]);

    // The Filters command opens the phone disclosure before focusing its first field.
    useEffect(() => {
        if (page.left() || !filtersRequested || iterationsLoading) return;
        if (phoneWidth && filterPanelRef.current && mobilePanel !== 'filters') {
            const frame = window.requestAnimationFrame(() => setMobilePanel('filters'));
            return () => window.cancelAnimationFrame(frame);
        }
        filterPanelRef.current?.querySelector<HTMLElement>('select, input')?.focus();
        setTaskContextParam('panel', null);
    }, [filtersRequested, iterationsLoading, mobilePanel, page, phoneWidth, setTaskContextParam]);

    // The scope in the URL decides. A task opened by a URL that names no iteration moves the
    // scope to the task's iteration once; a link, a reload or a scope already chosen that names
    // an iteration (Backlog too) keeps it. The scope bar then changes the scope freely.
    useEffect(() => {
        if (requestedTaskId === null) {
            taskScopeMoveRef.current = null;
            return;
        }
        if (taskScopeMoveRef.current?.taskId !== requestedTaskId) {
            taskScopeMoveRef.current = { taskId: requestedTaskId, pending: !iterationNamedByUrl };
        }
        const move = taskScopeMoveRef.current;
        if (!move.pending || page.left()) return;
        const focusedTask = focusedTaskQuery.data;
        if (!focusedTask || focusedTask.id !== requestedTaskId || !iterations) return;
        move.pending = false;
        if (
            focusedTask.iteration_id === null
            || focusedTask.iteration_id === selectedIterationId
            || !iterations.some(iteration => iteration.id === focusedTask.iteration_id)
        ) {
            return;
        }
        appliedScopeChangeRef.current = focusedTask.iteration_id;
        setIteration(focusedTask.iteration_id);
    }, [
        focusedTaskQuery.data,
        iterationNamedByUrl,
        iterations,
        page,
        requestedTaskId,
        selectedIterationId,
        setIteration,
    ]);

    const closeTaskCreator = useCallback(() => {
        setIsCreating(false);
        setCreateTitle('');
        if (isBacklogView) void queryClient.invalidateQueries({ queryKey: ['backlog'] });
        if (!createTaskRequested) return;
        setTaskContextParam('create', null);
    }, [createTaskRequested, isBacklogView, queryClient, setTaskContextParam]);

    // A link that names a task opens that task; its create request is dropped from the address,
    // so closing the drawer, a reload or a copied link never opens the create form afterwards.
    useEffect(() => {
        if (requestedTaskId === null || !createTaskRequested) return;
        setTaskContextParam('create', null);
    }, [createTaskRequested, requestedTaskId, setTaskContextParam]);

    const closeFocusedTask = useCallback(() => {
        updateSearchParams(next => {
            next.delete('create');
            next.delete(OVERVIEW_TASK_PARAM);
            next.delete(OVERVIEW_TASK_THREAD_PARAM);
            next.delete(TASK_FIELD_PARAM);
            next.delete(TASK_PART_PARAM);
        });
    }, [updateSearchParams]);
    // Opening a task puts it in the URL, so a refresh or a copied link reopens it.
    const openTask = useCallback((task: Task) => {
        changeSearchParams(next => {
            next.set(OVERVIEW_TASK_PARAM, String(task.id));
            next.delete(TASK_PART_PARAM);
            next.delete('create');
        });
    }, [changeSearchParams]);

    // Another iteration in the scope bar starts with no filters, no search and no saved view.
    const clearIterationViewContext = useCallback(() => {
        appliedRequestedViewIdRef.current = null;
        updateSearchParams(deleteIterationContext);
    }, [updateSearchParams]);

    useEffect(() => {
        if (page.left()) return;
        const previous = shownIterationRef.current;
        shownIterationRef.current = iteration;
        const kept = appliedScopeChangeRef.current === iteration;
        // The mark ends with its iteration shown, or with no other one on the way: a choice can be taken back
        // before the page shows it, and a later choice of that iteration starts clean again.
        const onTheWay = parseScope(page.read().search).iteration;
        if (kept || onTheWay === undefined || onTheWay === iteration) appliedScopeChangeRef.current = null;
        if (previous === undefined || previous === iteration || kept) return;
        clearIterationViewContext();
    }, [clearIterationViewContext, iteration, page]);

    // A link that names only a saved view (?view=<id>) shows that view's filters and order once.
    // A link that also carries filters or an order shows those: it is the view as someone left it.
    useEffect(() => {
        if (!requestedSavedViewId) {
            appliedRequestedViewIdRef.current = null;
            return;
        }
        if (page.left() || appliedRequestedViewIdRef.current === requestedSavedViewId || !requestedSavedView?.is_valid) return;
        appliedRequestedViewIdRef.current = requestedSavedViewId;
        if (searchParamsNameView(searchParams)) return;
        updateSearchParams(next => {
            // Since this render another view, All tasks or own filters may have been chosen; that choice stays.
            if (next.get(VIEW_PARAM) !== String(requestedSavedViewId) || searchParamsNameView(next)) return;
            writeViewToSearchParams(next, requestedSavedView);
        });
    }, [page, requestedSavedView, requestedSavedViewId, searchParams, updateSearchParams]);

    const createRefusedNote = createRefused && <p role="status" className="tasks-view-state">{readOnly.reason}</p>;
    const header = (title: ReactNode, ready: boolean) => {
        const { modified, canMutateSelected, selectedView, statusMessage, statusIsError } = savedViewManager;
        const secondaryAction = ready && modified && !phoneWidth
            ? (
                <DisabledControl reason={readOnly.reason}>
                    {props => <Button
                        {...props}
                        ref={saveViewActionRef}
                        variant="secondary"
                        onClick={canMutateSelected ? () => void savedViewManager.saveChanges() : savedViewManager.openSaveAs}
                        isLoading={canMutateSelected && savedViewManager.isSaving}
                    >
                        {t(canMutateSelected ? 'teamwork.saveChanges' : 'teamwork.saveAs')}
                    </Button>}
                </DisabledControl>
            )
            : undefined;
        // A failed save is shown on its own line, so the Modified view notice never hides it.
        const modifiedNotice = ready && modified && (
            <p role="status" className="tasks-view-state">
                <span className="font-medium text-feedback-warning-foreground">{t('teamwork.modifiedView')}</span>
                {' · '}
                {t(selectedView ? 'tasks.modifiedViewHelp' : 'tasks.draftViewHelp')}
            </p>
        );
        const statusNote = statusMessage && (statusIsError
            ? <p role="alert" className="tasks-view-state is-error">{statusMessage}</p>
            : !modifiedNotice && <p role="status" className="tasks-view-state">{statusMessage}</p>);
        const meta = modifiedNotice || statusNote || createRefusedNote
            ? <>{createRefusedNote}{modifiedNotice}{statusNote}</>
            : undefined;
        return (
            <PageHeader
                title={title}
                purpose={t('tasks.description')}
                meta={meta}
                primaryAction={(
                    // Stays enabled while the drawer is open, so closing the drawer can return focus to it.
                    <DisabledControl reason={readOnly.reason} disabled={!ready || !canCreateTask}>
                        {props => (
                            <Button
                                {...props}
                                ref={newTaskButtonRef}
                                className="tasks-primary-action"
                                onClick={() => setIsCreating(true)}
                            >
                                <Plus className="h-4 w-4" aria-hidden="true" />
                                {t('tasks.newTask')}
                            </Button>
                        )}
                    </DisabledControl>
                )}
                secondaryActions={secondaryAction}
                overflowItems={[
                    {
                        label: t('actions.import'),
                        icon: <Upload className="h-4 w-4" aria-hidden="true" />,
                        onSelect: () => setIsImporting(true),
                        disabled: !ready || selectedIterationId === 0,
                        disabledReason: readOnly.reason,
                    },
                    {
                        label: t('taskFilters.textMode'),
                        icon: <FileText className="h-4 w-4" aria-hidden="true" />,
                        onSelect: () => setIsTextEditorOpen(true),
                        disabled: !ready || selectedIterationId === 0,
                        disabledReason: readOnly.reason,
                    },
                    {
                        label: t('actions.enterFullScreen'),
                        icon: <Maximize2 className="h-4 w-4" aria-hidden="true" />,
                        onSelect: enterFullscreen,
                        disabled: !ready,
                    },
                ]}
            />
        );
    };

    // Read before the loading guard below, so the hook order is the same on every render.
    const setupProgress = useFirstRunProgress();

    if (iterationsLoading || iterationsError) {
        return (
            <PageLayout>
                {header(t('tasks.title'), false)}
                {iterationsLoading
                    ? <QueryLoadingState message={t('queryFeedback.loading')} />
                    : <QueryErrorState error={iterationsError} onRetry={() => void refetchIterations()} />}
            </PageLayout>
        );
    }

    const layoutLabel = (label: string) => <span className="tasks-layout-label">{label}</span>;
    const viewSwitch = <ViewSwitch<ViewMode>
        label={t('tasks.layout')}
        value={viewMode}
        onChange={changeViewMode}
        options={[
            { value: 'list', label: layoutLabel(t('tasks.list')), icon: <List aria-hidden="true" className="h-4 w-4" /> },
            { value: 'board', label: layoutLabel(t('tasks.board')), icon: <LayoutGrid aria-hidden="true" className="h-4 w-4" /> },
            { value: 'pipeline', label: layoutLabel(t('tasks.pipeline')), icon: <Bot aria-hidden="true" className="h-4 w-4" /> },
        ]}
    />;

    const taskCreator = isCreateModalOpen && <GuardedTaskDrawer
        title={t('tasks.createNewTask')} closeLabel={t('actions.close')} onClose={closeTaskCreator}
        iterationId={isBacklogView ? null : selectedIterationId} parentProjectId={backlogProjectId}
        initialTitle={createTitle}
        // Opened by a link from another page, the drawer has no opener here; closing it returns focus to New task.
        restoreFocusRef={createTaskRequested && !isCreating ? newTaskButtonRef : undefined}
    />;

    if (viewMode !== 'pipeline' && (!iterations || iterations.length === 0 || isBacklogView)) {
        // No project yet means no backlog task can exist: the page offers the one setup step, not capture.
        const beforeFirstProject = setupProgress.known && setupProgress.facts.projectCount === 0;
        return <PageLayout>
            {/* Leaving the backlog changes only the scope, so it replaces this entry; Iterations is a new page. */}
            <PageHeader title={t('tasks.title')} purpose={t('teamwork.backlogHelp')}
                meta={createRefusedNote || undefined}
                secondaryActions={beforeFirstProject ? undefined : <ButtonLink variant="secondary" replace={iterationTasksScope !== undefined} to={iterationTasksScope ? scopeLink('/tasks', iterationTasksScope) : scopeLink(firstRunPlanHref('iteration'))}>{t(iterations?.length ? 'teamwork.iterationTasks' : 'firstRun.steps.iteration.title')}</ButtonLink>} />
            <PageToolbar compact label={t('tasks.toolbar')} viewSwitch={viewSwitch} />
            {beforeFirstProject ? (
                <NextStepEmptyState
                    title={t('emptyStates.tasks.backlogTitle')}
                    description={t('emptyStates.tasks.backlogBody')}
                    fallback={{ label: t('firstRun.steps.iteration.title'), to: scopeLink(firstRunPlanHref('iteration')) }}
                />
            ) : <BacklogPanel />}
            {taskCreator}
            <TaskEditorDrawer taskId={requestedTaskId} open={requestedTaskId !== null} onClose={closeFocusedTask}
                title={task => task?.title ?? t('taskEditor.editTask')} />
        </PageLayout>;
    }

    const viewName = savedViewManager.selectedView
        ? savedViewDisplay(savedViewManager.selectedView).name
        : t('tasks.allTasks');
    const viewNotice = requestedSavedViewLoadFailed
        ? { title: t('tasks.savedViewsLoadFailed'), body: t('tasks.savedViewsLoadFailedBody') }
        : requestedSavedViewMissing
            ? { title: t('tasks.savedViewUnavailable'), body: t('tasks.savedViewUnavailableBody') }
            : null;

    return (
        <PageLayout variant="workbench" className="wc-workbench-flush tasks-workbench">
            <div className="tasks-workbench-shell flex-1 min-w-0 flex flex-col h-full overflow-hidden">
                <PlanReturnBar />
                <OverviewTaskReturnBar
                    active={isFromOverview}
                    taskId={returnTaskId}
                    taskTitle={focusedTaskQuery.data?.title}
                    returnActionRef={overviewReturnActionRef}
                />
                <div className="tasks-workbench-header-wrap shrink-0">
                    {header(<SavedViewPicker manager={savedViewManager} label={viewName} readOnlyReason={readOnly.reason} triggerRef={savedViewTriggerRef} />, true)}
                </div>

                <div className="tasks-toolbar-wrap shrink-0">
                    {/* While tasks are selected the bulk bar shows here, over the toolbar, so the list does not move. */}
                    <div ref={setSelectionBarHost} className="tasks-selection-slot" />
                    <PageToolbar
                        compact
                        className="tasks-toolbar"
                        label={t('tasks.toolbar')}
                        search={(
                            <>
                                {phoneWidth && (
                                    <Button
                                        ref={searchToggleRef}
                                        className="tasks-search-toggle"
                                        variant="secondary"
                                        iconOnly
                                        aria-label={t(searchText ? 'tasks.searchActive' : 'tasks.searchList')}
                                        aria-expanded={mobilePanel === 'search'}
                                        aria-controls={searchPanelId}
                                        data-active={searchText !== '' || undefined}
                                        onClick={() => toggleMobilePanel('search')}
                                    >
                                        <Search aria-hidden="true" className="h-4 w-4" />
                                    </Button>
                                )}
                                <div id={searchPanelId} ref={searchPanelRef} className="tasks-search-panel relative"
                                    hidden={phoneWidth && mobilePanel !== 'search'}>
                                    <Search aria-hidden="true" className="pointer-events-none absolute left-3 top-1/2 z-10 h-4 w-4 -translate-y-1/2 text-content-tertiary" />
                                    <Input
                                        ref={searchInputRef}
                                        type="search"
                                        aria-label={t('tasks.searchList')}
                                        placeholder={t('tasks.searchPlaceholder')}
                                        value={searchText}
                                        maxLength={200}
                                        onChange={event => changeSearch(event.target.value)}
                                        className="pl-9"
                                    />
                                </div>
                            </>
                        )}
                        filters={(
                            <>
                                {phoneWidth && (
                                    <Button
                                        ref={filterToggleRef}
                                        className="tasks-filter-toggle"
                                        variant="secondary"
                                        aria-label={toolbarFilterCount > 0 ? t('tasks.filterToggleWithCount', { count: toolbarFilterCount }) : t('tasks.filterToggle')}
                                        aria-expanded={mobilePanel === 'filters'}
                                        aria-controls={filterPanelId}
                                        onClick={() => toggleMobilePanel('filters')}
                                    >
                                        <ListFilter aria-hidden="true" className="h-4 w-4" />
                                        <span className="tasks-filter-toggle-label">{t('tasks.filterToggle')}</span>
                                        {toolbarFilterCount > 0 && <span className="wc-filter-count" aria-hidden="true">{toolbarFilterCount}</span>}
                                    </Button>
                                )}
                                <div id={filterPanelId} ref={filterPanelRef} className="tasks-filter-panel"
                                    hidden={phoneWidth && mobilePanel !== 'filters'}
                                    onClickCapture={phoneWidth && mobilePanel === 'filters' ? event => {
                                        // Clear and chip removal can unmount the focused button after the URL changes.
                                        const focused = document.activeElement;
                                        filterActionFocus.current = focused instanceof HTMLButtonElement && event.currentTarget.contains(focused)
                                            ? focused
                                            : null;
                                    } : undefined}>
                                    <TaskFiltersBar
                                        iterationId={selectedIterationId}
                                        filters={filters}
                                        onFiltersChange={changeFilters}
                                        optionFeedbackHost={filterOptionsFeedbackHost}
                                        showAll={phoneWidth}
                                        agentFilter={viewMode === 'pipeline' ? { value: agentFilter, options: pipelineQuery.agents, onChange: value => setTaskContextParam('agent', value || null) } : undefined}
                                        hideProject={viewMode === 'pipeline'}
                                        onClear={clearFilters}
                                    />
                                </div>
                            </>
                        )}
                        viewSwitch={viewSwitch}
                        viewOptions={viewMode === 'list' ? (
                            <TaskViewOptions
                                sortKey={sortKey}
                                onSortKeyChange={changeSortKey}
                                groupByStatus={groupByStatus}
                                onGroupByStatusChange={changeGrouping}
                            />
                        ) : undefined}
                    />
                    <div className="contents" ref={setFilterOptionsFeedbackHost} />
                    {viewMode === 'pipeline' && reader.workViews && !adminView.on && !hasAgentKey && <AdminLockedSurface surface="evidence" compact className="px-4 py-2" />}
                    {requestedSavedViewId && savedViewsLoading && (
                        <p role="status" className="tasks-view-notice">{t('tasks.loadingSavedView')}</p>
                    )}
                    {viewNotice && (
                        <div role="status" className="tasks-view-notice is-warning">
                            <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
                            <span className="min-w-0 flex-1">
                                <strong className="font-medium">{viewNotice.title}</strong>
                                {' · '}
                                {viewNotice.body}
                            </span>
                            <Button variant="ghost" size="sm" onClick={clearViewContext}>
                                <X className="mr-1 h-4 w-4" aria-hidden="true" />
                                {t('tasks.clearView')}
                            </Button>
                        </div>
                    )}
                </div>

                <TaskEditorDrawer
                    beforeForm={viewMode === 'pipeline'
                        ? task => task ? <PipelineTaskEvidence key={`${task.id}:${task.version}`} task={task} /> : null
                        : filters.planningIssue === 'at-risk' ? task => task ? <AtRiskTaskReasons task={task} /> : null : undefined}
                    taskId={requestedTaskId}
                    open={requestedTaskId !== null}
                    onClose={closeFocusedTask}
                    title={task => task?.title ?? (
                        isFromOverview && requestedTaskId !== null
                            ? t('taskEditor.taskCode', { id: requestedTaskId })
                            : t('taskEditor.editTask')
                    )}
                    subtitle={isFromOverview
                        ? t(
                            taskThreadSource === 'attention'
                                ? 'overview.thread.drawerAttention'
                                : 'overview.thread.drawerWorkNow',
                        )
                        : undefined}
                    icon={isFromOverview
                        ? <Waypoints aria-hidden="true" className="h-4 w-4" />
                        : undefined}
                    className={clsx(
                        'max-w-2xl',
                        isFromOverview && 'overview-task-drawer',
                    )}
                    restoreFocusRef={isFromOverview
                        ? overviewReturnActionRef
                        : undefined}
                />

                {(selectedIterationId > 0 || viewMode === 'pipeline') && (
                    <FullscreenWorkspace
                        open={isFullScreen}
                        onClose={exitFullscreen}
                        ariaLabel={t('tasks.fullScreenLabel')}
                        className="tasks-workbench-content flex-1 overflow-hidden relative"
                    >
                        {isFullScreen && (
                            <div className="flex justify-between items-center gap-4 px-6 py-4 shrink-0 border-b border-border-subtle">
                                {/* The selection bar covers the title only, so Exit full screen stays in reach. */}
                                <div className="relative min-w-0 flex-1">
                                    <div ref={setFullscreenSelectionHost} data-testid="fullscreen-selection-slot" className="tasks-selection-slot tasks-selection-slot-fullscreen" />
                                    <h2 className="text-2xl font-bold text-content-primary">
                                        {viewMode === 'pipeline' ? t('tasks.pipeline') : viewMode === 'board' ? t('tasks.boardView') : t('tasks.taskList')}
                                    </h2>
                                    <p className="text-content-secondary text-sm">{t('tasks.focusMode')}</p>
                                </div>
                                <Button variant="ghost" className="shrink-0" onClick={exitFullscreen}>
                                    <Minimize2 className="w-5 h-5 mr-2" /> {t('actions.exitFullScreen')}
                                </Button>
                            </div>
                        )}

                        {viewMode === 'list' && (
                            <div ref={setListScrollBox} className="h-full overflow-y-auto">
                                <div className={clsx(
                                    'tasks-list-content',
                                    isFullScreen ? 'p-6' : 'px-4 pb-6',
                                )}>
                                    <DeliveryTimesBlock key={selectedIterationId} iterationId={selectedIterationId} />
                                    <TaskList
                                        scrollElement={listScrollBox}
                                        iterationId={selectedIterationId}
                                        filters={filters}
                                        sortKey={sortKey}
                                        groupByStatus={groupByStatus}
                                        selectionBarHost={selectionBarHost}
                                        leadingRow={(
                                            <QuickCapture listRow target={{ kind: 'task', iterationId: selectedIterationId }}
                                                disabledReason={readOnly.reason}
                                                onExpand={title => { setCreateTitle(title); setIsCreating(true); }} />
                                        )}
                                        hasActiveFilters={listHasActiveFilters}
                                        activeViewName={savedViewManager.selectedView ? viewName : undefined}
                                        onClearFilters={clearListConditions}
                                        onCreateTask={() => setIsCreating(true)}
                                        requestedMode={taskMode}
                                        onModeChange={mode => setTaskContextParam('mode', mode)}
                                        preselectAllInBulk={taskMode === 'bulk' && filters.planningIssue === 'unassigned'}
                                        onOpenTask={openTask}
                                    />
                                </div>
                            </div>
                        )}
                        {viewMode === 'board' && (
                            <div className="h-full overflow-hidden">
                                <KanbanBoard iterationId={selectedIterationId} filters={filters}
                                    onCreateTask={() => setIsCreating(true)} hasActiveFilters={listHasActiveFilters}
                                    onClearFilters={clearListConditions} />
                            </div>
                        )}
                        {viewMode === 'pipeline' && (
                            <div className="h-full overflow-y-auto px-4 pb-6">
                                <PipelineView query={pipelineQuery}
                                    onOpenTask={openTask}
                                    hasActiveFilters={listHasActiveFilters || agentFilter !== ''}
                                    onClearFilters={() => { clearListConditions(); setTaskContextParam('agent', null); }} />
                            </div>
                        )}
                    </FullscreenWorkspace>
                )}
            </div>

            {savedViewManager.dialogs}

            {taskCreator}

            {isImporting && (
                <ImportTasksModal
                    iterationId={selectedIterationId}
                    onClose={() => setIsImporting(false)}
                />
            )}

            {isTextEditorOpen && (
                <TaskTextEditorModal
                    iterationId={selectedIterationId}
                    onClose={() => setIsTextEditorOpen(false)}
                />
            )}
        </PageLayout>
    );
};

export default TasksPage;
