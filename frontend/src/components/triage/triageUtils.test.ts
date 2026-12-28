import { describe, expect, it } from 'vitest';
import type { SavedView } from '../../types/savedView';
import { DEFAULT_TRIAGE_STATE, savedViewFiltersFromTriage, triageFiltersFromSavedView, type TriageViewState } from './triageUtils';

const view = (filters_json: Record<string, unknown>) => ({ id: 1, name: 'View', view_type: 'triage', filters_json } as unknown as SavedView);

describe('triageFiltersFromSavedView', () => {
    it('carries the labels and needs-details filters', () => {
        expect(triageFiltersFromSavedView(view({ active: false, statuses: ['accepted'], q: 'csv', source: 'email', labels: ['calendar', 'search'], needs_details: true })))
            .toEqual({ active: false, status: 'accepted', q: 'csv', source: 'email', label: 'calendar', needsDetails: true });
    });

    it('defaults both when the view leaves them out or holds malformed values', () => {
        expect(triageFiltersFromSavedView(view({}))).toEqual({ active: true, status: '', q: '', source: '', label: '', needsDetails: false });
        expect(triageFiltersFromSavedView(view({ labels: 'calendar', needs_details: 'true' })))
            .toMatchObject({ label: '', needsDetails: false });
        expect(triageFiltersFromSavedView(view({ labels: [3, 'search'], needs_details: false }))).toMatchObject({ label: 'search', needsDetails: false });
    });
});

const stored = { active: true, statuses: [], q: '', source: '', labels: [], needs_details: null };

describe('savedViewFiltersFromTriage', () => {
    it.each<[string, Partial<TriageViewState>, Record<string, unknown>]>([
        ['the search', { q: 'csv' }, { q: 'csv' }],
        ['all requests', { active: false }, { active: false }],
        ['the status', { status: 'snoozed' }, { statuses: ['snoozed'] }],
        ['the source', { source: 'email' }, { source: 'email' }],
        ['the label', { label: 'calendar' }, { labels: ['calendar'] }],
        ['needs details', { needsDetails: true }, { needs_details: true }],
        ['every filter', { active: false, status: 'snoozed', q: 'csv', source: 'email', label: 'calendar', needsDetails: true },
            { active: false, statuses: ['snoozed'], q: 'csv', source: 'email', labels: ['calendar'], needs_details: true }],
    ])('writes %s, and the view reads back to the same page', (_name, state, filters) => {
        const shown = { ...DEFAULT_TRIAGE_STATE, ...state };
        const written = savedViewFiltersFromTriage(shown);
        expect(written).toEqual({ ...stored, ...filters });
        expect(triageFiltersFromSavedView(view(written))).toEqual(shown);
    });

    it.each([['  x  ', 'x'], ['   ', '']])('writes the search %j as %j', (q, trimmed) => {
        expect(savedViewFiltersFromTriage({ ...DEFAULT_TRIAGE_STATE, q })).toEqual({ ...stored, q: trimmed });
    });
});
