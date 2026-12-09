/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { englishResources } from '../../i18n/resources.en';
import { russianResources } from '../../i18n/resources.ru';

type CodeText = { label?: unknown; recovery?: unknown };
type Catalogue = Record<string, CodeText>;

// Hand-maintained list: backend/tests/test_agent_team_manifest_codes.py fails when it and the
// codes the setup modules emit differ, so a new backend code lands here first.
const backendCodes = (JSON.parse(
    readFileSync(resolve(process.cwd(), '../config/agent-team-manifest-codes.json'), 'utf8'),
) as { codes: string[] }).codes;

const catalogues: Array<[string, Catalogue]> = [
    ['en', (englishResources.translation.agentTeamSetup as unknown as { codes: Catalogue }).codes],
    ['ru', (russianResources.translation.agentTeamSetup as unknown as { codes: Catalogue }).codes],
];

describe('team-setup code text', () => {
    it.each(catalogues)('has a label and a recovery line in %s for every backend code', (_locale, catalogue) => {
        const missing = backendCodes.filter(code => {
            const text = catalogue[code];
            return typeof text?.label !== 'string' || !text.label.trim()
                || typeof text.recovery !== 'string' || !text.recovery.trim();
        });
        expect(missing).toEqual([]);
    });

    it.each(catalogues)('has no %s text for a code the backend no longer emits', (_locale, catalogue) => {
        expect(Object.keys(catalogue).filter(code => !backendCodes.includes(code))).toEqual([]);
    });

    it('writes the Russian text in Russian', () => {
        const [, catalogue] = catalogues[1];
        const english = catalogues[0][1];
        const untranslated = backendCodes.filter(code => catalogue[code].label === english[code].label
            || !/[А-Яа-яЁё]/.test(String(catalogue[code].label))
            || !/[А-Яа-яЁё]/.test(String(catalogue[code].recovery)));
        expect(untranslated).toEqual([]);
    });
});

// The manifest rules that carry a stable code in a 422 detail; backend/tests/test_agent_team_manifest_codes.py keeps
// this list equal to the codes the schema raises, so a new rule lands there first and needs a sentence here.
const schemaErrorCodes = (JSON.parse(
    readFileSync(resolve(process.cwd(), '../config/agent-team-schema-error-codes.json'), 'utf8'),
) as { codes: string[] }).codes;

describe('team-setup schema error text', () => {
    const rules: Array<[string, Record<string, unknown>]> = [
        ['en', (englishResources.translation.agentTeamSetup as unknown as { schemaErrors: { rules: Record<string, unknown> } }).schemaErrors.rules],
        ['ru', (russianResources.translation.agentTeamSetup as unknown as { schemaErrors: { rules: Record<string, unknown> } }).schemaErrors.rules],
    ];

    it.each(rules)('has a sentence in %s for every manifest rule code', (_locale, catalogue) => {
        const missing = schemaErrorCodes.filter(code => typeof catalogue[code] !== 'string' || !(catalogue[code] as string).trim());
        expect(missing).toEqual([]);
    });

    it.each(rules)('words each role rule in %s', (_locale, catalogue) => {
        for (const rule of ['scope_preset', 'assignment_mode', 'skill_package']) {
            expect(typeof catalogue[`role_rule_violated_${rule}`], rule).toBe('string');
        }
    });

    it('writes the Russian rule sentences in Russian', () => {
        const [, russian] = rules[1];
        const english = rules[0][1];
        const untranslated = schemaErrorCodes.filter(code => russian[code] === english[code] || !/[А-Яа-яЁё]/.test(String(russian[code])));
        expect(untranslated).toEqual([]);
    });
});
