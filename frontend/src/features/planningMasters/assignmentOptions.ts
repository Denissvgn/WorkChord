import { labelService } from '../../services/labelService';
import { taskService } from '../../services/taskService';
import { teamService } from '../../services/teamService';
import type { Task } from '../../types/task';
import type { TeamMember } from '../../types/team';

export const assignmentOptions = (iterationId: number, unassigned: Task[], members: TeamMember[]) => ({
    queryKey: ['plan-assignment', iterationId, unassigned.map(task => [task.id, task.version]), members.map(member => member.id)],
    queryFn: async () => {
        const [labels, recommendations, workloads] = await Promise.all([
            labelService.getLabels({ group_key: 'capability', include_inactive: true }),
            Promise.all(unassigned.map(async task => ({ id: task.id, rows: await taskService.getAssigneeRecommendations(task.id) }))),
            Promise.all(members.map(member => teamService.getWorkload(member.id))),
        ]);
        return { labels, recommendations, workloads };
    },
});
