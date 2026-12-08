import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {
    baselineEntry,
    checkQueryFeedback,
    formatChanges,
    loadBaseline,
    saveBaseline,
    updateBaseline,
    findHookCalls,
} from './check-query-feedback.mjs';

const reviewedSource = `import { useQuery } from '@tanstack/react-query';
export const useThing = () => useQuery({ queryKey: ['thing'], queryFn: load });
`;
const changedSource = `import { useQuery } from '@tanstack/react-query';
export const useThing = () => useQuery({ queryKey: ['thing', 1], queryFn: load });
`;
const annotatedSource = `import { useMutation } from '@tanstack/react-query';
// feedback-policy: mutation pending,toast
export const useSave = () => useMutation({ mutationFn: save });
`;
const bareSource = `import { useMutation } from '@tanstack/react-query';
export const useBare = () => useMutation({ mutationFn: save });
`;

describe('query feedback guard', () => {
    let root;
    let baselinePath;
    const write = (name, content) => {
        const target = path.join(root, 'src', name);
        fs.mkdirSync(path.dirname(target), { recursive: true });
        fs.writeFileSync(target, content);
    };

    beforeEach(() => {
        root = fs.mkdtempSync(path.join(os.tmpdir(), 'query-feedback-'));
        baselinePath = path.join(root, 'baseline.json');
    });
    afterEach(() => fs.rmSync(root, { recursive: true, force: true }));

    const seed = async () => {
        const files = {};
        write('thing.ts', reviewedSource);
        write('other.ts', reviewedSource.replace('thing', 'other'));
        for (const file of ['thing.ts', 'other.ts']) {
            const relative = `src/${file}`;
            files[relative] = baselineEntry(findHookCalls(fs.readFileSync(path.join(root, relative), 'utf8'), relative));
        }
        saveBaseline(files, baselinePath);
        return loadBaseline(baselinePath);
    };

    it('passes when nothing changed', async () => {
        const baseline = await seed();
        assert.deepStrictEqual(checkQueryFeedback(root, baseline), []);
        assert.deepStrictEqual(updateBaseline(root, baseline).changes, []);
    });

    it('fails on an unreviewed change and on a hook without annotations', async () => {
        const baseline = await seed();
        write('thing.ts', changedSource);
        write('bare.ts', bareSource);
        const errors = checkQueryFeedback(root, baseline);
        assert.ok(errors.some(e => e.startsWith('src/thing.ts: hook implementation fingerprint changed')));
        assert.ok(errors.some(e => e.startsWith('src/bare.ts:line 2: missing reviewed mutation')));
    });

    it('accepts a new annotated hook file without a baseline entry', async () => {
        const baseline = await seed();
        write('annotated.ts', annotatedSource);
        assert.deepStrictEqual(checkQueryFeedback(root, baseline), []);
    });

    it('update rewrites only changed entries and prints the differences', async () => {
        const baseline = await seed();
        write('thing.ts', changedSource);
        const result = updateBaseline(root, baseline);
        assert.deepStrictEqual(result.errors, []);
        assert.strictEqual(result.changes.length, 1);
        assert.strictEqual(result.changes[0].file, 'src/thing.ts');
        assert.strictEqual(result.changes[0].removed.length, 1);
        assert.strictEqual(result.changes[0].added.length, 1);
        assert.deepStrictEqual(result.baseline['src/other.ts'], baseline['src/other.ts']);
        assert.notDeepStrictEqual(result.baseline['src/thing.ts'], baseline['src/thing.ts']);
        const text = formatChanges(result.changes);
        assert.match(text, /src\/thing\.ts: Q1\/M0 \w+ -> Q1\/M0 \w+/);
        assert.match(text, /\+ query \w{16} line 2: useQuery\(\{ queryKey: \['thing', 1\]/);
        assert.deepStrictEqual(checkQueryFeedback(root, result.baseline), []);
    });

    it('update drops entries of files that lost their hooks', async () => {
        const baseline = await seed();
        write('other.ts', 'export const other = 1;\n');
        const result = updateBaseline(root, baseline);
        assert.strictEqual(result.baseline['src/other.ts'], undefined);
        assert.match(formatChanges(result.changes), /src\/other\.ts: .*removed from baseline/);
    });

    it('update still reports hook files without annotations', async () => {
        const baseline = await seed();
        write('bare.ts', bareSource);
        const result = updateBaseline(root, baseline);
        assert.ok(result.errors.some(e => e.includes('src/bare.ts')));
        assert.strictEqual(result.baseline['src/bare.ts'], undefined);
    });
});
