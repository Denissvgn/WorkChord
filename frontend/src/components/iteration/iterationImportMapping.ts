import { actorRefKey, type DirectoryActor } from '../../services/operatingTeamService';

type JsonObject = Record<string, unknown>;
export type ImportMember = JsonObject & { name?: unknown; profile_id?: unknown; agent_id?: unknown };
export interface IterationImportSource {
    data: JsonObject;
    members: ImportMember[];
    projectId?: number;
}

const object = (value: unknown): value is JsonObject => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const positiveId = (value: unknown): value is number => typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
const MAX_JSON_IMPORT_BYTES = 2 * 1024 * 1024;

export async function readIterationImport(file: File): Promise<IterationImportSource> {
    if (file.size > MAX_JSON_IMPORT_BYTES) throw new Error('The import exceeds 2 MiB.');
    const data: unknown = JSON.parse(await file.text());
    if (!object(data)) throw new Error('The import must contain a JSON object.');
    const members = data.team_members ?? [];
    if (!Array.isArray(members) || members.length > 500 || !members.every(object)) {
        throw new Error('Import up to 500 capacity row objects.');
    }
    const project = object(data.iteration) ? data.iteration.project_id : undefined;
    return { data, members, projectId: positiveId(project) ? project : undefined };
}

export function exactImportActor(row: ImportMember, actors: DirectoryActor[]) {
    if (!positiveId(row.profile_id)) return '';
    const candidates = actors.filter(actor => actor.profile_id === row.profile_id
        && (row.agent_id == null || (actor.kind === 'agent' && actor.id === row.agent_id)));
    return candidates.length === 1 ? actorRefKey(candidates[0]) : '';
}

export function mapIterationImport(source: IterationImportSource, actors: DirectoryActor[]) {
    const sourceProfiles = new Map<number, number>();
    const sourceNames = new Map<string, number>();
    const add = <T>(map: Map<T, number>, key: T, index: number) => map.set(key, map.has(key) ? -1 : index);
    const members = source.members.map((row, index) => {
        if (positiveId(row.profile_id)) add(sourceProfiles, row.profile_id, index);
        if (typeof row.name === 'string') add(sourceNames, row.name, index);
        const actor = actors[index];
        return { ...row, profile_id: actor.profile_id, agent_id: actor.kind === 'agent' ? actor.id : null };
    });
    const data = structuredClone(source.data);
    if (data.team_members !== undefined) data.team_members = members;
    const pending = Array.isArray(data.tasks) ? [...data.tasks] : [];
    while (pending.length > 0) {
        const task: unknown = pending.pop();
        if (!object(task)) continue;
        if (Array.isArray(task.children)) {
            for (const child of task.children) pending.push(child);
        }
        const profile = task.assignee_profile_id;
        const name = task.assignee_name;
        if (profile == null && !name) continue;
        const index = positiveId(profile) ? sourceProfiles.get(profile)
            : profile == null && typeof name === 'string' ? sourceNames.get(name) : undefined;
        if (index == null || index < 0) return null;
        task.assignee_profile_id = actors[index].profile_id;
    }
    return data;
}
