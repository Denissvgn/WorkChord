import { describe, expect, it } from 'vitest';
import type { DirectoryActor } from '../../services/operatingTeamService';
import { exactImportActor, mapIterationImport } from './iterationImportMapping';

const person = (id: number): DirectoryActor => ({
    id, kind: 'person', profile_id: id, display_name: 'Sam', role: 'person', capabilities: [], available: true, reason: null,
});
const agent = { ...person(4), kind: 'agent', id: 8, role: 'worker' } satisfies DirectoryActor;

describe('iteration import staffing reconciliation', () => {
    it('never preselects an ambiguous agent on a shared profile', () => {
        expect(exactImportActor({ profile_id: 4 }, [person(4), agent])).toBe('');
        expect(exactImportActor({ profile_id: 4, agent_id: 8 }, [person(4), agent])).toBe('agent:8');
        expect(exactImportActor({ name: 'Sam' }, [person(4)])).toBe('');
    });

    it('rebinds nested task assignments by the original profile ID, preserving homonyms', () => {
        const members = [{ name: 'Sam', profile_id: 11 }, { name: 'Sam', profile_id: 22 }];
        const data = { team_members: members, tasks: [{ children: [{ assignee_name: 'Sam', assignee_profile_id: 22 }] }] };
        expect(mapIterationImport({ members, data }, [person(3), agent])).toEqual({
            team_members: [{ name: 'Sam', profile_id: 3, agent_id: null }, { name: 'Sam', profile_id: 4, agent_id: 8 }],
            tasks: [{ children: [{ assignee_name: 'Sam', assignee_profile_id: 4 }] }],
        });
        expect(data.tasks[0].children[0].assignee_profile_id).toBe(22);
        expect(mapIterationImport({ members, data: { ...data, tasks: [{ assignee_name: 'Sam' }] } }, [person(3), agent])).toBeNull();
    });
});
