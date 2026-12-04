import { afterEach, describe, expect, it, vi } from 'vitest';
import { copyText } from './copyText';

describe('copyText', () => {
    afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); });

    it('writes through the clipboard when it is available', async () => {
        const writeText = vi.fn().mockResolvedValue(undefined);
        vi.stubGlobal('navigator', { clipboard: { writeText } });
        expect(await copyText('abc')).toBe(true);
        expect(writeText).toHaveBeenCalledWith('abc');
    });

    it('keeps keyboard focus on the control that had it when the selection fallback is used', async () => {
        vi.stubGlobal('navigator', {});
        const exec = vi.fn().mockReturnValue(true);
        Object.defineProperty(document, 'execCommand', { value: exec, configurable: true });
        // Browsers focus a field when it is selected; jsdom does not, so make it do the same.
        const select = vi.spyOn(HTMLTextAreaElement.prototype, 'select').mockImplementation(function (this: HTMLTextAreaElement) { this.focus(); });
        const button = document.createElement('button');
        document.body.appendChild(button);
        button.focus();
        expect(await copyText('abc')).toBe(true);
        expect(exec).toHaveBeenCalledWith('copy');
        expect(select).toHaveBeenCalled();
        expect(document.activeElement).toBe(button);
        expect(document.querySelector('textarea')).toBeNull();
        button.remove();
        select.mockRestore();
    });

    it('reports false when the fallback cannot copy', async () => {
        vi.stubGlobal('navigator', {});
        Object.defineProperty(document, 'execCommand', { value: () => false, configurable: true });
        expect(await copyText('abc')).toBe(false);
    });
});
