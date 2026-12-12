import { useId, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ChevronRight } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import type { ReviewGroup, TeamReviewRecord, TeamTransition } from '../../services/operatingTeamService';
import { projectService } from '../../services/projectService';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { InitiativeForm } from '../projects/InitiativeForm';
import { ProjectForm } from '../projects/ProjectForm';
import { SlideOverDrawer } from '../ui';
import { TeamRecordLink } from './TeamRecordLink';

const GROUPS = [
    ['unmapped_initiatives', 'unmappedInitiatives'],
    ['unmapped_projects', 'unmappedProjects'],
    ['unlinked_agents', 'unlinkedAgents'],
    ['shared_profiles', 'sharedProfiles'],
    ['unmapped_allocations', 'unmappedAllocations'],
] as const;
const PAGE_SIZE = 5;

type EditTarget = { kind: 'initiative' | 'project'; id: number };

function ReviewEditor({ target, close }: { target: EditTarget; close: () => void }) {
    const { t } = useTranslation();
    // feedback-policy: query loading,error,retry,empty - fetch the current record only when opening its editor.
    const record = useQuery({
        queryKey: ['operating-teams', 'review', target.kind, target.id],
        queryFn: async () => target.kind === 'initiative'
            ? { kind: 'initiative' as const, item: await projectService.getInitiativeById(target.id) }
            : { kind: 'project' as const, item: await projectService.getById(target.id) },
        gcTime: 0,
    });
    return <SlideOverDrawer open onClose={close} closeLabel={t('actions.close')}
        title={t(target.kind === 'initiative' ? 'surfaces.projectsPage.editInitiative' : 'surfaces.projectsPage.editProject')}>
        <div className="p-5">
            {record.isPending && <QueryLoadingState />}
            {record.isError && <QueryErrorState error={record.error} onRetry={() => void record.refetch()} />}
            {record.isSuccess && (record.data.kind === 'initiative'
                ? <InitiativeForm initialData={record.data.item} onCancel={close} onSuccess={close} />
                : <ProjectForm initialData={record.data.item} onCancel={close} onSuccess={close} />)}
        </div>
    </SlideOverDrawer>;
}

function ReviewRow({ group, row, edit }: { group: ReviewGroup; row: TeamReviewRecord; edit: (target: EditTarget) => void }) {
    const { t } = useTranslation();
    const { id } = row;
    const name = row.name.trim() || t('operatingTeams.unnamed');
    const context = [
        row.initiative_name && t('operatingTeams.parentInitiative', { name: row.initiative_name }),
        row.project_name && t('operatingTeams.parentProject', { name: row.project_name }),
        row.iteration_name && t('operatingTeams.parentIteration', { name: row.iteration_name }),
        row.role && t(`teamPage.roles.${row.role}`, { defaultValue: row.role }),
    ].filter(Boolean).join(' · ');
    const scope = group === 'unmapped_initiatives' ? 'initiative' : group === 'unmapped_projects' ? 'project' : null;
    return <li className="flex items-start justify-between gap-3 py-2.5">
        <div className="min-w-0 wrap-anywhere">
            <span className="font-medium">{name}</span>
            <span className="ml-2 text-xs text-content-tertiary">#{id}</span>
            {context && <p className="text-xs text-content-secondary">{context}</p>}
            {row.description && row.description !== name && <p className="line-clamp-2 text-sm text-content-secondary">{row.description}</p>}
        </div>
        <div className="shrink-0">
            {scope && <Button type="button" size="sm" variant="secondary" aria-haspopup="dialog"
                aria-label={t('operatingTeams.editRecord', { name, id })} onClick={() => edit({ kind: scope, id })}>
                {t('actions.edit')}
            </Button>}
            {group === 'unlinked_agents' && <TeamRecordLink target={{ tab: 'members', actorId: id }}>{t('operatingTeams.viewAgent')}</TeamRecordLink>}
            {group === 'shared_profiles' && <TeamRecordLink target={{ tab: 'members', profileId: id }}>{t('operatingTeams.viewProfile')}</TeamRecordLink>}
            {group === 'unmapped_allocations' && row.iteration_id != null && <Link className="text-action underline underline-offset-2"
                to={`/plan?step=team&iteration=${row.iteration_id}${row.project_id == null ? '' : '&project=' + row.project_id}`}>
                {t('operatingTeams.viewCapacity')}
            </Link>}
        </div>
    </li>;
}

function ReviewSection({ group, heading, entries, expanded, edit }: {
    group: ReviewGroup; heading: string; entries: TeamReviewRecord[]; expanded: boolean; edit: (target: EditTarget) => void;
}) {
    const { t } = useTranslation();
    const [page, setPage] = useState(0);
    const last = Math.ceil(entries.length / PAGE_SIZE) - 1;
    const current = Math.min(page, last);
    const start = current * PAGE_SIZE;
    return <details className="group border-t border-border" open={expanded}>
        <summary className="flex cursor-pointer list-none items-center gap-2 px-4 py-3 font-medium">
            <ChevronRight className="h-4 w-4 shrink-0 group-open:rotate-90" aria-hidden="true" />
            {heading}
            <span className="ml-auto rounded-full bg-surface-muted px-2 py-0.5 text-xs tabular-nums">{entries.length}</span>
        </summary>
        <ul className="mx-4 divide-y divide-border-subtle sm:ml-10" aria-label={heading}>
            {entries.slice(start, start + PAGE_SIZE).map(row => <ReviewRow key={row.id} group={group} row={row} edit={edit} />)}
        </ul>
        {last > 0 && <nav aria-label={heading} className="flex flex-wrap items-center justify-end gap-2 px-4 pb-3">
            <span role="status" className="mr-auto tabular-nums text-content-secondary">
                {t('operatingTeams.range', { start: start + 1, end: Math.min(start + PAGE_SIZE, entries.length), total: entries.length })}
            </span>
            <Button type="button" variant="secondary" size="sm" disabled={current === 0} onClick={() => setPage(current - 1)}>{t('operatingTeams.previous')}</Button>
            <Button type="button" variant="secondary" size="sm" disabled={current === last} onClick={() => setPage(current + 1)}>{t('operatingTeams.next')}</Button>
        </nav>}
    </details>;
}

export function TeamReview({ report }: { report: TeamTransition }) {
    const { t } = useTranslation();
    const title = useId();
    const [search, setSearch] = useState('');
    const [target, setTarget] = useState<EditTarget | null>(null);
    const term = search.trim().toLocaleLowerCase();
    const groups = GROUPS.filter(([key]) => report[key].length > 0);
    if (!groups.length) return null;
    const matches = groups.map(([key, label]) => {
        const byId = new Map(report.records?.[key]?.map(row => [row.id, row]));
        const entries: TeamReviewRecord[] = report[key].map(id => byId.get(id) ?? { id, name: '' });
        return { key, label, entries: entries.filter(row => !term || [
            row.name, row.description, row.initiative_name, row.project_name, row.iteration_name, '#' + row.id,
        ].some(value => value?.toLocaleLowerCase().includes(term))) };
    }).filter(group => group.entries.length > 0);
    return <section aria-labelledby={title} className="rounded-md border border-border text-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3">
            <h3 id={title} className="font-semibold">{t('operatingTeams.transitionTitle')}</h3>
            <div className="w-full sm:max-w-xs">
                <Input type="search" aria-label={t('operatingTeams.searchRecords')} placeholder={t('operatingTeams.searchRecords')}
                    value={search} onChange={event => setSearch(event.target.value)} />
            </div>
        </div>
        {matches.map(({ key, label, entries }, index) => <ReviewSection key={key + term} group={key}
            heading={t(`operatingTeams.${label}`)} entries={entries} expanded={Boolean(term) || index === 0} edit={setTarget} />)}
        {!matches.length && <p role="status" className="px-4 pb-3 text-content-secondary">{t('operatingTeams.noRecords')}</p>}
        {report.truncated && <p className="px-4 pb-3 text-content-secondary">{t('operatingTeams.truncated')}</p>}
        {target && <ReviewEditor target={target} close={() => setTarget(null)} />}
    </section>;
}
