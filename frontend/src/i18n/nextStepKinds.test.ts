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

// What else the server answers that the page needs a sentence for; the backend test checks the lists.
const listed = JSON.parse(readFileSync(resolve(process.cwd(), '../config/refusal-next-step-kinds.json'), 'utf8')) as Record<string, string[]>;

describe('sentences for refusals, merge holds and reads of GitHub', () => {
    const catalogues = [['en', englishResources.translation], ['ru', russianResources.translation]] as const;
    const filled = (texts: Record<string, unknown>, keys: string[]) => keys.filter(key => typeof texts[key] !== 'string' || !(texts[key] as string).trim());

    it.each(catalogues)('has in %s a sentence for every listed answer and none for another', (_locale, translation) => {
        const texts = translation.deliveryRefusals;
        const states = Object.fromEntries(Object.entries(translation.teamwork as Record<string, unknown>)
            .filter(([key]) => key.startsWith('ghChecks_')).map(([key, value]) => [key.slice('ghChecks_'.length), value]));
        // A held merge says its remedy, so its code has no sentence of its own; own work has a second one.
        const codes = listed.page_refusal_codes.filter(code => code !== 'delivery_merge_pending');
        const expected: [Record<string, unknown>, string[]][] = [
            [texts.blockers, [...codes, 'independent_review_required_own']],
            [texts.mergeCase, listed.merge_remedies], [texts.mergeNext, listed.merge_remedies], [texts.reads, listed.merge_reads],
            [texts.githubError, listed.github_errors], [texts.githubAdvice, listed.github_errors],
            [texts.nextActions, listed.github_next_actions], [states, listed.github_check_states],
        ];
        for (const [catalogue, keys] of expected) {
            expect(filled(catalogue, keys)).toEqual([]);
            expect(Object.keys(catalogue).sort()).toEqual([...keys].sort());
        }
    });
});
