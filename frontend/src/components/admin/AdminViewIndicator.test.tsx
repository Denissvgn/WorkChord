import { describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, confirmedLocalIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import { changeAppLanguage } from '../../i18n/i18n';
import { AdminViewIndicator } from './AdminViewIndicator';

describe('admin view indicator', () => {
    it('says the admin view is off, as a status that assistive technology announces', () => {
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveTextContent('Admin view off');
        expect(indicator).toHaveAttribute('data-admin-view', 'off');
        expect(indicator).toHaveAttribute('title', 'Admin-only parts of this workspace are hidden or read-only.');
    });

    it('follows the session the server describes: on for an admin and for a confirmed trusted-local browser', () => {
        const { unmount } = renderWithProviders(<AdminViewIndicator />, { identity: adminIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'on');
        expect(screen.getByRole('status')).toHaveTextContent('Admin view on');
        unmount();
        const local = renderWithProviders(<AdminViewIndicator />, { identity: localIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'off');
        local.unmount();
        renderWithProviders(<AdminViewIndicator />, { identity: confirmedLocalIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'on');
    });

    it('keeps one live region when the server stops granting admin to the session', () => {
        const { rerender } = renderWithProviders(<AdminViewIndicator />, { identity: adminIdentity() });
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveAttribute('data-admin-view', 'on');
        rerender(<AdminViewIndicator />);
        expect(screen.getByRole('status')).toBe(indicator);
    });

    it('does not read a key stored in the tab', () => {
        sessionStorage.setItem('workchord_admin_api_key', 'operator-key');
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'off');
        sessionStorage.clear();
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveTextContent('Режим администратора выключен');
        await changeAppLanguage('en');
    });
});
