import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { Button } from './Button';
import { DisabledControl } from './DisabledControl';

describe('DisabledControl', () => {
    it('renders the control alone, enabled, without a reason', async () => {
        const save = vi.fn();
        const { user, container } = renderWithProviders(
            <DisabledControl reason={null}>{props => <Button {...props} onClick={save}>Save</Button>}</DisabledControl>,
        );
        const button = screen.getByRole('button', { name: 'Save' });
        expect(button).toBeEnabled();
        expect(button).not.toHaveAttribute('title');
        expect(container.querySelector('[data-disabled-reason]')).toBeNull();
        await user.click(button);
        expect(save).toHaveBeenCalledTimes(1);
    });

    it('keeps another cause of disabling without a reason', () => {
        renderWithProviders(<DisabledControl disabled>{props => <Button {...props}>Save</Button>}</DisabledControl>);
        expect(screen.getByRole('button', { name: 'Save' })).toBeDisabled();
    });

    it('disables the control and gives the reason as its tooltip and description', () => {
        renderWithProviders(
            <DisabledControl reason="This session is read-only.">{props => <Button {...props}>Save</Button>}</DisabledControl>,
        );
        const button = screen.getByRole('button', { name: 'Save' });
        expect(button).toBeDisabled();
        expect(button).toHaveAttribute('title', 'This session is read-only.');
        expect(button).toHaveAccessibleDescription('This session is read-only.');
        // A disabled control gets no pointer events, so the wrapper carries the tooltip too.
        expect(button.parentElement).toHaveAttribute('title', 'This session is read-only.');
    });

    it('writes the reason under the control on request', () => {
        renderWithProviders(
            <DisabledControl reason="This session is read-only." showReason>{props => <Button {...props}>Save</Button>}</DisabledControl>,
        );
        expect(screen.getByText('This session is read-only.')).toBeVisible();
        expect(screen.getByRole('button', { name: 'Save' })).toHaveAccessibleDescription('This session is read-only.');
    });
});
