import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { adminViewEnglish, adminViewRussian } from '../../i18n/adminView';
import { AdminLockedSurface, type AdminSurface } from './AdminLockedSurface';

const adminAccess = vi.hoisted(() => ({ hasAdminAccess: false, hasAdminKey: false }));
vi.mock('../../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess }));
vi.mock('../settings/AdminAccessPanel', () => ({
    AdminAccessPanel: ({ onAccepted }: { onAccepted?: () => void }) => <button type="button" onClick={onAccepted}>Save key</button>,
}));

const SURFACES = Object.keys(adminViewEnglish.surfaces) as AdminSurface[];

describe('admin locked surface', () => {
    it.each(['en', 'ru'])('names, explains and offers the unlock for every surface in %s', async language => {
        await changeAppLanguage(language);
        const copy = language === 'en' ? adminViewEnglish : adminViewRussian;
        for (const surface of SURFACES) {
            const { unmount } = renderWithProviders(<AdminLockedSurface surface={surface} />);
            const region = screen.getByTestId('admin-locked-surface');
            expect(region).toHaveAttribute('data-surface', surface);
            const heading = within(region).getByRole('heading', { level: 3 });
            expect(heading).toHaveTextContent(copy.surfaces[surface].name);
            expect(region).toHaveTextContent(copy.surfaces[surface].hidden);
            expect(region).toHaveTextContent(copy.locked.why);
            expect(region).toHaveTextContent(copy.unlockHow);
            // No untranslated key shows through.
            expect(region.textContent).not.toMatch(/adminView\./);
            expect(within(region).getByRole('button', { name: copy.unlockAction })).toHaveAttribute('aria-expanded', 'false');
            unmount();
        }
        await changeAppLanguage('en');
    });

    it('says the feature exists, so locked is not mistaken for not built', () => {
        renderWithProviders(<AdminLockedSurface surface="models" />);
        expect(screen.getByRole('region', { name: 'The model catalog and bindings is hidden' })).toHaveTextContent('The feature is built');
    });

    it('opens the unlock in place and closes it once the view is on', async () => {
        const { user } = renderWithProviders(<div><button type="button" id="return-here">Return here</button><AdminLockedSurface surface="connect" returnFocusTo="return-here" /></div>);
        const unlock = screen.getByRole('button', { name: 'Unlock admin view' });
        expect(unlock).toHaveAccessibleDescription(/The steps for connecting an agent/);
        await user.click(unlock);
        expect(unlock).toHaveAttribute('aria-expanded', 'true');
        await user.click(screen.getByRole('button', { name: 'Save key' }));
        expect(screen.queryByRole('button', { name: 'Save key' })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Return here' })).toHaveFocus();
    });

    it('can open on the unlock, and can point to a page-level control instead of repeating it', () => {
        const { unmount } = renderWithProviders(<AdminLockedSurface surface="settings" defaultOpen />);
        expect(screen.getByRole('button', { name: 'Save key' })).toBeVisible();
        unmount();
        renderWithProviders(<AdminLockedSurface surface="settings" unlockElsewhere />);
        expect(screen.queryByRole('button', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        expect(screen.getByText(adminViewEnglish.unlockAbove)).toBeVisible();
    });

    it('says when the view is on but the server still refused this part', () => {
        adminAccess.hasAdminAccess = true;
        renderWithProviders(<AdminLockedSurface surface="setup" />);
        expect(screen.getByTestId('admin-locked-surface')).toHaveTextContent('The admin view is on, but the server did not allow this part');
        adminAccess.hasAdminAccess = false;
        expect(i18n.language).toBe('en');
    });
});
