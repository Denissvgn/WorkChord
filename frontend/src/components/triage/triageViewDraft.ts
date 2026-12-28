import type { TriageViewState } from './triageUtils';

/**
 * What a save refused for an ended session keeps in this tab until the person has signed in again.
 * The key names the account, and the app clears such drafts when another account signs in.
 */
export interface TriageViewDraft {
    /** The view named in the link at that time; null for none. */
    view: string | null;
    /** The name typed for a new view; null when changes of a view were being saved. */
    name: string | null;
    filters: TriageViewState;
}

const key = (principalId: number) => `workchord-draft:${principalId}:triage-view`;

export const readTriageViewDraft = (principalId: number): TriageViewDraft | null => {
    try {
        const draft = JSON.parse(sessionStorage.getItem(key(principalId)) ?? 'null') as TriageViewDraft | null;
        return draft && typeof draft.filters === 'object' ? draft : null;
    } catch {
        return null;
    }
};

export const writeTriageViewDraft = (principalId: number, draft: TriageViewDraft) => {
    sessionStorage.setItem(key(principalId), JSON.stringify(draft));
};

export const removeTriageViewDraft = (principalId: number) => {
    sessionStorage.removeItem(key(principalId));
};
