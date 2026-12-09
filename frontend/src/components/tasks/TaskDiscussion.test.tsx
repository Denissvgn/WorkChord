import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityContext } from '../../features/identity/identityContext';
import { TaskDiscussion } from './TaskDiscussion';
import { memberIdentity } from '../../test/identityFixtures';

const service = vi.hoisted(() => ({ list: vi.fn(), mentions: vi.fn(), save: vi.fn(), history: vi.fn(), subscription: vi.fn(), subscribe: vi.fn() }));
vi.mock('../../services/discussionService', () => ({ discussionService: service }));
const comment = (version = 1, body = 'Original question') => ({ id: 7, task_id: 42, principal_id: 1, author_name: 'Sam', body, mentions: [], version, deleted: false, created_at: '2026-09-30T10:00:00Z', updated_at: '2026-09-30T10:00:00Z' });
const renderDiscussion = () => renderWithProviders(<IdentityContext.Provider value={{ identity: {
    mode: 'managed', authenticated: true, configured: true, principal: { id: 1, kind: 'human', display_name: 'Sam' },
    profile: { id: 8, display_name: 'Sam' }, workspace_role: 'member', projects: { '2': 'editor' }, csrf_token: null,
}, refresh: vi.fn(), signOut: async () => undefined }}><TaskDiscussion taskId={42} draftKey="discussion-test" disabled={false} onDirty={vi.fn()} onPending={vi.fn()} /></IdentityContext.Provider>);

describe('task discussion', () => {
    beforeEach(() => {
        sessionStorage.clear();
        vi.resetAllMocks();
        service.list.mockResolvedValue({ items: [comment()], has_more: false });
        service.subscription.mockResolvedValue({ version: 0, enabled: false, events: ['discussion', 'mention'] });
        service.mentions.mockResolvedValue({ items: [], has_more: false });
        service.history.mockResolvedValue({ items: [], has_more: false });
    });

    it('preserves an edit on conflict and explicitly adopts the reviewed current version', async () => {
        service.save.mockRejectedValueOnce(new Error('Conflict'));
        const { user } = renderDiscussion();
        await user.click(await screen.findByRole('button', { name: 'Edit' }));
        const input = screen.getByRole('textbox', { name: 'Edit comment' });
        await user.clear(input);
        await user.type(input, 'My retained draft');
        await user.click(screen.getByRole('button', { name: 'Save comment' }));
        await screen.findByRole('alert');
        expect(input).toHaveValue('My retained draft');
        service.list.mockResolvedValue({ items: [comment(2, 'Another editor changed the note')], has_more: false });
        await user.click(screen.getByRole('button', { name: 'Reload comments' }));
        await user.click(await screen.findByRole('button', { name: 'Keep draft with current version' }));
        service.save.mockResolvedValue(comment(3, 'My retained draft'));
        await user.click(screen.getByRole('button', { name: 'Save comment' }));
        await waitFor(() => expect(service.save).toHaveBeenLastCalledWith(42, 'My retained draft', [], expect.objectContaining({ id: 7, version: 2 }), false));
    });

    it('restores the original edit identity and renders HTML as plain text', async () => {
        sessionStorage.setItem('discussion-test:discussion', JSON.stringify({ body: 'Recovered edit', mentions: [2], editing: { id: 7, version: 1 }, savedAt: Date.now() }));
        service.list.mockResolvedValue({ items: [comment(1, '<script>alert(1)</script>')], has_more: false });
        service.save.mockResolvedValue(comment(2));
        const { user, container } = renderDiscussion();
        expect(await screen.findByText('<script>alert(1)</script>')).toBeInTheDocument();
        expect(container.querySelector('script')).toBeNull();
        expect(screen.getByRole('textbox', { name: 'Edit comment' })).toHaveValue('Recovered edit');
        await user.click(screen.getByRole('button', { name: 'Save comment' }));
        await waitFor(() => expect(service.save).toHaveBeenCalledWith(42, 'Recovered edit', [2], { id: 7, version: 1 }, false));
    });

    it('requires a current read and explicit comparison before resuming an uncertain recovered write', async () => {
        service.save.mockRejectedValueOnce(new TypeError('No verified response'));
        const view = renderDiscussion();
        await view.user.type(await screen.findByRole('textbox', { name: 'New comment' }), 'Possibly committed comment');
        await view.user.click(screen.getByRole('button', { name: 'Post comment' }));
        await screen.findByRole('alert');
        view.unmount();
        service.list.mockResolvedValue({ items: [comment(1, 'Possibly committed comment')], has_more: false });
        const reopened = renderDiscussion();
        expect(await screen.findByRole('textbox', { name: 'New comment' })).toHaveValue('Possibly committed comment');
        expect(screen.getByRole('button', { name: 'Post comment' })).toBeDisabled();
        await reopened.user.click(screen.getByRole('button', { name: 'Reload current comments' }));
        await reopened.user.click(await screen.findByRole('button', { name: 'I compared the current comments' }));
        expect(screen.getByRole('button', { name: 'Post comment' })).toBeEnabled();
        expect(service.save).toHaveBeenCalledTimes(1);
    });

    it('lets a local session read, and comment only as the profile it works as, marked local', async () => {
        service.list.mockResolvedValue({ items: [{ ...comment(), principal_id: null, author_profile_id: 4, author_local: true, author_name: 'Priya' }], has_more: false });
        const local = (profile: { id: number; display_name: string } | null) => renderWithProviders(<IdentityContext.Provider value={{ identity: {
            mode: 'trusted_local', authenticated: false, configured: false, principal: null, profile, workspace_role: null, projects: {}, csrf_token: null,
        }, refresh: vi.fn(), signOut: async () => undefined }}><TaskDiscussion taskId={42} draftKey={null} disabled={false} onDirty={vi.fn()} onPending={vi.fn()} /></IdentityContext.Provider>);
        const first = local(null);
        expect(await screen.findByText('· local, not verified', { exact: false })).toBeInTheDocument();
        expect(screen.getByText('To comment, choose who you are working as in the account menu.')).toBeInTheDocument();
        expect(screen.queryByRole('textbox', { name: 'New comment' })).toBeNull();
        expect(service.subscription).not.toHaveBeenCalled();
        first.unmount();
        local({ id: 4, display_name: 'Priya' });
        expect(await screen.findByRole('button', { name: 'Edit' })).toBeInTheDocument();
        expect(screen.getByRole('textbox', { name: 'New comment' })).toBeInTheDocument();
        expect(service.subscription).not.toHaveBeenCalled();
    });
});

describe('task discussion in a read-only session', () => {
    const READ_ONLY = 'This session is read-only.';
    const session = (access: 'observe' | 'full') => memberIdentity({ access, principal: { id: 1, kind: 'human', display_name: 'Sam' }, projects: { '2': 'editor' } });
    const render = (access: 'observe' | 'full') => renderWithProviders(
        <TaskDiscussion taskId={42} draftKey={null} disabled={false} onDirty={vi.fn()} onPending={vi.fn()} />, { identity: session(access) });

    beforeEach(() => {
        sessionStorage.clear();
        vi.resetAllMocks();
        service.list.mockResolvedValue({ items: [comment()], has_more: false });
        service.subscription.mockResolvedValue({ version: 0, enabled: true, events: ['discussion', 'mention'] });
        service.mentions.mockResolvedValue({ items: [], has_more: false });
        service.history.mockResolvedValue({ items: [], has_more: false });
    });

    it('reads the comments and history but disables writing, editing, removing and the notification choice, saying why', async () => {
        const { user } = render('observe');
        expect(await screen.findByText('Original question')).toBeInTheDocument();
        for (const name of ['Edit', 'Remove', 'Post comment']) {
            const button = screen.getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription(READ_ONLY);
        }
        const body = screen.getByRole('textbox', { name: 'New comment' });
        expect(body).toBeDisabled();
        expect(body).toHaveAccessibleDescription(READ_ONLY);
        expect(screen.getByRole('textbox', { name: 'Mention a person: search by name' })).toBeDisabled();
        const subscribe = await screen.findByRole('checkbox', { name: 'Follow this task' });
        expect(subscribe).toBeDisabled();
        expect(screen.getByRole('group', { name: 'Notifications' })).toHaveAccessibleDescription(READ_ONLY);
        await user.click(subscribe);
        expect(service.subscribe).not.toHaveBeenCalled();
        expect(screen.getAllByRole('button', { name: /history/i })[0]).toBeEnabled();
    });

    it('leaves the same controls working in an editable session', async () => {
        render('full');
        expect(await screen.findByText('Original question')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Edit' })).toBeEnabled();
        expect(screen.getByRole('button', { name: 'Remove' })).toBeEnabled();
        expect(screen.getByRole('textbox', { name: 'New comment' })).toBeEnabled();
        expect(await screen.findByRole('checkbox', { name: 'Follow this task' })).toBeEnabled();
        expect(screen.queryByText(READ_ONLY)).toBeNull();
    });
});
