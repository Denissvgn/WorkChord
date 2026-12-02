import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import {
    CalendarDays,
    CheckCircle2,
    Clock,
    Edit,
    Package,
    Tag,
} from 'lucide-react';
import clsx from 'clsx';
import { Button } from '../components/common/Button';
import { useConfirmDialog } from '../components/common/useConfirmDialog';
import { QueryErrorState } from '../components/feedback/QueryState';
import { WorkMetricsLine } from '../components/tasks/WorkMetricsLine';
import { ReleaseForm } from '../components/releases/ReleaseForm';
import { ReleaseDeploymentHistory } from '../components/releases/ReleaseDeploymentHistory';
import { PageHeader, PageLayout, SlideOverDrawer } from '../components/ui';
import { projectService } from '../services/projectService';
import { releaseService } from '../services/releaseService';
import { getApiErrorMessage, getApiErrorStatus } from '../utils/apiError';
import { formatDate, formatDateTime } from '../utils/formatDate';
import { isEndedState } from '../utils/taskState';
import type { Release, ReleaseStatus, ReleaseTaskSummary } from '../types/release';
import { isDisplayedState, pillToneClassName, STATE_TONE, stateTextClassName, wcPillClass } from '../components/ui/tone';
import { Breadcrumbs } from '../components/layout/Breadcrumbs';
import type { MutationFeedbackMeta } from '../features/mutationFeedback';

const releaseStatusLabelKeys: Record<ReleaseStatus, string> = {
    planned: 'surfaces.releaseDetail.statuses.planned',
    building: 'surfaces.releaseDetail.statuses.building',
    shipped: 'surfaces.releaseDetail.statuses.shipped',
    canceled: 'surfaces.releaseDetail.statuses.canceled',
};

const releaseStatusTone = (status: ReleaseStatus | string): 'gray' | 'blue' | 'green' | 'red' => {
    switch (status) {
        case 'building':
            return 'blue';
        case 'shipped':
            return 'green';
        case 'canceled':
            return 'red';
        default:
            return 'gray';
    }
};

const MetadataRow = ({
    label,
    value,
}: {
    label: string;
    value: React.ReactNode;
}) => (
    <div className="flex items-center justify-between gap-3 text-sm">
        <span className="text-content-secondary">{label}</span>
        <span className="text-right font-medium text-content-primary">{value}</span>
    </div>
);

const ReleaseTaskList = ({ tasks }: { tasks: ReleaseTaskSummary[] }) => {
    const { t } = useTranslation();
    if (tasks.length === 0) {
        return (
            <div className="rounded-lg border border-dashed border-border bg-surface-muted py-10 text-center text-content-secondary">
                {t('surfaces.releaseDetail.noTasksLinkedToThisRelease')}
            </div>
        );
    }

    return (
        <div className="divide-y divide-border-subtle rounded-lg border border-border">
            {tasks.map(task => {
                const state = String(task.displayed_state ?? task.status);
                return (
                <div key={task.id} className="flex flex-wrap items-center gap-3 px-4 py-3">
                    <CheckCircle2 className={clsx(
                        'h-5 w-5',
                        isDisplayedState(state) ? stateTextClassName[state] : 'text-content-secondary',
                    )} />
                    <div className="min-w-0 flex-1">
                        <p className="truncate font-medium text-content-primary">{task.title}</p>
                        <p className="text-xs text-content-secondary">{t('surfaces.releaseDetail.taskNumber', { id: task.id })}</p>
                    </div>
                    <span className={clsx(
                        'rounded-full border px-2 py-0.5 text-xs font-medium',
                        isDisplayedState(state) ? pillToneClassName[STATE_TONE[state]] : pillToneClassName.gray,
                    )}>
                        {isDisplayedState(state) ? t(`statuses.${state}`) : state}
                    </span>
                </div>
                );
            })}
        </div>
    );
};

const ProjectReleaseDetailPage = () => {
    const { projectId, releaseId } = useParams();
    const navigate = useNavigate();
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const numericProjectId = Number(projectId);
    const numericReleaseId = Number(releaseId);
    const [isEditing, setIsEditing] = useState(false);
    const [shipError, setShipError] = useState<string | null>(null);
    const { requestConfirmation, confirmationDialog } = useConfirmDialog();

    const projectEnabled = Number.isInteger(numericProjectId) && numericProjectId > 0;
    const releaseEnabled = Number.isInteger(numericReleaseId) && numericReleaseId > 0;

    const { data: project, error: projectError, refetch: refetchProject } = useQuery({
        queryKey: ['project', numericProjectId],
        queryFn: () => projectService.getById(numericProjectId),
        enabled: projectEnabled,
    });

    const {
        data: release,
        isLoading,
        isError,
        error,
        refetch: refetchRelease,
    } = useQuery({
        queryKey: ['release', numericReleaseId],
        queryFn: () => releaseService.getById(numericReleaseId),
        enabled: releaseEnabled,
    });

    const markShippedMutation = useMutation({
        meta: { success: data => t('feedback.releaseShipped', { name: (data as Release).name }) } satisfies MutationFeedbackMeta,
        mutationFn: () => releaseService.update(numericReleaseId, {
            status: 'shipped',
            shipped_at: new Date().toISOString(),
        }),
        onSuccess: (updatedRelease) => {
            setShipError(null);
            queryClient.setQueryData(['release', updatedRelease.id], updatedRelease);
            queryClient.invalidateQueries({ queryKey: ['release', updatedRelease.id] });
            queryClient.invalidateQueries({ queryKey: ['projectReleases', updatedRelease.project_id] });
            updatedRelease.tasks.forEach(task => {
                queryClient.invalidateQueries({ queryKey: ['task-timeline', task.id] });
            });
        },
        onError: (err: unknown) => {
            setShipError(getApiErrorMessage(err, t('surfaces.releaseDetail.markShippedFailed')));
        },
    });

    if (!projectEnabled || !releaseEnabled || getApiErrorStatus(projectError) === 404) {
        return (
            <PageLayout>
                <PageHeader
                    title={t('surfaces.releaseDetail.releaseNotFound')}
                    purpose={t('surfaces.releaseDetail.missingPurpose')}
                    primaryAction={<Button onClick={() => navigate('/projects')}>{t('surfaces.releaseDetail.backToProjects')}</Button>}
                />
            </PageLayout>
        );
    }

    if (projectError) return <QueryErrorState error={projectError} onRetry={() => void refetchProject()} />;

    if (isLoading) {
        return (
            <div className="py-20 text-center text-content-secondary">
                <Package className="mx-auto mb-2 h-5 w-5 animate-pulse" />
                {t('surfaces.releaseDetail.loadingRelease')}
            </div>
        );
    }

    if (!release || isError) {
        if (isError && getApiErrorStatus(error) !== 404) return <QueryErrorState error={error} onRetry={() => void refetchRelease()} />;
        return (
            <PageLayout>
                <PageHeader
                    title={t('surfaces.releaseDetail.releaseNotFound')}
                    purpose={t('surfaces.releaseDetail.missingPurpose')}
                    primaryAction={<Button onClick={() => navigate(`/projects/${numericProjectId}`)}>{t('surfaces.releaseDetail.backToProject')}</Button>}
                />
            </PageLayout>
        );
    }

    const releaseProjectId = release.project_id || numericProjectId;

    return (
        <PageLayout>
            <Breadcrumbs items={[
                { label: t('breadcrumbs.projects'), path: '/projects' },
                { label: project?.name ?? t('surfaces.releaseDetail.projectFallback'), path: `/projects/${releaseProjectId}` },
                { label: release.name },
            ]} />

            <PageHeader
                title={release.name}
                purpose={t('surfaces.releaseDetail.purpose')}
                meta={(
                    <>
                        {/* The canonical status pill for the tone; cobalt is not a record status. */}
                        <span className={`pill ${wcPillClass[releaseStatusTone(release.status)]}`}>
                            <span className="pdot"/>{t(releaseStatusLabelKeys[release.status])}
                        </span>
                        <span><CalendarDays className="inline h-3.5 w-3.5 mr-1"/>{formatDate(release.target_date)}</span>
                        {release.version && <span><Tag className="inline h-3.5 w-3.5 mr-1"/>{release.version}</span>}
                    </>
                )}
                primaryAction={release.status !== 'shipped' ? (
                    <Button
                        isLoading={markShippedMutation.isPending}
                        onClick={() => {
                            const unresolved = release.tasks.filter(task => {
                                const state = task.displayed_state ?? task.status;
                                return state !== 'resolved' && state !== 'closed' && !isEndedState(state);
                            });
                            requestConfirmation({
                                title: t('surfaces.releaseDetail.shipConfirmTitle', { name: release.name }),
                                description: <>
                                    {unresolved.length > 0 && <>
                                        <p>{t('surfaces.releaseDetail.shipConfirmWarning', { count: unresolved.length })}</p>
                                        <details className="mt-2">
                                            <summary className="cursor-pointer">{t('surfaces.releaseDetail.viewUnresolvedTasks')}</summary>
                                            <ul className="mt-2 max-h-40 list-disc overflow-y-auto pl-5">
                                                {unresolved.map(task => <li key={task.id}>{task.title} ({t('surfaces.releaseDetail.taskNumber', { id: task.id })})</li>)}
                                            </ul>
                                        </details>
                                    </>}
                                    <p className={unresolved.length > 0 ? 'mt-2' : undefined}>{t('surfaces.releaseDetail.shipConfirmBody')}</p>
                                </>,
                                confirmLabel: t('surfaces.releaseDetail.markShipped'),
                                cancelLabel: t('actions.cancel'),
                                closeLabel: t('actions.close'),
                                tone: unresolved.length > 0 ? 'warning' : 'neutral',
                                onConfirm: () => markShippedMutation.mutateAsync(),
                            });
                        }}
                    >
                        <CheckCircle2 aria-hidden="true" className="h-4 w-4"/> {t('surfaces.releaseDetail.markShipped')}
                    </Button>
                ) : undefined}
                secondaryActions={(
                    <Button variant="secondary" onClick={() => setIsEditing(true)}>
                        <Edit aria-hidden="true" className="h-4 w-4"/> {t('surfaces.releaseDetail.edit')}
                    </Button>
                )}
            />
            <WorkMetricsLine metrics={release} scope={numericReleaseId > 0 ? { release_id: numericReleaseId } : null} />
            {/* Release facts are metadata, not metrics: the status pill above and the metadata card below carry them, not KPI tiles. */}

            {shipError && (
                <div className="flex items-start justify-between gap-3 rounded-md bg-feedback-danger-muted p-3 text-sm text-feedback-danger-foreground">
                    <span>{shipError}</span>
                    <Button variant="ghost" size="sm" onClick={() => setShipError(null)}>
                        {t('surfaces.releaseDetail.dismiss')}
                    </Button>
                </div>
            )}

            <div className="wc-content-rail">
                <div className="wc-panel-stack">
                    {release.description && <div className="card card-pad"><h2>{t('surfaces.releaseDetail.description')}</h2><p className="whitespace-pre-wrap">{release.description}</p></div>}
                    <div className="card">
                        <div className="card-head">
                            <h2>{t('surfaces.releaseDetail.linkedTasks')}</h2>
                            <span className="sub">{t('surfaces.releaseDetail.taskCount', { count: release.tasks.length })}</span>
                        </div>
                        <div className="card-pad">
                            <ReleaseTaskList tasks={release.tasks}/>
                        </div>
                    </div>
                    <div className="card">
                        <div className="card-head">
                            <h2>{t('surfaces.releaseDetail.deployments')}</h2>
                            <span className="sub">{t('surfaces.releaseDetail.deploymentCount', { count: release.deployments?.length ?? 0 })}</span>
                        </div>
                        <div className="card-pad">
                            <ReleaseDeploymentHistory deployments={release.deployments ?? []}/>
                        </div>
                    </div>
                </div>
                <aside className="sticky-rail" aria-label={t('surfaces.releaseDetail.factsLabel')}>
                    <div className="card">
                        <div className="card-head"><h2>{t('surfaces.releaseDetail.releaseMetadata')}</h2></div>
                        <div className="card-pad" style={{display:'flex', flexDirection:'column', gap:10}}>
                            <MetadataRow label={t('surfaces.releaseDetail.target')} value={<span><CalendarDays className="inline h-3.5 w-3.5 mr-1"/>{formatDate(release.target_date)}</span>}/>
                            <MetadataRow label={t('surfaces.releaseDetail.shipped')} value={<span><Clock className="inline h-3.5 w-3.5 mr-1"/>{formatDateTime(release.shipped_at)}</span>}/>
                            <MetadataRow label={t('surfaces.releaseDetail.version')} value={release.version || '—'}/>
                            <MetadataRow label={t('surfaces.releaseDetail.environment')} value={release.environment || '—'}/>
                            <MetadataRow label={t('surfaces.releaseDetail.updated')} value={formatDateTime(release.updated_at)}/>
                        </div>
                    </div>
                    <div className="card card-pad">
                        <h2 style={{fontSize:12.5, fontWeight:600, margin:'0 0 8px'}}>{t('surfaces.releaseDetail.attachOrDetach')}</h2>
                        <p className="muted" style={{fontSize:12, marginBottom:12}}>
                            {t('surfaces.releaseDetail.useEditToChangeReleaseFieldsAndReplaceTheLinkedTaskSet')}
                        </p>
                        <Button  style={{width:'100%'}} onClick={() => setIsEditing(true)} variant="secondary">
                            {t('surfaces.releaseDetail.editLinkedTasks')}
                        </Button>
                    </div>
                </aside>
            </div>

            <SlideOverDrawer open={isEditing} title={t('surfaces.releaseDetail.editRelease')} closeLabel={t('actions.close')} onClose={() => setIsEditing(false)} className="max-w-3xl">
                <div className="p-5">{isEditing && (
                    <ReleaseForm
                        projectId={release.project_id}
                        initialData={release as Release}
                        onSuccess={() => setIsEditing(false)}
                        onCancel={() => setIsEditing(false)}
                    />
                )}</div>
            </SlideOverDrawer>
            {confirmationDialog}
        </PageLayout>
    );
};

export default ProjectReleaseDetailPage;
