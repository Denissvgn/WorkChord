import { screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, memberIdentity } from '../../test/identityFixtures';
import { identityService } from '../../features/identity/identityService';
import { changeAppLanguage } from '../../i18n/i18n';
import { AdminKeyUsagePanel } from './AdminKeyUsagePanel';

describe('AdminKeyUsagePanel', () => {
    afterEach(() => { vi.restoreAllMocks(); });

    it('shows an admin when and by what kind of client the static key was last used', async () => {
        vi.spyOn(identityService, 'adminKeyUsage').mockResolvedValue({ configured: true, last_used_at: '2026-12-01T09:30:00Z', last_client: 'script' });
        renderWithProviders(<AdminKeyUsagePanel />, { identity: adminIdentity() });
        const usage = await screen.findByTestId('admin-key-usage');
        expect(usage).toHaveTextContent(/Last used .*2026.* by a script\./);
    });

    it.each([
        [{ configured: true, last_used_at: null, last_client: null }, 'The static admin key has not been used.'],
        [{ configured: false, last_used_at: null, last_client: null }, 'No static admin key is set on this server.'],
    ])('says so when the key was never used or is not set', async (answer, text) => {
        vi.spyOn(identityService, 'adminKeyUsage').mockResolvedValue(answer);
        renderWithProviders(<AdminKeyUsagePanel />, { identity: adminIdentity() });
        expect(await screen.findByTestId('admin-key-usage')).toHaveTextContent(text);
    });

    it('names a failed read and offers to retry', async () => {
        const read = vi.spyOn(identityService, 'adminKeyUsage').mockRejectedValueOnce({ response: { status: 500 } })
            .mockResolvedValue({ configured: true, last_used_at: null, last_client: null });
        const { user } = renderWithProviders(<AdminKeyUsagePanel />, { identity: adminIdentity() });
        expect(await screen.findByRole('alert')).toHaveTextContent('Could not load when the static admin key was last used.');
        await user.click(screen.getByRole('button', { name: 'Retry' }));
        expect(await screen.findByTestId('admin-key-usage')).toBeVisible();
        expect(read).toHaveBeenCalledTimes(2);
    });

    it('shows nothing and reads nothing for a person without the capability', () => {
        const read = vi.spyOn(identityService, 'adminKeyUsage');
        renderWithProviders(<AdminKeyUsagePanel />, { identity: memberIdentity() });
        expect(screen.queryByRole('heading')).not.toBeInTheDocument();
        expect(read).not.toHaveBeenCalled();
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        vi.spyOn(identityService, 'adminKeyUsage').mockResolvedValue({ configured: true, last_used_at: '2026-12-01T09:30:00Z', last_client: 'cli' });
        renderWithProviders(<AdminKeyUsagePanel />, { identity: adminIdentity() });
        expect(await screen.findByTestId('admin-key-usage')).toHaveTextContent(/Последнее использование.*клиент командной строки/);
        await changeAppLanguage('en');
    });
});
