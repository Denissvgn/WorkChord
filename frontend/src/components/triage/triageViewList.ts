import { savedViewService } from '../../services/savedViewService';
import type { SavedView } from '../../types/savedView';

export const TRIAGE_VIEWS_KEY = ['saved-views', 'triage'];

// Each list answer carries the order in which its read started. A view named by the link is
// resolved only by a read that started after the link named it, never by cached data.
let readsStarted = 0;
const readStarts = new WeakMap<SavedView[], number>();

export const readTriageViews = async () => {
    readsStarted += 1;
    const started = readsStarted;
    const views = await savedViewService.getAll({ view_type: 'triage' });
    readStarts.set(views, started);
    return views;
};

/** How many list reads have started; a link names a view after this many. */
export const triageViewReads = () => readsStarted;

/** When the read that brought this list started; 0 for a list no read brought. */
export const triageViewReadStart = (views: SavedView[] | undefined) => (views && readStarts.get(views)) ?? 0;

/** What the link's `view` asks for, and how far the page got with it. */
export interface NamedTriageView {
    raw: string | null;
    after: number;
    phase: 'none' | 'pending' | 'applied' | 'unavailable';
}

export const nameTriageView = (raw: string | null): NamedTriageView => ({
    raw,
    after: readsStarted,
    phase: raw === null ? 'none' : /^[1-9]\d*$/.test(raw) ? 'pending' : 'unavailable',
});
