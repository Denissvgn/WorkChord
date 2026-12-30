/// <reference types="node" />

/**
 * Finds Russian texts that double a full stop after a date. A short date ends in "г.", so a text must not put
 * its own stop straight after one. The source says which placeholders receive dates: every translation call is
 * followed back through variables, helper returns, spreads, parameters and JSX props to a date formatter, and
 * a formatter counts when what it writes in Russian really ends with a stop. Nothing is listed by hand.
 */
import { resolve } from 'node:path';
import { format } from 'date-fns';
import { ru } from 'date-fns/locale';
import ts from 'typescript';
import * as formatters from '../utils/formatDate';

/** A full stop, but not an ellipsis written as three dots. */
const STOP = /^\.(?!\.\.)/;
const MONTHS = Array.from({ length: 12 }, (_, month) => new Date(2026, month, 5, 9, 5));

const formatterEndsWithStop = (name: string) => {
    const formatter = (formatters as Record<string, unknown>)[name];
    return typeof formatter === 'function' && MONTHS.some(date => String(formatter(date, 'ru')).endsWith('.'));
};
const patternEndsWithStop = (pattern: string) => MONTHS.some(date => format(date, pattern, { locale: ru }).endsWith('.'));

const escape = (value: string) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

const unwrap = (node: ts.Expression): ts.Expression => (
    ts.isParenthesizedExpression(node) || ts.isAsExpression(node) || ts.isNonNullExpression(node)
        || ts.isSatisfiesExpression(node) || ts.isAwaitExpression(node) ? unwrap(node.expression) : node
);

const returnsOf = (fn: ts.SignatureDeclaration): ts.Expression[] => {
    const body = (fn as ts.FunctionLikeDeclaration).body;
    if (!body) return [];
    if (!ts.isBlock(body)) return [body as ts.Expression];
    const found: ts.Expression[] = [];
    const visit = (node: ts.Node) => {
        if (ts.isFunctionLike(node)) return;
        if (ts.isReturnStatement(node) && node.expression) found.push(node.expression);
        ts.forEachChild(node, visit);
    };
    visit(body);
    return found;
};

const functionOf = (declaration: ts.Node | undefined): ts.FunctionLikeDeclaration | undefined => {
    if (!declaration) return undefined;
    if (ts.isFunctionDeclaration(declaration) || ts.isMethodDeclaration(declaration)) return declaration;
    if ((ts.isVariableDeclaration(declaration) || ts.isPropertyAssignment(declaration)) && declaration.initializer) {
        const value = unwrap(declaration.initializer);
        if (ts.isArrowFunction(value) || ts.isFunctionExpression(value)) return value;
    }
    return undefined;
};

export interface DatedTextReport {
    /** Each stop that doubles, and each date handed to a text the check cannot name. */
    offences: string[];
    /** "key placeholder" for every text that receives a date. */
    dated: string[];
}

/** Reads `roots` (paths below `src`) and their imports; `planted` adds in-memory sources for the check's own tests. */
export const findDoubledStops = (
    roots: string[], texts: Record<string, string>, planted: Record<string, string> = {},
): DatedTextReport => {
    const source = resolve(process.cwd(), 'src');
    const config = ts.readConfigFile(resolve(process.cwd(), 'tsconfig.app.json'), ts.sys.readFile);
    const { options } = ts.parseJsonConfigFileContent(config.config, ts.sys, process.cwd());
    const virtual = new Map(Object.entries(planted).map(([name, text]) => [resolve(source, name), text]));
    const host = ts.createCompilerHost(options, true);
    const { fileExists, readFile } = host;
    host.fileExists = name => virtual.has(name) || fileExists.call(host, name);
    host.readFile = name => virtual.get(name) ?? readFile.call(host, name);
    const program = ts.createProgram([...roots.map(name => resolve(source, name)), ...virtual.keys()], options, host);
    const checker = program.getTypeChecker();
    const files = program.getSourceFiles().filter(file => file.fileName.startsWith(`${source}/`)
        && !file.isDeclarationFile && !file.fileName.startsWith(`${source}/i18n/`));

    const declarationOf = (node: ts.Node): ts.Declaration | undefined => {
        let symbol = ts.isShorthandPropertyAssignment(node.parent) && node.parent.name === node
            ? checker.getShorthandAssignmentValueSymbol(node.parent) : checker.getSymbolAtLocation(node);
        if (symbol && symbol.flags & ts.SymbolFlags.Alias) symbol = checker.getAliasedSymbol(symbol);
        return symbol?.valueDeclaration ?? symbol?.declarations?.[0];
    };
    const calleeDeclaration = (call: ts.CallExpression) => {
        const callee = unwrap(call.expression);
        return declarationOf(ts.isPropertyAccessExpression(callee) ? callee.name : callee);
    };
    /** The i18next translation function, however it is named or passed around. */
    const translations = new Map<ts.CallExpression, boolean>();
    const isTranslation = (call: ts.CallExpression) => {
        let known = translations.get(call);
        if (known === undefined) {
            known = checker.getResolvedSignature(call)?.declaration?.getSourceFile().fileName.includes('/node_modules/i18next/') ?? false;
            translations.set(call, known);
        }
        return known;
    };
    /** What a formatter call writes: whether it ends with a stop, or undefined for any other call. */
    const formatterCall = (call: ts.CallExpression): boolean | undefined => {
        const callee = unwrap(call.expression);
        if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'toLocaleDateString') return true;
        const declaration = calleeDeclaration(call);
        const file = declaration?.getSourceFile().fileName ?? '';
        const name = declaration ? ts.getNameOfDeclaration(declaration)?.getText() ?? '' : '';
        if (file === `${source}/utils/formatDate.ts`) return formatterEndsWithStop(name);
        if (file.includes('/node_modules/date-fns/') && name === 'format') {
            const pattern = call.arguments[1];
            return pattern && ts.isStringLiteralLike(pattern) ? patternEndsWithStop(pattern.text) : true;
        }
        return undefined;
    };

    // What each variable, parameter, property and prop is given anywhere in the source.
    const given = new Map<ts.Node, ts.Expression[]>();
    const give = (to: ts.Node | undefined, value: ts.Expression) => {
        if (!to) return;
        const values = given.get(to);
        if (values) values.push(value); else given.set(to, [value]);
    };
    const calls: ts.CallExpression[] = [];
    const attributes: ts.JsxAttribute[] = [];
    const joins: ts.Node[] = [];
    const index = (node: ts.Node) => {
        if ((ts.isVariableDeclaration(node) || ts.isPropertyAssignment(node)) && node.initializer) give(node, node.initializer);
        if (ts.isFunctionDeclaration(node) || ts.isMethodDeclaration(node)) returnsOf(node).forEach(value => give(node, value));
        if (ts.isBindingElement(node) && ts.isIdentifier(node.name)) {
            const owner = node.parent.parent;
            if (ts.isVariableDeclaration(owner) && owner.initializer) give(node, owner.initializer);
        }
        if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken && ts.isIdentifier(node.left)) {
            give(declarationOf(node.left), node.right);
        }
        if (ts.isJsxAttribute(node)) attributes.push(node);
        if (ts.isCallExpression(node)) {
            calls.push(node);
            const fn = functionOf(calleeDeclaration(node));
            node.arguments.forEach((argument, position) => {
                if (fn?.parameters[position]) give(fn.parameters[position], argument);
                // A callback of `dates.map(...)` receives what the list holds.
                const callee = unwrap(node.expression);
                if (!fn && ts.isPropertyAccessExpression(callee) && ts.isArrowFunction(argument) && argument.parameters[0]) {
                    give(argument.parameters[0], callee.expression);
                }
            });
        }
        if (ts.isTemplateExpression(node) || ts.isBinaryExpression(node) || ts.isCallExpression(node)
            || ts.isJsxElement(node) || ts.isJsxFragment(node)) joins.push(node);
        ts.forEachChild(node, index);
    };
    files.forEach(index);

    /** The patterns a key expression can take; a part the source does not spell out matches anything. */
    const keys = (node: ts.Expression, seen = new Set<ts.Node>()): string[] => {
        const value = unwrap(node);
        if (seen.has(value)) return ['.*'];
        const inner = new Set(seen).add(value);
        if (ts.isStringLiteralLike(value)) return [escape(value.text)];
        if (ts.isTemplateExpression(value)) {
            return value.templateSpans.reduce((prefixes, span) => prefixes.flatMap(prefix => (
                keys(span.expression, inner).map(part => prefix + part + escape(span.literal.text)))), [escape(value.head.text)]);
        }
        if (ts.isConditionalExpression(value)) return [...keys(value.whenTrue, inner), ...keys(value.whenFalse, inner)];
        if (ts.isArrayLiteralExpression(value)) return value.elements.flatMap(element => keys(element, inner));
        if (ts.isIdentifier(value)) {
            const declaration = declarationOf(value);
            const values = declaration ? given.get(declaration) : undefined;
            if (values) return values.flatMap(item => keys(item, inner));
        }
        return ['.*'];
    };
    const plural = '(?:_(?:zero|one|two|few|many|other))?';
    const matching = (patterns: string[]) => {
        const named = patterns.filter(pattern => /[A-Za-z]/.test(pattern.replaceAll('.*', '')));
        const tests = named.map(pattern => new RegExp(`^${pattern}${plural}$`));
        return Object.keys(texts).filter(key => tests.some(test => test.test(key)));
    };

    const placeholderOf = (name: string) => `\\{\\{-?\\s*${escape(name)}\\s*(,[^}]*)?\\}\\}`;

    /** The values an options argument gives each placeholder; `*` when its names cannot be read. */
    const placeholders = (node: ts.Expression, seen = new Set<ts.Node>()): [string, ts.Expression][] => {
        const value = unwrap(node);
        if (seen.has(value)) return [];
        const inner = new Set(seen).add(value);
        const each = (items: ts.Expression[]) => items.flatMap(item => placeholders(item, inner));
        if (ts.isObjectLiteralExpression(value)) {
            return value.properties.flatMap((property): [string, ts.Expression][] => {
                if (ts.isSpreadAssignment(property)) return placeholders(property.expression, inner);
                if (ts.isShorthandPropertyAssignment(property)) return [[property.name.text, property.name]];
                if (ts.isPropertyAssignment(property)) return [[property.name.getText().replace(/['"]/g, ''), property.initializer]];
                return [];
            });
        }
        if (ts.isConditionalExpression(value)) return each([value.whenTrue, value.whenFalse]);
        if (ts.isBinaryExpression(value)) return each([value.left, value.right]);
        if (ts.isIdentifier(value)) {
            const declaration = declarationOf(value);
            const values = declaration ? given.get(declaration) : undefined;
            if (values) return each(values);
        }
        if (ts.isCallExpression(value)) {
            const fn = functionOf(calleeDeclaration(value));
            if (fn) return each(returnsOf(fn));
        }
        return [['*', value]];
    };
    const optionsOf = (call: ts.CallExpression) => call.arguments.slice(1).find(argument => !ts.isStringLiteralLike(argument));

    const ends = new Set<ts.Node>();
    /** Whether what `node` writes can end with a date's stop, given the declarations already known to. */
    const endsDated = (node: ts.Expression): boolean => {
        const value = unwrap(node);
        if (ts.isIdentifier(value)) {
            const declaration = declarationOf(value);
            if (!declaration) return false;
            if (ends.has(declaration)) return true;
            // A destructured parameter, `({ when }) => ...`, reads the prop or property of that name.
            if (!ts.isBindingElement(declaration) || !ts.isObjectBindingPattern(declaration.parent)
                || !ts.isParameter(declaration.parent.parent)) return false;
            const name = (declaration.propertyName ?? declaration.name).getText();
            const property = checker.getTypeAtLocation(declaration.parent).getProperty(name)?.declarations?.[0];
            return Boolean(property && ends.has(property));
        }
        if (ts.isPropertyAccessExpression(value)) {
            if (value.name.text === 'length') return false;
            const declaration = declarationOf(value.name);
            if (declaration && given.has(declaration)) return ends.has(declaration);
            return endsDated(value.expression);
        }
        if (ts.isElementAccessExpression(value)) return endsDated(value.expression);
        if (ts.isArrowFunction(value) || ts.isFunctionExpression(value)) return returnsOf(value).some(endsDated);
        if (ts.isTemplateExpression(value)) {
            const { templateSpans } = value;
            return templateSpans[templateSpans.length - 1].literal.text === '' && templateSpans.some(span => endsDated(span.expression));
        }
        if (ts.isBinaryExpression(value)) {
            const operator = value.operatorToken.kind;
            if (operator === ts.SyntaxKind.AmpersandAmpersandToken) return endsDated(value.right);
            const either = [ts.SyntaxKind.PlusToken, ts.SyntaxKind.BarBarToken, ts.SyntaxKind.QuestionQuestionToken];
            return either.includes(operator) && (endsDated(value.left) || endsDated(value.right));
        }
        if (ts.isConditionalExpression(value)) return endsDated(value.whenTrue) || endsDated(value.whenFalse);
        if (ts.isArrayLiteralExpression(value)) return value.elements.some(endsDated);
        if (ts.isSpreadElement(value)) return endsDated(value.expression);
        if (ts.isObjectLiteralExpression(value)) {
            return value.properties.some(property => (ts.isPropertyAssignment(property) ? endsDated(property.initializer)
                : ts.isShorthandPropertyAssignment(property) ? endsDated(property.name)
                    : ts.isSpreadAssignment(property) && endsDated(property.expression)));
        }
        if (!ts.isCallExpression(value)) return false;
        const written = formatterCall(value);
        if (written !== undefined) return written;
        const declaration = calleeDeclaration(value);
        // A function of this source has its own entry, filled from what it returns.
        if (declaration && functionOf(declaration)) return ends.has(declaration);
        const callee = unwrap(value.expression);
        // Without a date going in, none comes out. This is asked first: resolving a signature is costly.
        const takesDate = value.arguments.some(endsDated) || (ts.isPropertyAccessExpression(callee) && endsDated(callee.expression));
        if (!takesDate || !isTranslation(value)) return takesDate;
        // A translated phrase passes the date on when its own text ends with it, stop or no stop.
        const passedOptions = optionsOf(value);
        if (!passedOptions) return false;
        const found = matching(keys(value.arguments[0]));
        return placeholders(passedOptions).some(([name, item]) => endsDated(item)
            && found.some(key => new RegExp(`${placeholderOf(name)}\\.?$`).test(texts[key])));
    };
    const passed = new Set<ts.JsxAttribute>();
    for (let size = -1; size !== ends.size + passed.size;) {
        size = ends.size + passed.size;
        // Finding the prop an attribute fills asks the type checker, so only dated values are looked up.
        for (const attribute of attributes) {
            const value = attribute.initializer && ts.isJsxExpression(attribute.initializer) ? attribute.initializer.expression : undefined;
            if (!value || passed.has(attribute) || !endsDated(value)) continue;
            passed.add(attribute);
            give(checker.getContextualType(attribute.parent)?.getProperty(attribute.name.getText())?.declarations?.[0], value);
        }
        given.forEach((values, declaration) => {
            if (!ends.has(declaration) && values.some(endsDated)) ends.add(declaration);
        });
    }

    const offences = new Set<string>();
    const dated = new Set<string>();
    const at = (node: ts.Node) => {
        const file = node.getSourceFile();
        return `${file.fileName.slice(source.length + 1)}:${file.getLineAndCharacterOfPosition(node.getStart()).line + 1}`;
    };

    for (const call of calls) {
        const passedOptions = optionsOf(call);
        if (!passedOptions) continue;
        const received = placeholders(passedOptions).filter(([, item]) => endsDated(item));
        if (received.length === 0 || !isTranslation(call)) continue;
        for (const [name] of received) {
            const found = matching(keys(call.arguments[0]));
            if (found.length === 0 || name === '*') offences.add(`${at(call)}: a date reaches a text this check cannot name`);
            const placeholder = placeholderOf(name);
            for (const key of found) {
                if (!new RegExp(placeholder).test(texts[key])) continue;
                dated.add(`${key} ${name}`);
                if (new RegExp(`${placeholder}\\.(?!\\.\\.)`).test(texts[key])) offences.add(`${key}: a stop after {{${name}}} (${at(call)})`);
            }
        }
    }

    // Sentences put together in code.
    const startsWithStop = (node: ts.Node | undefined): boolean => Boolean(node && (
        ts.isJsxText(node) ? STOP.test(node.text)
            : ts.isJsxExpression(node) ? node.expression && startsWithStop(node.expression)
                : ts.isStringLiteralLike(node) ? STOP.test(node.text)
                    : ts.isTemplateExpression(node) && STOP.test(node.head.text)));
    const joined = (node: ts.Node) => offences.add(`${at(node)}: code puts a stop after a date`);
    for (const node of joins) {
        if (ts.isTemplateExpression(node)) {
            node.templateSpans.forEach(span => { if (STOP.test(span.literal.text) && endsDated(span.expression)) joined(span.expression); });
        } else if (ts.isBinaryExpression(node)) {
            if (node.operatorToken.kind === ts.SyntaxKind.PlusToken && startsWithStop(node.right) && endsDated(node.left)) joined(node);
        } else if (ts.isCallExpression(node)) {
            const callee = unwrap(node.expression);
            if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'join' && startsWithStop(node.arguments[0])
                && endsDated(callee.expression)) joined(node);
        } else if (ts.isJsxElement(node) || ts.isJsxFragment(node)) {
            node.children.forEach((child, position) => {
                if (ts.isJsxExpression(child) && child.expression && startsWithStop(node.children[position + 1])
                    && endsDated(child.expression)) joined(child);
            });
        }
    }

    return { offences: [...offences].sort(), dated: [...dated].sort() };
};
