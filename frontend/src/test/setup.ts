import '@testing-library/jest-dom/vitest';
import { cleanup, configure } from '@testing-library/react';
import { afterEach } from 'vitest';
import i18n from '../i18n/i18n';

// findBy and waitFor give up after one second by default, which a loaded machine can exceed
// before a render settles. A query that never matches still fails, only later.
configure({ asyncUtilTimeout: 10_000 });

afterEach(async () => {
    cleanup();
    window.localStorage.clear();
    window.sessionStorage.clear();

    if (i18n.language !== 'en') {
        await i18n.changeLanguage('en');
    }
});
