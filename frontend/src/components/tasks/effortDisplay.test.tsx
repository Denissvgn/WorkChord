import { afterEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { GanttTask, ScheduleDecisionExplanation } from '../../types/gantt';
import type { Project, ProjectSummary } from '../../types/project';
import type { Task } from '../../types/task';
import { GanttBarInputs } from '../gantt/GanttBarInputs';
import { ScheduleExplanationDetails } from '../gantt/ScheduleExplanationDetails';
import { ProjectSummaryTab } from '../projects/ProjectSummaryTab';
import { PipelineView } from './PipelineView';
import { TaskAssigneeDisplay } from './TaskAssigneeDisplay';
import { TaskRow } from './TaskRow';
import type { usePipelineBoard } from './usePipelineBoard';

vi.mock('../../services/teamService', () => ({ teamService: { getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../services/taskService', () => ({ taskService: { getByIteration: vi.fn().mockResolvedValue([]), getDetail: vi.fn().mockResolvedValue({}), getById: vi.fn().mockResolvedValue({}) } }));
vi.mock('../projects/MilestonesSection', () => ({ MilestonesSection: () => null }));

const task = (overrides: Partial<Task> = {}) => ({
    id: 41, iteration_id: 2, project_id: 1, title: 'Prepare the release notes', status: 'planned', priority: 2, version: 1,
    effort_days: 0.5, effort_hours: 4, dependencies: [], children: [], tags: [], is_overdue: false, is_delayed: false,
    is_composite: false, is_optional: false, is_deferred: false, sort_order: 0, external_links: [], request_count: 0,
    agent_readiness: { is_ready: false, blockers: [], warnings: [], criteria: [] }, ...overrides,
} as unknown as Task);

afterEach(async () => { await changeAppLanguage('en'); });

describe.each([
    { language: 'en', half: '0.5d', quarter: '0.25d', third: '1.33d', five: '5d', zero: '0d' },
    { language: 'ru', half: '0,5 д.', quarter: '0,25 д.', third: '1,33 д.', five: '5 д.', zero: '0 д.' },
])('effort in $language', ({ language, half, quarter, third, five, zero }) => {
    it('writes the fraction in a list row, and keeps zero and a missing estimate apart', async () => {
        await changeAppLanguage(language);
        const row = (id: number, effort: number | null) => <TaskRow id={id} title={`Task ${id}`} status="planned" effort={effort} onOpen={vi.fn()} menuItems={[]} />;
        renderWithProviders(<>{row(1, 0.5)}{row(2, 0)}{row(3, null)}{row(4, 0.25)}</>);
        expect(screen.getByText(half)).toBeInTheDocument();
        expect(screen.getByText(quarter)).toBeInTheDocument();
        expect(screen.getByText(zero)).toBeInTheDocument();
        expect(screen.getByText(i18n.t('domain.unknownEstimate'))).toBeInTheDocument();
        // Only the estimated rows are numbers: the missing one is not written as zero.
        expect(screen.getAllByText(zero)).toHaveLength(1);
    });

    it('writes the fraction on a pipeline card, and says when the estimate is missing', async () => {
        await changeAppLanguage(language);
        const items = [task({ id: 1 }), task({ id: 2, effort_days: null })];
        const query = { page: { stage: 'ready_to_assign', items, counts: { ready_to_assign: 2 } }, canRead: true, isPending: false, isError: false } as unknown as ReturnType<typeof usePipelineBoard>;
        renderWithProviders(<PipelineView query={query} onOpenTask={vi.fn()} />);
        expect(screen.getByText(i18n.t('agentPipeline.effort', { days: half }))).toBeInTheDocument();
        expect(screen.getByText(i18n.t('agentPipeline.estimateUnknown'))).toBeInTheDocument();
    });

    it('writes a bar’s length with the same unit', async () => {
        await changeAppLanguage(language);
        const { container } = renderWithProviders(<TaskAssigneeDisplay task={task()} iterationId={2} durationDays={5} />);
        expect(container.textContent?.replace(/\s/g, ' ')).toContain(`· ${five}`);
    });

    it('writes the estimate and the adjusted estimate of a scheduling decision', async () => {
        await changeAppLanguage(language);
        const decision = (id: number) => ({ task_id: id, task_title: `Task ${id}`, decision_type: 'scheduled', explanation: 'Placed first.' } as unknown as ScheduleDecisionExplanation);
        const lookup = new Map<number, GanttTask>([
            [1, { ...task({ id: 1 }), calculated_effort_days: 4 / 3 } as unknown as GanttTask],
            [2, task({ id: 2, effort_days: null }) as unknown as GanttTask],
        ]);
        const { user } = renderWithProviders(<ScheduleExplanationDetails decisions={[decision(1), decision(2)]} taskLookup={lookup}
            memberVacations={{}} workloadBalanced workloadIssues={[]} onOpenTask={vi.fn()} />);
        for (const button of screen.getAllByRole('button', { name: i18n.t('surfaces.scheduleExplanation.expandDecisionDetail') })) await user.click(button);
        const efforts = screen.getAllByText(i18n.t('surfaces.scheduleExplanation.effort')).map(label => label.nextElementSibling?.textContent?.replace(/\s/g, ' '));
        expect(efforts).toEqual([
            i18n.t('surfaces.scheduleExplanation.adjustedEffort', { effort: half, adjusted: third }).replace(/\s/g, ' '),
            i18n.t('domain.unknownEstimate'),
        ]);
    });

    it('writes the total of a project with one decimal', async () => {
        await changeAppLanguage(language);
        renderWithProviders(<ProjectSummaryTab project={{ id: 1, name: 'Calendar' } as Project} summary={{ total_effort_days: 4.25, remaining_effort_days: 2 } as ProjectSummary}
            updates={[]} milestones={{} as never} onPostUpdate={vi.fn()} />);
        const total = screen.getByText(i18n.t('surfaces.projectDetail.total')).nextElementSibling;
        expect(total?.textContent?.replace(/\s/g, ' ')).toBe(language === 'ru' ? '4,3 д.' : '4.3d');
    });

    it('writes how far a project slipped with the same unit', async () => {
        await changeAppLanguage(language);
        renderWithProviders(<ProjectSummaryTab project={{ id: 1, name: 'Calendar' } as Project} summary={{ target_date_slip_days: 5 } as ProjectSummary}
            updates={[]} milestones={{} as never} onPostUpdate={vi.fn()} />);
        const slip = screen.getByText(i18n.t('surfaces.projectDetail.slip')).nextElementSibling;
        expect(slip?.textContent?.replace(/\s/g, ' ')).toBe(five);
    });
});

describe.each([
    { language: 'en', dayHours: 7.5, typed: '10', hint: '= 1.33 days at 7.5 hours per day' },
    { language: 'ru', dayHours: 7.5, typed: '10', hint: '= 1,33 дн. по 7,5 ч. в день' },
    { language: 'en', dayHours: 8, typed: '2', hint: '= 0.25 days at 8 hours per day' },
    { language: 'ru', dayHours: 8, typed: '2', hint: '= 0,25 дн. по 8 ч. в день' },
    { language: 'ru', dayHours: 8, typed: '0.02', hint: '= <0,01 дн. по 8 ч. в день' },
])('$typed hours typed on a schedule bar in $language', ({ language, dayHours, typed, hint }) => {
    it('is explained in the interface language, and saved as typed', async () => {
        await changeAppLanguage(language);
        const onApply = vi.fn();
        const { user } = renderWithProviders(<GanttBarInputs task={task({ effort_hours: null, effort_days: null }) as unknown as GanttTask} iterationId={2}
            hoursPerDay={dayHours} taskOptions={[]} anchor={{ top: 0, left: 0 }} onApply={onApply} onMoreFields={vi.fn()} onClose={vi.fn()} />);
        const input = screen.getByRole('spinbutton', { name: i18n.t('surfaces.taskForm.effortHours') });
        await user.type(input, typed);
        expect(screen.getByText(hint)).toBeInTheDocument();
        expect(input).toHaveValue(Number(typed));
    });
});
