import { afterEach, describe, expect, it } from 'vitest';
import { changeAppLanguage } from './i18n';
import { labelDisplay, labelGroupDisplay, templateDisplay } from './seedDisplay';
import { englishResources } from './resources.en';
import { russianResources } from './resources.ru';
import type { LabelGroupBrief } from '../types/label';
import type { WorkTemplate } from '../types/template';

// Latin words that may stay in Russian template text: API and PR are product terms.
const LATIN_WORD_ALLOW_LIST = new Set(['API', 'PR']);

const latinWordsIn = (text: string): string[] => (
    (text.match(/[A-Za-z]+/g) ?? []).filter(word => !LATIN_WORD_ALLOW_LIST.has(word))
);

const russianTemplateStrings = (): Array<[string, string]> => (
    Object.entries(russianResources.translation.seedDisplay.templates).flatMap(([key, template]) => (
        Object.values(template).flatMap(value => (
            (Array.isArray(value) ? value : [value]).map(text => [key, text] as [string, string])
        ))
    ))
);

// A label carries only the brief group (id, key, name, colour, active); the full group record is not on it.
const embeddedGroup = (key: string, name: string): LabelGroupBrief => ({ id: 1, key, name, color: '#2563eb', is_active: true });

describe('seeded label group names', () => {
    afterEach(async () => {
        await changeAppLanguage('en');
    });

    it('shows the Russian name for a label whose embedded group is the seeded Type group', async () => {
        await changeAppLanguage('ru');

        expect(labelGroupDisplay(embeddedGroup('type', 'Type')).name).toBe('Тип');
        expect(labelGroupDisplay(embeddedGroup('area', 'Area')).name).toBe('Область');
        expect(labelGroupDisplay(embeddedGroup('risk', 'Risk')).name).toBe('Риск');
    });

    it('keeps the English name when the language is English', async () => {
        await changeAppLanguage('en');

        expect(labelGroupDisplay(embeddedGroup('type', 'Type')).name).toBe('Type');
    });

    it('translates a full seeded record by its seed key', async () => {
        await changeAppLanguage('ru');

        expect(labelGroupDisplay({ seed_key: 'group_source', name: 'Source' }).name).toBe('Источник');
    });

    it('translates a seeded label whose seed key the API writes with a hyphen', async () => {
        await changeAppLanguage('ru');

        expect(labelDisplay({ seed_key: 'label_needs-review', name: 'Needs review' }).name).toBe('Требует проверки');
    });

    it('leaves a renamed group alone', async () => {
        await changeAppLanguage('ru');

        expect(labelGroupDisplay(embeddedGroup('type', 'Kind')).name).toBe('Kind');
        expect(labelGroupDisplay(embeddedGroup('team_custom', 'Type')).name).toBe('Type');
    });
});

describe('seeded task template text', () => {
    afterEach(async () => {
        await changeAppLanguage('en');
    });

    it('has a Russian entry for every seeded template in English', () => {
        const englishKeys = Object.keys(englishResources.translation.seedDisplay.templates).sort();
        const russianKeys = Object.keys(russianResources.translation.seedDisplay.templates).sort();

        expect(russianKeys).toEqual(englishKeys);
    });

    it('uses no Latin words in Russian template text outside the allow-list', () => {
        const flagged = russianTemplateStrings()
            .flatMap(([key, text]) => latinWordsIn(text).map(word => `${key}: ${word}`));

        expect(flagged).toEqual([]);
    });

    it('flags a Latin word in Russian template text', () => {
        expect(latinWordsIn('Реализовать feature')).toEqual(['feature']);
        expect(latinWordsIn('Проверьте API и PR')).toEqual([]);
    });

    it('shows the Russian name, description and checklist for a seeded template', async () => {
        await changeAppLanguage('ru');

        const display = templateDisplay({
            seed_key: 'task_bug',
            name: 'Bug',
            description: 'Default template for defect investigation and fixes.',
            default_title: 'Fix bug',
            default_description: 'Reproduce the defect, identify the cause, implement the fix, and verify the regression path.',
            default_checklist: ['Reproduce', 'Fix', 'Verify'],
        } as WorkTemplate);

        expect(display.name).toBe('Ошибка');
        expect(display.default_title).toBe('Исправить ошибку');
        expect(display.default_checklist).toEqual(['Воспроизвести', 'Исправить', 'Проверить']);
    });
});
