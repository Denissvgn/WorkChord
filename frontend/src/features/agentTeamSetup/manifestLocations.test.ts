import { describe, expect, it } from 'vitest';
import { addManifestSection, fieldIssues, lineForExactPath, lineForPath, lineRange, pathIssue, syntaxIssue } from './manifestLocations';

const text = `{
  "schema_version": "agent-team-master-v1",
  "controller": {
    "role": "pm",
    "model_binding_keys": [
      "planning-default"
    ]
  },
  "workers": [
    {
      "role": "worker",
      "actor_key": "backend-worker"
    },
    {
      "role": "worker"
    }
  ]
}`;

describe('manifest locations', () => {
    it('falls back to the nearest parent, and reads server field errors', () => {
        expect(lineForPath(text, 'workers[1].actor_key')).toBe(14);
        expect(fieldIssues(text, [{ loc: ['body', 'manifest', 'workers', 0, 'role'], msg: 'Input should be worker' }]))
            .toEqual([{ line: 11, path: 'workers[0].role', message: 'Input should be worker' }]);
        expect(pathIssue(text, 'Secret-bearing field is not allowed at $.workers[0].actor_key').line).toBe(12);
    });

    it('words an item by its stable code or its Pydantic type and keeps the server text of what it does not know aside', () => {
        const t = ((keys: string | string[], options?: Record<string, unknown>) => {
            const found = (Array.isArray(keys) ? keys : [keys]).find(key => key in table);
            return found ? table[found].replace('{{path}}', String(options?.path)).replace('{{field}}', String(options?.field)) : String(options?.defaultValue);
        }) as unknown as import('i18next').TFunction;
        const table: Record<string, string> = {
            'agentTeamSetup.schemaErrors.types.extra_forbidden': '{{path}} is not allowed.',
            'agentTeamSetup.schemaErrors.rules.team_values_not_unique': 'Repeated {{field}}.',
            'agentTeamSetup.schemaErrors.rules.role_rule_violated_scope_preset': 'Wrong preset.',
            'agentTeamSetup.requestFailure.unknownItem': 'Refused: {{path}}.',
        };
        const issues = fieldIssues(text, [
            { type: 'extra_forbidden', loc: ['body', 'manifest', 'workers', 0, 'role'], msg: 'Extra inputs are not permitted' },
            { type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, x', code: 'team_values_not_unique', params: { field: 'credential_ref' } },
            { type: 'value_error', loc: ['body', 'manifest', 'workers', 0], msg: 'Value error, y', code: 'role_rule_violated', params: { rule: 'scope_preset' } },
            { type: 'value_error', loc: ['body', 'manifest', 'workers', 1], msg: 'Value error, z', code: 'unknown_rule' },
            { type: 'unknown_type', loc: ['body', 'manifest', 'workers', 1, 'role'], msg: 'Server words it' },
        ], t);
        expect(issues.map(issue => issue.message)).toEqual(['workers[0].role is not allowed.', 'Repeated credential_ref.', 'Wrong preset.',
            'Refused: workers[1].', 'Refused: workers[1].role.']);
        expect(issues.map(issue => issue.code)).toEqual([undefined, 'team_values_not_unique', 'role_rule_violated', 'unknown_rule', undefined]);
        expect(issues.map(issue => issue.serverMessage)).toEqual([undefined, undefined, undefined, 'Value error, z', 'Server words it']);
        // Without a translator the server text is kept as before.
        expect(fieldIssues(text, [{ type: 'extra_forbidden', loc: ['body', 'manifest', 'workers', 0, 'role'], msg: 'Extra inputs are not permitted' }])[0].message).toBe('Extra inputs are not permitted');
    });

    it('gives syntax errors a line and selects a line by offsets', () => {
        const broken = '{\n  "a": 1,\n  "b": \n}';
        let error: unknown;
        try { JSON.parse(broken); } catch (cause) { error = cause; }
        expect(syntaxIssue(broken, error)?.line).toBe(4);
        expect(lineRange('ab\ncd\nef', 2)).toEqual([3, 5]);
    });
});

describe('section shortcuts', () => {
    it('finds a section only when it is really there', () => {
        expect(lineForExactPath(text, 'workers')).toBe(9);
        expect(lineForExactPath(text, 'verifiers')).toBeNull();
        expect(lineForExactPath(text, 'controller.model_binding_keys')).toBe(5);
    });

    it('adds a missing section, creating parents, and leaves existing ones alone', () => {
        const minimal = '{\n  "schema_version": "agent-team-master-v1"\n}\n';
        const withWorkers = addManifestSection(minimal, 'workers');
        expect(JSON.parse(withWorkers!)).toEqual({ schema_version: 'agent-team-master-v1', workers: [] });
        expect(lineForExactPath(withWorkers!, 'workers')).toBe(3);
        expect(JSON.parse(addManifestSection(minimal, 'controller.model_binding_keys')!).controller).toEqual({ model_binding_keys: [] });
        expect(JSON.parse(addManifestSection(text, 'workers')!).workers).toHaveLength(2);
    });

    it('refuses text that is not a JSON object', () => {
        expect(addManifestSection('{ "workers": ', 'workers')).toBeNull();
        expect(addManifestSection('[]', 'workers')).toBeNull();
    });
});

describe('schema error paths', () => {
    it('keeps the path the server names for a rule over the item location', () => {
        const t = ((_keys: string | string[], options?: Record<string, unknown>) => `at ${String(options?.path)}`) as unknown as import('i18next').TFunction;
        const [issue] = fieldIssues('{}', [{ type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, x',
            code: 'secret_field_forbidden', params: { path: 'workers[0].environment.token' } }], t);
        expect(issue.message).toBe('at workers[0].environment.token');
    });
});
