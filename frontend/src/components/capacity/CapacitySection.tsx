import { useMemo, useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { OverflowMenu } from '../ui/OverflowMenu';
import { VacationCsvImport } from '../team/VacationCsvImport';
import { ImportTeamModal } from '../team/ImportTeamModal';
import { teamService } from '../../services/teamService';
import { projectService } from '../../services/projectService';
import { operatingTeamService } from '../../services/operatingTeamService';
import type { Iteration, UndispatchableAgentRow } from '../../types/iteration';
import type { TeamMember } from '../../types/team';
import { getApiErrorMessage } from '../../utils/apiError';
import { TeamList } from './TeamList';
import { TeamForm } from './TeamForm';
import { PlanQuickAddCapacity } from './PlanQuickAddCapacity';
import { addCapacityRows, refreshCapacity } from './capacityMutations';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { TeamConnect } from '../team/TeamConnect';
import { UndispatchableAgentRows } from './UndispatchableAgentRows';
import { QuotaReviewPanel } from './QuotaReviewPanel';
import type { QuotaReview } from '../../types/iteration';
import type { Task } from '../../types/task';
import { QuotaUtilizationPanel } from './QuotaUtilizationPanel';
import { quotaByMember } from './quotaPlanning';
import type { QuotaUtilization, SupplierQuotaIssue } from '../../types/quota';

const CONNECT_PARAM = 'connect';

class CapacityCopyBlocked extends Error {}

export const CapacitySection = ({ iteration, iterations, members, primary, undispatchable = [], quota = [], quotaIssues = [], quotaReceivedAt = 0, quotaReview, reviewTasks = [], canManage = true }: {
    iteration: Iteration; iterations: Iteration[]; members: TeamMember[]; primary: boolean;
    /** Agent rows with open work that no agent can be dispatched for, from planning readiness. */
    undispatchable?: UndispatchableAgentRow[];
    /** Agent rows that plan by supplier quota, and the quota findings, from planning readiness. */
    quota?: QuotaUtilization[];
    quotaIssues?: SupplierQuotaIssue[];
    /** When planning readiness, which holds them, answered. */
    quotaReceivedAt?: number;
    quotaReview?: QuotaReview | null;
    reviewTasks?: Task[];
    /** Whether the reader may manage the iteration (set its model targets); readers see the targets only. */
    canManage?: boolean;
}) => {
    const { t } = useTranslation();
    const client = useQueryClient();
    const readOnly = useReadOnly();
    // A read-only session sees the model targets as a reader does, without the edit buttons.
    const mayEditTargets = canManage && !readOnly.readOnly;
    const [editing, setEditing] = useState<TeamMember | null>(null);
    const [editingTarget, setEditingTarget] = useState<string | null>(null);
    const quotaRows = useMemo(() => quotaByMember(quota), [quota]);
    const [formState, setFormState] = useState({ dirty: false, pending: false });
    const [importing, setImporting] = useState(false);
    const [importingVacations, setImportingVacations] = useState(false);
    // The open drawer lives in the address: unlocking editing inside it remounts the page, and the drawer stays open.
    const [searchParams, setSearchParams] = useSearchParams();
    const connecting = searchParams.get(CONNECT_PARAM) === '1';
    const setConnecting = (open: boolean) => setSearchParams(previous => {
        const next = new URLSearchParams(previous);
        if (open) { next.set(CONNECT_PARAM, '1'); next.set('step', 'team'); } else next.delete(CONNECT_PARAM);
        return next;
    }, { replace: true });
    // Refresh staffing after a runtime setup change.
    const closeConnect = () => {
        setConnecting(false);
        void client.invalidateQueries({ queryKey: ['teamMemberProfiles'] });
        void client.invalidateQueries({ queryKey: ['actor-directory'] });
        void refreshCapacity(client);
    };
    const previous = iterations.filter(candidate => candidate.id !== iteration.id
        && (candidate.project_id ?? null) === (iteration.project_id ?? null)
        && candidate.end_date < iteration.start_date)
        .sort((left, right) => right.end_date.localeCompare(left.end_date) || right.id - left.id)[0];
    // feedback-policy: mutation pending,inline
    const copy = useMutation({
        mutationFn: async () => {
            const projectId = iteration.project_id;
            const project = projectId == null ? null : await projectService.getById(projectId);
            const [rows, directory] = await Promise.all([
                teamService.getByIteration(previous!.id), operatingTeamService.roster(project?.effective_team_id ?? undefined),
            ]);
            const eligible = new Set(directory.items.filter(actor => actor.available).map(actor => actor.profile_id));
            const unmapped = rows.find(row => row.profile_id == null || !eligible.has(row.profile_id));
            if (projectId != null && directory.required && project?.effective_team_id == null) {
                throw new CapacityCopyBlocked(t('operatingTeams.unresolvedStaffing'));
            }
            if (unmapped) throw new CapacityCopyBlocked(t('operatingTeams.copyNeedsMapping', { name: unmapped.name }));
            await addCapacityRows(iteration.id, rows.map(row => ({
                name: row.name, position: row.position, email: row.email, profile_id: row.profile_id,
                availability_percent: row.availability_percent,
                professionalism_coefficient: row.professionalism_coefficient,
                operational_utilization: row.operational_utilization,
            })));
        },
        onSettled: () => refreshCapacity(client),
    });
    // The profile this session works as can add itself in one step, as a person with full availability.
    const identity = useIdentity()?.identity;
    const me = identity?.profile ?? null;
    const meOnIteration = me !== null && members.some(member => member.profile_id === me.id);
    // The shortcut uses the same server-side eligibility checks as other capacity writes.

    // feedback-policy: mutation pending,inline
    const addMe = useMutation({
        mutationFn: (profile: { id: number; display_name: string }) => addCapacityRows(iteration.id, [{
            name: profile.display_name,
            position: t('plan.quickCapacity.personRole'),
            profile_id: profile.id,
            availability_percent: 100,
            professionalism_coefficient: 1,
            operational_utilization: 20,
        }]),
        onSettled: () => refreshCapacity(client),
    });
    return <div className="space-y-4">
        <div className="flex flex-wrap items-center gap-2">
            <PlanQuickAddCapacity iteration={iteration} members={members} primary={primary} disabledReason={readOnly.reason} />
            {me && !meOnIteration && <DisabledControl reason={readOnly.reason} disabled={addMe.isPending}>
                {props => <Button {...props} variant="secondary" onClick={() => addMe.mutate(me)} isLoading={addMe.isPending}>{t('identity.addMe')}</Button>}
            </DisabledControl>}
            <DisabledControl reason={readOnly.reason}>
                {props => <Button {...props} variant="secondary" onClick={() => setConnecting(true)}>{t('teamPage.connectAgent')}</Button>}
            </DisabledControl>
            {previous && <DisabledControl reason={readOnly.reason} disabled={copy.isPending}>
                {props => <Button {...props} variant="secondary" onClick={() => copy.mutate()} isLoading={copy.isPending}>{t('capacity.copyPrevious')}</Button>}
            </DisabledControl>}
            <OverflowMenu className="ml-auto" label={t('capacity.sectionActions')} alwaysMenu items={[
                { label: t('teamPage.importCapacity'), onSelect: () => setImporting(true), disabledReason: readOnly.reason },
                { label: t('teamVacations.importCsv'), onSelect: () => setImportingVacations(true), disabledReason: readOnly.reason },
            ]} />
        </div>
        {addMe.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(addMe.error, t('plan.quickCapacity.addFailed'))}</p>}
        {copy.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{copy.error instanceof CapacityCopyBlocked ? copy.error.message : getApiErrorMessage(copy.error, t('capacity.copyFailed'))}</p>}
        {copy.isSuccess && <p role="status" className="text-sm text-content-secondary">{t('capacity.copied')}</p>}
        <UndispatchableAgentRows rows={undispatchable} />
        <QuotaUtilizationPanel quota={quota} issues={quotaIssues} receivedAt={quotaReceivedAt} onEditTarget={mayEditTargets ? setEditingTarget : undefined} />
        {quotaReview && <QuotaReviewPanel key={`${quotaReview.digest}-${quotaReview.allowed_task_id}`}
            review={quotaReview} tasks={reviewTasks.filter(task => task.assignee && quotaRows.has(task.assignee.id))}
            iterationId={iteration.id}
            canDecide={mayEditTargets && Boolean(identity?.admin) && !identity?.agent_admin_session} />}
        {importingVacations && <VacationCsvImport iterationId={iteration.id} onSuccess={() => { setImportingVacations(false); void refreshCapacity(client); }} />}
        <TeamList iterationId={iteration.id} onEdit={setEditing} layout="table" readOnlyReason={readOnly.reason}
            quota={quotaRows} editingTarget={editingTarget} onEditTarget={mayEditTargets ? setEditingTarget : undefined} />
        {editing && <SlideOverDrawer open title={t('teamPage.editCapacity')} subtitle={editing.name} closeDisabled={formState.pending} onClose={() => setEditing(null)}>
            <div className="p-5"><TeamForm iterationId={iteration.id} projectId={iteration.project_id} initialData={editing} onStateChange={setFormState}
                onCancel={() => setEditing(null)} onSuccess={() => { setEditing(null); void refreshCapacity(client); }} /></div>
        </SlideOverDrawer>}
        {/* A link (?connect=1) does not open the drawer in a read-only session; Plan says why under its header. */}
        {connecting && !readOnly.readOnly && <SlideOverDrawer open title={t('teamPage.connectAgent')} onClose={closeConnect}>
            <div className="p-5"><TeamConnect showTitle={false} origin={{ project: iteration.project?.name, iteration: iteration.name }}
                location={{ teamKey: searchParams.get('connectTeam'), actorKey: searchParams.get('connectActor'), creating: searchParams.has('connectCreate') }}
                onNavigate={({ teamKey, actorKey, creating }, options) => {
                    const next = new URLSearchParams(searchParams);
                    for (const [param, value] of Object.entries({ connectTeam: teamKey, connectActor: actorKey, connectCreate: creating ? '1' : null })) {
                        if (value) next.set(param, value);
                        else next.delete(param);
                    }
                    setSearchParams(next, { replace: options?.replace });
                }} /></div>
        </SlideOverDrawer>}
        {importing && <ImportTeamModal key={iteration.id} iterationId={iteration.id} projectId={iteration.project_id} onClose={() => setImporting(false)} onSuccess={() => { setImporting(false); void refreshCapacity(client); }} />}
    </div>;
};
