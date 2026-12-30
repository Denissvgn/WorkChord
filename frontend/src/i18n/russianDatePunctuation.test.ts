/// <reference types="node" />

import { readdirSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { findDoubledStops } from '../test/datedText';
import { formatDateTime } from '../utils/formatDate';
import i18n, { ensureLanguageResources } from './i18n';
import { russianResources } from './resources.ru';

const flatten = (value: unknown, prefix = ''): [string, string][] => (
    value && typeof value === 'object' && !Array.isArray(value)
        ? Object.entries(value as Record<string, unknown>).flatMap(([key, child]) => flatten(child, prefix ? `${prefix}.${key}` : key))
        : typeof value === 'string' ? [[prefix, value]] : []
);
const russian = Object.fromEntries(flatten(russianResources.translation));

const root = resolve(process.cwd(), 'src');
const sources = (dir: string): string[] => readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return entry.name === 'test' || entry.name === 'i18n' ? [] : sources(path);
    return /\.tsx?$/.test(path) && !/\.(test|fixture|d)\./.test(path) ? [relative(root, path)] : [];
});

// The check type-checks the source, which takes far longer than an ordinary test on a busy machine.
const TIMEOUT = 120_000;

const HEAD = `
import { useTranslation } from 'react-i18next';
import { formatDate, formatDateTime } from './utils/formatDate';
`;

describe('Russian texts around dates', () => {
    it('never put a full stop after a short date, which already ends in one', () => {
        const report = findDoubledStops(sources(root), russian);
        expect(report.offences).toEqual([]);
        // The check has to see the dates it guards, or an empty list would mean nothing.
        expect(report.dated).toEqual(expect.arrayContaining([
            'capacity.quota.issue.supplier_quota_drift.body resets',
            'capacity.quota.issue.supplier_quota_shared_overcommit.body resets',
            'domain.approvalApprovedBy date',
            'domain.postponedSince date',
            'gantt.openScheduledTask end',
            'gantt.taskBarSummary end',
            'plan.page.closedReleasedHours date',
            'plan.page.closedUnknownHours date',
        ]));
    }, TIMEOUT);

    it('finds a planted stop in every kind of bundle, however the date reaches the text', () => {
        // Each key lives in a different dictionary; the stop is added to its real text.
        const planted = {
            'domain.metOn': '{{date}}',
            'plan.page.closedReleasedHours': '{{date}}',
            'surfaces.projectDetail.targetValue': '{{date}}',
            'teamwork.readersConnected': '{{date}}',
            'quotaAdmin.agents.sessionLimitedUntil': '{{at}}',
            'planSchedule.keptDatesRange': '{{end}}',
            'modelCards.effectiveOn': '{{date}}',
            'modelCards.benchmarkAsOf': '{{date}}',
            'modelCards.benchmarkMeta': '{{when}}',
            'capacity.quota.issue.supplier_quota_drift.body': '{{resets}}',
            'overview.purpose.iteration': '{{end}}',
        };
        const texts = { ...russian };
        for (const [key, placeholder] of Object.entries(planted)) {
            expect(texts[key]).toContain(placeholder);
            texts[key] = texts[key].replace(`${placeholder})`, placeholder).replace(placeholder, `${placeholder}.`);
        }
        const report = findDoubledStops([], texts, { 'planted.tsx': `${HEAD}
const range = (value: string) => ({ start: formatDate(value), end: formatDate(value) });
const Line = ({ when }: { when: string }) => {
    const { t } = useTranslation();
    return <p>{t('teamwork.readersConnected', { date: when })}</p>;
};
export const Planted = ({ value, code }: { value: string; code: string }) => {
    const { t, i18n } = useTranslation();
    const resets = value ? formatDate(value, i18n.language) : '';
    const dates = range(value);
    const show = (day: string) => formatDate(day);
    const base = \`capacity.quota.issue.\${code}\`;
    return <>
        {t('domain.metOn', { date: formatDate(value) })}
        {t('plan.page.closedReleasedHours', { date: resets, hours: 1 })}
        {t('surfaces.projectDetail.targetValue', { date: [value].map(day => show(day)).join(', ') })}
        <Line when={formatDate(value)} />
        {t('planSchedule.keptDatesRange', range(value))}
        {t('quotaAdmin.agents.sessionLimitedUntil', { at: value || formatDate(value) })}
        {t(value ? 'modelCards.effectiveOn' : 'modelCards.effectiveUntil', { date: show(value) })}
        {t('modelCards.benchmarkMeta', { source: value, when: t('modelCards.benchmarkAsOf', { date: resets }) })}
        {t(\`\${base}.body\`, { resets })}
        {t('overview.purpose.iteration', { project: value, ...dates })}
    </>;
};
` });
        for (const [key, placeholder] of Object.entries(planted)) {
            expect(report.offences.filter(offence => offence.startsWith(`${key}: a stop after ${placeholder}`)), key).not.toEqual([]);
        }
    }, TIMEOUT);

    it('finds a stop that code adds, and a date it cannot follow to a text', () => {
        const report = findDoubledStops([], russian, { 'planted.tsx': `${HEAD}
export const Planted = ({ value, name }: { value: string; name: string }) => {
    const { t } = useTranslation();
    const day = formatDate(value);
    return <>
        <p>{\`\${day}. \${name}\`}</p>
        <p>{day + '.'}</p>
        <p>{[day].join('. ')}</p>
        <p>{formatDate(value)}.</p>
        <p>{t(name, { date: day })}</p>
    </>;
};
` });
        expect(report.offences.filter(offence => offence.endsWith('code puts a stop after a date'))).toHaveLength(4);
        expect(report.offences.filter(offence => offence.includes('cannot name'))).toHaveLength(1);
    }, TIMEOUT);

    it('keeps the stop after a date with a time, which ends in the zone name', async () => {
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        const at = formatDateTime('2026-05-05T09:05:00Z', 'ru');
        expect(i18n.t('surfaces.releaseDetail.archivedBanner', { date: at }))
            .toBe('В архиве с 5 мая 2026 г. 9:05 UTC. Автоматизация никогда не выбирает этот релиз.');
        expect(i18n.t('agentTeamSetup.statusScopes.lastConfirmed', { date: at }))
            .toBe('Последнее подтверждение: 5 мая 2026 г. 9:05 UTC.');
        expect(i18n.t('deliveryAnalytics.observedWindow', { start: at, end: at }))
            .toBe('Окно наблюдения: 5 мая 2026 г. 9:05 UTC — 5 мая 2026 г. 9:05 UTC. История использует область, записанную в момент события.');
    });

    it('leaves other stops alone', () => {
        const texts = {
            ...russian,
            // Free text, a URL, a decimal, an abbreviation and both ellipses, none straight after a date.
            'domain.metOn': 'Версия 2.5.. См. https://example.test/{{path}}. и т. д.… ({{date}}). «{{date}}». {{date}}... {{date}}…',
            'plan.page.closedReleasedHours': 'Освобождено часов: {{hours}}. Готово: {{name}}.. {{date}} — всё.',
        };
        const report = findDoubledStops([], texts, { 'planted.tsx': `${HEAD}
export const Planted = ({ value, name, share }: { value: string; name: string; share: number }) => {
    const { t } = useTranslation();
    return <>
        {t('domain.metOn', { date: formatDate(value), path: name })}
        {t('plan.page.closedReleasedHours', { date: formatDate(value), hours: share.toFixed(2), name })}
        {t('domain.postponedSince', { date: name })}
        <p>{\`\${formatDateTime(value)}.\`}</p>
        <p>{\`\${formatDate(value)} (\${name}).\`}</p>
        <p>May 5, 2026. Done.</p>
    </>;
};
` });
        expect(report.offences).toEqual([]);
    }, TIMEOUT);
});
