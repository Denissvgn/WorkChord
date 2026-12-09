import { describe, expect, it } from 'vitest';
import { fireEvent, screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, confirmedLocalIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import { changeAppLanguage } from '../../i18n/i18n';
import { AdminViewIndicator } from './AdminViewIndicator';

describe('admin view indicator', () => {
    it('says the admin view is off, as a status that assistive technology announces', () => {
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveTextContent('Admin view off');
        expect(indicator).toHaveAttribute('data-admin-view', 'off');
        expect(indicator).toHaveAttribute('title', 'Admin-only parts of this workspace are hidden or read-only.');
    });

    it('follows the session the server describes: on for an admin and for a confirmed trusted-local browser', () => {
        const { unmount } = renderWithProviders(<AdminViewIndicator />, { identity: adminIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'on');
        expect(screen.getByRole('status')).toHaveTextContent('Admin view on');
        unmount();
        const local = renderWithProviders(<AdminViewIndicator />, { identity: localIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'off');
        local.unmount();
        renderWithProviders(<AdminViewIndicator />, { identity: confirmedLocalIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'on');
    });

    it('keeps one live region when the server stops granting admin to the session', () => {
        const { rerender } = renderWithProviders(<AdminViewIndicator />, { identity: adminIdentity() });
        const indicator = screen.getByRole('status');
        expect(indicator).toHaveAttribute('data-admin-view', 'on');
        rerender(<AdminViewIndicator />);
        expect(screen.getByRole('status')).toBe(indicator);
    });

    it('does not read a key stored in the tab', () => {
        sessionStorage.setItem('workchord_admin_api_key', 'operator-key');
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveAttribute('data-admin-view', 'off');
        sessionStorage.clear();
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveTextContent('Режим администратора выключен');
        await changeAppLanguage('en');
    });
});

describe('admin view indicator without hover', () => {
    const panel = () => document.getElementById(screen.getByRole('button', { name: /Admin view|Режим администратора/ }).getAttribute('aria-controls')!)!;

    it.each([
        ['en', 'Admin view off', 'Admin-only parts of this workspace are hidden or read-only.'],
        ['ru', 'Режим администратора выключен', 'Разделы рабочего пространства только для администратора скрыты или доступны только для чтения.'],
    ])('shows the state in words when the keyboard reaches it (%s), and Escape closes it', async (language, state, detail) => {
        await changeAppLanguage(language);
        const { user } = renderWithProviders(<><a href="#before">Before</a><AdminViewIndicator /></>, { identity: memberIdentity() });
        const control = screen.getByRole('button', { name: state });
        expect(control).toHaveAttribute('aria-expanded', 'false');
        expect(panel()).not.toBeVisible();

        await user.tab();
        await user.tab();
        expect(control).toHaveFocus();
        expect(control).toHaveAttribute('aria-expanded', 'true');
        expect(panel()).toBeVisible();
        expect(panel()).toHaveTextContent(`${state}${detail}`);

        await user.keyboard('{Escape}');
        expect(panel()).not.toBeVisible();
        expect(control).toHaveFocus();
        await changeAppLanguage('en');
    });

    it('shows the state on a tap, and a second tap or a tap elsewhere closes it', async () => {
        const { user } = renderWithProviders(<><p>Elsewhere</p><AdminViewIndicator /></>, { identity: adminIdentity() });
        const control = screen.getByRole('button', { name: 'Admin view on' });

        await user.click(control);
        expect(panel()).toBeVisible();
        expect(panel()).toHaveTextContent('Admin view on');
        expect(panel()).toHaveTextContent('You can see and change admin-only parts of this workspace.');

        await user.click(control);
        expect(panel()).not.toBeVisible();

        await user.click(control);
        expect(panel()).toBeVisible();
        fireEvent.pointerDown(screen.getByText('Elsewhere'));
        expect(panel()).not.toBeVisible();
    });

    it('speaks the state once when the panel opens: its copy of the state is hidden from assistive technology', async () => {
        const { user } = renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        await user.click(screen.getByRole('button', { name: 'Admin view off' }));
        const status = screen.getByRole('status');
        const spoken = [...status.querySelectorAll('*')]
            .filter(element => element.children.length === 0 && element.textContent === 'Admin view off')
            .filter(element => !element.closest('[aria-hidden="true"]'));
        expect(spoken).toHaveLength(1);
        expect(within(status).getByText('Admin-only parts of this workspace are hidden or read-only.')).not.toHaveAttribute('aria-hidden');
    });

    it('keeps the panel inside one live region with the state, so opening it is announced', () => {
        renderWithProviders(<AdminViewIndicator />, { identity: memberIdentity() });
        const status = screen.getByRole('status');
        expect(status).toContainElement(screen.getByRole('button', { name: 'Admin view off' }));
        expect(status).toContainElement(panel());
    });
});
