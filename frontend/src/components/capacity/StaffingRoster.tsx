import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { ButtonLink } from '../common/ButtonLink';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { useStaffingRoster } from './useStaffingRoster';

export function StaffingRosterStatus({ roster }: { roster: ReturnType<typeof useStaffingRoster> }) {
    const { t } = useTranslation();
    return <div className="space-y-2 text-sm text-content-secondary">
        {roster.pending && <QueryLoadingState />}
        {roster.error && <QueryErrorState error={roster.error} fallback={t('operatingTeams.directoryFailed')} onRetry={() => {
            if (roster.project.isError) void roster.project.refetch();
            if (roster.directory.isError) void roster.directory.refetch();
            if (roster.teams.isError) void roster.teams.refetch();
        }} />}
        {roster.unresolved ? <p role="status">{t('operatingTeams.unresolvedStaffing')}</p>
            : roster.directory.isSuccess && <>
                <p>{roster.teamId == null ? t('operatingTeams.workspaceRoster')
                    : t('operatingTeams.staffingTeam', { name: roster.scope ?? `#${roster.teamId}` })}</p>
                {!roster.directory.data.roster_complete && <p role="status">{t('operatingTeams.incomplete', { reason: t(`operatingTeams.actorReasons.${roster.directory.data.roster_reason}`, { defaultValue: roster.directory.data.roster_reason ?? '' }) })}</p>}
                {roster.actors.length === 0 && <p>{t('operatingTeams.noStaffingActors')}</p>}
            </>}
        <ButtonLink variant="ghost" size="sm" to="/team?tab=members" target="_blank" rel="noopener">{t('operatingTeams.openDirectory')}</ButtonLink>
        {roster.directory.isSuccess && <Button type="button" variant="ghost" size="sm" onClick={() => {
            if (roster.project.isSuccess) void roster.project.refetch();
            void roster.directory.refetch();
        }}>{t('operatingTeams.refreshRoster')}</Button>}
    </div>;
}
