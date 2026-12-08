import { describe, expect, it } from 'vitest';
import { changeAppLanguage } from '../i18n/i18n';
import { getApiErrorMessage } from './apiError';

const refusal = (code: string) => ({ response: { status: 409, data: { detail: {
    code, message: 'Refused in English.', next_step: { kind: 'k', authority: 'workspace_operator', message: 'Do this.', commands: {}, ui_action: null },
} } } });

describe('a refused link between an agent and a person’s profile', () => {
    it.each([
        ['en', 'agent_profile_is_person', /cannot be linked to a person’s profile.*agent or hybrid profile/],
        ['ru', 'agent_profile_is_person', /нельзя привязать к профилю человека.*гибридный профиль/],
        ['en', 'profile_kind_person_agent_linked', /cannot become a person’s profile.*another agent or hybrid profile/],
        ['ru', 'profile_kind_person_agent_linked', /не может стать профилем человека.*другому профилю агента/],
    ])('is worded in %s for %s with what to do next', async (language, code, pattern) => {
        await changeAppLanguage(language);
        try {
            const message = getApiErrorMessage(refusal(code), 'fallback');
            expect(message).toMatch(pattern);
            expect(message).not.toContain('Refused in English.');
        } finally {
            await changeAppLanguage('en');
        }
    });
});
