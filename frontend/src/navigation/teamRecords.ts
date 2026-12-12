export type TeamRecord =
    | { tab: 'members'; profileId: number }
    | { tab: 'members'; actorId: number }
    | { tab: 'models'; bindingId: number }
    | { tab: 'models'; catalogKey: string }
    | { tab: 'models'; modelTask: number }
    | { tab: 'cards'; cardKey: string }
    | { tab: 'quotas'; accountId?: number; actorId?: number }
    | { tab: 'connect'; profileId?: number; team?: string; actor?: string; createTeam?: 1 }
    | { tab: 'teams'; team?: string };

const recordKeys = ['actor', 'actorId', 'profileId', 'bindingId', 'catalogKey', 'modelTask', 'cardKey', 'accountId', 'add', 'createTeam'];

export function teamCollection(search: URLSearchParams, tab: TeamRecord['tab']) {
    const next = new URLSearchParams(search);
    for (const key of recordKeys) next.delete(key);
    if (tab !== 'connect' && tab !== 'teams') next.delete('team');
    if (tab === 'members') next.delete('tab');
    else next.set('tab', tab);
    return next;
}

export function teamRecordHref(target: TeamRecord, search = '', taskId?: number) {
    const origin = new URLSearchParams(search);
    const params = new URLSearchParams();
    for (const key of ['project', 'iteration', 'fromPlanStep', 'fromTask']) {
        const value = origin.get(key);
        if (value) params.set(key, value);
    }
    if (taskId) params.set('fromTask', String(taskId));
    for (const [key, value] of Object.entries(target)) {
        if (value !== undefined && !(key === 'tab' && value === 'members')) params.set(key, String(value));
    }
    return '/team?' + params.toString();
}

// A present but malformed ID must miss the lookup, including zero and unsafe integers.
export function recordId(params: URLSearchParams, key: string) {
    const value = params.get(key);
    if (value === null) return undefined;
    return /^[1-9]\d*$/.test(value) && Number.isSafeInteger(Number(value)) ? Number(value) : -1;
}

export function taskReturnHref(params: URLSearchParams) {
    const id = recordId(params, 'fromTask');
    if (!id || id < 1) return null;
    const target = new URLSearchParams({ task: String(id) });
    for (const key of ['project', 'iteration']) {
        const value = params.get(key);
        if (value) target.set(key, value);
    }
    return '/tasks?' + target.toString();
}
