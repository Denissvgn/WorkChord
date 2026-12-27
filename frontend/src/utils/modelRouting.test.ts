import { describe, expect, it } from 'vitest';
import type { TaskDifficultyAxes } from '../types/agent';
import {
    createAgentCommandMetadata,
    deriveDifficultyBand,
    minimumReviewMode,
    reviewModeMeets,
    toAgentAuditRationale,
    createBodyReasonCommandMetadata,
} from './modelRouting';

const routineAxes: TaskDifficultyAxes = {
    reasoning: 1,
    ambiguity: 1,
    context_breadth: 1,
    risk: 1,
    verification_burden: 1,
};

describe('model routing policy helpers', () => {
    it('classifies an all-low assessment without reason codes as routine', () => {
        expect(deriveDifficultyBand(routineAxes, [])).toBe('routine');
    });

    it('classifies a level-three axis or policy reason code as advanced', () => {
        expect(deriveDifficultyBand(
            { ...routineAxes, context_breadth: 3 },
            [],
        )).toBe('advanced');
        expect(deriveDifficultyBand(
            routineAxes,
            ['novel-architecture'],
        )).toBe('advanced');
    });

    it('requires independent review for high-risk work', () => {
        const minimum = minimumReviewMode(
            { ...routineAxes, risk: 3 },
            [],
        );

        expect(minimum).toBe('independent');
        expect(reviewModeMeets('standard', minimum)).toBe(false);
        expect(reviewModeMeets('independent', minimum)).toBe(true);
    });

    it('keeps specialist verification above the independent review floor', () => {
        const minimum = minimumReviewMode(
            routineAxes,
            ['specialist-verification'],
        );

        expect(minimum).toBe('specialist-independent');
        expect(reviewModeMeets('independent', minimum)).toBe(false);
        expect(reviewModeMeets('specialist-independent', minimum)).toBe(true);
    });

    it('derives a one-line audit header without cutting it or changing the payload text', () => {
        const payloadRationale = `First line\nSecond\tline\u0000 ${'x'.repeat(2_100)}`;
        const auditRationale = toAgentAuditRationale(payloadRationale);
        const metadata = createAgentCommandMetadata(payloadRationale);

        expect(payloadRationale).toContain('\n');
        // The NUL is one space, and the space beside it stays; the header text is not cut.
        expect(auditRationale).toBe(`First line Second line  ${'x'.repeat(2_100)}`);
        expect(metadata.rationale).toBe(auditRationale);
    });

    it('points to the body when a reason the body also carries cannot go in the header', () => {
        const pointer = 'See command payload rationale.';
        for (const text of ['б'.repeat(2_001), 'r'.repeat(8_000), 'Order \u202ereversed\u202c here']) {
            expect(createBodyReasonCommandMetadata(text).rationale).toBe(pointer);
        }
        // Counted after the ends are trimmed and line breaks are one space each, so this is 2000 characters.
        const atTheLimit = `  ${'б'.repeat(1_000)}\r\n${'б'.repeat(999)}  `;
        expect(createBodyReasonCommandMetadata(atTheLimit).rationale).toBe(`${'б'.repeat(1_000)} ${'б'.repeat(999)}`);
        expect(createBodyReasonCommandMetadata('\n\t ').rationale).toBe(pointer);
    });
});
