import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { memberIdentity } from '../../test/identityFixtures';
import { TaskForm } from '../../components/tasks/TaskForm';
import { IdentityBadge } from './AccountMenu';
import { IdentityBanners } from './IdentityBanners';
import { IdentityContext } from './identityContext';

// A link that signs the person in again names the page to come back to. It is drawn with the address of that moment,
// and the address can change while the link stays on the screen.

vi.mock('../../services/teamService', () => ({ teamService: { getProfiles: vi.fn().mockResolvedValue([]), getByIteration: vi.fn().mockResolvedValue([]) } }));
vi.mock('../../services/projectService', () => ({ projectService: { getAll: vi.fn().mockResolvedValue([]), getRoadmapMilestones: vi.fn().mockResolvedValue({ items: [], next_cursor: null }) } }));
vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]), getById: vi.fn() } }));

const expired = memberIdentity({ mode: 'managed', authenticated: false, principal: null, authentication_error: 'session_expired' });
const returnTo = (address: string) => `/api/auth/login?return_to=${encodeURIComponent(address)}`;

const DRAWN = '/tasks?layout=list';
const LATER = '/tasks?layout=board&status=planned';

const LINKS: [string, () => Promise<HTMLElement>][] = [
    ['the notice that the session expired', async () => {
        renderWithProviders(
            <IdentityContext.Provider value={{
                identity: expired, refresh: () => undefined, signOut: async () => undefined,
                banners: { expired: true, error: null, membershipMissing: false, signInHref: returnTo(DRAWN) },
            }}><IdentityBanners /></IdentityContext.Provider>,
        );
        return screen.getByRole('link', { name: 'Sign in' });
    }],
    ['the account menu', async () => {
        const { user } = renderWithProviders(<IdentityBadge />, { identity: expired });
        await user.click(screen.getByRole('button', { name: 'Account and access' }));
        return within(screen.getByRole('dialog', { name: 'Account and access' })).getByRole('link', { name: 'Sign in' });
    }],
    ['the task form', async () => {
        renderWithProviders(<TaskForm iterationId={null} parentProjectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />, { identity: expired });
        return screen.getByRole('link', { name: 'Sign in' });
    }],
];

/** Keeps jsdom on this page; it runs after the link's own handler. */
const stay = (event: Event) => event.preventDefault();

describe('a link that signs the person in again', () => {
    beforeEach(() => {
        window.history.replaceState(null, '', DRAWN);
        document.addEventListener('click', stay);
    });
    afterEach(() => {
        document.removeEventListener('click', stay);
        window.history.replaceState(null, '', '/');
    });

    it.each(LINKS)('in %s returns to the address the page has when it is followed', async (_where, find) => {
        const link = await find();
        window.history.replaceState(null, '', LATER);

        fireEvent.click(link);

        expect(link).toHaveAttribute('href', returnTo(LATER));
    });

    it.each(LINKS)('in %s does the same for the middle button', async (_where, find) => {
        const link = await find();
        window.history.replaceState(null, '', LATER);

        fireEvent(link, new MouseEvent('auxclick', { bubbles: true, button: 1 }));

        expect(link).toHaveAttribute('href', returnTo(LATER));
    });
});
