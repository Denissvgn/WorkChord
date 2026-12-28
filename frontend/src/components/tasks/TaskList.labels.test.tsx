/** The task list alone: label colours, the order of the answers, and the task read's own failure. */
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { TaskList } from './TaskList';
import { renderWithProviders } from '../../test/renderWithProviders';
import {
    activeGroups, allGroups, answering, fails, held, labelledTasks, type Answer,
} from '../../test/labelLookupFixtures';
import { taskLabelsEnglish as en } from '../../i18n/taskLabels.en';
import type { LabelGroup } from '../../types/label';
import type { Task } from '../../types/task';

const taskServiceMock = vi.hoisted(() => ({ getByIteration: vi.fn(), getById: vi.fn() }));
const labelServiceMock = vi.hoisted(() => ({ getGroups: vi.fn() }));
const teamServiceMock = vi.hoisted(() => ({ getByIteration: vi.fn() }));

vi.mock('../../services/taskService', () => ({ taskService: taskServiceMock }));
vi.mock('../../services/labelService', () => ({ labelService: labelServiceMock }));
vi.mock('../../services/teamService', () => ({ teamService: teamServiceMock }));
vi.mock('./TaskAgentReadinessBadge', () => ({ TaskAgentReadinessBadge: () => null }));

let answer: { a: Answer<LabelGroup[]>; b: Answer<LabelGroup[]>; t: Answer<Task[]> };

const reads = (which: 'a' | 'b') => labelServiceMock.getGroups.mock.calls
    .filter(([params]) => Boolean((params as { include_inactive?: boolean } | undefined)?.include_inactive) === (which === 'b')).length;

const open = () => renderWithProviders(<TaskList iterationId={1} sortKey="priority" />);
const rowTitles = () => screen.queryAllByRole('button', { name: /^(Alpha|Beta|Gamma)$/ }).map(row => row.textContent);
const ALL = ['Alpha', 'Beta', 'Gamma'];

const swatch = (slug: string) => screen.getByText(slug, { selector: 'span.rounded-full' })
    .querySelector<HTMLElement>('[aria-hidden="true"]')?.style.backgroundColor ?? '';

const openDetails = async (user: ReturnType<typeof open>['user'], title: string) => {
    // A row draws its menu button while the pointer or the focus is on it.
    fireEvent.mouseOver(screen.getByRole('button', { name: title }).closest('[data-task-row]')!);
    await user.click(screen.getByRole('button', { name: `Actions for ${title}` }));
    await user.click(await screen.findByRole('menuitem', { name: /^Details/ }));
};

describe('task list label lookups', () => {
    beforeEach(() => {
        answer = { a: answering(activeGroups), b: answering(allGroups), t: answering(labelledTasks()) };
        labelServiceMock.getGroups.mockReset().mockImplementation((params?: { include_inactive?: boolean }) => (
            params?.include_inactive ? answer.b() : answer.a()));
        taskServiceMock.getByIteration.mockReset().mockImplementation(() => answer.t());
        teamServiceMock.getByIteration.mockResolvedValue([]);
    });

    it('colours active labels from their own lookup when the archived ones fail', async () => {
        answer.b = fails;
        const failed = open();
        await screen.findByText(en.colors);
        await openDetails(failed.user, 'Alpha');
        expect(swatch('backend')).toBe('rgb(17, 34, 51)');
        expect(swatch('legacy')).toBe('');
        failed.unmount();

        answer.b = answering(allGroups);
        const healthy = open();
        await screen.findByRole('button', { name: 'Alpha' });
        await openDetails(healthy.user, 'Alpha');
        await waitFor(() => expect(swatch('legacy')).toBe('rgb(68, 85, 102)'));
        expect(swatch('backend')).toBe('rgb(17, 34, 51)');
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });

    it('shows loading alone while the tasks are on the way, then the rows with the notice', async () => {
        const tasks = held<Task[]>();
        answer.t = tasks.answer;
        answer.b = fails;
        open();

        expect(await screen.findByText('Loading tasks…')).toBeInTheDocument();
        await waitFor(() => expect(reads('b')).toBe(1));
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();

        await act(async () => { tasks.resolve(labelledTasks()); });
        expect(await screen.findByText(en.colors)).toBeInTheDocument();
        expect(rowTitles()).toEqual(ALL);
    });

    it('adds the notice to rows already shown without remaking them', async () => {
        const archived = held<LabelGroup[]>();
        answer.b = archived.answer;
        open();
        await screen.findByRole('button', { name: 'Alpha' });
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        const rows = ALL.map(title => screen.getByRole('button', { name: title }));

        await act(async () => { archived.reject(new Error('unavailable')); });
        expect(await screen.findByText(en.colors)).toBeInTheDocument();
        ALL.forEach((title, index) => expect(screen.getByRole('button', { name: title })).toBe(rows[index]));
    });

    it('keeps the task failure and its Retry apart from the label lookups', async () => {
        answer.t = fails;
        const { user } = open();
        const alert = await screen.findByRole('alert');
        expect(within(alert).getByRole('button', { name: 'Retry' })).toBeInTheDocument();
        expect(rowTitles()).toEqual([]);
        expect(screen.queryByText(en.title)).not.toBeInTheDocument();
        const before = { a: reads('a'), b: reads('b'), t: taskServiceMock.getByIteration.mock.calls.length };

        answer.t = answering(labelledTasks());
        await user.click(within(alert).getByRole('button', { name: 'Retry' }));

        await waitFor(() => expect(rowTitles()).toEqual(ALL));
        expect(taskServiceMock.getByIteration.mock.calls.length).toBe(before.t + 1);
        expect(reads('a')).toBe(before.a);
        expect(reads('b')).toBe(before.b);
    });

    it('shows the task failure alone, then the rows with the label notice', async () => {
        answer.t = fails;
        answer.b = fails;
        const { user } = open();
        const alert = await screen.findByRole('alert');
        expect(screen.getAllByRole('alert')).toHaveLength(1);
        expect(screen.queryByText(en.title)).not.toBeInTheDocument();

        answer.t = answering(labelledTasks());
        await user.click(within(alert).getByRole('button', { name: 'Retry' }));

        expect(await screen.findByText(en.colors)).toBeInTheDocument();
        expect(rowTitles()).toEqual(ALL);
    });
});
