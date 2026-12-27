import { screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { useState } from 'react';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { AuditedChangeDialog } from './AuditedChangeDialog';

const Dialog = ({ scope, onConfirm }: { scope: 'catalog' | 'binding'; onConfirm: () => void }) => {
    const [reason, setReason] = useState('');
    return (
        <AuditedChangeDialog
            change={{ scope, operation: 'edit', modelName: 'Fixture model', modelKey: 'fixture', liveAssignments: 0 }}
            rationale={reason} onRationaleChange={setReason} reconcile={false} onReconcileChange={() => undefined}
            busy={false} onCancel={() => undefined} onConfirm={onConfirm} />
    );
};

describe.each(['en', 'ru'] as const)('the reason of a catalog or binding change, in %s', language => {
    afterEach(async () => { await changeAppLanguage('en'); });

    it.each((['catalog', 'binding'] as const).flatMap(scope => [
        [scope, 'a reason of 2001 characters', 'я'.repeat(2_001), 'tooLong'],
        [scope, 'a bidirectional control', 'Order \u202ereversed', 'bidiControl'],
    ] as const))('refuses in the %s dialog %s before anything is sent', async (scope, _name, text, problem) => {
        await changeAppLanguage(language);
        const confirm = vi.fn();
        const { user } = renderWithProviders(<Dialog scope={scope} onConfirm={confirm} />);
        const dialog = screen.getByRole('dialog');
        const field = within(dialog).getByRole('textbox');
        await user.click(field);
        await user.paste(text);

        const sentence = i18n.t(`agentTeamSetup.reasonRefused.${problem}`, { limit: 2000 });
        expect(within(dialog).getByRole('alert')).toHaveTextContent(sentence);
        expect(sentence).toMatch(problem === 'tooLong' ? /2000/ : language === 'en' ? /direction of text/ : /направление текста/);
        expect(field).toHaveAccessibleDescription(sentence);
        const buttons = within(dialog).getAllByRole('button');
        const commit = buttons[buttons.length - 1];
        expect(commit).toBeDisabled();
        await user.type(field, '{Enter}');
        expect(confirm).not.toHaveBeenCalled();
        await user.clear(field);
        await user.paste('я'.repeat(2_000));
        expect(within(dialog).queryByRole('alert')).not.toBeInTheDocument();
        await user.click(commit);
        expect(confirm).toHaveBeenCalledTimes(1);
    });
});
