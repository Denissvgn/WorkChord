import { describe, expect, it } from 'vitest';
import type { SavedView } from '../../types/savedView';
import { triageFiltersFromSavedView } from './triageUtils';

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
