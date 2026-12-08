import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';
import ts from 'typescript';

const HOOK_KINDS = new Map([
    ['useQuery', 'query'],
    ['useQueries', 'query'],
    ['useInfiniteQuery', 'query'],
    ['useLiveWindow', 'query'],
    ['useMutation', 'mutation'],
]);

const walkAst = (node, visit) => {
    visit(node);
    ts.forEachChild(node, child => walkAst(child, visit));
};

const unwrapExpression = expression => {
    let current = expression;
    while (
        ts.isParenthesizedExpression(current)
        || ts.isAsExpression(current)
        || ts.isTypeAssertionExpression(current)
        || ts.isNonNullExpression(current)
    ) {
        current = current.expression;
    }
    return current;
};

/**
 * Locate React Query hooks through the TypeScript AST so generics, multiline
 * calls, import aliases, and simple variable aliases cannot bypass review.
 */
export const findHookCalls = (source, fileName = 'source.tsx') => {
    const sourceFile = ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
    const aliases = new Map(HOOK_KINDS);
    const namespaces = new Set();

    for (const statement of sourceFile.statements) {
        if (!ts.isImportDeclaration(statement)
            || !ts.isStringLiteral(statement.moduleSpecifier)
            || statement.moduleSpecifier.text !== '@tanstack/react-query') continue;

        const clause = statement.importClause;
        const bindings = clause?.namedBindings;
        if (bindings && ts.isNamespaceImport(bindings)) namespaces.add(bindings.name.text);
        if (bindings && ts.isNamedImports(bindings)) {
            for (const element of bindings.elements) {
                const importedName = (element.propertyName ?? element.name).text;
                const kind = HOOK_KINDS.get(importedName);
                if (kind) aliases.set(element.name.text, kind);
            }
        }
    }

    const expressionKind = expression => {
        const candidate = unwrapExpression(expression);
        if (ts.isIdentifier(candidate)) return aliases.get(candidate.text);
        if (ts.isPropertyAccessExpression(candidate)
            && ts.isIdentifier(candidate.expression)
            && namespaces.has(candidate.expression.text)) {
            return HOOK_KINDS.get(candidate.name.text);
        }
        if (ts.isElementAccessExpression(candidate)
            && ts.isIdentifier(candidate.expression)
            && namespaces.has(candidate.expression.text)
            && ts.isStringLiteral(candidate.argumentExpression)) {
            return HOOK_KINDS.get(candidate.argumentExpression.text);
        }
        return undefined;
    };

    // Resolve chains such as `const queryHook = importedUseQuery;` before
    // locating calls. A bounded fixed point also covers aliases of aliases.
    for (let pass = 0; pass < 8; pass += 1) {
        let changed = false;
        walkAst(sourceFile, node => {
            if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer) {
                const kind = expressionKind(node.initializer);
                if (kind && aliases.get(node.name.text) !== kind) {
                    aliases.set(node.name.text, kind);
                    changed = true;
                }
            }
            if (ts.isVariableDeclaration(node)
                && ts.isObjectBindingPattern(node.name)
                && node.initializer
                && ts.isIdentifier(unwrapExpression(node.initializer))
                && namespaces.has(unwrapExpression(node.initializer).text)) {
                for (const element of node.name.elements) {
                    if (!ts.isIdentifier(element.name)) continue;
                    const importedName = element.propertyName && ts.isIdentifier(element.propertyName)
                        ? element.propertyName.text
                        : element.name.text;
                    const kind = HOOK_KINDS.get(importedName);
                    if (kind && aliases.get(element.name.text) !== kind) {
                        aliases.set(element.name.text, kind);
                        changed = true;
                    }
                }
            }
        });
        if (!changed) break;
    }

    const calls = [];
    walkAst(sourceFile, node => {
        if (!ts.isCallExpression(node)) return;
        const kind = expressionKind(node.expression);
        if (!kind) return;
        const { line } = sourceFile.getLineAndCharacterOfPosition(node.getStart(sourceFile));
        const normalizedSource = node.getText(sourceFile).replace(/\s+/g, ' ').trim();
        const signature = crypto
            .createHash('sha256')
            .update(`${kind}:${normalizedSource}`)
            .digest('hex')
            .slice(0, 16);
        calls.push({ kind, line: line + 1, signature, text: normalizedSource });
    });
    return calls;
};

const defaultBaselinePath = path.join(path.dirname(fileURLToPath(import.meta.url)), 'query-feedback-baseline.json');

/**
 * The reviewed baseline lives in query-feedback-baseline.json. Each file entry
 * holds the query/mutation counts, the inventory fingerprint, and the per-call
 * signatures that let --update show which calls changed.
 */
export const loadBaseline = (baselinePath = defaultBaselinePath) => JSON.parse(fs.readFileSync(baselinePath, 'utf8')).files;

export const saveBaseline = (files, baselinePath = defaultBaselinePath) => {
    const sorted = Object.fromEntries(Object.keys(files).sort().map(key => [key, files[key]]));
    fs.writeFileSync(baselinePath, `${JSON.stringify({ files: sorted }, null, 2)}\n`);
};

const walk = directory => fs.readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const target = path.join(directory, entry.name);
    return entry.isDirectory() ? walk(target) : [target];
});

export const validateNewHookAnnotations = source => {
    const lines = source.split(/\r?\n/);
    const errors = [];
    findHookCalls(source).forEach(({ kind, line }) => {
        const index = line - 1;
        const context = lines.slice(Math.max(0, index - 3), index + 1).join('\n');
        const expected = kind === 'query'
            ? /feedback-policy:\s*query\s+loading,error,retry,empty/
            : /feedback-policy:\s*mutation\s+pending,(field|inline|toast)/;
        if (!expected.test(context)) errors.push(`line ${index + 1}: missing reviewed ${kind} feedback-policy annotation`);
    });
    return errors;
};

const scanSources = root => {
    const sourceRoot = path.join(root, 'src');
    const found = [];
    for (const absolutePath of walk(sourceRoot).filter(file => /\.(ts|tsx)$/.test(file) && !/\.test\./.test(file))) {
        const relativePath = path.relative(root, absolutePath).replaceAll(path.sep, '/');
        const source = fs.readFileSync(absolutePath, 'utf8');
        const calls = findHookCalls(source, relativePath);
        if (calls.length > 0) found.push({ relativePath, source, calls });
    }
    return found;
};

const countsOf = calls => [
    calls.filter(call => call.kind === 'query').length,
    calls.filter(call => call.kind === 'mutation').length,
];

const fingerprintOf = calls => crypto
    .createHash('sha256')
    .update(calls.map(call => call.signature).join('|'))
    .digest('hex')
    .slice(0, 16);

export const baselineEntry = calls => ({
    counts: countsOf(calls),
    fingerprint: fingerprintOf(calls),
    calls: calls.map(({ kind, signature }) => ({ kind, signature })),
});

export const checkQueryFeedback = (root, baseline = loadBaseline()) => {
    const errors = [];
    const seen = new Set();
    for (const { relativePath, source, calls } of scanSources(root)) {
        seen.add(relativePath);
        const actual = countsOf(calls);
        const reviewed = baseline[relativePath];
        if (!reviewed) {
            errors.push(...validateNewHookAnnotations(source).map(error => `${relativePath}:${error}`));
            continue;
        }
        if (actual[0] !== reviewed.counts[0] || actual[1] !== reviewed.counts[1]) {
            errors.push(`${relativePath}: hook inventory changed from Q${reviewed.counts[0]}/M${reviewed.counts[1]} to Q${actual[0]}/M${actual[1]}; review feedback policy and update baseline`);
        }
        if (!reviewed.fingerprint) {
            errors.push(`${relativePath}: reviewed hook fingerprint is missing`);
        } else if (fingerprintOf(calls) !== reviewed.fingerprint) {
            errors.push(`${relativePath}: hook implementation fingerprint changed; review loading/error/retry/empty and pending/failure policy, then run npm run lint:query-feedback:update`);
        }
    }
    for (const reviewedPath of Object.keys(baseline)) {
        if (!seen.has(reviewedPath)) errors.push(`${reviewedPath}: reviewed hook file is missing or no longer contains hooks`);
    }
    return errors;
};

const MAX_CALL_TEXT = 240;
const clip = text => (text.length > MAX_CALL_TEXT ? `${text.slice(0, MAX_CALL_TEXT)}...` : text);

/**
 * Recompute the baseline entries of reviewed files whose hooks changed and
 * return the new baseline plus a per-file before/after description. Hook files
 * that are not in the baseline are never added: they must carry feedback-policy
 * annotations, and a missing annotation stays an error.
 */
export const updateBaseline = (root, baseline = loadBaseline()) => {
    const next = { ...baseline };
    const changes = [];
    const errors = [];
    const seen = new Set();
    for (const { relativePath, source, calls } of scanSources(root)) {
        seen.add(relativePath);
        const reviewed = baseline[relativePath];
        if (!reviewed) {
            errors.push(...validateNewHookAnnotations(source).map(error => `${relativePath}:${error}`));
            continue;
        }
        const counts = countsOf(calls);
        const fingerprint = fingerprintOf(calls);
        const unchanged = fingerprint === reviewed.fingerprint
            && counts[0] === reviewed.counts[0]
            && counts[1] === reviewed.counts[1];
        if (unchanged) continue;
        const remaining = new Map();
        for (const call of reviewed.calls ?? []) {
            remaining.set(call.signature, (remaining.get(call.signature) ?? 0) + 1);
        }
        const added = [];
        for (const call of calls) {
            const left = remaining.get(call.signature) ?? 0;
            if (left > 0) remaining.set(call.signature, left - 1);
            else added.push(call);
        }
        const removed = (reviewed.calls ?? []).filter(call => {
            const left = remaining.get(call.signature) ?? 0;
            if (left > 0) remaining.set(call.signature, left - 1);
            return left > 0;
        });
        changes.push({
            file: relativePath,
            before: { counts: reviewed.counts, fingerprint: reviewed.fingerprint },
            after: { counts, fingerprint },
            removed,
            added: added.map(({ kind, signature, line, text }) => ({ kind, signature, line, text: clip(text) })),
        });
        next[relativePath] = baselineEntry(calls);
    }
    for (const reviewedPath of Object.keys(baseline)) {
        if (seen.has(reviewedPath)) continue;
        changes.push({
            file: reviewedPath,
            before: { counts: baseline[reviewedPath].counts, fingerprint: baseline[reviewedPath].fingerprint },
            after: null,
            removed: baseline[reviewedPath].calls ?? [],
            added: [],
        });
        delete next[reviewedPath];
    }
    return { baseline: next, changes, errors };
};

export const formatChanges = changes => changes.flatMap(change => {
    const before = `Q${change.before.counts[0]}/M${change.before.counts[1]} ${change.before.fingerprint}`;
    const after = change.after
        ? `Q${change.after.counts[0]}/M${change.after.counts[1]} ${change.after.fingerprint}`
        : 'removed from baseline (file missing or no hooks)';
    return [
        `${change.file}: ${before} -> ${after}`,
        ...change.removed.map(call => `  - ${call.kind} ${call.signature}`),
        ...change.added.map(call => `  + ${call.kind} ${call.signature} line ${call.line}: ${call.text}`),
    ];
}).join('\n');

const isMain = process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url;
if (isMain) {
    const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
    const update = process.argv.slice(2).includes('--update');
    const baseline = loadBaseline();
    let errors;
    if (update) {
        const result = updateBaseline(root, baseline);
        errors = result.errors;
        if (result.changes.length === 0) {
            console.log('Query feedback baseline already up to date.');
        } else {
            console.log(formatChanges(result.changes));
            saveBaseline(result.baseline);
            console.log(`Updated ${result.changes.length} baseline entr${result.changes.length === 1 ? 'y' : 'ies'}; review the loading, error, empty and pending policy of each file above.`);
        }
    } else {
        errors = checkQueryFeedback(root, baseline);
    }
    if (errors.length > 0) {
        console.error(errors.join('\n'));
        process.exitCode = 1;
    } else if (!update) {
        console.log(`Query feedback guard passed (${Object.keys(baseline).length} reviewed files).`);
    }
}
