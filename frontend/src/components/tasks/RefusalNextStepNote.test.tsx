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
