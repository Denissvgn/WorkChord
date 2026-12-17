import type { CapacityIssue } from '../../types/gantt';

/** Capacity issues the server reports without refusing a schedule apply. */
export const ADVISORY_CAPACITY_ISSUE_CODES: ReadonlySet<string> = new Set([
    'supplier_quota_drift',
    'supplier_quota_unknown',
    'committed_capacity_preexisting',
]);

export const blockingCapacityIssues = (issues: CapacityIssue[] = []) => (
    issues.filter(issue => !ADVISORY_CAPACITY_ISSUE_CODES.has(issue.code))
);
