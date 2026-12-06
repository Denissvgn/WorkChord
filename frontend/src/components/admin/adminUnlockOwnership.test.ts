import { describe, expect, it } from 'vitest';

// Raw source of every component and page, so the check reads what ships, not what a test renders.
const sources = import.meta.glob<string>(['/src/**/*.tsx', '/src/**/*.ts', '!/src/**/*.test.*'], { query: '?raw', import: 'default', eager: true });

const importersOf = (name: string) => Object.entries(sources)
    .filter(([, text]) => new RegExp(`import[^;]*\\b${name}\\b[^;]*from`).test(text))
    .map(([path]) => path.replace('/src/', ''))
    .sort();

describe('the admin unlock', () => {
    it('is opened by one shared entry point, not by each surface', () => {
        // The key panel is the unlock method today. Only the shared unlock hosts it, plus the Access tab of
        // Settings, which is where the key is managed rather than a surface that is locked.
        expect(importersOf('AdminAccessPanel')).toEqual([
            'components/admin/useAdminUnlock.tsx',
            'pages/SettingsPage.tsx',
        ]);
    });

    it('is used by every locked surface through the shared hook or component', () => {
        expect(importersOf('useAdminUnlock')).toEqual([
            'components/admin/AdminLockedSurface.tsx',
            'components/settings/AdminAccessGate.tsx',
            'components/team/AgentModelAdministration.tsx',
            'components/team/ConnectAgentSteps.tsx',
            'pages/SettingsPage.tsx',
        ]);
    });
});
