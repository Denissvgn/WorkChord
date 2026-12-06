import { describe, expect, it, vi } from 'vitest';
import { act, screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import { ADMIN_API_KEY_STORAGE_KEY, clearAdminApiKey, setAdminApiKey } from '../../utils/adminAccess';
import { AdminViewIndicator } from './AdminViewIndicator';

vi.mock('../../features/identity/identityContext', () => ({ useIdentity: () => null }));

describe('admin view indicator', () => {
    it('says the admin view is off, as a status that assistive technology announces', () => {
        renderWithProviders(<AdminViewIndicator />);
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveTextContent('Admin view off');
        expect(indicator).toHaveAttribute('data-admin-view', 'off');
        expect(indicator).toHaveAttribute('title', 'Admin-only parts of this workspace are hidden or read-only.');
    });

    it('turns to on when the key is saved and back to off when it is cleared, in the same live region', () => {
        renderWithProviders(<AdminViewIndicator />);
        const indicator = screen.getByRole('status');
        act(() => setAdminApiKey('operator-key'));
        expect(window.sessionStorage.getItem(ADMIN_API_KEY_STORAGE_KEY)).toBe('operator-key');
        expect(screen.getByRole('status')).toBe(indicator);
        expect(indicator).toHaveTextContent('Admin view on');
        expect(indicator).toHaveAttribute('data-admin-view', 'on');
        act(() => clearAdminApiKey());
        expect(indicator).toHaveTextContent('Admin view off');
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<AdminViewIndicator />);
        expect(screen.getByRole('status')).toHaveTextContent('Режим администратора выключен');
        await changeAppLanguage('en');
    });
});
