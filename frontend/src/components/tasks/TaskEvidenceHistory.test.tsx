import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { TaskEvidenceHistory } from './TaskEvidenceHistory';
import { taskService } from '../../services/taskService';
import { changeAppLanguage } from '../../i18n/i18n';

const history = vi.hoisted(() => vi.fn());
const briefs = vi.hoisted(() => vi.fn().mockResolvedValue({ items: [], has_more: false, next_after_id: null }));
const reviews = vi.hoisted(() => vi.fn());
vi.mock('../../services/taskService', () => ({ taskService: { progressHistory: history, briefHistory: briefs, reviews } }));

describe('criterion evidence history', () => {
    it('shows all pages and distinguishes current progress from older revisions', async () => {
        history.mockImplementation(async (_id: number, cursor: number) => cursor === 0 ? {
            items: [{ id: 1, task_version: 2, brief_revision: 1, artifact_revision: 1, principal_id: null, created_at: '2026-01-01T00:00:00Z', criterion_texts: [{ criterion_id: 'first', criterion_revision: 1, text: 'Original requirement' }], payload: {
                criteria: [{ criterion_id: 'first', criterion_revision: 1, state: 'completed', evidence: 'Earlier proof' }], artifacts: ['https://example.com/old'],
            } }], has_more: true, next_after_id: 1,
        } : { items: [{ id: 2, task_version: 4, brief_revision: 2, artifact_revision: 2, principal_id: 7, created_at: '2026-01-02T00:00:00Z', payload: {
            criteria: [{ criterion_id: 'first', criterion_revision: 2, state: 'completed', evidence: 'New proof' },
                { criterion_id: 'second', criterion_revision: 1, state: 'completed', evidence: 'Another proof' }], artifacts: ['https://example.com/check'],
        } }], has_more: false, next_after_id: null });
        const task = { id: 42, version: 4, brief_revision: 2, artifact_revision: 2, brief: { acceptance_criteria: [
            { id: 'first', revision: 2 }, { id: 'second', revision: 1 },
        ] } } as Task;
        renderWithProviders(<TaskEvidenceHistory task={task} />);
        expect(await screen.findByText('Earlier proof')).toBeInTheDocument();
        expect(screen.getByText('Original requirement')).toBeInTheDocument();
        expect(screen.getAllByText('Criterion wording is unknown.').length).toBeGreaterThan(0);
        expect(screen.getByText('New proof')).toBeInTheDocument();
        expect(screen.getByText('Another proof')).toBeInTheDocument();
        expect(screen.getByText(/Task version 2/)).toBeInTheDocument();
        expect(screen.getByText(/Superseded progress revision/)).toBeInTheDocument();
        expect(screen.getAllByText(/candidate currency unknown/)).toHaveLength(2);
        expect(screen.getByRole('link', { name: 'https://example.com/check' })).toHaveAttribute('href', 'https://example.com/check');
    });

    it('translates progress states in Russian', async () => {
        await changeAppLanguage('ru');
        try {
            history.mockResolvedValue({ items: [{ id: 3, task_version: 1, brief_revision: 1, artifact_revision: 1, principal_id: null,
                created_at: '2026-01-01T00:00:00Z', payload: { criteria: [
                    { criterion_id: 'a', criterion_revision: 1, state: 'pending', evidence: '' },
                    { criterion_id: 'b', criterion_revision: 1, state: 'in_progress', evidence: '' },
                    { criterion_id: 'c', criterion_revision: 1, state: 'completed', evidence: '' },
                ], artifacts: [] } }], has_more: false, next_after_id: null });
            renderWithProviders(<TaskEvidenceHistory task={{ id: 44, version: 1 } as Task} />);
            expect(await screen.findByText(/Ожидает/)).toBeInTheDocument();
            expect(screen.getByText(/В работе/)).toBeInTheDocument();
            expect(screen.getByText(/Завершено/)).toBeInTheDocument();
        } finally { await changeAppLanguage('en'); }
    });

    it('reports unknown proof when there are no records', async () => {
        history.mockResolvedValue({ items: [], has_more: false, next_after_id: null });
        renderWithProviders(<TaskEvidenceHistory task={{ id: 43, version: 1, brief: { acceptance_criteria: [
            { id: 'unrecorded', revision: 1 },
        ] } } as Task} />);
        expect(await screen.findByText(/unrecorded.*revision 1.*Evidence is unknown/i)).toBeInTheDocument();
    });

    it('identifies omitted criteria from the historical revision, including removed ones', async () => {
        briefs.mockImplementation(async (_id: number, cursor: number) => cursor === 0 ? {
            items: [{ id: 10, revision: 1, payload: { acceptance_criteria: [
                { id: 'first', revision: 1, text: 'Original' }, { id: 'removed', revision: 1, text: 'Removed requirement' },
            ] } }], has_more: true, next_after_id: 10,
        } : { items: [], has_more: false, next_after_id: null });
        history.mockResolvedValue({ items: [{ id: 1, task_version: 2, brief_revision: 1, artifact_revision: 1,
            principal_id: null, created_at: '2026-01-01T00:00:00Z', payload: {
                criteria: [{ criterion_id: 'first', criterion_revision: 1, state: 'completed', evidence: 'Old proof' }], artifacts: [],
            } }], has_more: false, next_after_id: null });
        renderWithProviders(<TaskEvidenceHistory task={{ id: 45, version: 3, brief_revision: 2, artifact_revision: 2,
            brief: { acceptance_criteria: [{ id: 'first', revision: 2 }] } } as Task} />);
        expect(await screen.findByText('Old proof')).toBeInTheDocument();
        expect(screen.getByText(/removed.*revision 1.*Evidence is unknown/i)).toBeInTheDocument();
        expect(screen.getByText('Removed requirement')).toBeInTheDocument();
        expect(screen.getByText(/first.*revision 2.*Evidence is unknown/i)).toBeInTheDocument();
        expect(briefs).toHaveBeenCalledWith(45, 10);
        briefs.mockReset().mockResolvedValue({ items: [], has_more: false, next_after_id: null });
    });

    it('shows current criteria as unknown after a changed artifact and only omits criteria with current progress', async () => {
        history.mockResolvedValue({ items: [
            { id: 1, task_version: 2, brief_revision: 1, artifact_revision: 1, principal_id: null,
                created_at: '2026-01-01T00:00:00Z', payload: { criteria: [
                    { criterion_id: 'first', criterion_revision: 1, state: 'completed', evidence: 'Old candidate proof' },
                ], artifacts: [] } },
        ], has_more: false, next_after_id: null });
        const task = { id: 48, version: 3, brief_revision: 1, artifact_revision: 2, brief: { acceptance_criteria: [
            { id: 'first', revision: 1, text: 'First criterion' }, { id: 'added', revision: 1, text: 'Added criterion' },
        ] } } as Task;
        const { rerender } = renderWithProviders(<TaskEvidenceHistory task={task} />);
        expect(await screen.findByText('Old candidate proof')).toBeInTheDocument();
        expect(screen.getByText(/first.*revision 1.*Evidence is unknown/i)).toBeInTheDocument();
        expect(screen.getAllByText(/added.*revision 1.*Evidence is unknown/i)).toHaveLength(2);
        expect(screen.getByText(/Superseded progress revision/)).toBeInTheDocument();
        history.mockResolvedValue({ items: [{ id: 2, task_version: 4, brief_revision: 1, artifact_revision: 2,
            principal_id: null, created_at: '2026-01-02T00:00:00Z', payload: { criteria: [
                { criterion_id: 'first', criterion_revision: 1, state: 'completed', evidence: 'Current proof' },
            ], artifacts: [] } }], has_more: false, next_after_id: null });
        rerender(<TaskEvidenceHistory task={{ ...task, version: 4 }} />);
        expect(await screen.findByText('Current proof')).toBeInTheDocument();
        expect(screen.queryByText(/first.*revision 1.*Evidence is unknown/i)).not.toBeInTheDocument();
        expect(screen.getAllByText(/added.*revision 1.*Evidence is unknown/i)).toHaveLength(2);
    });

    it('states that missing historical criteria are unknown when the snapshot is unavailable', async () => {
        history.mockResolvedValue({ items: [{ id: 1, task_version: 2, brief_revision: 1, artifact_revision: 1,
            principal_id: null, created_at: '2026-01-01T00:00:00Z', payload: { criteria: [], artifacts: [] } }], has_more: false, next_after_id: null });
        renderWithProviders(<TaskEvidenceHistory task={{ id: 47, version: 3, brief_revision: 2, brief: { acceptance_criteria: [] } } as unknown as Task} />);
        expect(await screen.findByText(/Historical brief snapshot is unavailable/)).toBeInTheDocument();
    });

    it('shows the submitted run and candidate while keeping its currency unknown', async () => {
        const head = 'https://github.com/example/repo/commit/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa';
        history.mockResolvedValue({ items: [{ id: 8, task_version: 2, brief_revision: 1, artifact_revision: 1,
            principal_id: 3, created_at: '2026-01-01T00:00:00Z', payload: { criteria: [
                { criterion_id: 'first', criterion_revision: 1, state: 'completed', evidence: 'Verified first' },
                { criterion_id: 'second', criterion_revision: 1, state: 'completed', evidence: 'Verified second' },
            ], artifacts: ['https://example.com/check'], candidate: { assignment_id: 11, run_id: 12,
                commit_url: head, commit_urls: [], pr_url: null, base_commit_url: null } } }], has_more: false, next_after_id: null });
        renderWithProviders(<TaskEvidenceHistory task={{ id: 46, version: 2, brief_revision: 1, artifact_revision: 1,
            brief: { acceptance_criteria: [{ id: 'first', revision: 1 }, { id: 'second', revision: 1 }] } } as Task} />);
        expect(await screen.findByText('Assignment 11 · run 12')).toBeInTheDocument();
        expect(screen.getByRole('link', { name: head })).toHaveAttribute('href', head);
        expect(screen.getByText('Verified first')).toBeInTheDocument();
        expect(screen.getByText('Verified second')).toBeInTheDocument();
        expect(screen.getByRole('link', { name: 'https://example.com/check' })).toBeInTheDocument();
        expect(screen.getAllByText(/candidate currency unknown/)).toHaveLength(2);
    });
});

import fixture from '../../test/fixtures/criterion-evidence-v1.json';
import { TaskReviewHistory } from './TaskReviewHistory';

it('renders the shared submission and rework history in the work view', async () => {
    history.mockResolvedValue({ items: fixture.progress, has_more: false, next_after_id: null });
    // The service is the network boundary; the fixture itself is validated by the backend suite.
    vi.mocked(taskService.reviews).mockResolvedValue(fixture.reviews as never);
    const task = fixture.task as Task;
    renderWithProviders(<><TaskReviewHistory task={task} /><TaskEvidenceHistory task={task} /></>);
    expect(await screen.findByText('Corrected result inspected')).toBeInTheDocument();
    expect(screen.getByText('First result inspected')).toBeInTheDocument();
    expect(screen.getByText('Correct result')).toBeInTheDocument();
    expect(screen.getByText('Corrected result')).toBeInTheDocument();
    expect(screen.getByText('Corrected checks passed')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: fixture.progress[1].payload.candidate.commit_url })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'https://example.com/check/corrected' })).toBeInTheDocument();
    expect(screen.getByText('Assignment 202 · run 302')).toBeInTheDocument();
    expect(screen.getAllByText('Recorded by principal: 101')).toHaveLength(2);
    expect(screen.getByText('Changes requested')).toBeInTheDocument();
    expect(screen.getAllByText(/Superseded progress revision/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Current progress revision/).length).toBeGreaterThan(0);
    expect(await screen.findByText(/Correct the result/)).toBeInTheDocument();
    expect(screen.getByText(/Review principal: 102/)).toBeInTheDocument();
});

it('renders the shared legacy closure as unknown evidence', async () => {
    history.mockResolvedValue({ items: fixture.legacy_progress, has_more: false, next_after_id: null });
    renderWithProviders(<TaskEvidenceHistory task={fixture.task as Task} />);
    expect(await screen.findByText(/result.*revision 2.*Evidence is unknown/i)).toBeInTheDocument();
});

// The test environment has no layout: the class states the intent, and the browser journey measures the result.
it.each([['en', 'Criterion evidence history'], ['ru', 'История подтверждений критериев']])(
    'lets a long word break in every list of the history (%s)', async (language, name) => {
        const word = 'Konfigurationsparameterueberpruefungsergebnisdokumentationxy';
        await changeAppLanguage(language);
        history.mockResolvedValue({ items: [{ id: 9, task_version: 2, brief_revision: 1, artifact_revision: 1, principal_id: null,
            created_at: '2026-01-01T00:00:00Z', payload: { criteria: [
                { criterion_id: 'recorded', criterion_revision: 1, state: 'completed', evidence: word },
            ], artifacts: [] } }], has_more: false, next_after_id: null });
        renderWithProviders(<TaskEvidenceHistory task={{ id: 49, version: 2, brief_revision: 1, artifact_revision: 1, brief: { acceptance_criteria: [
            { id: 'recorded', revision: 1, text: `Recorded ${word}` }, { id: 'unrecorded', revision: 1, text: `Unrecorded ${word}` },
        ] } } as Task} />);
        const region = await screen.findByRole('region', { name });
        // In the record, in its list of omitted criteria, and in the list of current criteria without progress.
        expect(within(region).getByText(word)).toBeInTheDocument();
        expect(within(region).getByText(`Recorded ${word}`)).toBeInTheDocument();
        expect(within(region).getAllByText(`Unrecorded ${word}`)).toHaveLength(2);
        expect(region).toHaveClass('break-words');
    });
