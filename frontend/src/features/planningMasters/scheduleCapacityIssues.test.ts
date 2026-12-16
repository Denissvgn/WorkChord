/// <reference types="node" />

import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { expect, it } from 'vitest';
import { ADVISORY_CAPACITY_ISSUE_CODES } from './scheduleCapacityIssues';

it('matches the server advisory codes checked by test_quota_planning.py', () => {
    const fixtureCodes = JSON.parse(readFileSync(
        resolve(process.cwd(), '../backend/tests/fixtures/plan-quota-advisory-codes.json'), 'utf8',
    )) as string[];

    expect({
        onlyInPlan: [...ADVISORY_CAPACITY_ISSUE_CODES].filter(code => !fixtureCodes.includes(code)).sort(),
        onlyInFixture: fixtureCodes.filter(code => !ADVISORY_CAPACITY_ISSUE_CODES.has(code)).sort(),
    }).toEqual({ onlyInPlan: [], onlyInFixture: [] });
});
