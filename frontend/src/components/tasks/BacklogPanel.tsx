import { useLiveWindow } from '../../features/useLiveWindow';
import { stateOf } from '../../utils/taskState';
import { LiveWindowStatus } from '../../components/feedback/LiveWindowStatus';
import { useId, useState, type MouseEvent } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import { projectService } from '../../services/projectService';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { QueryErrorState } from '../feedback/QueryState';
import { GuardedTaskDrawer } from './GuardedTaskDrawer';
import { useCommandLink, useLinkScope, useScopeLink } from '../../features/scope/useScopeLink';
import { usePageAddress } from '../../navigation/useCurrentAddress';
import { useSetWorkScope } from '../../features/scope/useWorkScope';

import { Select } from '../../components/common/Select';
export const BacklogPanel = () => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    const id = useId();
    const [params] = useSearchParams();
    const navigate = useNavigate();
    const commandLink = useCommandLink();
    const page = usePageAddress();
    // The project is the one of the work scope: the URL first, then the remembered scope.
    const { project } = useLinkScope();
    const projectId = typeof project === 'number' ? project : null;
    // Choosing a project here changes the project of the work scope like every other project
    // control: the iteration resets to the project's default and the URL is replaced in place.
    const { setProject } = useSetWorkScope();
    const chooseProject = (value: string) => setProject(value ? Number(value) : 'all');
    const [creating, setCreating] = useState(false);
    const readOnly = useReadOnly();
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const projects = useQuery({ queryKey: ['projects'], queryFn: projectService.getAll });
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const tasks = useLiveWindow({ queryKey: ['backlog', projectId], initialPageParam: 0,
        queryFn: ({ pageParam }) => taskService.lookup({ project_id: projectId ?? undefined, backlog_only: true, after_id: pageParam }),
        getNextPageParam: page => page.has_more ? page.next_after_id : undefined });
    const rowSearch = (search: string, taskId: number) => {
        const next = new URLSearchParams(search);
        next.set('task', String(taskId));
        return `/tasks?${next}`;
    };
    // A click adds the task to the address the page has now, which can be newer than the row's link. A click with
    // a modifier key, and the middle button, are the browser's: they open the link as drawn elsewhere.
    const openRow = (event: MouseEvent<HTMLAnchorElement>, taskId: number) => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const { pathname, search } = page.read();
        const target = commandLink(address => rowSearch(address.search, taskId));
        // As a link does: the address already held is replaced, any other one adds a history entry.
        navigate(target, { replace: target === `${pathname}${search}` });
    };
    return <section className="space-y-3" aria-labelledby={`${id}-title`}>
        <h2 id={`${id}-title`} className="text-lg font-semibold">{t('teamwork.projectBacklog')}</h2>
        <div className="flex flex-wrap items-end gap-3"><div className="min-w-0 flex-1"><label className="field-lbl" htmlFor={`${id}-project`}>{t('teamwork.project')}</label>
            <Select id={`${id}-project`} className="input w-full" value={projectId ?? ''} onChange={event => chooseProject(event.target.value)}>
                <option value="">{t('teamwork.allProjects')}</option>{projects.data?.map(project => <option key={project.id} value={project.id}>{project.name}</option>)}
            </Select></div><DisabledControl reason={readOnly.reason} disabled={!projectId || !projects.data?.some(project => project.id === projectId)}>
                {props => <Button {...props} onClick={() => setCreating(true)}>{t('teamwork.captureTask')}</Button>}
            </DisabledControl></div>
        {!projectId && <p className="text-sm text-content-secondary">{t('teamwork.chooseProject')}</p>}
        {projects.isLoading && <p role="status">{t('common.loading')}</p>}
        {projects.isError && <QueryErrorState error={projects.error} fallback={t('teamwork.loadFailed')} onRetry={() => void projects.refetch()} />}
        <LiveWindowStatus window={tasks} />
        {tasks.isLoading && <p role="status">{t('common.loading')}</p>}
        {tasks.isError && <QueryErrorState error={tasks.error} fallback={t('teamwork.loadFailed')} onRetry={() => void tasks.refetch()} />}
        <ul className="divide-y divide-border">{tasks.data?.pages.flatMap(page => page.items).map(task => <li key={task.id} className="py-2">
            <Link className="inline-block min-h-9 wrap-break-word font-medium text-action hover:underline" to={scopeLink(rowSearch(params.toString(), task.id))}
                onClick={event => openRow(event, task.id)}>#{task.id} · {task.title}</Link>
            <p className="text-sm text-content-secondary">{task.project_name} · {t(`statuses.${stateOf(task)}`)}</p>
        </li>)}</ul>
        {tasks.isSuccess && tasks.data.pages.every(page => page.items.length === 0) && <p className="text-sm text-content-secondary">{t('teamwork.emptyBacklog')}</p>}
        {tasks.hasNextPage && <Button variant="secondary" disabled={tasks.isFetchingNextPage} onClick={() => void tasks.fetchNextPage()}>{t('teamwork.loadMore')}</Button>}
        {creating && projectId && !readOnly.readOnly && <GuardedTaskDrawer title={t('teamwork.captureTask')} closeLabel={t('actions.close')} iterationId={null} parentProjectId={projectId}
            onClose={() => { setCreating(false); void tasks.refetch(); }} />}
    </section>;
};
