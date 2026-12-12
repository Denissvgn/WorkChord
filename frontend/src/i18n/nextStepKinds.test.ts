/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { englishResources } from './resources.en';
import { russianResources } from './resources.ru';

// The backend contract test checks this projection against the server's kind registry.
const definitions = (JSON.parse(
    readFileSync(resolve(process.cwd(), '../config/refusal-next-step-kinds.json'), 'utf8'),
) as { kinds: Record<string, { authority: string; message: string }> }).kinds;
const serverKinds = Object.keys(definitions);

const sentences: Array<[string, Record<string, unknown>]> = [
    ['en', englishResources.translation.domain.nextStepKinds as Record<string, unknown>],
    ['ru', russianResources.translation.domain.nextStepKinds as Record<string, unknown>],
];

describe('refusal next-step sentences', () => {
    it('reads the server kind definitions', () => {
        expect(serverKinds.length).toBeGreaterThan(50);
        const incomplete = serverKinds.filter(kind => !definitions[kind].authority?.trim() || !definitions[kind].message?.trim());
        expect(incomplete).toEqual([]);
    });

    it.each(sentences)('has a sentence in %s for every server kind', (_locale, catalogue) => {
        const missing = serverKinds.filter(kind => typeof catalogue[kind] !== 'string' || !(catalogue[kind] as string).trim());
        expect(missing).toEqual([]);
    });

    it('keeps the English sentences identical to the server instructions', () => {
        const expected = Object.fromEntries(Object.entries(definitions).map(([kind, step]) => [kind, step.message]));
        expect(englishResources.translation.domain.nextStepKinds).toEqual(expected);
    });

    it('holds the same kinds in English and Russian', () => {
        const [english, russian] = sentences.map(([, catalogue]) => Object.keys(catalogue).sort());
        expect(english).toEqual(russian);
    });

    it('holds no kind the server does not return', () => {
        for (const [, catalogue] of sentences) {
            expect(Object.keys(catalogue).filter(kind => !serverKinds.includes(kind))).toEqual([]);
        }
    });
});
