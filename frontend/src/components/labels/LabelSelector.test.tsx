/** The label picker while one of its two lookups is slow, failed or retried. */
import { useState } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import { LabelSelector } from './LabelSelector';
import { renderWithProviders } from '../../test/renderWithProviders';
import {
    activeGroups, allGroups, answering, fails, held, SERVER_WORDS, type Answer,
} from '../../test/labelLookupFixtures';
import i18n from '../../i18n/i18n';
import { taskLabelsEnglish as en } from '../../i18n/taskLabels.en';
import type { LabelGroup } from '../../types/label';

const labelServiceMock = vi.hoisted(() => ({ getGroups: vi.fn() }));
vi.mock('../../services/labelService', () => ({ labelService: labelServiceMock }));

let answer: { a: Answer<LabelGroup[]>; b: Answer<LabelGroup[]> };
const reads = (which: 'a' | 'b') => labelServiceMock.getGroups.mock.calls
    .filter(([params]) => Boolean((params as { include_inactive?: boolean } | undefined)?.include_inactive) === (which === 'b')).length;

const Picker = ({ initial }: { initial: string[] }) => {
    const [value, setValue] = useState(initial);
    return <LabelSelector value={value} onChange={setValue} />;
};
const open = (initial: string[]) => renderWithProviders(<Picker initial={initial} />);
const select = () => screen.getByRole('combobox', { name: i18n.t('surfaces.labelSelector.addGovernedLabel') });
const offered = () => within(select()).getAllByRole('option').slice(1).map(option => option.textContent);
const chips = () => screen.getAllByRole('button', { name: /^Remove / }).map(button => button.closest('span')!.textContent);
const OPTION_FAILED = 'Options could not be loaded. Retry before continuing.';

describe('LabelSelector label lookups', () => {
    beforeEach(() => {
        answer = { a: answering(activeGroups), b: answering(allGroups) };
        labelServiceMock.getGroups.mockReset().mockImplementation((params?: { include_inactive?: boolean }) => (
            params?.include_inactive ? answer.b() : answer.a()));
    });

    it('stays usable while the archived labels load', async () => {
        const archived = held<LabelGroup[]>();
        answer.b = archived.answer;
        const { user } = open(['backend', 'legacy']);

        await waitFor(() => expect(select()).toBeEnabled());
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        // Nothing left to offer until the one active label is taken off; then it can be added again.
        await user.click(screen.getByRole('button', { name: 'Remove Backend' }));
        expect(offered()).toEqual(['Backend · Area']);
        await user.selectOptions(select(), 'backend');
        expect(chips()).toContain('Backendbackend');
    });

    it('offers the active labels and warns once when an archived label cannot be named', async () => {
        answer.b = fails;
        open(['backend', 'legacy']);

        await screen.findByText(en.editorArchived);
        expect(select()).toBeEnabled();
        expect(offered()).toEqual([]);
        expect(chips()).toEqual(['Backendbackend', 'legacy']);
        expect(screen.getAllByRole('alert')).toHaveLength(1);
        expect(document.body.textContent).not.toContain(SERVER_WORDS);
    });

    it('keeps the typed text and hands the focus to the select after a successful Retry', async () => {
        answer.b = fails;
        const { user } = open(['backend', 'legacy']);
        await screen.findByText(en.editorArchived);
        await user.type(screen.getByRole('textbox', { name: 'Add custom label' }), 'typed');
        const later = held<LabelGroup[]>();
        answer.b = later.answer;
        const alert = screen.getByRole('alert');
        const button = within(alert).getByRole('button', { name: 'Retry' });

        await user.click(button);
        await waitFor(() => expect(button).toHaveAttribute('aria-busy', 'true'));
        expect(screen.getByRole('alert')).toBe(alert);
        expect(select()).toBeEnabled();
        expect(button).toHaveFocus();

        await act(async () => { later.resolve(allGroups); });
        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
        expect(chips()).toEqual(['Backendbackend', `Legacylegacy${i18n.t('surfaces.labelSelector.archived')}`]);
        expect(screen.getByRole('textbox', { name: 'Add custom label' })).toHaveValue('typed');
        expect(select()).toHaveFocus();
    });

    it('says nothing when the failed lookup affects no selected label', async () => {
        answer.b = fails;
        open(['backend']);

        await waitFor(() => expect(reads('b')).toBe(1));
        await waitFor(() => expect(select()).toBeEnabled());
        await act(async () => { await Promise.resolve(); });
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });

    it('is off without the active labels, through a delayed and a failed Retry, and takes the focus back', async () => {
        answer.a = fails;
        const { user } = open(['backend']);
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent(OPTION_FAILED);
        expect(select()).toBeDisabled();
        expect(document.body.textContent).not.toContain(SERVER_WORDS);

        const later = held<LabelGroup[]>();
        answer.a = later.answer;
        const button = within(alert).getByRole('button', { name: 'Retry' });
        await user.click(button);
        await waitFor(() => expect(button).toHaveAttribute('aria-busy', 'true'));
        expect(select()).toBeDisabled();
        expect(screen.getByRole('alert')).toBe(alert);
        expect(button).toHaveFocus();

        await act(async () => { later.reject(new Error('unavailable')); });
        await waitFor(() => expect(button).not.toHaveAttribute('aria-busy'));
        expect(screen.getByRole('alert')).toBe(alert);
        expect(button).toBeEnabled();
        expect(button).toHaveFocus();

        answer.a = answering(activeGroups);
        await user.click(button);
        await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument());
        expect(select()).toBeEnabled();
        expect(select()).toHaveFocus();
        expect(reads('b')).toBe(1);
    });
});
