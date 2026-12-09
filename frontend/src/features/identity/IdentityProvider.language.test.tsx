import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityProvider } from './IdentityProvider';
import { SystemLanguageProvider } from '../../i18n/SystemLanguageProvider';
import { InterfaceLanguageSettings } from '../../components/settings/InterfaceLanguageSettings';
import type { LanguageCode, SystemSettings } from '../../types/systemSettings';

const service = vi.hoisted(() => ({ get: vi.fn(), logout: vi.fn() }));
vi.mock('./identityService', () => ({ identityService: service }));
const settingsService = vi.hoisted(() => ({ getSettings: vi.fn(), updateApp: vi.fn() }));
vi.mock('../../services/systemSettingsService', () => ({ systemSettingsService: settingsService }));

const adminMe = (ui_language: LanguageCode) => ({ mode: 'managed', authenticated: true, configured: true, admin: true, ui_language,
    principal: { id: 3, kind: 'human', display_name: 'Olga' }, profile: null, workspace_role: 'owner', projects: {}, csrf_token: 'csrf' });
const appSettings = (ui_language: LanguageCode) => ({ ui_language, ai_language_mode: 'auto' as const, field_sources: {} });
const systemSettings = (ui_language: LanguageCode) => ({ app: appSettings(ui_language) } as unknown as SystemSettings);

// Lets queued refetches and language switches run, so a loop would show up in the counts below.
const settle = () => act(async () => { await new Promise(resolve => setTimeout(resolve, 100)); });

describe('workspace language for admin sessions', () => {
    let changes: string[];
    const record = (language: string) => { changes.push(language); };

    beforeEach(async () => {
        vi.resetAllMocks();
        sessionStorage.clear();
        await changeAppLanguage('en');
        changes = [];
        i18n.on('languageChanged', record);
    });
    afterEach(async () => {
        i18n.off('languageChanged', record);
        await changeAppLanguage('en');
    });

    const renderSettings = () => renderWithProviders(<IdentityProvider>
        <SystemLanguageProvider><InterfaceLanguageSettings /></SystemLanguageProvider>
    </IdentityProvider>);

    it('switches once and refreshes the identity once when an admin saves a new language', async () => {
        service.get.mockResolvedValue(adminMe('en'));
        settingsService.getSettings.mockResolvedValue(systemSettings('en'));
        const { user } = renderSettings();
        await screen.findByRole('button', { name: 'Save interface language' });
        await settle();
        const identityReads = service.get.mock.calls.length;
        expect(changes).toEqual([]);

        settingsService.updateApp.mockResolvedValue(appSettings('ru'));
        settingsService.getSettings.mockResolvedValue(systemSettings('ru'));
        service.get.mockResolvedValue(adminMe('ru'));
        await user.selectOptions(screen.getByLabelText('Interface language'), 'ru');
        await user.click(screen.getByRole('button', { name: 'Save interface language' }));

        await waitFor(() => expect(service.get).toHaveBeenCalledTimes(identityReads + 1));
        await settle();
        expect(changes).toEqual(['ru']);
        expect(service.get).toHaveBeenCalledTimes(identityReads + 1);
        expect(i18n.language).toBe('ru');
    });

    it('keeps the saved language when the cached settings still hold the old one', async () => {
        service.get.mockResolvedValue(adminMe('en'));
        settingsService.getSettings.mockResolvedValue(systemSettings('en'));
        const { user } = renderSettings();
        await screen.findByRole('button', { name: 'Save interface language' });
        await settle();

        // The settings refetch after the save still returns the old language; the identity has the new one.
        settingsService.updateApp.mockResolvedValue(appSettings('ru'));
        service.get.mockResolvedValue(adminMe('ru'));
        await user.selectOptions(screen.getByLabelText('Interface language'), 'ru');
        await user.click(screen.getByRole('button', { name: 'Save interface language' }));

        await waitFor(() => expect(i18n.language).toBe('ru'));
        await waitFor(() => expect(settingsService.getSettings).toHaveBeenCalledTimes(2));
        await settle();
        expect(changes).toEqual(['ru']);
        expect(i18n.language).toBe('ru');
    });

    it('follows a language saved elsewhere once, even while its own settings cache is stale', async () => {
        service.get.mockResolvedValue(adminMe('ru'));
        settingsService.getSettings.mockResolvedValue(systemSettings('ru'));
        const { queryClient: outer } = renderSettings();
        await waitFor(() => expect(i18n.language).toBe('ru'));
        await settle();
        changes = [];

        service.get.mockResolvedValue(adminMe('en'));
        await act(async () => { await outer.invalidateQueries({ queryKey: ['workspaceIdentity'] }); });
        await waitFor(() => expect(i18n.language).toBe('en'));
        await settle();
        expect(changes).toEqual(['en']);
    });
});

describe('workspace language effect', () => {
    beforeEach(async () => {
        vi.resetAllMocks();
        sessionStorage.clear();
        await changeAppLanguage('en');
    });
    afterEach(async () => { await changeAppLanguage('en'); });

    it('does not undo a language change from elsewhere while the workspace language is unchanged', async () => {
        service.get.mockResolvedValue({ ...adminMe('en'), admin: false, workspace_role: 'member' });
        renderWithProviders(<IdentityProvider><p>content</p></IdentityProvider>);
        await screen.findByText('content');
        await settle();
        const changes: string[] = [];
        const record = (language: string) => { changes.push(language); };
        i18n.on('languageChanged', record);
        try {
            // A new language gives react-i18next a new i18n object; the workspace language itself has not changed.
            await act(async () => { await changeAppLanguage('ru'); });
            await settle();
            expect(changes).toEqual(['ru']);
            expect(i18n.language).toBe('ru');
        } finally { i18n.off('languageChanged', record); }
    });
});
