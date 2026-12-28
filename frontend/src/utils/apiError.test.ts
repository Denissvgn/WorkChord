import { beforeAll, describe, expect, it } from 'vitest';
import i18n, { ensureLanguageResources } from '../i18n/i18n';
import { normalizeApiError } from './apiError';

const refused = (detail: unknown) => ({ response: { status: 409, data: { detail } } });

describe('a refusal said outside a review form', () => {
    beforeAll(async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
    });

    it('says what holds a delivery merge and what to do, in the app\'s language', () => {
        const shown = normalizeApiError(refused({ code: 'delivery_merge_pending', message: 'Server sentence.', next_step: {
            kind: 'wait_for_delivery_merge', authority: 'any_signed_in_member', message: 'Server step.', commands: {}, remedy: 'draft' } }), 'fallback');
        expect(shown.message).toBe('Pull request ещё черновик. Тот, кто может менять его на GitHub, отмечает его готовым и вливает. Если WorkChord не показывает изменение, тот, кто может редактировать задачу, нажимает «Запустить догоняющее чтение».');
        expect(shown.serverMessage).toBe('Server sentence.');
    });

    it.each([['permission_denied', 'Project manage permission is required.'], ['task_blocked', 'This task is blocked: waiting.']])(
        'leaves %s, which other commands answer with too, as the server said it', (code, message) => {
            expect(normalizeApiError(refused({ code, message }), 'fallback').message).toBe(message);
        });
});
