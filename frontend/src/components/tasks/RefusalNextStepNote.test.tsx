import { beforeEach, describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import type { RefusalNextStep } from '../../types/task';
import { RefusalNextStepNote } from './RefusalNextStepNote';

const stepOf = (kind: string): RefusalNextStep => ({
    kind, authority: 'operator', message: `Server sentence for ${kind}.`, commands: {}, ui_action: null });

// The instruction each kind shows in the person's language when a refusal supplies a fallback.
const SENTENCES: Record<string, { en: RegExp; ru: RegExp }> = {
    use_agent_or_hybrid_profile: { en: /Choose an agent or hybrid profile for this agent/, ru: /Выберите для этого агента профиль агента или гибридный профиль/ },
    relink_agent_before_person_kind: { en: /Keep this profile an agent or hybrid profile, or first link each agent/, ru: /Оставьте этот профиль профилем агента или гибридным профилем/ },
    remove_work_execute_from_pm: { en: /Repeat the request without the work:execute scope for this PM agent/, ru: /Повторите запрос без области доступа work:execute для этого агента-менеджера проекта/ },
    run_repairs_only: { en: /The deployment operator runs the repair step once the migration step has finished/, ru: /Оператор развёртывания запускает шаг исправления данных/ },
    ask_for_project_role: {
        en: /Ask a workspace owner or operator, or the manager of the project .* the agent's principal a project role with a written reason/,
        ru: /Попросите владельца или оператора рабочего пространства либо менеджера проекта, .* агента роль в проекте с письменной причиной/,
    },
    ask_for_workspace_role: {
        en: /Ask a workspace owner to give you a workspace role .* a project role alone does not admit you/,
        ru: /Попросите владельца рабочего пространства выдать вам роль в рабочем пространстве .* одной роли в проекте недостаточно/,
    },
    ask_for_project_or_workspace_role: {
        en: /Ask a workspace owner or operator, or the manager of the project .* for a role in that project\. You can also ask a workspace owner for a workspace role/,
        ru: /Попросите владельца или оператора рабочего пространства либо менеджера нужного проекта выдать вам роль в этом проекте\. Вы также можете попросить владельца рабочего пространства выдать вам роль в рабочем пространстве/,
    },
};

describe('localized refusal next steps', () => {
    beforeEach(async () => {
        await ensureLanguageResources('ru');
    });

    it.each(Object.keys(SENTENCES))('shows %s in English', async kind => {
        await i18n.changeLanguage('en');
        renderWithProviders(<RefusalNextStepNote step={stepOf(kind)} />);
        const note = await screen.findByTestId('refusal-next-step');
        expect(note).toHaveTextContent(SENTENCES[kind].en);
        expect(note).not.toHaveTextContent('Server sentence');
    });

    it.each(Object.keys(SENTENCES))('shows %s in Russian', async kind => {
        await i18n.changeLanguage('ru');
        renderWithProviders(<RefusalNextStepNote step={stepOf(kind)} />);
        const note = await screen.findByTestId('refusal-next-step');
        expect(note).toHaveTextContent(SENTENCES[kind].ru);
        expect(note).not.toHaveTextContent('Server sentence');
    });
});

// One next-step kind serves every merge hold; its remedy says which sentence it is.
const mergeStep = (remedy: string | null, reads?: string): RefusalNextStep => ({
    kind: 'wait_for_delivery_merge', authority: 'any_signed_in_member', message: 'Server sentence.', ui_action: null,
    commands: { rest: 'POST /api/tasks/42/github-reconciliation/catch-up', mcp: 'agent_run_github_catch_up' },
    ...(remedy ? { remedy } : {}), ...(reads ? { reads } : {}),
});

const REMEDIES = ['draft', 'open', 'closed_unmerged', 'unconfirmed', 'commit_unknown', 'not_linked', 'wrong_target',
    'stale_head', 'too_many_links'];
const ENDS_WITH_CATCH_UP = ['draft', 'open', 'closed_unmerged', 'unconfirmed', 'not_linked'];
const WITHOUT_COMMANDS = ['commit_unknown', 'wrong_target', 'stale_head'];

describe('the next step of a delivery merge hold', () => {
    beforeEach(async () => {
        await ensureLanguageResources('ru');
    });

    const textOf = async (language: string, step: RefusalNextStep) => {
        await i18n.changeLanguage(language);
        const view = renderWithProviders(<RefusalNextStepNote step={step} />);
        const note = await screen.findByTestId('refusal-next-step');
        const sentence = note.querySelector('p')?.textContent ?? '';
        const whole = note.textContent ?? '';
        const commands = [...note.querySelectorAll('code')].map(code => code.textContent);
        view.unmount();
        return { sentence, whole, commands };
    };

    it.each(['en', 'ru'].flatMap(language => REMEDIES.map(remedy => [remedy, language])))('says what %s needs in %s', async (remedy, language) => {
        const shown = await textOf(language, mergeStep(remedy));
        const next = i18n.t(`deliveryRefusals.mergeNext.${remedy}`);
        const expected = ENDS_WITH_CATCH_UP.includes(remedy) ? `${next} ${i18n.t('deliveryRefusals.catchUp')}` : next;
        expect(shown.sentence).toBe(`${i18n.t('domain.nextStep')} ${expected}`);
        expect(shown.whole).not.toContain('Server sentence.');
        expect(shown.commands).toEqual(WITHOUT_COMMANDS.includes(remedy) ? []
            : ['POST /api/tasks/42/github-reconciliation/catch-up', 'agent_run_github_catch_up']);
    });

    it('reads a draft in full in both languages', async () => {
        expect((await textOf('en', mergeStep('draft'))).sentence).toBe('Next step: Someone who can change it on GitHub marks it ready and merges it. If WorkChord does not show the change, someone who can edit the task uses Run catch-up.');
        expect((await textOf('ru', mergeStep('draft'))).sentence).toBe('Следующий шаг: Тот, кто может менять его на GitHub, отмечает его готовым и вливает. Если WorkChord не показывает изменение, тот, кто может редактировать задачу, нажимает «Запустить догоняющее чтение».');
    });

    it.each([['open', 'off'], ['closed_unmerged', 'demo'], ['wrong_target', 'unreadable']])('names why %s cannot be read, where reads are %s', async (remedy, reads) => {
        const shown = await textOf('ru', mergeStep(remedy, reads));
        expect(shown.sentence).toBe(`Следующий шаг: ${i18n.t(`deliveryRefusals.mergeNext.${remedy}`)} ${i18n.t(`deliveryRefusals.reads.${reads}`)}`);
        expect(shown.sentence).not.toContain('догоняющее чтение»');
    });

    it.each([['a remedy the page does not know', mergeStep('x')], ['no remedy', mergeStep(null)], ['a kind the page does not know', stepOf('something_new')]])(
        'keeps the server sentence in English and closed in Russian for %s', async (_case, step) => {
            expect((await textOf('en', step)).sentence).toBe(`Next step: ${step.message}`);
            await i18n.changeLanguage('ru');
            renderWithProviders(<RefusalNextStepNote step={step} />);
            const note = await screen.findByTestId('refusal-next-step');
            expect(note.querySelector('p')?.textContent).toBe('Следующий шаг: Для следующего шага на этой странице нет текста. Он указан в технических подробностях.');
            const details = note.querySelector('details');
            expect(details).not.toHaveAttribute('open');
            expect(details).toHaveTextContent(`${step.kind}${step.message}`);
        });
});
