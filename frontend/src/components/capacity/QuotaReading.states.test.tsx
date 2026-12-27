import { act, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { changeAppLanguage } from '../../i18n/i18n';
import { confirmedLocalIdentity } from '../../test/identityFixtures';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { QuotaObservation } from '../../types/supplierQuota';
import { formatReadingTime } from '../team/quotaAdminModel';
import { QuotaReading } from './QuotaReading';

/**
 * Every state and reason the server sends, with the words each form must say. The expected words are
 * written out here, not read from the bundles, so that a changed sentence is noticed.
 */
const NOW = '2026-12-25T06:00:00Z';
const clock = (minutes: number) => new Date(Date.parse(NOW) + minutes * 60_000).toISOString();
const RESET = '2026-12-28T00:00:00Z';

const reading = (overrides: Partial<QuotaObservation> = {}): QuotaObservation => ({
    state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured', observed_at: clock(-10),
    age_seconds: 600, expires_at: clock(60), resets_at: RESET, window_key: 'weekly', revision: 3, next_action: 'none', ...overrides,
});
const nothingRead = { confidence: 'none' as const, source: null, observed_at: null, age_seconds: null, expires_at: null,
    resets_at: null, revision: null };
const booked = { confidence: 'booked' as const, source: null, observed_at: null, age_seconds: null, expires_at: null,
    window_key: 'month' };
const source = (reason: string): Partial<QuotaObservation> => ({ state: 'unavailable', reason, ...nothingRead, window_key: null,
    next_action: 'link_account' });

interface Words { full: string[]; line: string }
interface Row { row: string; observation: QuotaObservation | null; en: Words; ru: Words }

const M = { en: 'percent of the window, measured by the agent', ru: 'процент окна, измерено агентом' };
const B = { en: 'money, from WorkChord’s own cost bookings', ru: 'деньги, по учёту расходов самого WorkChord' };
const SEEN = { en: 'Saved reading from 10 minutes ago: {seen}', ru: 'Сохранённое показание, 10 минут назад: {seen}' };
const CMD = 'workchord-iteration quota-check --report';
const OPEN_LINK = { en: 'Open quotas', ru: 'Открыть квоты' };
const NEXT = {
    newer: {
        en: 'A newer figure counts once it is recorded: with this command, or entered in Team, Quotas.',
        ru: 'Новое значение учитывается только после записи: этой командой или в разделе «Команда → Квоты».',
    },
    report: {
        en: 'Next: the worker records a reading with this command. If the runtime cannot be read, an admin enters the usage in Team, Quotas.',
        ru: 'Далее: исполнитель записывает показание этой командой. Если получить данные из среды агента не удаётся, администратор вводит расход в разделе «Команда → Квоты».',
    },
    link: {
        en: 'Next: the operator links the supplier account or approves free local work in Team, Quotas.',
        ru: 'Далее: оператор привязывает аккаунт поставщика или разрешает бесплатную локальную работу в разделе «Команда → Квоты».',
    },
    cost: {
        en: 'Next: the PM asks an admin to review the cost total and the agent’s share in Team, Quotas.',
        ru: 'Далее: PM просит администратора проверить лимит расходов и долю агента в разделе «Команда → Квоты».',
    },
    reset: {
        en: 'Next: the PM waits for the reset or plans the work on another supplier. A lower live figure is recorded with this command.',
        ru: 'Далее: PM ждёт сброса или планирует работу на другого поставщика. Если текущее значение ниже, запишите его этой командой.',
    },
    hold: {
        en: 'Next: the PM waits for the hold to end or plans the work on another supplier.',
        ru: 'Далее: PM ждёт окончания приостановки или планирует работу на другого поставщика.',
    },
    session: {
        en: 'Next: the worker waits for the limit to end, then records a reading with this command.',
        ru: 'Далее: исполнитель ждёт окончания лимита и записывает показание этой командой.',
    },
};
const WAITS = {
    open: {
        en: 'This reading holds no work. WorkChord cannot know whether the provider shows more use since this reading. Compare the live figure before dispatch.',
        ru: 'Это показание не удерживает работу. WorkChord не может знать, не показывает ли поставщик уже больший расход. Перед отправкой сравните с текущим значением.',
    },
    booked: { en: 'This reading holds no work. No provider reading is needed.', ru: 'Это показание не удерживает работу. Показание поставщика не требуется.' },
    newReading: { en: 'Dispatch of new work is on hold until a new reading.', ru: 'Отправка новой работы приостановлена до нового показания.' },
    held: { en: 'Dispatch of new work is on hold.', ru: 'Отправка новой работы приостановлена.' },
    usedUp: {
        en: 'Dispatch of new work is on hold until the window resets, {end}. Then a new reading is needed.',
        ru: 'Отправка новой работы приостановлена до сброса окна: {end}. Затем нужно новое показание.',
    },
    earlier: {
        en: 'Dispatch of new work is on hold until {end}: the window reset early, and the hold of the old window stays. No reading ends it sooner. Then a valid reading is needed.',
        ru: 'Отправка новой работы приостановлена до {end}: окно сброшено раньше срока, а приостановка прежнего окна действует. Никакое показание не снимет её раньше. Затем нужно действующее показание.',
    },
    reserved: {
        en: 'Estimates of running work take the rest. Dispatch of new work is on hold until a new reading leaves room.',
        ru: 'Остаток занят оценками выполняемой работы. Отправка новой работы приостановлена, пока новое показание не освободит квоту.',
    },
    cost: {
        en: 'The cost total or the agent’s share has no room for new work. Dispatch of new work is on hold.',
        ru: 'В общем лимите расходов или в доле агента не осталось места для новой работы. Отправка новой работы приостановлена.',
    },
    session: {
        en: 'Dispatch to this agent is on hold until {end}, and then a new report from it or an admin’s entry is still needed. This limit holds no other agent, and the account’s reading can still be current.',
        ru: 'Отправка работы этому агенту приостановлена до {end}, и после этого всё ещё нужен его новый отчёт или показание, введённое администратором. Других агентов этот лимит не удерживает, и показание аккаунта может по-прежнему действовать.',
    },
    sessionBooked: {
        en: 'Dispatch to this agent is on hold until {end}. This limit holds no other agent.',
        ru: 'Отправка работы этому агенту приостановлена до {end}. Других агентов этот лимит не удерживает.',
    },
    sessionEnded: {
        en: 'Dispatch to this agent is on hold until a new reading from it or an admin’s entry is recorded. Other agents are not held by this.',
        ru: 'Отправка работы этому агенту приостановлена, пока не будет записано его новое показание или показание, введённое администратором. Других агентов это не удерживает.',
    },
    restricted: { en: 'Ask someone with planning access about the quota.', ru: 'Спросите о квоте того, у кого есть доступ к планированию.' },
    unknown: {
        en: 'WorkChord sent no evidence about this reading. Do not treat it as current.',
        ru: 'WorkChord не прислал сведений об этом показании. Не считайте его действующим.',
    },
    ended: {
        en: 'The answer ran out while the page was open. WorkChord is asked again; until it answers, do not treat this reading as current.',
        ru: 'Данные устарели, пока страница была открыта. Отправлен повторный запрос; до ответа не считайте это показание действующим.',
    },
};

const STATE = {
    current: { en: 'Reading current', ru: 'Показание действует' },
    booked: { en: 'Within the cost limit', ru: 'В пределах лимита стоимости' },
    expired: { en: 'Reading too old', ru: 'Показание устарело' },
    reset: { en: 'Not read since the reset', ru: 'После сброса не считывалось' },
    unavailable: { en: 'No usable reading', ru: 'Нет пригодного показания' },
    exhausted: { en: 'Quota used up', ru: 'Квота исчерпана' },
    paused: { en: 'Session limit running', ru: 'Действует лимит сессии' },
    sessionEnded: { en: 'Session limit ended, no new reading', ru: 'Лимит сессии закончился, нового показания нет' },
    none: { en: 'No supplier limit', ru: 'Без лимита поставщика' },
    restricted: { en: 'Quota evidence hidden from you', ru: 'Сведения о квоте вам недоступны' },
    unknown: { en: 'Reading not known', ru: 'Показание неизвестно' },
    ended: { en: 'Validity ended, not confirmed', ru: 'Срок действия истёк, не подтверждено' },
};
const AGO = { en: '10 minutes ago', ru: '10 минут назад' };

type Lang = 'en' | 'ru';
const both = (make: (lang: Lang) => Words) => ({ en: make('en'), ru: make('ru') });
const L = {
    counts: { en: 'Counts until {end}', ru: 'Действует до {end}' },
    stopped: { en: 'Stopped counting {end}', ru: 'Перестало действовать {end}' },
    limitEnds: { en: 'Session limit ends {end}', ru: 'Лимит сессии закончится {end}' },
    holdUntil: { en: 'Work on hold until {end}', ru: 'Работа приостановлена до {end}' },
    resets: { en: 'Window resets {reset}', ru: 'Окно обновится {reset}' },
    assumed: { en: 'Next reset, assumed {reset}', ru: 'Следующий сброс (предположительно) {reset}' },
    total: { en: 'Cost total resets {reset}', ru: 'Сумма расходов обнулится {reset}' },
    newNeeded: { en: ', then a new reading is needed', ru: ', затем нужно новое показание' },
    validNeeded: { en: ', then a valid reading is needed', ru: ', затем нужно действующее показание' },
    reportNeeded: {
        en: ', then a new report from the agent or an admin’s entry is needed', ru: ', затем нужен новый отчёт агента или показание администратора',
    },
    needed: { en: 'A new reading is needed', ru: 'Нужно новое показание' },
    onHold: { en: 'Work on hold', ru: 'Работа приостановлена' },
};

/** A source that cannot be used: no time, the reason, and the operator. */
const unusable = (row: string, reason: string, why: { en: string; ru: string }): Row => ({
    row, observation: reading(source(reason)),
    ...both(lang => ({
        full: [STATE.unavailable[lang], `${why[lang]} ${WAITS.held[lang]}`, NEXT.link[lang], OPEN_LINK[lang]],
        line: STATE.unavailable[lang],
    })),
});

const holdFor = (row: string, reason: string): Row => ({
    row,
    observation: reading({ state: 'exhausted', reason, ...booked, resets_at: '2027-01-01T00:00:00Z', next_action: 'review_cost_limit' }),
    ...both(lang => ({
        full: [`${STATE.exhausted[lang]} · ${B[lang]}`, L.total[lang], WAITS.cost[lang], NEXT.cost[lang], OPEN_LINK[lang]],
        line: `${STATE.exhausted[lang]} · ${L.total[lang]}`,
    })),
});

const ROWS: Row[] = [
    {
        row: '1 current, newer reading unknown', observation: reading(),
        ...both(lang => ({
            full: [`${STATE.current[lang]} · ${M[lang]}`, SEEN[lang], L.counts[lang], L.resets[lang], WAITS.open[lang], NEXT.newer[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.current[lang]} · ${AGO[lang]} · ${L.resets[lang]}`,
        })),
    },
    {
        row: '2 current, booked cost', observation: reading({ reason: null, ...booked, resets_at: '2027-01-01T00:00:00Z' }),
        ...both(lang => ({
            full: [`${STATE.booked[lang]} · ${B[lang]}`, L.total[lang], WAITS.booked[lang]],
            line: `${STATE.booked[lang]} · ${L.total[lang]}`,
        })),
    },
    {
        row: '3 expired', observation: reading({ state: 'expired', reason: 'quota_reading_expired', observed_at: clock(-4320),
            age_seconds: 3 * 86_400, expires_at: clock(-2880), next_action: 'report_reading' }),
        ...both(lang => ({
            full: [`${STATE.expired[lang]} · ${M[lang]}`,
                lang === 'en' ? 'Saved reading from 3 days ago: {seen}' : 'Сохранённое показание, 3 дня назад: {seen}',
                L.stopped[lang], L.resets[lang], WAITS.newReading[lang], NEXT.report[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.expired[lang]} · ${lang === 'en' ? '3 days ago' : '3 дня назад'} · ${L.resets[lang]}`,
        })),
    },
    {
        row: '4 reset', observation: reading({ state: 'reset', reason: 'quota_window_reset', confidence: 'assumed', source: 'window_reset',
            observed_at: null, age_seconds: null, expires_at: null, next_action: 'report_reading' }),
        ...both(lang => ({
            full: [`${STATE.reset[lang]} · ${lang === 'en' ? 'assumed after the reset, not read' : 'предположение после сброса, не считано'}`,
                L.assumed[lang], WAITS.newReading[lang], NEXT.report[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.reset[lang]} · ${L.assumed[lang]}`,
        })),
    },
    {
        row: '5 never read', observation: reading({ state: 'unavailable', reason: 'quota_not_measured', ...nothingRead,
            next_action: 'report_reading' }),
        ...both(lang => ({
            full: [STATE.unavailable[lang],
                `${lang === 'en' ? 'No reading was ever recorded.' : 'Показание ни разу не записывалось.'} ${WAITS.held[lang]}`,
                NEXT.report[lang], CMD, OPEN_LINK[lang]],
            line: STATE.unavailable[lang],
        })),
    },
    unusable('6 account disabled', 'supplier_account_disabled', { en: 'The supplier account is disabled.', ru: 'Аккаунт поставщика отключён.' }),
    unusable('7 no model binding', 'model_binding_missing', { en: 'The agent has no model binding.', ru: 'У агента нет привязки модели.' }),
    unusable('8 no account', 'supplier_account_not_set', { en: 'The agent has no supplier account.', ru: 'У агента нет аккаунта поставщика.' }),
    unusable('9 unlinked', 'supplier_account_unlinked', {
        en: 'The agent was unlinked from its supplier account.', ru: 'Агент отвязан от аккаунта поставщика.' }),
    unusable('10 several accounts', 'supplier_account_ambiguous', {
        en: 'The model’s agents draw on several accounts.', ru: 'Агенты этой модели используют разные аккаунты.' }),
    unusable('11 no window', 'window_not_applicable', {
        en: 'No quota window covers this model.', ru: 'Ни одно окно квоты не относится к этой модели.' }),
    unusable('12 local work not approved', 'quota_local_approval_required', {
        en: 'Free local work is not approved for this agent.', ru: 'Бесплатная локальная работа этому агенту не разрешена.' }),
    {
        row: '13 no cost allocation', observation: reading({ state: 'unavailable', reason: 'agent_cost_allocation_missing', ...booked,
            resets_at: '2027-01-01T00:00:00Z', next_action: 'review_cost_limit' }),
        ...both(lang => ({
            full: [`${STATE.unavailable[lang]} · ${B[lang]}`, L.total[lang],
                `${lang === 'en' ? 'The agent has no share of the cost total.' : 'Агенту не выделена доля лимита расходов.'} ${WAITS.held[lang]}`,
                NEXT.cost[lang], OPEN_LINK[lang]],
            line: `${STATE.unavailable[lang]} · ${L.total[lang]}`,
        })),
    },
    {
        row: '14 used-up window', observation: reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: clock(90),
            resets_at: clock(90), next_action: 'wait_for_reset' }),
        ...both(lang => ({
            full: [`${STATE.exhausted[lang]} · ${M[lang]}`, SEEN[lang], WAITS.usedUp[lang], NEXT.reset[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.exhausted[lang]} · ${AGO[lang]} · ${L.holdUntil[lang]}${L.newNeeded[lang]}`,
        })),
    },
    {
        row: '15 hold left of an early reset', observation: reading({ state: 'exhausted', reason: 'supplier_quota_exhausted',
            expires_at: clock(90), next_action: 'wait_for_reset' }),
        ...both(lang => ({
            full: [`${STATE.exhausted[lang]} · ${M[lang]}`, SEEN[lang], L.resets[lang], WAITS.earlier[lang], NEXT.hold[lang], OPEN_LINK[lang]],
            line: `${STATE.exhausted[lang]} · ${AGO[lang]} · ${L.holdUntil[lang]}${L.validNeeded[lang]}`,
        })),
    },
    {
        row: '16 reserved by open work', observation: reading({ state: 'exhausted', reason: 'quota_reserved_by_open_work',
            observed_at: clock(-180), age_seconds: 10_800, expires_at: clock(1260), next_action: 'report_reading' }),
        ...both(lang => ({
            full: [`${STATE.exhausted[lang]} · ${M[lang]}`,
                lang === 'en' ? 'Saved reading from 3 hours ago: {seen}' : 'Сохранённое показание, 3 часа назад: {seen}',
                L.resets[lang], WAITS.reserved[lang], NEXT.report[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.exhausted[lang]} · ${lang === 'en' ? '3 hours ago' : '3 часа назад'} · ${L.needed[lang]}`,
        })),
    },
    holdFor('17 cost total reached', 'supplier_cost_limit_reached'),
    holdFor('18 agent share reached', 'agent_cost_allocation_reached'),
    {
        // A month's figure that a person entered carries its time; cost booked by WorkChord has none.
        row: '17 cost total reached, the figure entered by a person', observation: reading({ state: 'exhausted',
            reason: 'supplier_cost_limit_reached', ...booked, source: 'person', observed_at: clock(-10), age_seconds: 600,
            resets_at: '2027-01-01T00:00:00Z', next_action: 'review_cost_limit' }),
        ...both(lang => ({
            full: [`${STATE.exhausted[lang]} · ${B[lang]}`, SEEN[lang], L.total[lang], WAITS.cost[lang], NEXT.cost[lang], OPEN_LINK[lang]],
            line: `${STATE.exhausted[lang]} · ${AGO[lang]} · ${L.total[lang]}`,
        })),
    },
    {
        row: '19 session limit', observation: reading({ state: 'paused', reason: 'session_limited', expires_at: clock(120),
            next_action: 'wait_for_session' }),
        ...both(lang => ({
            full: [`${STATE.paused[lang]} · ${M[lang]}`, SEEN[lang], L.limitEnds[lang], L.resets[lang], WAITS.session[lang], NEXT.session[lang], CMD],
            line: `${STATE.paused[lang]} · ${AGO[lang]} · ${L.limitEnds[lang]}${L.reportNeeded[lang]}`,
        })),
    },
    {
        // The figures and times stay those of the saved reading. Only the clock has ended the limit.
        row: '19a session limit that has ended', observation: reading({ state: 'reset', reason: 'session_limited', expires_at: null,
            next_action: 'report_reading' }),
        ...both(lang => ({
            full: [`${STATE.sessionEnded[lang]} · ${M[lang]}`, SEEN[lang], L.resets[lang], WAITS.sessionEnded[lang], NEXT.report[lang],
                CMD, OPEN_LINK[lang]],
            line: `${STATE.sessionEnded[lang]} · ${AGO[lang]} · ${L.resets[lang]}`,
        })),
    },
    {
        row: '20 session limit of an API agent', observation: reading({ state: 'paused', reason: 'session_limited', ...booked,
            expires_at: clock(120), resets_at: '2027-01-01T00:00:00Z', next_action: 'wait_for_session' }),
        ...both(lang => ({
            full: [`${STATE.paused[lang]} · ${B[lang]}`, L.limitEnds[lang], L.total[lang], WAITS.sessionBooked[lang], NEXT.session[lang], CMD],
            line: `${STATE.paused[lang]} · ${L.limitEnds[lang]}`,
        })),
    },
    {
        row: '21 free local work', observation: reading({ state: 'not_applicable', reason: 'free_local', ...nothingRead, window_key: null }),
        ...both(lang => ({
            full: [STATE.none[lang], lang === 'en' ? 'Approved free local work: no subscription window.' : 'Разрешённая бесплатная локальная работа: окна подписки нет.'],
            line: STATE.none[lang],
        })),
    },
    {
        row: '22 local model', observation: reading({ state: 'not_applicable', reason: 'local_model', ...nothingRead, window_key: null }),
        ...both(lang => ({
            full: [STATE.none[lang], lang === 'en' ? 'A local model: no subscription window.' : 'Локальная модель: окна подписки нет.'],
            line: STATE.none[lang],
        })),
    },
    {
        row: '23 restricted', observation: reading({ state: 'restricted', reason: null, ...nothingRead, window_key: null }),
        ...both(lang => ({ full: [STATE.restricted[lang], WAITS.restricted[lang]], line: STATE.restricted[lang] })),
    },
    {
        row: '24 no observation', observation: null,
        ...both(lang => ({ full: [STATE.unknown[lang], WAITS.unknown[lang]], line: STATE.unknown[lang] })),
    },
    {
        row: '25 exhausted for an unknown reason', observation: reading({ state: 'exhausted', reason: 'some_new_reason',
            expires_at: clock(90), next_action: 'wait_for_reset' }),
        ...both(lang => ({
            full: [`${STATE.exhausted[lang]} · ${M[lang]}`, SEEN[lang], WAITS.held[lang], NEXT.reset[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.exhausted[lang]} · ${AGO[lang]} · ${L.onHold[lang]}`,
        })),
    },
    {
        row: '26 paused for an unknown reason', observation: reading({ state: 'paused', reason: 'some_new_reason',
            expires_at: clock(90), next_action: 'wait_for_session' }),
        ...both(lang => ({
            full: [`${STATE.paused[lang]} · ${M[lang]}`, SEEN[lang], WAITS.held[lang], NEXT.session[lang], CMD],
            line: `${STATE.paused[lang]} · ${AGO[lang]} · ${L.onHold[lang]}`,
        })),
    },
    {
        row: '27 current for an unknown reason', observation: reading({ reason: 'some_new_reason' }),
        ...both(lang => ({
            full: [`${STATE.current[lang]} · ${M[lang]}`, SEEN[lang], WAITS.open[lang], NEXT.newer[lang], CMD, OPEN_LINK[lang]],
            line: `${STATE.current[lang]} · ${AGO[lang]}`,
        })),
    },
];

/** A reading whose time passes on the open page: no end of a hold, no next step, nothing promised. */
const ranOut = (row: string, observation: QuotaObservation, kept: (lang: Lang) => string[], lineEnd: (lang: Lang) => string | null,
    confidence = M, seen = true): Row => ({
    row, observation,
    ...both(lang => ({
        full: [`${STATE.ended[lang]} · ${confidence[lang]}`,
            ...(seen ? [lang === 'en' ? 'Saved reading from 12 minutes ago: {seen}' : 'Сохранённое показание, 12 минут назад: {seen}'] : []),
            ...kept(lang), WAITS.ended[lang]],
        line: [STATE.ended[lang], seen ? (lang === 'en' ? '12 minutes ago' : '12 минут назад') : null, lineEnd(lang)].filter(Boolean).join(' · '),
    })),
});

const RAN_OUT: Row[] = [
    ranOut('E1 current', reading({ expires_at: clock(1) }), lang => [L.counts[lang], L.resets[lang]], lang => L.resets[lang]),
    ranOut('E2 session limit', reading({ state: 'paused', reason: 'session_limited', expires_at: clock(1), next_action: 'wait_for_session' }),
        lang => [L.resets[lang]], lang => L.resets[lang]),
    ranOut('E3 used-up window', reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: clock(1), resets_at: clock(1),
        next_action: 'wait_for_reset' }), () => [], () => null),
    ranOut('E4 hold of an early reset', reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: clock(1),
        next_action: 'wait_for_reset' }), lang => [L.resets[lang]], lang => L.resets[lang]),
    ranOut('E5 reserved', reading({ state: 'exhausted', reason: 'quota_reserved_by_open_work', expires_at: clock(1),
        next_action: 'report_reading' }), lang => [L.resets[lang]], lang => L.resets[lang]),
    ranOut('E6 cost total', reading({ state: 'exhausted', reason: 'supplier_cost_limit_reached', ...booked, resets_at: clock(1),
        next_action: 'review_cost_limit' }), lang => [L.total[lang]], lang => L.total[lang], B, false),
];

const filled = (words: string, observation: QuotaObservation | null, language: Lang) => words
    .replace('{seen}', () => formatReadingTime(observation?.observed_at ?? '', language))
    .replace('{end}', () => formatReadingTime(observation?.expires_at ?? '', language))
    .replace('{reset}', () => formatReadingTime(observation?.resets_at ?? '', language));

const show = (observation: QuotaObservation | null, compact: boolean) => renderWithProviders(
    <QuotaReading observation={observation} receivedAt={Date.now()} subject="Builder" accountId={3} compact={compact} />,
    { identity: confirmedLocalIdentity() });
const paragraphs = () => [...screen.getByRole('group').querySelectorAll(':scope > p, :scope > a')].map(item => item.textContent);

beforeEach(() => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    vi.setSystemTime(new Date(NOW));
});
afterEach(async () => {
    vi.useRealTimers();
    await changeAppLanguage('en');
});

describe.each(['en', 'ru'] as const)('the words for every state and reason, in %s', language => {
    beforeEach(async () => { await changeAppLanguage(language); });

    it.each(ROWS)('$row, in full', ({ observation, [language]: words }) => {
        show(observation, false);
        expect(paragraphs()).toEqual(words.full.map(item => filled(item, observation, language)));
    });

    it.each(ROWS)('$row, in one line', ({ observation, [language]: words }) => {
        show(observation, true);
        expect(screen.getByRole('group').textContent).toBe(filled(words.line, observation, language));
    });

    it.each(RAN_OUT)('$row, ran out, in full', async ({ observation, [language]: words }) => {
        show(observation, false);
        await act(async () => { await vi.advanceTimersByTimeAsync(2 * 60_000); });
        expect(paragraphs()).toEqual(words.full.map(item => filled(item, observation, language)));
    });

    it.each(RAN_OUT)('$row, ran out, in one line', async ({ observation, [language]: words }) => {
        show(observation, true);
        await act(async () => { await vi.advanceTimersByTimeAsync(2 * 60_000); });
        expect(screen.getByRole('group').textContent).toBe(filled(words.line, observation, language));
    });
});
