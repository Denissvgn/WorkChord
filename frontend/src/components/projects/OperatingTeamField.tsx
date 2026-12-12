import { useTranslation } from 'react-i18next';
import { ButtonLink } from '../common/ButtonLink';
import { Select } from '../common/Select';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { useOperatingTeamChoices } from './useOperatingTeamChoices';

export function OperatingTeamField({ state, value, onChange, allowInherit = false, inheritedTeamId, requireSelection = state.policy.data?.required }: {
    state: ReturnType<typeof useOperatingTeamChoices>;
    value: number | null;
    onChange: (value: number | null) => void;
    allowInherit?: boolean;
    inheritedTeamId?: number | null;
    requireSelection?: boolean;
}) {
    const { t } = useTranslation();
    const inherited = state.teams.data?.find(team => team.id === inheritedTeamId);
    return <div className="space-y-2">
        {state.pending && <QueryLoadingState />}
        {state.error && <QueryErrorState error={state.error} fallback={t('operatingTeams.loadFailed')} onRetry={() => {
            if (state.teams.isError) void state.teams.refetch();
            if (state.policy.isError) void state.policy.refetch();
        }} />}
        <Select label={t('operatingTeams.workTeam')} value={value ?? ''} disabled={state.pending || Boolean(state.error)}
            required={!allowInherit && requireSelection} onChange={event => onChange(event.target.value ? Number(event.target.value) : null)}>
            <option value="">{allowInherit
                ? t('operatingTeams.inheritNamed', { name: inherited?.name ?? t('operatingTeams.teamId', { id: inheritedTeamId }) })
                : t('operatingTeams.chooseTeam')}</option>
            {value != null && !state.choices.some(team => team.id === value) && <option value={value}>{t('operatingTeams.teamId', { id: value })}</option>}
            {state.choices.map(team => <option key={team.id} value={team.id}>{team.name} · #{team.id}</option>)}
        </Select>
        {!state.pending && !state.error && state.choices.length === 0 && <div className="space-y-1">
            <p className="text-sm text-content-secondary">{t('operatingTeams.emptyChoices')}</p>
            <ButtonLink variant="secondary" size="sm" to="/team?tab=teams" target="_blank" rel="noopener">{t('operatingTeams.openTeams')}</ButtonLink>
        </div>}
    </div>;
}
