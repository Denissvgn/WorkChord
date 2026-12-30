import { useQuery } from '@tanstack/react-query';
import { taskSearchResultCopy } from '../tasks/taskSearchResults';
import { taskService } from '../../services/taskService';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { KeyboardEvent as ReactKeyboardEvent } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
    ArrowUpDown,
    Bookmark,
    ClipboardCheck,
    FolderOpen,
    Command,
    Layers,
    List,
    LayoutGrid,
    ListFilter,
    ListTodo,
    MapPin,
    Maximize2,
    Minimize2,
    Plus,
    Search,
} from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Checkbox } from '../common/Checkbox';
import { Modal } from '../common/Modal';
import { OPEN_COMMAND_MENU_EVENT } from './commandMenuEvents';
import { useSingleKeyShortcutPreference } from '../../hooks/useSingleKeyShortcutPreference';
import { getWorkspaceForPath } from '../../navigation/workspaces';
import { projectService } from '../../services/projectService';
import { savedViewService } from '../../services/savedViewService';
import { savedViewDisplay } from '../../i18n/seedDisplay';
import type { SavedView } from '../../types/savedView';
import { DESTINATIONS, DESTINATION_VIEWS } from '../../navigation/destinations';
import { iterationService } from '../../services/iterationService';
import { useSetWorkScope } from '../../features/scope/useWorkScope';
import type { ScopeProject, ScopeIteration } from '../../features/scope/workScope';
import { useCommandLink, useLinkScope } from '../../features/scope/useScopeLink';
import { useReadOnly } from '../../features/identity/useReadOnly';

import { Button } from '../../components/common/Button';
type CommandGroup = 'results' | 'tasks' | 'current' | 'navigate' | 'suggested';

interface CommandAction {
    id: string;
    group: CommandGroup;
    label: string;
    description: string;
    keywords?: string[];
    icon: LucideIcon;
    shortcut?: string;
    ariaShortcut?: string;
    /** Where the command goes as the screen shows it; a Tasks command builds its target again when it runs. */
    to: string;
    /** What a Tasks command changes in the address of the Tasks page. */
    change?: TaskChange;
    picker?: 'project' | 'iteration';
    project?: ScopeProject;
    iteration?: ScopeIteration;
    /** Why the command cannot run here, such as a read-only session: it stays listed, says it, and does nothing. */
    disabledReason?: string | null;
}

// Destinations that keep their established command ids (recent commands and suggestions refer to them) and wording.
const NAV_COMMAND_IDS: Record<string, string> = { '/plan': 'plan-work', '/tasks': 'tasks', '/gantt': 'gantt', '/team': 'team', '/settings': 'settings' };
const NAV_COMMAND_KEYS: Record<string, string> = { '/plan': 'planWork', '/tasks': 'tasks', '/gantt': 'gantt', '/team': 'team', '/settings': 'settings' };
const MAX_ENTITY_RESULTS = 5;
const SAVED_VIEW_TYPES = ['tasks', 'triage', 'projects'] as const;
const savedViewPath = (view: SavedView) => `${view.view_type === 'tasks' ? '/tasks' : view.view_type === 'triage' ? '/triage' : '/projects'}?view=${view.id}`;

const TASKS_FIRST_GROUPS = ['tasks', 'current', 'navigate'] as const satisfies readonly CommandGroup[];
const CURRENT_FIRST_GROUPS = ['current', 'navigate', 'tasks'] as const satisfies readonly CommandGroup[];
const COMPACT_GROUPS = ['current', 'suggested'] as const satisfies readonly CommandGroup[];
const MAX_COMPACT_SUGGESTIONS = 3;
const MAX_RECENT_COMMANDS = 3;

export const RECENT_COMMANDS_STORAGE_KEY = 'workchord.command-menu.recent';

const WORKSPACE_SUGGESTION_IDS: Record<
    ReturnType<typeof getWorkspaceForPath>['key'],
    readonly string[]
> = {
    delivery: ['new-task', 'task-filters', 'plan-work', 'gantt'],
    planning: ['gantt', 'tasks', 'team', 'settings'],
    resource: ['settings', 'team', 'tasks', 'gantt', 'plan-work'],
};

const readRecentCommandIds = () => {
    if (typeof window === 'undefined') return [];
    try {
        const parsed = JSON.parse(window.localStorage.getItem(RECENT_COMMANDS_STORAGE_KEY) ?? '[]');
        return Array.isArray(parsed)
            ? [...new Set(parsed.filter((value): value is string => typeof value === 'string'))]
                .slice(0, MAX_RECENT_COMMANDS)
            : [];
    } catch {
        return [];
    }
};

type TaskChange = readonly [key: string, value: string | null];

const isTasksWorkspacePath = (pathname: string) => (
    pathname === '/tasks' || pathname.startsWith('/tasks/')
);

const isInteractiveTarget = (target: EventTarget | null) => {
    if (!(target instanceof HTMLElement)) return false;
    return target.isContentEditable || Boolean(target.closest([
        'a[href]',
        'button',
        'input',
        'select',
        'textarea',
        '[contenteditable]:not([contenteditable="false"])',
        '[role="button"]',
        '[role="combobox"]',
        '[role="link"]',
        '[role="menuitem"]',
        '[role="option"]',
        '[role="slider"]',
        '[role="spinbutton"]',
        '[role="switch"]',
        '[role="tab"]',
        '[role="textbox"]',
    ].join(',')));
};

const withTaskCommand = (
    address: Pick<ReturnType<typeof useLocation>, 'pathname' | 'search'>,
    [key, value]: TaskChange,
) => {
    const params = isTasksWorkspacePath(address.pathname)
        ? new URLSearchParams(address.search)
        : new URLSearchParams();
    // The one-time states replace each other; the order (sort) is part of the view and stays. A request to open
    // the filters (panel) stays too: the page takes it away itself once the filters are open, so a command that
    // follows before that ends like one that follows after it.
    if (key !== 'layout') {
        ['create', 'mode', 'fullscreen'].forEach(param => {
            if (param !== key) params.delete(param);
        });
    }
    if (value === null) params.delete(key);
    else params.set(key, value);
    const search = params.toString();
    return search ? `/tasks?${search}` : '/tasks';
};

export const CommandMenu = () => {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const commandLink = useCommandLink();
    const location = useLocation();
    const scope = useLinkScope();
    const { setProject, setIteration } = useSetWorkScope();
    const [picker, setPicker] = useState<'project' | 'iteration' | null>(null);
    const searchInputRef = useRef<HTMLInputElement>(null);
    const [open, setOpen] = useState(false);
    const [query, setQuery] = useState('');
    const [taskQuery, setTaskQuery] = useState('');
    useEffect(() => { const timer = setTimeout(() => setTaskQuery(query.trim().slice(0, 200)), 200); return () => clearTimeout(timer); }, [query]);
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const taskResults = useQuery({ queryKey: ['command-task-search', taskQuery], enabled: open && !picker && taskQuery.length > 0,
        queryFn: () => taskService.lookup({ q: taskQuery, limit: 8 }) });
    // feedback-policy: query loading,error,retry,empty - project and view matches are optional extras; tasks and commands still answer.
    const projectResults = useQuery({ queryKey: ['projects'], enabled: open, staleTime: 60000,
        queryFn: ({ signal }) => projectService.getAll({ signal }) });
    // feedback-policy: query loading,error,retry,empty - project and view matches are optional extras; tasks and commands still answer.
    const viewResults = useQuery({ queryKey: ['saved-views', 'command-menu'], enabled: open && !picker && taskQuery.length > 0, staleTime: 60000,
        queryFn: async () => (await Promise.allSettled(SAVED_VIEW_TYPES.map(type => savedViewService.getAll({ view_type: type }))))
            .flatMap(result => result.status === 'fulfilled' ? result.value : []) });
    // feedback-policy: query loading,error,retry,empty - scope choices show loading and retry feedback below.
    const iterationResults = useQuery({ queryKey: ['iterations'], queryFn: iterationService.getAll, enabled: open });
    const [activeIndex, setActiveIndex] = useState(0);
    const [showAllCommands, setShowAllCommands] = useState(false);
    const [recentCommandIds, setRecentCommandIds] = useState<string[]>(readRecentCommandIds);
    const {
        enabled: singleKeyShortcutsEnabled,
        setEnabled: setSingleKeyShortcutsEnabled,
    } = useSingleKeyShortcutPreference();
    const inTasksWorkspace = isTasksWorkspacePath(location.pathname);
    // New task opens a form that saves; a read-only session sees it off with the reason, by click or by N.
    const readOnlyReason = useReadOnly().reason;
    const taskParams = inTasksWorkspace
        ? new URLSearchParams(location.search)
        : null;
    const isBoardView = taskParams?.get('layout') === 'board';
    const isTaskFullscreen = taskParams?.get('fullscreen') === '1';
    const currentWorkspace = getWorkspaceForPath(location.pathname);

    /** A Tasks command as the menu lists it; its target is built again from `change` when it runs. */
    const taskTarget = useCallback((change: TaskChange) => ({ change, to: withTaskCommand(location, change) }), [location]);

    const commands = useMemo<CommandAction[]>(() => [
        {
            id: 'new-task',
            group: 'tasks',
            label: t('commandMenu.commands.newTask.label'),
            description: t('commandMenu.commands.newTask.description'),
            icon: Plus,
            shortcut: 'N',
            ariaShortcut: 'N',
            ...taskTarget(['create', '1']),
            disabledReason: readOnlyReason,
        },
        {
            id: 'task-filters',
            group: 'tasks',
            label: t('commandMenu.commands.filters.label'),
            description: t('commandMenu.commands.filters.description'),
            icon: ListFilter,
            shortcut: 'F',
            ariaShortcut: 'F',
            ...taskTarget(['panel', 'filters']),
        },
        {
            id: 'reorder-tasks',
            group: 'tasks',
            label: t('commandMenu.commands.reorder.label'),
            description: t('commandMenu.commands.reorder.description'),
            icon: ArrowUpDown,
            shortcut: 'R',
            ariaShortcut: 'R',
            ...taskTarget(['sort', 'manual']),
        },
        {
            id: 'bulk-edit',
            group: 'tasks',
            label: t('commandMenu.commands.bulkEdit.label'),
            description: t('commandMenu.commands.bulkEdit.description'),
            icon: ClipboardCheck,
            shortcut: 'B',
            ariaShortcut: 'B',
            ...taskTarget(['mode', 'bulk']),
        },
        {
            id: 'merge-tasks',
            group: 'tasks',
            label: t('commandMenu.commands.merge.label'),
            description: t('commandMenu.commands.merge.description'),
            icon: Layers,
            shortcut: 'M',
            ariaShortcut: 'M',
            ...taskTarget(['mode', 'merge']),
        },
        {
            id: 'task-layout',
            group: 'tasks',
            label: t(isBoardView
                ? 'commandMenu.commands.list.label'
                : 'commandMenu.commands.board.label'),
            description: t(isBoardView
                ? 'commandMenu.commands.list.description'
                : 'commandMenu.commands.board.description'),
            icon: isBoardView ? List : LayoutGrid,
            ...taskTarget(['layout', isBoardView ? null : 'board']),
        },
        {
            id: 'task-fullscreen',
            group: 'tasks',
            label: t(isTaskFullscreen
                ? 'commandMenu.commands.exitFullscreen.label'
                : 'commandMenu.commands.fullscreen.label'),
            description: t(isTaskFullscreen
                ? 'commandMenu.commands.exitFullscreen.description'
                : 'commandMenu.commands.fullscreen.description'),
            icon: isTaskFullscreen ? Minimize2 : Maximize2,
            ...taskTarget(['fullscreen', isTaskFullscreen ? null : '1']),
        },
        ...[...DESTINATIONS, ...DESTINATION_VIEWS].map((item): CommandAction => {
            const key = NAV_COMMAND_KEYS[item.path];
            const page = t(item.labelKey, item.defaultLabel);
            return {
                id: NAV_COMMAND_IDS[item.path] ?? `go-${item.id}`,
                group: 'navigate',
                label: key ? t(`commandMenu.commands.${key}.label`) : t('commandMenu.openPage', { page }),
                description: page,
                keywords: [page],
                icon: item.icon,
                to: item.path,
            };
        }),
        ...(['project', 'iteration'] as const).map(kind => ({
            id: `switch-${kind}`, group: 'navigate' as const,
            label: t(kind === 'project' ? 'commandMenu.switchProject' : 'commandMenu.switchIteration'),
            description: t('commandMenu.chooseScope'), icon: ArrowUpDown, to: '', picker: kind,
        })),
    ], [isBoardView, isTaskFullscreen, t, readOnlyReason, taskTarget]);

    const contextualCommands = useMemo<CommandAction[]>(() => {
        const isWorkspaceHome = location.pathname === currentWorkspace.defaultPath;
        const promotedCommandId = isWorkspaceHome
            ? {
                delivery: 'tasks',
                planning: null,
                resource: 'settings',
            }[currentWorkspace.key]
            : null;
        const promotedCommand = promotedCommandId
            ? commands.find(command => command.id === promotedCommandId)
            : undefined;
        const homeCommand = commands.find(command => (
            command.group === 'navigate'
            && command.to === currentWorkspace.defaultPath
        ));

        const currentWorkspaceAction: CommandAction = promotedCommand
            ? {
                ...promotedCommand,
                id: 'current-workspace-action',
                group: 'current',
            }
            : isWorkspaceHome && currentWorkspace.key === 'planning'
                ? {
                    id: 'current-workspace-action',
                    group: 'current',
                    label: t('commandMenu.commands.continuePlanWork.label'),
                    description: t('commandMenu.commands.continuePlanWork.description'),
                    keywords: homeCommand
                        ? [homeCommand.label, homeCommand.description]
                        : undefined,
                    icon: MapPin,
                    to: '/plan',
                }
                : {
                    id: 'current-workspace-action',
                    group: 'current',
                    label: t('nav.openWorkAreaHome', {
                        area: t(currentWorkspace.labelKey, currentWorkspace.defaultLabel),
                    }),
                    description: t(
                        currentWorkspace.descriptionKey,
                        currentWorkspace.defaultDescription,
                    ),
                    keywords: homeCommand
                        ? [homeCommand.label, homeCommand.description]
                        : undefined,
                    icon: currentWorkspace.icon,
                    to: currentWorkspace.defaultPath,
                };
        const suppressPlanLauncher = isWorkspaceHome && currentWorkspace.key === 'planning';

        return [
            currentWorkspaceAction,
            ...commands.filter(command => (
                command.to !== currentWorkspaceAction.to
                && !(suppressPlanLauncher && command.id === 'plan-work')
            )),
        ];
    }, [commands, currentWorkspace, location.pathname, t]);

    const groupOrder = inTasksWorkspace
        ? TASKS_FIRST_GROUPS
        : CURRENT_FIRST_GROUPS;
    const orderedCommands = useMemo(() => (
        groupOrder.flatMap(group => contextualCommands.filter(command => command.group === group))
    ), [contextualCommands, groupOrder]);

    const compactCommands = useMemo<CommandAction[]>(() => {
        const currentAction = contextualCommands.find(command => command.group === 'current');
        if (!currentAction) return [];

        const commandById = new Map(contextualCommands.map(command => [command.id, command]));
        const suggestions: CommandAction[] = [];
        const seenIds = new Set([currentAction.id]);
        const seenTargets = new Set([currentAction.to]);
        const currentLocation = `${location.pathname}${location.search}`;
        const addSuggestion = (command: CommandAction | undefined) => {
            if (
                !command
                || command.group === 'current'
                || command.to === currentLocation
                || seenIds.has(command.id)
                || seenTargets.has(command.to)
                || suggestions.length >= MAX_COMPACT_SUGGESTIONS
            ) return;

            seenIds.add(command.id);
            seenTargets.add(command.to);
            suggestions.push({ ...command, group: 'suggested' });
        };

        recentCommandIds.forEach(id => addSuggestion(commandById.get(id)));
        WORKSPACE_SUGGESTION_IDS[currentWorkspace.key]
            .forEach(id => addSuggestion(commandById.get(id)));
        orderedCommands.forEach(command => addSuggestion(command));

        return [currentAction, ...suggestions];
    }, [
        contextualCommands,
        currentWorkspace.key,
        location.pathname,
        location.search,
        orderedCommands,
        recentCommandIds,
    ]);

    const hasSearchQuery = query.trim().length > 0;
    const isCompactView = !picker && !hasSearchQuery && !showAllCommands;
    const visibleGroupOrder: readonly CommandGroup[] = isCompactView
        ? COMPACT_GROUPS
        : ['results', ...groupOrder];
    const filteredCommands = useMemo(() => {
        const normalizedQuery = query.trim().toLocaleLowerCase();
        if (picker) {
            const choices: CommandAction[] = picker === 'project'
                ? [{ id: 'scope-all', group: 'results', label: t('teamwork.allProjects'), description: '', icon: FolderOpen, to: '', project: 'all' },
                    ...(projectResults.data ?? []).map(project => ({ id: `scope-project-${project.id}`, group: 'results' as const, label: project.name, description: '', icon: FolderOpen, to: '', project: project.id }))]
                : [{ id: 'scope-backlog', group: 'results', label: t('teamwork.backlog'), description: '', icon: Layers, to: '', iteration: 'backlog' },
                    ...(iterationResults.data ?? []).filter(iteration => scope.project === 'all' || iteration.project_id === scope.project).map(iteration => ({
                        id: `scope-iteration-${iteration.id}`, group: 'results' as const, label: iteration.name,
                        description: iteration.project?.name ?? projectResults.data?.find(project => project.id === iteration.project_id)?.name ?? '',
                        icon: Layers, to: '', iteration: iteration.id,
                    }))];
            return choices.filter(command => `${command.label} ${command.description}`.toLocaleLowerCase().includes(normalizedQuery));
        }
        if (!normalizedQuery) return showAllCommands ? orderedCommands : compactCommands;
        const taskCommands: CommandAction[] = (taskQuery === query.trim().slice(0, 200) ? taskResults.data?.items ?? [] : []).map(task => ({
            id: `task-result-${task.id}`, group: 'results', ...taskSearchResultCopy(task, t),
            icon: ListTodo, ...taskTarget(['task', String(task.id)]),
        }));
        const matches = (text: string) => text.toLocaleLowerCase().includes(normalizedQuery);
        const projectCommands: CommandAction[] = (projectResults.data ?? []).filter(project => matches(project.name))
            .slice(0, MAX_ENTITY_RESULTS).map(project => ({
                id: `project-result-${project.id}`, group: 'results', label: project.name,
                description: t('commandMenu.projectResult'), icon: FolderOpen, to: `/projects/${project.id}`,
            }));
        const viewCommands: CommandAction[] = (viewResults.data ?? []).filter(view => matches(savedViewDisplay(view).name))
            .slice(0, MAX_ENTITY_RESULTS).map(view => ({
                id: `view-result-${view.id}`, group: 'results', label: savedViewDisplay(view).name,
                description: t('commandMenu.savedViewResult', { type: t(`surfaces.savedViewDashboard.${view.view_type}`) }),
                icon: Bookmark, to: savedViewPath(view),
            }));
        return [...projectCommands, ...viewCommands, ...taskCommands, ...groupOrder.flatMap(group => commands.filter(command => command.group === group)).filter(command => (
            `${command.label} ${command.description} ${command.keywords?.join(' ') ?? ''}`
                .toLocaleLowerCase()
                .includes(normalizedQuery)
        ))];
    }, [commands, groupOrder, compactCommands, orderedCommands, query, showAllCommands, taskResults.data, projectResults.data, viewResults.data, taskQuery, taskTarget, t, picker, scope.project, iterationResults.data]);

    useEffect(() => {
        if (!open) return;
        const activeCommand = filteredCommands[activeIndex];
        if (!activeCommand) return;

        document
            .getElementById(`workchord-command-option-${activeCommand.id}`)
            ?.scrollIntoView?.({ block: 'nearest' });
    }, [activeIndex, filteredCommands, open]);

    const closeMenu = () => {
        setOpen(false);
        setPicker(null);
        setQuery('');
        setActiveIndex(0);
        setShowAllCommands(false);
    };

    const rememberCommand = useCallback((commandId: string) => {
        if (commandId === 'current-workspace-action') return;
        setRecentCommandIds(current => {
            const next = [commandId, ...current.filter(id => id !== commandId)]
                .slice(0, MAX_RECENT_COMMANDS);
            try {
                window.localStorage.setItem(RECENT_COMMANDS_STORAGE_KEY, JSON.stringify(next));
            } catch {
                // The command still runs when browser storage is unavailable.
            }
            return next;
        });
    }, []);

    /**
     * Goes where the command leads from the address the page has now. The address on the screen can be older than
     * one just written by a filter, a view or another command, which a target built from it would undo.
     */
    const follow = useCallback((command: CommandAction) => {
        navigate(commandLink(address => (command.change ? withTaskCommand(address, command.change) : command.to)));
    }, [commandLink, navigate]);

    const runCommand = (command: CommandAction) => {
        if (command.disabledReason) return;
        if (command.picker) {
            setPicker(command.picker);
            setQuery('');
            setActiveIndex(0);
            searchInputRef.current?.focus();
            return;
        }
        if (command.project !== undefined || command.iteration !== undefined) {
            if (command.project !== undefined) setProject(command.project);
            if (command.iteration !== undefined) setIteration(command.iteration);
            closeMenu();
            return;
        }
        rememberCommand(command.id);
        closeMenu();
        follow(command);
    };

    useEffect(() => {
        const handleOpenRequest = () => {
            setPicker(null);
            setQuery('');
            setActiveIndex(0);
            setShowAllCommands(false);
            setOpen(true);
        };
        const handleKeyDown = (event: KeyboardEvent) => {
            if ((event.metaKey || event.ctrlKey) && event.key.toLocaleLowerCase() === 'k') {
                event.preventDefault();
                setPicker(null);
                setQuery('');
                setActiveIndex(0);
                setShowAllCommands(false);
                setOpen(!open);
                return;
            }
            if (
                open
                || !singleKeyShortcutsEnabled
                || event.defaultPrevented
                || event.repeat
                || !inTasksWorkspace
                || isInteractiveTarget(event.target)
                || document.querySelector('[role="dialog"][aria-modal="true"]')
                || event.metaKey
                || event.ctrlKey
                || event.altKey
            ) {
                return;
            }

            const shortcut = event.key.toLocaleUpperCase();
            const command = commands.find(item => item.shortcut === shortcut);
            if (!command) return;
            event.preventDefault();
            if (command.disabledReason) return;
            rememberCommand(command.id);
            follow(command);
        };

        window.addEventListener(OPEN_COMMAND_MENU_EVENT, handleOpenRequest);
        window.addEventListener('keydown', handleKeyDown);
        return () => {
            window.removeEventListener(OPEN_COMMAND_MENU_EVENT, handleOpenRequest);
            window.removeEventListener('keydown', handleKeyDown);
        };
    }, [
        commands,
        follow,
        inTasksWorkspace,
        open,
        rememberCommand,
        singleKeyShortcutsEnabled,
    ]);

    const handleSearchKeyDown = (event: ReactKeyboardEvent<HTMLInputElement>) => {
        if (event.key === 'ArrowDown') {
            event.preventDefault();
            setActiveIndex(current => (
                filteredCommands.length === 0 ? 0 : (current + 1) % filteredCommands.length
            ));
        } else if (event.key === 'ArrowUp') {
            event.preventDefault();
            setActiveIndex(current => (
                filteredCommands.length === 0
                    ? 0
                    : (current - 1 + filteredCommands.length) % filteredCommands.length
            ));
        } else if (event.key === 'Enter' && filteredCommands[activeIndex]) {
            event.preventDefault();
            runCommand(filteredCommands[activeIndex]);
        }
    };

    return (
        <Modal
            open={open}
            title={(
                <span className="command-menu-title">
                    <Command aria-hidden="true" className="h-5 w-5" />
                    {t('commandMenu.title')}
                </span>
            )}
            description={t('commandMenu.description')}
            closeLabel={t('actions.close')}
            onClose={closeMenu}
            initialFocusRef={searchInputRef}
            className="command-menu-dialog"
            contentClassName="command-menu-content"
            footerCommits={false}
            footer={(
                <div className="command-menu-shortcut-setting">
                    <Checkbox
                        checked={singleKeyShortcutsEnabled}
                        onChange={setSingleKeyShortcutsEnabled}
                        label={t('commandMenu.singleKeyShortcuts.label')}
                        aria-describedby="command-menu-shortcut-description"
                    />
                    <p id="command-menu-shortcut-description">
                        {t('commandMenu.singleKeyShortcuts.description')}
                    </p>
                </div>
            )}
        >
            <div className="command-menu-search">
                <Search aria-hidden="true" className="h-4 w-4" />
                <label className="sr-only" htmlFor="workchord-command-search">
                    {t('commandMenu.searchLabel')}
                </label>
                <input
                    ref={searchInputRef}
                    id="workchord-command-search"
                    value={query}
                    onChange={event => {
                        setQuery(event.target.value);
                        setActiveIndex(0);
                    }}
                    onKeyDown={handleSearchKeyDown}
                    placeholder={t('commandMenu.searchPlaceholder')}
                    autoComplete="off"
                    role="combobox"
                    aria-autocomplete="list"
                    aria-expanded="true"
                    aria-haspopup="listbox"
                    aria-controls="workchord-command-results"
                    aria-activedescendant={
                        filteredCommands[activeIndex]
                            ? `workchord-command-option-${filteredCommands[activeIndex].id}`
                            : undefined
                    }
                />
                <kbd>{t('commandMenu.closeShortcut')}</kbd>
            </div>

            {picker && <div className="command-menu-view-mode">
                <p>{t(picker === 'project' ? 'commandMenu.switchProject' : 'commandMenu.switchIteration')}</p>
                <Button type="button" onClick={() => { setPicker(null); setQuery(''); setActiveIndex(0); setShowAllCommands(true); }} variant="secondary">{t('commandMenu.showAllCommands')}</Button>
            </div>}
            {picker && (picker === 'project' ? projectResults : iterationResults).isLoading && <p role="status">{t('common.loading')}</p>}
            {picker && (picker === 'project' ? projectResults : iterationResults).isError && <p role="alert">{t('teamwork.loadFailed')} <Button type="button" onClick={() => void (picker === 'project' ? projectResults : iterationResults).refetch()} variant="secondary">{t('teamwork.retry')}</Button></p>}
            {!picker && !hasSearchQuery && (
                <div className="command-menu-view-mode">
                    <p>
                        {showAllCommands
                            ? t('commandMenu.allCommandsHint', { count: orderedCommands.length })
                            : t('commandMenu.suggestedCommandsHint')}
                    </p>
                    <Button
                        type="button"
                        onClick={() => {
                            setShowAllCommands(value => !value);
                            setActiveIndex(0);
                            searchInputRef.current?.focus();
                        }}
                     variant="secondary">
                        {showAllCommands
                            ? t('commandMenu.showSuggestedCommands')
                            : t('commandMenu.showAllCommands')}
                    </Button>
                </div>
            )}

            {!picker && hasSearchQuery && taskResults.isFetching && <p role="status" className="text-sm text-content-secondary">{t('common.loading')}</p>}
            {!picker && hasSearchQuery && taskResults.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{t('teamwork.loadFailed')} <Button type="button" onClick={() => void taskResults.refetch()} variant="secondary">{t('teamwork.retry')}</Button></p>}
            <div
                id="workchord-command-results"
                className="command-menu-results"
                role="listbox"
                aria-label={t('commandMenu.resultsLabel')}
            >
                {filteredCommands.length === 0 ? (
                    <div className="command-menu-empty" role="status">
                        <Search aria-hidden="true" className="h-5 w-5" />
                        <p>{t('commandMenu.noResults')}</p>
                    </div>
                ) : (
                    visibleGroupOrder.map(group => {
                        const groupedCommands = filteredCommands
                            .map((command, index) => ({ command, index }))
                            .filter(item => item.command.group === group);
                        if (groupedCommands.length === 0) return null;

                        return (
                            <section
                                key={group}
                                role="group"
                                aria-labelledby={`command-menu-group-${group}`}
                            >
                                <h3 id={`command-menu-group-${group}`}>
                                    {t(`commandMenu.groups.${group}`)}
                                </h3>
                                <div>
                                    {groupedCommands.map(({ command, index }) => {
                                        const Icon = command.icon;
                                        const active = activeIndex === index;
                                        return (
                                            <Button
                                                key={command.id}
                                                id={`workchord-command-option-${command.id}`}
                                                type="button"
                                                role="option"
                                                tabIndex={-1}
                                                className="command-menu-item"
                                                data-active={active || undefined}
                                                aria-selected={active}
                                                aria-disabled={command.disabledReason ? true : undefined}
                                                title={command.disabledReason ?? undefined}
                                                aria-keyshortcuts={
                                                    singleKeyShortcutsEnabled
                                                        ? command.ariaShortcut
                                                        : undefined
                                                }
                                                onMouseEnter={() => setActiveIndex(index)}
                                                onClick={() => runCommand(command)}
                                             variant="secondary">
                                                <span className="command-menu-item-icon" aria-hidden="true">
                                                    <Icon className="h-4 w-4" />
                                                </span>
                                                <span className="command-menu-item-copy">
                                                    <strong>{command.label}</strong>
                                                    <span>{command.disabledReason ?? command.description}</span>
                                                </span>
                                                {singleKeyShortcutsEnabled && command.shortcut && (
                                                    <kbd aria-hidden="true">{command.shortcut}</kbd>
                                                )}
                                            </Button>
                                        );
                                    })}
                                </div>
                            </section>
                        );
                    })
                )}
            </div>
        </Modal>
    );
};
