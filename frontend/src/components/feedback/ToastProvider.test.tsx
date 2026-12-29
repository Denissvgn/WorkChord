import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import { ToastProvider } from './ToastProvider';
import { useToast } from './toast';

import { Button } from '../../components/common/Button';
const Trigger = ({ kind }: { kind: 'success' | 'error' }) => {
    const toast = useToast();
    return <Button type="button" onClick={() => toast[kind](kind === 'error' ? 'The project could not be saved.' : 'Project saved.')} variant="secondary">show</Button>;
};

describe('one feedback rule for toasts', () => {
    afterEach(() => {
        vi.useRealTimers();
        vi.restoreAllMocks();
    });

    it('keeps an error toast until it is dismissed and announces it assertively', () => {
        vi.useFakeTimers();
        render(<ToastProvider><Trigger kind="error" /></ToastProvider>);
        act(() => screen.getByRole('button', { name: 'show' }).click());
        act(() => { vi.advanceTimersByTime(60_000); });
        expect(screen.getByRole('alert')).toHaveTextContent('The project could not be saved.');
    });

    it('keeps the stack on the screen: a long message scrolls, its close button stays outside the scrolling part', () => {
        render(<ToastProvider><Trigger kind="error" /></ToastProvider>);
        act(() => screen.getByRole('button', { name: 'show' }).click());

        const message = screen.getByText('The project could not be saved.');
        const toast = screen.getByRole('alert');
        // jsdom has no layout: these are the rules that keep the stack inside the screen.
        const stack = toast.parentElement!;
        expect(stack).toHaveClass('flex', 'flex-col', 'justify-end');
        // One height only: of two, the one built later wins, whatever their order here.
        expect([...stack.classList].filter(name => /(^|:)h-/.test(name))).toEqual(['h-[calc(100dvh-2rem)]']);
        expect(toast).toHaveClass('flex-1', 'min-h-0', 'max-h-max', 'overflow-hidden');
        expect(message).toHaveClass('min-h-0', 'overflow-y-auto');
        const close = screen.getByRole('button', { name: 'Dismiss notification' });
        expect(message).not.toContainElement(close);
        expect(close.parentElement).toBe(toast);
        // A message that fits is not a stop for the keyboard.
        expect(message).not.toHaveAttribute('tabindex');
    });

    it('lets the keyboard reach a message that does not fit', () => {
        vi.spyOn(HTMLElement.prototype, 'scrollHeight', 'get').mockReturnValue(600);
        vi.spyOn(HTMLElement.prototype, 'clientHeight', 'get').mockReturnValue(200);
        render(<ToastProvider><Trigger kind="error" /></ToastProvider>);
        act(() => screen.getByRole('button', { name: 'show' }).click());

        expect(screen.getByText('The project could not be saved.')).toHaveAttribute('tabindex', '0');
    });

    it('lets a success toast time out', () => {
        vi.useFakeTimers();
        render(<ToastProvider><Trigger kind="success" /></ToastProvider>);
        act(() => screen.getByRole('button', { name: 'show' }).click());
        expect(screen.getByText('Project saved.')).toBeInTheDocument();
        act(() => { vi.advanceTimersByTime(6_000); });
        expect(screen.queryByText('Project saved.')).not.toBeInTheDocument();
    });
});
