import type { QueryClient } from '@tanstack/react-query';
import api from './api';

export interface ActorRef {
    kind: 'person' | 'agent';
    id: number;
}

export interface DirectoryActor extends ActorRef {
    profile_id: number | null;
    display_name: string;
    role: string;
    capabilities: string[];
    available: boolean;
    reason: string | null;
}

export interface ActorDirectory {
    items: DirectoryActor[];
    next_offset: number | null;
    roster_complete: boolean;
    roster_reason: string | null;
    required: boolean;
}

export interface OperatingTeam {
    id: number;
    name: string;
    version: number;
    archived: boolean;
    members: ActorRef[];
    roster_complete: boolean;
}

export interface TeamReviewRecord {
    id: number;
    name: string;
    description?: string | null;
    initiative_name?: string | null;
    project_id?: number | null;
    project_name?: string | null;
    iteration_id?: number | null;
    iteration_name?: string | null;
    role?: string | null;
}

export type ReviewGroup = 'unmapped_initiatives' | 'unmapped_projects' | 'unlinked_agents' | 'shared_profiles' | 'unmapped_allocations';

export interface TeamTransition extends Record<ReviewGroup, number[]> {
    required: boolean;
    truncated: boolean;
    records?: Partial<Record<ReviewGroup, TeamReviewRecord[]>>;
}

export const actorRefKey = ({ kind, id }: ActorRef) => `${kind}:${id}`;
export const operatingTeamKey = ['operating-teams'];
export const actorDirectoryKey = ['actor-directory'];

export const operatingTeamService = {
    list: async () => (await api.get<OperatingTeam[]>('/operating-teams')).data,
    directory: async (params: { offset?: number; limit?: number; q?: string; team_id?: number } = {}, signal?: AbortSignal) =>
        (await api.get<ActorDirectory>('/actor-directory', { params, signal })).data,
    roster: async (teamId?: number, signal?: AbortSignal) => {
        const first = await operatingTeamService.directory({ team_id: teamId }, signal);
        const items = [...first.items];
        let offset = first.next_offset;
        let complete = first.roster_complete;
        while (offset !== null) {
            const page = await operatingTeamService.directory({ offset, team_id: teamId }, signal);
            if (page.next_offset !== null && page.next_offset <= offset) throw new Error('Invalid actor directory cursor');
            items.push(...page.items);
            complete &&= page.roster_complete;
            offset = page.next_offset;
        }
        return { ...first, items, roster_complete: complete, next_offset: null };
    },
    create: async (data: { name: string; members: ActorRef[] }) =>
        (await api.post<OperatingTeam>('/operating-teams', data)).data,
    change: async (id: number, data: { expected_version: number; name?: string; members?: ActorRef[]; archived?: boolean }) =>
        (await api.patch<OperatingTeam>(`/operating-teams/${id}`, data)).data,
    transition: async () => (await api.get<TeamTransition>('/operating-teams/transition')).data,
};

export const refreshTeamScope = async (client: QueryClient) => {
    await Promise.all([
        operatingTeamKey, actorDirectoryKey, ['project'], ['projects'], ['initiatives'], ['projectSummary'],
        ['projectTasks'], ['team'], ['planning-navigation-summary'], ['assigneeRecommendations'], ['taskOwnerOptions'],
        ['tasks', 'needs-model'], ['tasks', 'model-choice'],
    ].map(queryKey => client.invalidateQueries({ queryKey })));
};
