import type { TFunction } from 'i18next';

/**
 * Where things are in the manifest editor: the line of each JSON path, so a
 * problem can say "line 12" and the editor can jump there.
 */

export interface EditorIssue {
    line: number | null;
    path: string | null;
    message: string;
    /** The server's code for the rule, quoted in the disclosure below the problems. */
    code?: string;
    /** The server's own words, kept there too when the page has none for the rule. */
    serverMessage?: string;
}

const lineAt = (text: string, position: number) => text.slice(0, Math.max(0, position)).split('\n').length;

/** Paths such as `workers[0].role` mapped to the 1-based line where their key or value starts. */
const manifestPathLines = (text: string): Map<string, number> => {
    const lines = new Map<string, number>();
    type Frame = { kind: 'object'; key: string | null } | { kind: 'array'; index: number };
    const stack: Frame[] = [];
    let line = 1;
    const pathOf = (extra?: string | number) => {
        const parts = stack.map(frame => frame.kind === 'object' ? frame.key : frame.index);
        if (extra !== undefined) parts.push(extra);
        return parts.filter(part => part !== null && part !== -1).reduce<string>((path, part) => (
            typeof part === 'number' ? `${path}[${part}]` : path ? `${path}.${part}` : String(part)), '');
    };
    const beginValue = () => {
        const top = stack[stack.length - 1];
        if (top?.kind === 'array') {
            top.index += 1;
            lines.set(pathOf(), line);
        }
    };
    let expectKey = false;
    for (let i = 0; i < text.length; i += 1) {
        const char = text[i];
        if (char === '\n') { line += 1; continue; }
        if (char === '"') {
            let end = i + 1;
            while (end < text.length && text[end] !== '"') end += text[end] === '\\' ? 2 : 1;
            const value = text.slice(i + 1, end);
            const top = stack[stack.length - 1];
            if (expectKey && top?.kind === 'object') {
                top.key = value;
                lines.set(pathOf(), line);
                expectKey = false;
            } else {
                beginValue();
            }
            i = end;
            continue;
        }
        if (char === '{') { beginValue(); stack.push({ kind: 'object', key: null }); expectKey = true; continue; }
        if (char === '[') { beginValue(); stack.push({ kind: 'array', index: -1 }); continue; }
        if (char === '}' || char === ']') { stack.pop(); continue; }
        if (char === ',') { if (stack[stack.length - 1]?.kind === 'object') expectKey = true; continue; }
        if (/[-0-9tfn]/.test(char)) {
            beginValue();
            while (i + 1 < text.length && /[-+.0-9a-zA-Z]/.test(text[i + 1])) i += 1;
        }
    }
    return lines;
};

/** The line of a path, or of its nearest parent that exists in the text. */
export const lineForPath = (text: string, path: string): number | null => {
    const lines = manifestPathLines(text);
    let candidate = path;
    while (candidate) {
        const found = lines.get(candidate);
        if (found !== undefined) return found;
        const cut = Math.max(candidate.lastIndexOf('.'), candidate.lastIndexOf('['));
        candidate = cut > 0 ? candidate.slice(0, cut) : '';
    }
    return null;
};

/** The line of a path only when the path itself is in the text (no parent fallback). */
export const lineForExactPath = (text: string, path: string): number | null => (
    manifestPathLines(text).get(path) ?? null
);

const SECTION_DEFAULTS: Record<string, unknown> = {
    schema_version: 'agent-team-master-v1',
    controller: {},
    workers: [],
    verifiers: [],
    model_binding_keys: [],
};

/**
 * Adds an empty section (for example `workers` or `controller.model_binding_keys`)
 * to a manifest that parses as a JSON object. Returns null when the text is not
 * such an object, so the caller can point at the syntax problem instead.
 */
export const addManifestSection = (text: string, path: string): string | null => {
    let root: unknown;
    try { root = JSON.parse(text); } catch { return null; }
    if (!root || typeof root !== 'object' || Array.isArray(root)) return null;
    const parts = path.split('.');
    let node = root as Record<string, unknown>;
    for (const part of parts.slice(0, -1)) {
        const next = node[part];
        if (next === undefined) node[part] = {};
        else if (!next || typeof next !== 'object' || Array.isArray(next)) return null;
        node = node[part] as Record<string, unknown>;
    }
    const last = parts[parts.length - 1];
    if (node[last] === undefined) {
        const fallback = SECTION_DEFAULTS[last];
        node[last] = typeof fallback === 'object' ? structuredClone(fallback) : fallback ?? null;
    }
    return `${JSON.stringify(root, null, 2)}\n`;
};

/**
 * Engines that report no position quote about ten characters on each side of
 * the bad token instead; find that excerpt in the text.
 */
const excerptLine = (text: string, message: string): number | null => {
    if (/unexpected end/i.test(message)) return text.trimEnd().split('\n').length;
    const match = /Unexpected token '(.+?)', (\.\.\.)?"([\s\S]*?)"(?:\.\.\.)? is not valid JSON/.exec(message);
    if (!match) return null;
    const [, token, leading, excerpt] = match;
    const start = text.indexOf(excerpt);
    if (start < 0) return null;
    return lineAt(text, start + (leading ? 10 : Math.max(0, excerpt.indexOf(token))));
};

/** A JSON syntax error with the line it happened on, when the browser reports a position. */
export const syntaxIssue = (text: string, error: unknown): EditorIssue | null => {
    if (!(error instanceof SyntaxError)) return null;
    const lineColumn = /line (\d+) column (\d+)/i.exec(error.message);
    const position = /position (\d+)/i.exec(error.message);
    const line = lineColumn ? Number(lineColumn[1]) : position ? lineAt(text, Number(position[1])) : excerptLine(text, error.message);
    return { line, path: null, message: error.message };
};

/** The secret check names a JSON path such as `$.workers[0].token`. */
export const pathIssue = (text: string, message: string): EditorIssue => {
    const match = /\$\.([\w.[\]-]+)/.exec(message);
    const path = match ? match[1] : null;
    return { line: path ? lineForPath(text, path) : null, path, message };
};

const KEY_SHAPE = /^[a-z][a-z0-9_]*$/;

/** A value i18next never holds, so that a missing text is told apart from an empty one. */
const NO_TEXT = '\u0000';

/** One broken rule as the server names it: in a 422 `detail`, a 400 `detail.errors` or a refused connection. */
export interface RuleItem {
    path: string;
    serverMessage: string;
    type: unknown;
    code: string | null;
    params: unknown;
}

/** The items of a list of broken rules; `loc` such as ["body", "manifest", "workers", 0, "role"] becomes `workers[0].role`. */
export const ruleItems = (list: unknown): RuleItem[] => {
    if (!Array.isArray(list)) return [];
    return list.flatMap(item => {
        if (!item || typeof item !== 'object' || !Array.isArray((item as { loc?: unknown }).loc)) return [];
        const loc = ((item as { loc: Array<string | number> }).loc).filter(part => part !== 'body' && part !== 'manifest' && part !== 'header');
        const path = loc.reduce<string>((value, part) => typeof part === 'number' ? `${value}[${part}]` : value ? `${value}.${part}` : String(part), '');
        const { msg, type, code, params } = item as { msg?: unknown; type?: unknown; code?: unknown; params?: unknown };
        return [{ path, serverMessage: String(msg ?? ''), type, code: typeof code === 'string' && code ? code : null, params }];
    });
};

/** The sentence for one broken rule, from its stable code or its Pydantic type; null when this page has no text for it. */
export const ruleText = (t: TFunction, item: Pick<RuleItem, 'type' | 'code' | 'params' | 'path'>): string | null => {
    // The page sends no empty reason, so a server that received none is older than the page, or the reason was dropped on the way.
    if (item.path === 'X-Agent-Rationale' && (item.type === 'string_too_short' || item.type === 'missing')) {
        return t('agentTeamSetup.requestFailure.reasonNotReceived');
    }
    const params = item.params && typeof item.params === 'object' ? item.params as Record<string, unknown> : {};
    const keys: string[] = [];
    if (item.code && KEY_SHAPE.test(item.code)) {
        const rule = typeof params.rule === 'string' && KEY_SHAPE.test(params.rule) ? params.rule : null;
        if (rule) keys.push(`agentTeamSetup.schemaErrors.rules.${item.code}_${rule}`);
        keys.push(`agentTeamSetup.schemaErrors.rules.${item.code}`);
    }
    if (typeof item.type === 'string' && KEY_SHAPE.test(item.type)) keys.push(`agentTeamSetup.schemaErrors.types.${item.type}`);
    if (keys.length === 0) return null;
    const text = t(keys, { path: item.path || '/', ...params, defaultValue: NO_TEXT });
    return text === NO_TEXT ? null : text;
};

/**
 * FastAPI field errors, worded in the interface language and placed on the line of their path. A rule the page does not
 * know gets a general sentence that names the path, and keeps the server's words for the disclosure. Without `t` an
 * item keeps the server's `msg`.
 */
export const fieldIssues = (text: string, detail: unknown, t?: TFunction): EditorIssue[] => ruleItems(detail).map(item => {
    const line = item.path ? lineForPath(text, item.path) : null;
    const path = item.path || null;
    if (!t) return { line, path, message: item.serverMessage };
    const worded = ruleText(t, item);
    const unknown = () => t(item.path ? 'agentTeamSetup.requestFailure.unknownItem' : 'agentTeamSetup.requestFailure.unknownItemNoPath', { path: item.path });
    return {
        line, path, message: worded ?? unknown(),
        ...(item.code ? { code: item.code } : {}),
        ...(worded === null && item.serverMessage ? { serverMessage: item.serverMessage } : {}),
    };
});

/** Character offsets of a 1-based line, to select it in a textarea. */
export const lineRange = (text: string, line: number): [number, number] => {
    const rows = text.split('\n');
    const start = rows.slice(0, line - 1).reduce((sum, row) => sum + row.length + 1, 0);
    return [start, start + (rows[line - 1]?.length ?? 0)];
};
