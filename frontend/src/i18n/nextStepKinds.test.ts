/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { englishResources } from './resources.en';
import { russianResources } from './resources.ru';

// Every next-step kind the server can return; backend/tests/test_refusal_next_steps.py fails when this
// list and the server's catalogue differ, so a new kind lands there first and needs a sentence here.
const serverKinds = (JSON.parse(
    readFileSync(resolve(process.cwd(), '../config/refusal-next-step-kinds.json'), 'utf8'),
) as { kinds: string[] }).kinds;

const sentences: Array<[string, Record<string, unknown>]> = [
    ['en', englishResources.translation.domain.nextStepKinds as Record<string, unknown>],
    ['ru', russianResources.translation.domain.nextStepKinds as Record<string, unknown>],
];

describe('refusal next-step sentences', () => {
    it('reads a non-empty list of server kinds', () => {
        expect(serverKinds.length).toBeGreaterThan(50);
        expect(new Set(serverKinds).size).toBe(serverKinds.length);
    });

    it.each(sentences)('has a sentence in %s for every server kind', (_locale, catalogue) => {
        const missing = serverKinds.filter(kind => typeof catalogue[kind] !== 'string' || !(catalogue[kind] as string).trim());
        expect(missing).toEqual([]);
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
