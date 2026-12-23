import { useQueries } from '@tanstack/react-query';
import { teamLabel, teamStatusOptions, useTeamTargets } from '../../features/agentTeamSetup/teamQueries';
import { indexTeamStatuses } from './directoryModel';

/** The directory reads status only. The member drawer loads the setup manifest on demand. */
export function useDirectoryTeams(enabled: boolean, canList: boolean, interval: number) {
    const targets = useTeamTargets(enabled && canList, interval);
    const teams = canList && targets.isSuccess ? targets.data : [];
    // A status-only reader can see the default team. Never substitute it for a failed team list.
    const keys = !enabled ? [] : canList ? teams.map(team => team.topology_key) : [undefined];
    // feedback-policy: query loading,error,retry,empty - isolate failures per team, use last contact where status is unavailable.
    const reads = useQueries({
        queries: keys.map(key => teamStatusOptions(key, interval)),
    });
    const results = reads.map((read, i) => {
        const team = teams[i];
        if (!read.isSuccess || (team && team.topology_key !== read.data.topology_key)) return {};
        return { status: read.data, label: team && teamLabel(team, teams) };
    });
    const index = indexTeamStatuses(results);
    const listing = enabled && canList && targets.isPending && !targets.errorUpdateCount;
    const queries = enabled && canList ? [targets, ...reads] : reads;
    return {
        index,
        pending: listing || (reads.length === 1 && reads[0].isPending && !reads[0].errorUpdateCount),
        /** The statuses that were read, for a view that needs a member by role rather than by actor. */
        teams: results.flatMap(result => (result.status ? [result] : [])),
        errors: queries.flatMap(query => (query.isError ? [query.error] : [])),
        /** A paused read is offline: what it holds may be out of date. */
        paused: queries.some(query => query.fetchStatus === 'paused'),
        reading: enabled && (listing || reads.some(read => read.isPending && !read.errorUpdateCount)),
        refetch: () => { queries.forEach(query => { void query.refetch(); }); },
    };
}
