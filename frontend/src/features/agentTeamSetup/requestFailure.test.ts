/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { AxiosError } from 'axios';
import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import i18n, { changeAppLanguage, ensureLanguageResources } from '../../i18n/i18n';
import { describeRequestFailure } from './requestFailure';

const answered = (status: number, data: unknown) => new AxiosError('Refused', 'ERR_BAD_REQUEST', undefined, undefined,
    { status, data, headers: {}, statusText: '', config: {} as never });
const describeIt = (error: unknown, write = false) => describeRequestFailure(i18n.t.bind(i18n), i18n, error, write);
const t = (key: string, options?: Record<string, unknown>) => i18n.t(`agentTeamSetup.${key}`, options ?? {}) as string;

const listed = (name: string) => (JSON.parse(readFileSync(resolve(process.cwd(), `../config/${name}`), 'utf8')) as { codes: string[] }).codes;

describe('team request failure', () => {
    beforeAll(async () => { await ensureLanguageResources('ru'); });
    afterEach(async () => { await changeAppLanguage('en'); });

    it.each(['en', 'ru'] as const)('has words of its own for every refusal and blocker code in %s', async language => {
        await changeAppLanguage(language);

        for (const code of [...listed('agent-team-refusal-codes.json'), ...listed('agent-team-manifest-codes.json')]) {
            const failure = describeIt(answered(409, { detail: { code, message: 'Said in English' } }));
            expect(failure.lines, code).toHaveLength(2);
            expect(failure.lines.join(' '), code).not.toContain(t('requestFailure.unknownCode'));
            expect(failure.lines.join(' '), code).not.toContain(code);
            expect(failure.codes, code).toEqual([code]);
        }
    });

    it.each([
        [401, ['signedOut', 'restoreAccess'], ['signedOut', 'restoreAccess']],
        [403, ['notAllowed', 'restoreAccess'], ['notAllowed', 'restoreAccess']],
        [404, ['notFound'], ['notFound']],
        [408, ['unavailable'], ['unavailableWrite']],
        [429, ['unavailable'], ['unavailableWrite']],
        [500, ['unavailable'], ['unavailableWrite']],
        [504, ['unavailable'], ['unavailableWrite']],
        [409, ['refused'], ['refused']],
    ])('says what a %s without a code means, for a read and for a change', (status, read, write) => {
        for (const data of ['<html>proxy page</html>', { detail: 'Older server' }, null]) {
            expect(describeIt(answered(status, data)).lines).toEqual(read.map(key => t(`requestFailure.${key}`)));
            expect(describeIt(answered(status, data), true).lines).toEqual(write.map(key => t(`requestFailure.${key}`)));
            expect(Boolean(describeIt(answered(status, data), true).unknownOutcome)).toBe(write[0] === 'unavailableWrite');
            expect(describeIt(answered(status, data)).messages[0]).toBe(`HTTP ${status}`);
            expect(describeIt(answered(status, data)).codes).toEqual([]);
        }
    });

    it('says that the outcome of a change is unknown when no answer or only an unknown failure comes back', () => {
        const lost = new AxiosError('Network Error', 'ERR_NETWORK', undefined, {});
        expect(describeIt(lost).lines).toEqual([t('requestFailure.noAnswer')]);
        expect(describeIt(lost, true).lines).toEqual([t('requestFailure.noAnswerWrite')]);
        const failed = answered(500, { detail: { code: 'team_status_busy', message: 'Busy' } });
        expect(describeIt(failed, true).lines).toEqual([t('requestFailure.unknownCode'), t('requestFailure.unknownOutcome')]);
        expect(describeIt(failed).lines).toEqual([t('requestFailure.unknownCode')]);
        expect([describeIt(lost).unknownOutcome, describeIt(lost, true).unknownOutcome, describeIt(failed, true).unknownOutcome])
            .toEqual([false, true, true]);
    });

    it.each([
        ['database_unavailable', 503, true],
        ['database_pool_timeout', 503, true],
        ['maintenance_mode', 503, false],
        ['identity_migration_required', 503, false],
        ['database_transaction_conflict', 409, false],
    ])('knows after %s whether a change can have been made', (code, status, unknown) => {
        const failure = describeIt(answered(status, { detail: { code, message: 'Said in English' } }), true);

        expect(failure.unknownOutcome).toBe(unknown);
        // Where it can, the advice to try again gives way to the advice to check first; a read keeps its own advice.
        expect(failure.lines).toEqual([t(`refusals.${code}.label`), unknown ? t('requestFailure.unknownOutcome') : t(`refusals.${code}.recovery`)]);
        const read = describeIt(answered(status, { detail: { code, message: 'Said in English' } }));
        expect([read.unknownOutcome, read.lines[1]]).toEqual([false, t(`refusals.${code}.recovery`)]);
    });

    it('keeps the server\'s words where the code names only the kind of refusal, and nowhere else', () => {
        const lookup = describeIt(answered(400, { detail: { code: 'agent_validation_error', message: 'Agent team not found' } }));
        expect(lookup.lines).toEqual([t('refusals.agent_validation_error.label'), t('refusals.agent_validation_error.recovery')]);
        expect(lookup.messages).toEqual([t('connect.serverReason', { reason: 'Agent team not found' })]);
        expect(describeIt(answered(409, { detail: { code: 'agent_team_removal_stale', message: 'Changed' } })).messages).toEqual([]);
    });

    it('words rules from a 422, and says generally what it does not know while keeping the code', () => {
        const failure = describeIt(answered(422, { detail: [
            { type: 'string_too_long', loc: ['body', 'display_name'], msg: 'String should have at most 255 characters' },
            { type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, x', code: 'rule_from_a_newer_server', params: {} },
            { type: 'value_error', loc: ['body'], msg: 'Value error, y' },
        ] }));
        expect(failure.lines).toEqual([t('schemaErrors.types.string_too_long', { path: 'display_name' }), t('requestFailure.unknownItemNoPath')]);
        expect(failure.codes).toEqual(['rule_from_a_newer_server']);
        expect(failure.messages).toEqual(['Value error, x', 'Value error, y']);
    });

    it('keeps the page\'s own sentences and errors as they are', () => {
        expect(describeIt('Said by the page')).toEqual({ lines: ['Said by the page'], codes: [], messages: [] });
        expect(describeIt(new Error('Also the page'))).toEqual({ lines: ['Also the page'], codes: [], messages: [] });
        expect(describeIt(new SyntaxError('Unexpected token'))).toEqual({
            lines: [t('schemaErrors.types.json_invalid')], codes: [], messages: ['Unexpected token'],
        });
    });
});
