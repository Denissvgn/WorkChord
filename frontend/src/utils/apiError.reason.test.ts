import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import { afterEach, describe, expect, it } from 'vitest';
import i18n, { changeAppLanguage } from '../i18n/i18n';
import fixture from '../test/fixtures/agentReasonRefusals.json';
import { isEmptyReasonText, normalizeApiError } from './apiError';

const refused = (status: number, data: unknown) => {
    const config = {} as InternalAxiosRequestConfig;
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    return new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
};
const said = (status: number, data: unknown) => normalizeApiError(refused(status, data), 'The change failed').message;
const entry = (field: string, type: string, input = "''") => (
    `1 validation error for AgentPlanningCommandContext\n${field}\n  Some words [type=${type}, input_value=${input}, input_type=str]`
);
const missing = { detail: [{ type: 'missing', loc: ['header', 'X-Agent-Rationale'], msg: 'Field required' }] };

describe.each(['en', 'ru'] as const)('a refused reason on the screens without their own wording, in %s', language => {
    const notReceived = () => i18n.t('agentTeamSetup.requestFailure.reasonNotReceived');
    afterEach(async () => { await changeAppLanguage('en'); });

    it('says that the server received no reason, for each form of the answer', async () => {
        await changeAppLanguage(language);
        // The planning dependency answers a text; a service command answers it beside a code.
        expect(said(400, { detail: fixture.emptyReason })).toBe(notReceived());
        expect(said(400, { detail: { code: 'agent_validation_error', message: fixture.emptyReason } })).toBe(notReceived());
        // A header dropped on the way is a missing field.
        expect(said(422, missing)).toBe(notReceived());
        expect(notReceived()).not.toMatch(/Latin|латин|X-Agent|validation/i);
    });

    it('keeps the other fields of a list beside the reason', async () => {
        await changeAppLanguage(language);
        const text = said(422, { detail: [...missing.detail, { type: 'missing', loc: ['body', 'key'], msg: 'Field required' }] });
        expect(text).toBe(`key: Field required; ${notReceived()}`);
    });

    it.each(['agent_rationale_malformed', 'agent_rationale_unprintable'])('words %s from its code', async code => {
        await changeAppLanguage(language);
        const text = said(400, { detail: { code, message: 'X-Agent-Rationale-Base64 cannot be used: words of the server.' } });
        expect(text).toBe(`${i18n.t(`agentTeamSetup.refusals.${code}.label`)}. ${i18n.t(`agentTeamSetup.refusals.${code}.recovery`)}`);
        expect(text).not.toMatch(/Base64|words of the server/);
    });
});

describe('telling an empty reason by the marks of the server text', () => {
    it('takes the server answer, whatever words stand between the marks', () => {
        expect(isEmptyReasonText(fixture.emptyReason)).toBe(true);
        expect(isEmptyReasonText(entry('rationale', 'string_too_short'))).toBe(true);
        expect(isEmptyReasonText(`2 validation errors for AgentPlanningCommandContext\nidempotency_key\n  Other [type=string_too_long, input_value='', input_type=str]\nrationale\n  Other [type=string_too_short, input_value='', input_type=str]`)).toBe(true);
    });

    it.each([
        ['another field', entry('correlation_id', 'string_too_short')],
        ['another type', entry('rationale', 'string_too_long')],
        ['a reason that quotes the marks', entry('rationale', 'value_error', "'x [type=string_too_short, y'")],
        ['another model', fixture.emptyReason.replace('AgentPlanningCommandContext', 'SomethingElse')],
        ['a sentence that names them', 'rationale string_too_short AgentPlanningCommandContext'],
    ])('leaves %s as the server said it', (_name, text) => {
        expect(isEmptyReasonText(text)).toBe(false);
        expect(said(400, { detail: text })).toBe(text);
    });
});
