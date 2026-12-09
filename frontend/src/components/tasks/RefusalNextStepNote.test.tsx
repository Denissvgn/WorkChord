import { beforeEach, describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import type { RefusalNextStep } from '../../types/task';
import { RefusalNextStepNote } from './RefusalNextStepNote';

const stepOf = (kind: string): RefusalNextStep => ({
    kind, authority: 'operator', message: `Server sentence for ${kind}.`, commands: {}, ui_action: null });

// The sentence each kind shows in the person's language, taken from a refusal envelope; none of them is the server message.
const SENTENCES: Record<string, { en: RegExp; ru: RegExp }> = {
    use_agent_or_hybrid_profile: { en: /Choose an agent or hybrid profile for this agent/, ru: /Выберите для этого агента профиль агента или гибридный профиль/ },
    relink_agent_before_person_kind: { en: /Keep this profile an agent or hybrid profile, or first link each agent/, ru: /Оставьте этот профиль профилем агента или гибридным профилем/ },
    remove_work_execute_from_pm: { en: /Repeat the request without the work:execute scope for this PM agent/, ru: /Повторите запрос без области доступа work:execute для этого агента-менеджера проекта/ },
    run_repairs_only: { en: /The deployment operator runs the repair step once the migration step has finished/, ru: /Оператор развёртывания запускает шаг исправления данных/ },
};

describe('the next step sentence for kinds that once fell back to the server message', () => {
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
