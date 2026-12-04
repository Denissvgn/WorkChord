import { describe, expect, it } from 'vitest';
import type { AgentTeamMemberSpec } from '../../types/agent';
import { runtimeOfMember } from './connectAgent';

const memberAt = (runtimeRef: string) => ({ runtime_ref: runtimeRef } as AgentTeamMemberSpec);

describe('runtimeOfMember', () => {
    it.each([
        ['runtime://claude-code/claude-code-worker-1', 'claude-code'],
        ['runtime://claude_code/claude-code-worker-1', 'claude-code'],
        ['runtime://Claude_Code/claude-code-worker-1', 'claude-code'],
        ['runtime://codex/codex-worker-1', 'codex'],
        ['runtime://antigravity/antigravity-worker-1', 'antigravity'],
        ['runtime://pi/pi-worker-1', 'pi'],
        ['runtime://pi_lab/pi-worker-1', 'pi'],
    ])('maps the stored reference %s to %s', (runtimeRef, runtime) => {
        expect(runtimeOfMember(memberAt(runtimeRef))).toBe(runtime);
    });

    it.each([
        ['runtime://gemini/gemini-worker-1'],
        ['runtime://other/other-worker-1'],
        ['runtime://constructor/worker-1'],
    ])('gives the manual path for an unknown runtime in %s', runtimeRef => {
        expect(runtimeOfMember(memberAt(runtimeRef))).toBe('other');
    });

    it('gives the manual path for a server template reference with no runtime segment', () => {
        expect(runtimeOfMember(memberAt('runtime://workchord-pm'))).toBe('other');
        expect(runtimeOfMember(memberAt('runtime://claude_code'))).toBe('other');
    });

    it('gives the manual path for a reference that is not a runtime reference at all', () => {
        expect(runtimeOfMember(memberAt(''))).toBe('other');
        expect(runtimeOfMember(memberAt('pmag_aaaaaaaaaaaaaaaaaaaaaaaa'))).toBe('other');
    });
});
