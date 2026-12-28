import { describe, expect, it } from 'vitest';
import type { CapacityIssue } from '../../types/gantt';
import { listsOverflow, reasonToSend, scheduleApplyState, type ScheduleCalculation } from './scheduleApply';

const REASON = 'Customer moved the launch';
const issue = (code: string): CapacityIssue => ({ profile_id: 4, code, message: 'Server sentence.' });
const calculation = (codes: string[] = [], over: Partial<ScheduleCalculation> & { success?: boolean } = {}): ScheduleCalculation => {
    const { success = true, ...rest } = over;
    return {
        preview: {
            input_revision: 7, input_planning_revision: 19, tasks: [], overdue_task_ids: [],
            schedule_result: { success, decisions: [], workload_balanced: true, workload_issues: [], unscheduled: [], capacity_issues: codes.map(issue) },
        },
        reason: null, offered: false, ...rest,
    };
};
const state = (over: Partial<Parameters<typeof scheduleApplyState>[0]> = {}) => scheduleApplyState({
    calculation: calculation(), typed: '', revision: 7, planMarkedChanged: false, planReading: false, readOnly: false, pending: false, ...over,
});
const OVERFLOW = 'committed_capacity_exceeded';

describe('reasonToSend', () => {
    it.each([
        ['', null], ['          ', null], ['1234567', null], ['12345678', '12345678'],
        ['  12345678  ', '12345678'],
        // Eight UTF-16 units are four characters.
        ['\u{1F600}'.repeat(4), null], ['\u{1F600}'.repeat(8), '\u{1F600}'.repeat(8)],
        ['  Customer  moved\nthe launch  ', 'Customer  moved\nthe launch'],
    ])('reads %j as %j where a reason is offered', (typed, sent) => {
        expect(reasonToSend(typed, true)).toBe(sent);
    });

    it('sends nothing where the plan adds to no saved commitment', () => {
        expect(reasonToSend(REASON, false)).toBeNull();
    });
});

describe('listsOverflow', () => {
    it('finds only the saved-commitment overflow', () => {
        expect(listsOverflow([issue(OVERFLOW)])).toBe(true);
        expect(listsOverflow([issue('committed_capacity_preexisting'), issue('supplier_quota_overcommitted')])).toBe(false);
        expect(listsOverflow()).toBe(false);
    });
});

describe('scheduleApplyState', () => {
    const offered = (codes: string[], over: Partial<ScheduleCalculation> = {}) => calculation(codes, { offered: true, ...over });
    const checked = (codes: string[] = []) => offered(codes, { reason: REASON });

    it.each([
        ['a clean answer', {}, 'available'],
        ['advisory findings only', { calculation: calculation(['committed_capacity_preexisting', 'supplier_quota_drift', 'supplier_quota_unknown']) }, 'available'],
        ['the checked reason', { calculation: checked(), typed: REASON }, 'available'],
        ['outer spaces added to the checked reason', { calculation: checked(), typed: `  ${REASON} ` }, 'available'],
        ['text left in the field where none is offered', { typed: REASON }, 'available'],
        ['a read-only session', { readOnly: true }, 'readOnly'],
        ['something pending', { pending: true }, 'pending'],
        ['a plan marked changed', { planMarkedChanged: true }, 'planUnread'],
        ['a plan marked changed and being read', { planMarkedChanged: true, planReading: true }, 'planReading'],
        ['another revision', { revision: 8 }, 'planChanged'],
        ['no revision', { revision: undefined }, 'planChanged'],
        ['another blocking finding', { calculation: calculation(['capacity_profile_required']) }, 'blocked'],
        ['an unknown finding', { calculation: calculation(['future_capacity_issue']) }, 'blocked'],
        ['another finding beside an unchecked reason', { calculation: offered([OVERFLOW, 'supplier_quota_overcommitted']), typed: REASON }, 'blocked'],
        ['a refused check', { calculation: offered([OVERFLOW], { forbidden: true }), typed: REASON }, 'reasonForbidden'],
        ['a refused check and a cleared field', { calculation: offered([OVERFLOW], { forbidden: true }) }, 'reasonForbidden'],
        ['a refused check and another finding', { calculation: offered([OVERFLOW, 'capacity_profile_required'], { forbidden: true }) }, 'blocked'],
        ['a cleared reason', { calculation: checked(), typed: '' }, 'reasonRemoved'],
        ['a shortened reason', { calculation: checked(), typed: 'short' }, 'reasonRemoved'],
        ['an edited reason', { calculation: checked(), typed: `${REASON}!` }, 'reasonUnchecked'],
        ['a reason typed and not checked', { calculation: offered([OVERFLOW]), typed: REASON }, 'reasonUnchecked'],
        ['the overflow without a reason', { calculation: offered([OVERFLOW]) }, 'needsReason'],
        ['the overflow with a reason too short', { calculation: offered([OVERFLOW]), typed: '1234567' }, 'needsReason'],
        ['the overflow left after the check', { calculation: checked([OVERFLOW]), typed: REASON }, 'stillBlocked'],
        ['a failed run without a finding', { calculation: calculation([], { success: false }) }, 'failed'],
    ] as const)('answers %s', (_case, over, expected) => {
        expect(state(over)).toBe(expected);
    });

    it.each([
        ['read-only before pending', { readOnly: true, pending: true }, 'readOnly'],
        ['pending before the unread plan', { pending: true, planMarkedChanged: true }, 'pending'],
        ['the unread plan before the changed revision', { planMarkedChanged: true, revision: 8 }, 'planUnread'],
        ['the changed revision before a finding', { revision: 8, calculation: calculation(['capacity_profile_required']) }, 'planChanged'],
    ] as const)('names %s', (_case, over, expected) => {
        expect(state(over)).toBe(expected);
    });
});
