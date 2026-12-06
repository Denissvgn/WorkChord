import { screen, waitFor } from '@testing-library/react';
import { Link } from 'react-router-dom';
import { expect, it } from 'vitest';
import { renderWithDataRouter } from '../../test/renderWithProviders';
import { SettingsUnsavedBar } from './SettingsUnsavedBar';

const Editor = ({ dirty }: { dirty: boolean }) => (
    <>
        <SettingsUnsavedBar dirty={dirty} />
        <Link to="/elsewhere">Go elsewhere</Link>
    </>
);

const routes = (dirty: boolean) => [
    { path: '/settings', element: <Editor dirty={dirty} /> },
    { path: '/elsewhere', element: <p>Elsewhere page</p> },
];

it('asks before leaving with unsaved changes, and stays when the person says so', async () => {
    const { user, router } = renderWithDataRouter(routes(true), { initialEntries: ['/settings'] });
    await user.click(screen.getByRole('link', { name: 'Go elsewhere' }));
    const dialog = await screen.findByRole('dialog', { name: 'Leave without saving?' });
    expect(router.state.location.pathname).toBe('/settings');
    await user.click(screen.getByRole('button', { name: 'Stay on page' }));
    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Leave without saving?' })).not.toBeInTheDocument());
    expect(dialog).not.toBeInTheDocument();
    expect(router.state.location.pathname).toBe('/settings');
});

it('leaves once the person confirms', async () => {
    const { user, router } = renderWithDataRouter(routes(true), { initialEntries: ['/settings'] });
    await user.click(screen.getByRole('link', { name: 'Go elsewhere' }));
    await user.click(await screen.findByRole('button', { name: 'Leave without saving' }));
    expect(await screen.findByText('Elsewhere page')).toBeVisible();
    expect(router.state.location.pathname).toBe('/elsewhere');
});

it('leaves without asking when nothing changed', async () => {
    const { user } = renderWithDataRouter(routes(false), { initialEntries: ['/settings'] });
    await user.click(screen.getByRole('link', { name: 'Go elsewhere' }));
    expect(await screen.findByText('Elsewhere page')).toBeVisible();
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
});
