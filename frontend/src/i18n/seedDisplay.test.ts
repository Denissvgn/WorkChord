import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { changeAppLanguage } from './i18n';
import { labelDisplay, labelGroupDisplay, templateBaselines, templateDisplay } from './seedDisplay';
import { englishResources } from './resources.en';
import { russianResources } from './resources.ru';
import type { LabelGroupBrief } from '../types/label';
import type { WorkTemplate } from '../types/template';

// Latin words that may stay in Russian seed text: API, PR and GitHub are product terms.
const LATIN_WORD_ALLOW_LIST = new Set(['API', 'PR', 'GitHub']);

// Placeholders in braces, such as {github_event_type}, are filled in by the server and are not wording.
const latinWordsIn = (text: string): string[] => (
    (text.replace(/\{[^{}]*\}/g, '').match(/[A-Za-z]+/g) ?? []).filter(word => !LATIN_WORD_ALLOW_LIST.has(word))
);

type SeedTemplateText = Pick<WorkTemplate, 'name' | 'description' | 'default_title' | 'default_description' | 'default_checklist'>;

// Reads the built-in template seed from the backend source, without running the backend. Each seed entry
// has plain string fields and a default_description that is either a triple-quoted or a plain string literal.
const backendTemplateSeeds = (): Record<string, SeedTemplateText> => {
    const source = readFileSync(resolve(process.cwd(), '../backend/app/services/template_service.py'), 'utf8');
    const seeds: Record<string, SeedTemplateText> = {};
    for (const chunk of source.split('"seed_key": "').slice(1)) {
        const key = chunk.match(/^([^"]+)"/)?.[1];
        if (!key) continue;
        const plain = (field: string) => chunk.match(new RegExp(`"${field}": "([^"]*)"`))?.[1] ?? '';
        const description = chunk.match(/"default_description": (?:"""([\s\S]*?)"""|"([^"]*)")/);
        const checklist = chunk.match(/"default_checklist": \[([\s\S]*?)\]/)?.[1] ?? '';
        seeds[key] = {
            name: plain('name'),
            description: plain('description'),
            default_title: plain('default_title'),
            default_description: description?.[1] ?? description?.[2] ?? '',
            default_checklist: [...checklist.matchAll(/"((?:[^"\\]|\\.)*)"/g)].map(match => match[1]),
        };
    }
    return seeds;
};

// Every string of every seed display group (templates, label groups, labels, saved views, GitHub rules).
const seedStrings = (group: unknown, path = 'seedDisplay'): Array<[string, string]> => {
    if (typeof group === 'string') return [[path, group]];
    if (Array.isArray(group)) return group.flatMap((value, index) => seedStrings(value, `${path}[${index}]`));
    if (group && typeof group === 'object') return Object.entries(group).flatMap(([key, value]) => seedStrings(value, `${path}.${key}`));
    return [];
};
const russianSeedStrings = () => seedStrings(russianResources.translation.seedDisplay);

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

    it('has a Russian entry for every seeded template', () => {
        const seededKeys = Object.keys(templateBaselines).sort();
        const russianKeys = Object.keys(russianResources.translation.seedDisplay.templates).sort();

        expect(seededKeys).toHaveLength(7);
        expect(russianKeys).toEqual(seededKeys);
    });

    it('keeps each seeded template baseline equal to the backend seed', () => {
        const seeds = backendTemplateSeeds();

        expect(Object.keys(templateBaselines).sort()).toEqual(Object.keys(seeds).sort());
        for (const [key, baseline] of Object.entries(templateBaselines)) {
            expect(baseline, key).toEqual(seeds[key]);
        }
    });

    it('keeps the English resource equal to the backend seed', () => {
        const seeds = backendTemplateSeeds();
        const englishTemplates = englishResources.translation.seedDisplay.templates;

        for (const [key, seed] of Object.entries(seeds)) {
            const english = englishTemplates[key as keyof typeof englishTemplates];
            expect({ ...english, default_checklist: [...english.default_checklist] }, key).toEqual(seed);
        }
    });

    it('shows Russian text for the current agent-ready seed', async () => {
        await changeAppLanguage('ru');
        const seed = backendTemplateSeeds().task_agent_ready;

        const display = templateDisplay({ seed_key: 'task_agent_ready', ...seed } as WorkTemplate);

        expect(display.name).toBe('Задача для агента');
        expect(display.default_description?.startsWith('## Цель\n')).toBe(true);
        expect(display.default_description ?? '').not.toMatch(/Goal|Scope|Verification/);
        expect(display.default_checklist).toEqual([
            'Заполнить все обязательные разделы постановки задачи',
            'Подтвердить готовность описания до назначения',
            'Указать проверяющего и подтверждения проверки',
        ]);
    });

    it('walks all five seed display groups', () => {
        const groups = Object.keys(russianResources.translation.seedDisplay);
        expect([...groups].sort()).toEqual(['githubRules', 'labelGroups', 'labels', 'savedViews', 'templates']);
        for (const group of groups) {
            expect(russianSeedStrings().some(([path]) => path.startsWith(`seedDisplay.${group}.`)), group).toBe(true);
        }
    });

    it('uses no Latin words in Russian seed text outside the allow-list and placeholders', () => {
        const flagged = russianSeedStrings().flatMap(([path, text]) => latinWordsIn(text).map(word => `${path}: ${word}`));

        expect(flagged).toEqual([]);
    });

    it('flags a Latin word in Russian seed text', () => {
        expect(latinWordsIn('Реализовать feature')).toEqual(['feature']);
        expect(latinWordsIn('Проверьте API и PR')).toEqual([]);
        expect(latinWordsIn('Автоматизация GitHub: {github_event_type} для {repo} PR #{pr_number}')).toEqual([]);
    });

    it('flags a Latin word added to a label group description', () => {
        const changed = structuredClone(russianResources.translation.seedDisplay) as { labelGroups: Record<string, { description: string }> };
        changed.labelGroups.group_area.description = 'Метки product или инженерной области.';

        const flagged = seedStrings(changed).flatMap(([path, text]) => latinWordsIn(text).map(word => `${path}: ${word}`));

        expect(flagged).toEqual(['seedDisplay.labelGroups.group_area.description: product']);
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
