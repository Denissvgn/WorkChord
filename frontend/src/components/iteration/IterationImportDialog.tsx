import { useId, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { iterationService } from '../../services/iterationService';
import { actorRefKey, type DirectoryActor } from '../../services/operatingTeamService';
import { StaffingRosterStatus } from '../capacity/StaffingRoster';
import { useStaffingRoster } from '../capacity/useStaffingRoster';
import { exactImportActor, mapIterationImport, readIterationImport } from './iterationImportMapping';
import { Select } from '../common/Select';
import { exportService } from '../../services/exportService';
import type { ObservedRevisions } from '../../services/planningInputService';
import { useActiveMount } from '../tasks/useDraftDismissal';
import { Modal } from '../common/Modal';
import { Button } from '../common/Button';
import { DisabledReason } from '../common/DisabledReason';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { getApiErrorMessage } from '../../utils/apiError';

export const IterationImportDialog = ({ file, iterationId, onClose }: { file: File; iterationId?: number; onClose: () => void }) => {
    const { t } = useTranslation();
    const opening = useId();
    const active = useActiveMount();
    const queryClient = useQueryClient();
    const [mapping, setMapping] = useState<{ scope: string; selected: Record<number, string> }>();
    // feedback-policy: query loading,error,retry,empty
    const source = useQuery({ queryKey: ['iterationImportFile', opening], queryFn: () => readIterationImport(file), retry: false });
    // feedback-policy: query loading,error,retry,empty
    const iteration = useQuery({ queryKey: ['iteration', iterationId], queryFn: () => iterationService.getById(iterationId!), enabled: iterationId !== undefined });
    const projectId = iterationId !== undefined ? iteration.data?.project_id : source.data?.projectId;
    const rows = source.data?.members ?? [];
    const needsRoster = source.isSuccess && rows.length > 0 && (iterationId === undefined || iteration.isSuccess);
    const roster = useStaffingRoster(projectId, needsRoster);
    const scope = `${projectId}:${roster.project.data?.team_revision}`;
    const selected = mapping?.scope === scope ? mapping.selected : {};
    const keys = rows.map((row, index) => selected[index] ?? exactImportActor(row, roster.actors));
    const mappingKey = keys.join(',');
    const prepared = useMemo(() => {
        if (!source.data) return null;
        if (rows.length === 0) return { payload: file, error: null };
        if (!roster.ready) return null;
        const resolved = mappingKey.split(',').map(key => roster.actors.find(actor => actorRefKey(actor) === key));
        if (resolved.some(actor => actor?.profile_id == null)) return null;
        const actors = resolved as DirectoryActor[];
        if (new Set(actors.map(actor => actor.profile_id)).size !== actors.length) return { payload: null, error: 'duplicateAllocation' };
        const data = mapIterationImport(source.data, actors);
        if (!data) return { payload: null, error: 'unmappedImportAssignee' };
        return { payload: new File([JSON.stringify(data)], file.name, { type: 'application/json' }), error: null };
    }, [file, mappingKey, roster.actors, roster.ready, rows.length, source.data]);
    // feedback-policy: query loading,error,retry,empty
    const preview = useQuery({ queryKey: ['iterationImportPreview', opening, iterationId, scope, mappingKey],
        queryFn: ({ signal }) => exportService.previewImport(prepared!.payload!, iterationId, signal),
        enabled: Boolean(prepared?.payload), staleTime: Infinity, gcTime: 0, refetchOnWindowFocus: false, retry: false });
    // feedback-policy: mutation pending,inline
    const write = useMutation({ mutationFn: ({ payload, revisions }: { payload: File; revisions: ObservedRevisions }) => iterationId
        ? exportService.importIntoIteration(iterationId, payload, revisions) : exportService.importIteration(payload, revisions),
        onSuccess: () => { if (!active()) return;
            for (const root of ['iterations', 'tasks', 'team', 'gantt']) void queryClient.invalidateQueries({ queryKey: [root] });
            onClose();
        }, onError: () => undefined });
    return <Modal open title={t('planningInput.preview')} description={file.name} closeLabel={t('actions.close')}
        closeDisabled={write.isPending} onClose={onClose} footer={<div className="flex flex-wrap items-center justify-end gap-2">
            <DisabledReason className="mr-auto" reason={preview.data && !preview.data.complete && !preview.isFetching && t('disabledReasons.previewIncomplete')} />
            <Button type="button" variant="ghost" disabled={write.isPending} onClick={onClose}>{t('actions.cancel')}</Button>
            <Button type="button" variant="secondary" disabled={!prepared?.payload || write.isPending || preview.isFetching}
                onClick={() => void preview.refetch()}>{t('planningInput.reviewAgain')}</Button>
            <Button type="button" disabled={!prepared?.payload || !preview.data?.complete || preview.isError || preview.isFetching} isLoading={write.isPending}
                onClick={() => { if (preview.data && prepared?.payload) write.mutate({ payload: prepared.payload, revisions: preview.data.expected_revisions }); }}>{t('actions.import')}</Button>
        </div>}>
        {(source.isPending || (iterationId != null && iteration.isPending) || preview.isFetching) && <QueryLoadingState />}
        {source.isError && <QueryErrorState error={source.error} fallback={t('operatingTeams.invalidJsonImport')} onRetry={() => void source.refetch()} />}
        {iteration.isError && <QueryErrorState error={iteration.error} onRetry={() => void iteration.refetch()} />}
        {needsRoster && <div className="space-y-2 pb-3">
            <h3 className="text-sm font-semibold">{t('operatingTeams.mapRows')}</h3>
            <StaffingRosterStatus roster={roster} />
            {rows.map((row, index) => <Select key={index} label={t('operatingTeams.importRow', { number: index + 1, line: typeof row.name === 'string' ? row.name : '' })}
                value={keys[index]} disabled={!roster.ready || write.isPending} onChange={event => {
                    setMapping({ scope, selected: { ...selected, [index]: event.target.value } });
                }}>
                <option value="">{t('operatingTeams.chooseActor')}</option>
                {roster.actors.map(actor => <option key={actorRefKey(actor)} value={actorRefKey(actor)}>
                    {t('operatingTeams.actorLabel', { name: actor.display_name, kind: t(`capacity.${actor.kind}`), id: actor.id })}
                </option>)}
            </Select>)}
        </div>}
        {prepared?.error && <p role="alert" className="text-sm text-feedback-danger-foreground">{t(`operatingTeams.${prepared.error}`)}</p>}
        {preview.isError && <QueryErrorState error={preview.error} onRetry={() => void preview.refetch()} />}
        {write.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(write.error, t('iterations.importFailed'))}</p>}
        {preview.data && <p className="text-sm text-content-secondary">{t('planningInput.previewReady')}</p>}
    </Modal>;
};
