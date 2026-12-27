import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { changeAppLanguage } from './i18n';
import {
    githubRuleBaselines, labelBaselines, labelDescriptionBaselines, labelDisplay, labelGroupBaselines, labelGroupDisplay, retiredSavedViewDescriptions,
    savedViewBaselines, savedViewDisplay, templateBaselines, templateDisplay,
} from './seedDisplay';
import { englishResources } from './resources.en';
import { russianResources } from './resources.ru';
import type { LabelGroupBrief } from '../types/label';
import type { SavedView } from '../types/savedView';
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

// A capability description names skill keys, which are typed on a profile as they are written.
const flaggedLatinWords = (strings: Array<[string, string]>) => {
    const skillKeys = Object.values(backendCapabilityDescriptions()).flatMap(skillKeysIn);
    return strings.flatMap(([path, text]) => latinWordsIn(
        /\.label_cap_[a-z]+\.description$/.test(path) ? skillKeys.reduce((rest, key) => rest.replace(key, ''), text) : text,
    ).map(word => `${path}: ${word}`));
};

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
        expect(flaggedLatinWords(russianSeedStrings())).toEqual([]);
    });

    it('flags a Latin word in Russian seed text', () => {
        expect(latinWordsIn('Реализовать feature')).toEqual(['feature']);
        expect(latinWordsIn('Проверьте API и PR')).toEqual([]);
        expect(latinWordsIn('Автоматизация GitHub: {github_event_type} для {repo} PR #{pr_number}')).toEqual([]);
    });

    it('flags a Latin word added to a label group description', () => {
        const changed = structuredClone(russianResources.translation.seedDisplay) as { labelGroups: Record<string, { description: string }> };
        changed.labelGroups.group_area.description = 'Метки product или инженерной области.';

        expect(flaggedLatinWords(seedStrings(changed))).toEqual(['seedDisplay.labelGroups.group_area.description: product']);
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

// The seed tables of the other groups are read from the backend source in the same way as the templates: the
// source text is cut at the table's start and end markers and each entry's quoted fields are matched.
const backendTable = (source: string, start: string, end: string) => {
    const from = source.indexOf(start);
    const to = source.indexOf(end, from);
    expect(from, `${start} is missing from the backend source`).toBeGreaterThanOrEqual(0);
    expect(to, `${end} is missing from the backend source`).toBeGreaterThan(from);
    return source.slice(from, to);
};
const quoted = (chunk: string, field: string) => chunk.match(new RegExp(`"${field}": "([^"]*)"`))?.[1] ?? '';

const backendLabelSeeds = () => {
    const table = backendTable(
        readFileSync(resolve(process.cwd(), '../backend/app/services/label_service.py'), 'utf8'),
        'DEFAULT_LABEL_GROUP_DEFINITIONS', 'CAPABILITY_LABEL_DESCRIPTIONS');
    const groups: Record<string, { name: string; description: string }> = {};
    const labels: Record<string, string> = {};
    for (const chunk of table.split('"seed_key": "').slice(1)) {
        const key = chunk.match(/^([^"]+)"/)?.[1] ?? '';
        groups[key] = { name: quoted(chunk, 'name'), description: quoted(chunk, 'description') };
        for (const [, slug, name] of chunk.matchAll(/\(\s*"([^"]+)",\s*"([^"]+)",\s*"#[0-9a-fA-F]+"\s*\)/g)) {
            labels[`label_${slug.replace(':', '_')}`] = name;
        }
    }
    return { groups, labels };
};

const savedViewServiceSource = () => readFileSync(resolve(process.cwd(), '../backend/app/services/saved_view_service.py'), 'utf8');

// A field is read only when its value is one plain string on its own line. Anything else gives no text, so the
// comparison fails instead of passing on part of a value.
const backendSavedViewSeeds = () => {
    const table = backendTable(savedViewServiceSource(), 'DEFAULT_SAVED_VIEW_DEFINITIONS', 'DASHBOARD_CARD_SEED_ORDER');
    const views: Record<string, { name: string; description: string }> = {};
    for (const chunk of table.split('"seed_key": "').slice(1)) {
        const line = (field: string) => chunk.match(new RegExp(`\n\\s*"${field}": "([^"\\\\]*)",\n`))?.[1] ?? '';
        views[chunk.match(/^([^"]+)"/)?.[1] ?? ''] = { name: line('name'), description: line('description') };
    }
    // A definition written as a dict literal has one view type, so one this reader does not recognise fails the count.
    // Entries built with dict(...) or unpacked from another list are not seen.
    expect(Object.keys(views)).toHaveLength([...table.matchAll(/["']view_type["']:/g)].length);
    return views;
};

// The whole table must consist of `"key": ("text", ...),` entries; anything left over fails the test.
const backendRetiredSavedViewDescriptions = () => {
    const table = backendTable(savedViewServiceSource(), 'RETIRED_SEED_DESCRIPTIONS: dict', '\n}\n');
    const retired: Record<string, string[]> = {};
    const unread = table.slice(table.indexOf('{') + 1)
        .replace(/^\s*#.*$/gm, '')
        .replace(/"([a-z0-9_-]+)":\s*\(\s*((?:"[^"\\]*"\s*,\s*)+(?:"[^"\\]*"\s*)?)\),/g, (_entry, key: string, texts: string) => {
            expect(retired[key], `${key} is listed twice`).toBeUndefined();
            retired[key] = [...texts.matchAll(/"([^"]*)"/g)].map(match => match[1]);
            return '';
        });
    expect(unread.trim()).toBe('');
    return retired;
};

const backendGithubRuleSeeds = () => {
    const source = readFileSync(resolve(process.cwd(), '../backend/app/services/github_status_automation_service.py'), 'utf8');
    const reason = source.match(/DEFAULT_REASON_TEMPLATE = \(\s*"([^"]*)"/)?.[1] ?? '';
    const field = (chunk: string, name: string) => chunk.match(new RegExp(`${name}="([^"]*)"`))?.[1] ?? '';
    return backendTable(source, 'DEFAULT_GITHUB_STATUS_AUTOMATION_RULES = [', 'DEFAULT_GITHUB_STATUS_AUTOMATION_RULE_TUPLES')
        .split('GitHubStatusAutomationRuleCreate(').slice(1).map(chunk => ({
            name: field(chunk, 'name'), description: field(chunk, 'description'), github_event_type: field(chunk, 'github_event_type'),
            from_status: field(chunk, 'from_status'), target_status: field(chunk, 'target_status'),
            reason_template: chunk.includes('reason_template=DEFAULT_REASON_TEMPLATE') ? reason : field(chunk, 'reason_template'),
        }));
};

// The whole table must consist of `"cap:x": "text",` lines; anything left over fails the test.
const backendCapabilityDescriptions = () => {
    const table = backendTable(
        readFileSync(resolve(process.cwd(), '../backend/app/services/label_service.py'), 'utf8'),
        'CAPABILITY_LABEL_DESCRIPTIONS = {', '\n}\n');
    const descriptions: Record<string, string> = {};
    const unread = table.slice(table.indexOf('{') + 1).replace(/^ {4}"(cap:[a-z0-9_-]+)": "([^"\\]*)",$/gm, (_line, slug: string, text: string) => {
        descriptions[`label_${slug.replace(':', '_')}`] = text;
        return '';
    });
    expect(unread.trim()).toBe('');
    return descriptions;
};
const skillKeysIn = (description: string) => description.slice(description.lastIndexOf(': ') + 2).replace(/\.$/, '').split(', ');

// The bundle keys use underscores where the API writes a hyphen in a seed key.
const bundleKey = (seedKey: string) => seedKey.replace(/-/g, '_');
const seededLabels = () => Object.fromEntries(Object.entries(backendLabelSeeds().labels).map(([key, name]) => [bundleKey(key), name]));
const english = englishResources.translation.seedDisplay;
const russian = russianResources.translation.seedDisplay;

describe('seeded label group text', () => {
    it('keeps each baseline equal to the backend seed', () => {
        expect(Object.keys(backendLabelSeeds().groups)).toHaveLength(5);
        expect(labelGroupBaselines).toEqual(backendLabelSeeds().groups);
    });

    it('keeps the English resource equal to the backend seed', () => {
        expect(english.labelGroups).toEqual(backendLabelSeeds().groups);
    });

    it('has a Russian entry with a name and a description for every seeded group', () => {
        for (const key of Object.keys(backendLabelSeeds().groups)) {
            const entry = (russian.labelGroups as Record<string, { name?: string; description?: string } | undefined>)[key];
            expect(entry?.name, key).toBeTruthy();
            expect(entry?.description, key).toBeTruthy();
        }
    });
});

describe('seeded label text', () => {
    it('keeps each baseline equal to the backend seed', () => {
        expect(Object.keys(seededLabels()).length).toBeGreaterThan(20);
        expect(labelBaselines).toEqual(seededLabels());
    });

    it('keeps the English resource equal to the backend seed', () => {
        expect(Object.fromEntries(Object.entries(english.labels).map(([key, entry]) => [key, entry.name]))).toEqual(seededLabels());
    });

    it('has a Russian name for every seeded label', () => {
        for (const key of Object.keys(seededLabels())) {
            expect((russian.labels as Record<string, { name?: string } | undefined>)[key]?.name, key).toBeTruthy();
        }
    });
});

describe('seeded saved view text', () => {
    it('keeps each baseline equal to the backend seed', () => {
        expect(Object.keys(backendSavedViewSeeds()).length).toBeGreaterThan(8);
        expect(savedViewBaselines).toEqual(backendSavedViewSeeds());
    });

    it('keeps each retired description equal to the backend list', () => {
        expect(Object.keys(backendRetiredSavedViewDescriptions()).length).toBeGreaterThan(0);
        expect(retiredSavedViewDescriptions).toEqual(backendRetiredSavedViewDescriptions());
    });

    // The baseline decides whether a stored value is translated, so it must equal the seed; the English display text
    // may use the product vocabulary instead of the seed wording, but every seeded view needs it.
    it('has English display text with a name and a description for every seeded view', () => {
        for (const key of Object.keys(backendSavedViewSeeds())) {
            const entry = (english.savedViews as Record<string, { name?: string; description?: string } | undefined>)[key];
            expect(entry?.name, key).toBeTruthy();
            expect(entry?.description, key).toBeTruthy();
        }
    });

    it('has a Russian entry with a name and a description for every seeded view', () => {
        for (const key of Object.keys(backendSavedViewSeeds())) {
            const entry = (russian.savedViews as Record<string, { name?: string; description?: string } | undefined>)[key];
            expect(entry?.name, key).toBeTruthy();
            expect(entry?.description, key).toBeTruthy();
        }
    });
});

describe('seeded saved view display', () => {
    afterEach(async () => {
        await changeAppLanguage('en');
    });

    type Texts = Record<string, { name: string; description: string }>;
    const view = (seed_key: string | null, name: string, description: string | null) => ({ seed_key, name, description }) as SavedView;

    it.each([['en', english], ['ru', russian]] as const)('shows current and retired defaults in product terms in %s', async (language, bundle) => {
        await changeAppLanguage(language);
        const seeds = backendSavedViewSeeds();
        const translated = bundle.savedViews as Texts;

        for (const [key, seed] of Object.entries(seeds)) {
            for (const description of [seed.description, ...(backendRetiredSavedViewDescriptions()[key] ?? [])]) {
                expect(savedViewDisplay(view(key, seed.name, description)), `${key}: ${description}`)
                    .toEqual({ name: translated[key].name, description: translated[key].description });
            }
        }
    });

    it.each(['en', 'ru'] as const)('keeps every other description as stored in %s', async language => {
        await changeAppLanguage(language);
        const retired = backendRetiredSavedViewDescriptions();

        for (const [key, texts] of Object.entries(retired)) {
            const other = Object.entries(retired).find(([candidate]) => candidate !== key)![1][0];
            for (const text of texts) {
                for (const description of [`${text} `, text.slice(0, -1), text.toLowerCase(), 'Ours to watch.', other, '', null]) {
                    expect(savedViewDisplay(view(key, 'Our view', description)), `${key}: ${description}`)
                        .toEqual({ name: 'Our view', description });
                }
                for (const seedKey of [null, 'not_a_seed']) {
                    expect(savedViewDisplay(view(seedKey, 'Our view', text))).toEqual({ name: 'Our view', description: text });
                }
            }
        }
    });
});

describe('seeded GitHub rule text', () => {
    const baselines = githubRuleBaselines.map(rule => ({ name: rule.name, description: rule.description, github_event_type: rule.github_event_type,
        from_status: rule.from_status, target_status: rule.target_status, reason_template: rule.reason_template }));
    const seeds = () => backendGithubRuleSeeds().map(({ name, description, github_event_type, from_status, target_status, reason_template }) => (
        { name, description, github_event_type, from_status, target_status, reason_template }));

    it('keeps each baseline equal to the backend seed, in the same order', () => {
        expect(seeds()).toHaveLength(2);
        expect(baselines).toEqual(seeds());
    });

    it('keeps the English resource equal to the backend seed', () => {
        githubRuleBaselines.forEach((baseline, index) => {
            const entry = (english.githubRules as Record<string, { name: string; description: string; reason_template: string }>)[baseline.seedKey];
            const seed = seeds()[index];
            expect(entry, baseline.seedKey).toEqual({ name: seed.name, description: seed.description, reason_template: seed.reason_template });
        });
    });

    it('has a Russian entry with a name, a description and a reason template for every seeded rule', () => {
        for (const baseline of githubRuleBaselines) {
            const entry = (russian.githubRules as Record<string, { name?: string; description?: string; reason_template?: string } | undefined>)[baseline.seedKey];
            expect(entry?.name, baseline.seedKey).toBeTruthy();
            expect(entry?.description, baseline.seedKey).toBeTruthy();
            expect(entry?.reason_template, baseline.seedKey).toBeTruthy();
        }
    });
});

describe('seeded capability description', () => {
    afterEach(async () => {
        await changeAppLanguage('en');
    });

    type Texts = Record<string, { name: string; description?: string }>;
    const bundles = () => [['en', english.labels as Texts], ['ru', russian.labels as Texts]] as const;
    const label = (seed_key: string | null, description: string | null, name = 'Ours') => ({ seed_key, name, description });

    it('keeps a baseline for every description the server seeds, equal to it', () => {
        expect(Object.keys(backendCapabilityDescriptions()).length).toBeGreaterThan(3);
        expect(labelDescriptionBaselines).toEqual(backendCapabilityDescriptions());
    });

    it('has English text equal to the seed and Russian text that names the same skills', () => {
        for (const [key, seed] of Object.entries(backendCapabilityDescriptions())) {
            expect((english.labels as Texts)[key].description, key).toBe(seed);
            const translated = (russian.labels as Texts)[key]?.description ?? '';
            expect(translated, key).toMatch(/[А-Яа-яЁё]/);
            expect(skillKeysIn(translated), key).toEqual(skillKeysIn(seed));
        }
    });

    it.each(['en', 'ru'] as const)('shows an untouched default in the reader\'s language in %s', async language => {
        await changeAppLanguage(language);
        const texts = Object.fromEntries(bundles())[language];

        for (const [key, seed] of Object.entries(backendCapabilityDescriptions())) {
            expect(labelDisplay(label(key, seed)).description, key).toBe(texts[key].description);
        }
    });

    it.each(['en', 'ru'] as const)('keeps every other description word for word in %s', async language => {
        await changeAppLanguage(language);

        for (const [key, seed] of Object.entries(backendCapabilityDescriptions())) {
            const other = Object.entries(backendCapabilityDescriptions()).find(([candidate]) => candidate !== key)![1];
            // One character less, more or different; a default that a later version words otherwise; another label's default.
            for (const text of [seed.slice(0, -1), `${seed} `, seed.toLowerCase(), `${seed} It now says more.`, 'Our own words.', other, '']) {
                expect(labelDisplay(label(key, text)).description, `${key}: ${text}`).toBe(text);
            }
            expect(labelDisplay(label(key, null)).description).toBeNull();
            for (const seedKey of [null, 'label_cap_review', 'label_bug']) {
                expect(labelDisplay(label(seedKey, seed)).description, `${seedKey}: ${key}`).toBe(seed);
            }
        }
    });

    it('never translates a name that a person chose', async () => {
        await changeAppLanguage('ru');

        expect(labelDisplay(label('label_cap_code', backendCapabilityDescriptions().label_cap_code, 'Our code')).name).toBe('Our code');
        expect(labelDisplay(label(null, null, 'Code')).name).toBe('Code');
    });
});
