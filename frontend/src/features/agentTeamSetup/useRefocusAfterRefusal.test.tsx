import { act, renderHook } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { useRefocusAfterRefusal } from './useRefocusAfterRefusal';

/** A scrolled content area with one control, whose height on screen a test can move. */
const page = () => {
    const area = document.body.appendChild(document.createElement('div'));
    area.style.overflowY = 'auto';
    Object.defineProperty(area, 'scrollHeight', { value: 2000 });
    Object.defineProperty(area, 'clientHeight', { value: 900 });
    area.scrollTop = 700;
    const control = area.appendChild(document.createElement('button'));
    const top = vi.spyOn(control, 'getBoundingClientRect').mockReturnValue({ top: 500 } as DOMRect);
    control.focus();
    return { area, control, movedTo: (value: number) => top.mockReturnValue({ top: value } as DOMRect) };
};
/** Sends a request from the control, then has it refused, with `meanwhile` happening in between. */
const refuse = (control: HTMLElement, meanwhile: () => void) => {
    const hook = renderHook(({ busy }) => useRefocusAfterRefusal(busy), { initialProps: { busy: false } });
    act(() => hook.result.current.remember(control));
    hook.rerender({ busy: true });
    act(() => { control.blur(); meanwhile(); hook.result.current.refuse(); });
    hook.rerender({ busy: false });
};

describe('focus after a refusal', () => {
    afterEach(() => { document.body.innerHTML = ''; });

    it('returns focus to the control and keeps it at its height when a message appears above it', () => {
        const { area, control, movedTo } = page();

        refuse(control, () => movedTo(690));

        expect(control).toHaveFocus();
        expect(area.scrollTop).toBe(890);
    });

    it('leaves the scroll position to a person who scrolled meanwhile', () => {
        const { area, control, movedTo } = page();

        refuse(control, () => { area.scrollTop = 100; movedTo(1100); });

        expect(area.scrollTop).toBe(100);
    });

    it('leaves focus where a person put it meanwhile', () => {
        const { control } = page();
        const other = document.body.appendChild(document.createElement('input'));

        refuse(control, () => other.focus());

        expect(other).toHaveFocus();
    });
});
