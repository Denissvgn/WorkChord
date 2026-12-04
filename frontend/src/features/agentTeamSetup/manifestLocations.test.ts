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
