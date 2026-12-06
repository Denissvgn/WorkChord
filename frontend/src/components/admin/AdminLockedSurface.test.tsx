import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { adminViewEnglish, adminViewRussian } from '../../i18n/adminView';
import { AdminLockedSurface, type AdminSurface } from './AdminLockedSurface';

vi.mock('../settings/AdminAccessPanel', () => ({
    AdminAccessPanel: ({ onAccepted }: { onAccepted?: () => void }) => <button type="button" onClick={onAccepted}>Confirm browser</button>,
}));

const SURFACES = Object.keys(adminViewEnglish.surfaces) as AdminSurface[];

describe('admin locked surface', () => {
    it.each(['en', 'ru'])('names, explains and offers the unlock for every surface in %s', async language => {
        await changeAppLanguage(language);
        const copy = language === 'en' ? adminViewEnglish : adminViewRussian;
        for (const surface of SURFACES) {
            const { unmount } = renderWithProviders(<AdminLockedSurface surface={surface} />, { identity: localIdentity() });
            const region = screen.getByTestId('admin-locked-surface');
            expect(region).toHaveAttribute('data-surface', surface);
            const heading = within(region).getByRole('heading', { level: 3 });
            expect(heading).toHaveTextContent(copy.surfaces[surface].name);
            expect(region).toHaveTextContent(copy.surfaces[surface].hidden);
            expect(region).toHaveTextContent(copy.locked.why);
            expect(region).toHaveTextContent(copy.unlockHow.local);
            // No untranslated key shows through.
            expect(region.textContent).not.toMatch(/adminView\./);
            expect(within(region).getByRole('button', { name: copy.unlockAction })).toHaveAttribute('aria-expanded', 'false');
            unmount();
        }
        await changeAppLanguage('en');
    });

    it('says the feature exists, so locked is not mistaken for not built', () => {
        renderWithProviders(<AdminLockedSurface surface="models" />, { identity: localIdentity() });
        expect(screen.getByRole('region', { name: 'Hidden: The model catalog and bindings' })).toHaveTextContent('The feature is built');
    });

    it('opens the unlock in place and closes it once the view is on', async () => {
        const { user } = renderWithProviders(<div><button type="button" id="return-here">Return here</button><AdminLockedSurface surface="connect" returnFocusTo="return-here" /></div>, { identity: localIdentity() });
        const unlock = screen.getByRole('button', { name: 'Unlock admin view' });
        expect(unlock).toHaveAccessibleDescription(/The steps for connecting an agent/);
        await user.click(unlock);
        expect(unlock).toHaveAttribute('aria-expanded', 'true');
        await user.click(screen.getByRole('button', { name: 'Confirm browser' }));
        expect(screen.queryByRole('button', { name: 'Confirm browser' })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Return here' })).toHaveFocus();
    });

    it('can open on the unlock, and can point to a page-level control instead of repeating it', () => {
        const { unmount } = renderWithProviders(<AdminLockedSurface surface="settings" defaultOpen />, { identity: localIdentity() });
        expect(screen.getByRole('button', { name: 'Confirm browser' })).toBeVisible();
        unmount();
        renderWithProviders(<AdminLockedSurface surface="settings" unlockElsewhere />, { identity: localIdentity() });
        expect(screen.queryByRole('button', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        expect(screen.getByText(adminViewEnglish.unlockAbove)).toBeVisible();
    });

    it('offers no unlock to a person without the capability, and says who can grant it', () => {
        renderWithProviders(<AdminLockedSurface surface="setup" defaultOpen />, { identity: memberIdentity() });
        const region = screen.getByTestId('admin-locked-surface');
        expect(region).toHaveTextContent(adminViewEnglish.locked.why);
        expect(region).toHaveTextContent(adminViewEnglish.unlockHow.request);
        expect(within(region).queryByRole('button')).not.toBeInTheDocument();
    });

    it('offers no unlock to a read-only session', () => {
        renderWithProviders(<AdminLockedSurface surface="setup" />, { identity: memberIdentity({ access: 'observe' }) });
        const region = screen.getByTestId('admin-locked-surface');
        expect(region).toHaveTextContent(adminViewEnglish.unlockHow.observer);
        expect(within(region).queryByRole('button')).not.toBeInTheDocument();
    });

    it('points an ended session to signing in again', () => {
        renderWithProviders(<AdminLockedSurface surface="setup" />, { identity: memberIdentity({ authenticated: false, authentication_error: 'session_expired' }) });
        const region = screen.getByTestId('admin-locked-surface');
        expect(region).toHaveTextContent(adminViewEnglish.unlockHow.signIn);
        expect(within(region).getByRole('button', { name: 'Sign in' })).toBeVisible();
    });

    it('says when the view is on but the server still refused this part, with no unlock that could help', () => {
        renderWithProviders(<AdminLockedSurface surface="setup" />, { identity: adminIdentity() });
        const region = screen.getByTestId('admin-locked-surface');
        expect(region).toHaveTextContent('The admin view is on, but the server did not allow this part');
        expect(region).toHaveTextContent(adminViewEnglish.unlockHow.refused);
        expect(within(region).queryByRole('button')).not.toBeInTheDocument();
        expect(i18n.language).toBe('en');
    });
});
