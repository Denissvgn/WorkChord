import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { InternalAxiosRequestConfig } from 'axios';

/**
 * Checks a request the API client sends against a client contract that the backend exports
 * (`scripts/generate_client_contract.py`): the route and method exist, path and query parameters are
 * declared, every header the route requires is sent, and the body names every required field and no field
 * the route does not accept. A body field the server does not declare is reported, so a misspelt revision
 * such as `revision` in place of `expected_revision` fails instead of being dropped or refused at run time.
 *
 * Every value is also held to the limits its schema declares. A schema that uses a construct this check
 * does not know is reported by name and place, so a limit is never skipped without notice. Rules the server
 * applies outside its schema, such as trimming or refusing a blank text, are not visible here.
 */

type Schema = {
    $ref?: string;
    type?: string;
    enum?: unknown[];
    const?: unknown;
    anyOf?: Schema[];
    allOf?: Schema[];
    properties?: Record<string, Schema>;
    required?: string[];
    additionalProperties?: boolean | Schema;
    items?: Schema;
    format?: string;
    pattern?: string;
    minLength?: number;
    maxLength?: number;
    minimum?: number;
    maximum?: number;
    exclusiveMinimum?: number;
    exclusiveMaximum?: number;
    minItems?: number;
    maxItems?: number;
    minProperties?: number;
    maxProperties?: number;
};
type Parameter = { name: string; in: 'path' | 'query' | 'header' | 'cookie'; required?: boolean; schema?: Schema };
type Operation = {
    parameters?: Parameter[];
    requestBody?: { required?: boolean; content?: Record<string, { schema?: Schema }> };
};
export type ApiContract = {
    paths: Record<string, Record<string, Operation>>;
    components: { schemas: Record<string, Schema> };
};
export type ContractName = 'client-contract-v1' | 'admin-client-contract-v1';
export type ContractCall = {
    method: string;
    /** As the API client receives it: relative to its `/api` base, with path values already encoded. */
    url: string;
    data?: unknown;
    params?: Record<string, unknown>;
    /** Headers the call itself sets; a header the route requires must be among them. */
    headers?: Record<string, unknown>;
};

const API_BASE = '/api';

export const loadContract = (name: ContractName): ApiContract => JSON.parse(
    readFileSync(resolve(process.cwd(), '../backend/tests/fixtures', `${name}.json`), 'utf8'),
) as ApiContract;

const BODY_METHODS = new Set(['post', 'put', 'patch']);

/**
 * The call a mocked axios instance received: `get`/`delete` take `(url, config)`, `post`/`put`/`patch`
 * take `(url, data, config)`.
 */
export const callFromAxiosArgs = (method: string, args: unknown[]): ContractCall => {
    const lower = method.toLowerCase();
    const [url, second, third] = args as [string, unknown, unknown];
    const config = (BODY_METHODS.has(lower) ? third : second) as
        | { params?: Record<string, unknown>; data?: unknown; headers?: Record<string, unknown> }
        | undefined;
    return {
        method: lower,
        url,
        data: BODY_METHODS.has(lower) ? second : config?.data,
        params: config?.params,
        headers: config?.headers,
    };
};

/**
 * The request as the transport of the real API client receives it: the headers after every interceptor and
 * the body as it is serialised. A test installs an adapter and reads each request from its configuration.
 */
export const callFromRequestConfig = (config: InternalAxiosRequestConfig): ContractCall => ({
    method: (config.method ?? 'get').toLowerCase(),
    url: config.url ?? '',
    data: typeof config.data === 'string' ? JSON.parse(config.data) : config.data,
    params: config.params,
    headers: config.headers.toJSON(),
});

const segments = (path: string) => path.split('/').filter(Boolean);

/** The contract path a URL resolves to; a literal segment wins over a template (`/resolve` over `/{id}`). */
const matchPath = (contract: ApiContract, url: string) => {
    const actual = segments(`${API_BASE}${url.split('?')[0]}`);
    let best: { template: string; values: Record<string, string>; literals: number } | null = null;
    for (const template of Object.keys(contract.paths)) {
        const expected = segments(template);
        if (expected.length !== actual.length) continue;
        const values: Record<string, string> = {};
        let literals = 0;
        const matches = expected.every((part, index) => {
            const placeholder = /^\{(.+)\}$/.exec(part);
            if (placeholder) {
                values[placeholder[1]] = decodeURIComponent(actual[index]);
                return actual[index].length > 0;
            }
            literals += 1;
            return part === actual[index];
        });
        if (matches && (!best || literals > best.literals)) best = { template, values, literals };
    }
    return best;
};

const kindOf = (value: unknown) => (value === null ? 'null' : Array.isArray(value) ? 'array' : typeof value);

const BOUND_KEYWORDS = [
    'minLength', 'maxLength', 'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum',
    'minItems', 'maxItems', 'minProperties', 'maxProperties',
] as const;
const ENFORCED_KEYWORDS = new Set<string>([
    '$ref', 'type', 'enum', 'const', 'anyOf', 'allOf', 'properties', 'required', 'additionalProperties', 'items',
    'format', 'pattern', ...BOUND_KEYWORDS,
]);
/** Keywords that limit no value here. `x-secret-free` marks a model whose secret scan only the server runs. */
const ANNOTATION_KEYWORDS = new Set(['title', 'description', 'default', 'writeOnly', 'x-secret-free']);
const TYPES = new Set(['null', 'string', 'boolean', 'integer', 'number', 'array', 'object']);

const isCalendarDate = (text: string) => {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) return false;
    const date = new Date(`${text}T00:00:00Z`);
    // A day past the end of its month rolls over into the next one instead of being refused.
    return !Number.isNaN(date.getTime()) && date.toISOString().startsWith(text);
};
const FORMATS: Record<string, (text: string) => boolean> = {
    date: isCalendarDate,
    'date-time': (text) => {
        const match = /^(.{10})[T ]([01]\d|2[0-3]):[0-5]\d(:[0-5]\d(\.\d+)?)?(Z|[+-]([01]\d|2[0-3]):?[0-5]\d)?$/i.exec(text);
        return match !== null && isCalendarDate(match[1]);
    },
    uuid: (text) => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(text),
    /** Says how to show a value, not what it may be. */
    password: () => true,
};

/**
 * The published patterns come from Python. `\w`, `\b` and their negations read only ASCII in JavaScript,
 * so a pattern that uses one is not checked. `\d` and `\s` also differ, but only for non-ASCII digits
 * (refused here, accepted by the server) and for U+0085 and U+FEFF. A pattern is searched rather than
 * matched whole, as JSON Schema says: the decimal patterns have no end anchor, so they accept more than
 * the server does.
 */
const compilePattern = (pattern: string) => {
    if (/\\[wWbBD]/.test(pattern)) return null;
    try {
        return new RegExp(pattern, 'u');
    } catch {
        return null;
    }
};

const UNSUPPORTED = 'is not supported by the contract check';

/** What one schema node asks for that this check cannot enforce. */
const unsupportedIn = (schema: Schema, where: string): string[] => {
    // `true` and `false` are schemas too, and `false` refuses every value.
    if (kindOf(schema) !== 'object') return [`${where}: a schema that is not an object ${UNSUPPORTED}`];
    const found = Object.keys(schema)
        .filter((key) => !ENFORCED_KEYWORDS.has(key) && !ANNOTATION_KEYWORDS.has(key))
        .map((key) => `keyword \`${key}\``);
    if (schema.type !== undefined && !TYPES.has(schema.type)) found.push(`type \`${JSON.stringify(schema.type)}\``);
    if (schema.format !== undefined && !(schema.format in FORMATS)) found.push(`format \`${schema.format}\``);
    if (schema.pattern !== undefined && !compilePattern(schema.pattern)) found.push(`pattern \`${schema.pattern}\``);
    if (schema.items !== undefined && kindOf(schema.items) !== 'object') found.push('keyword `items` that is not one schema');
    for (const key of BOUND_KEYWORDS) {
        if (schema[key] !== undefined && typeof schema[key] !== 'number') found.push(`keyword \`${key}\` that is not a number`);
    }
    return found.map((what) => `${where}: ${what} ${UNSUPPORTED}`);
};

const referenceName = (ref: string) => ref.replace('#/components/schemas/', '');

/** Whether a union branch is written for values of this kind. */
const writtenFor = (contract: ApiContract, schema: Schema, value: unknown) => {
    const type = (schema.$ref ? contract.components.schemas[referenceName(schema.$ref)] : schema)?.type;
    return type === undefined || (type === 'integer' ? 'number' : type) === kindOf(value);
};

/**
 * A value passes a union when one branch accepts it. Otherwise the branch written for this kind of value
 * is reported, so a nullable field names the limit it broke and not that it expected null.
 */
const unionViolations = (contract: ApiContract, options: Schema[], value: unknown, where: string): string[] => {
    const results = options.map((option) => ({ option, problems: valueViolations(contract, option, value, where) }));
    if (results.some(({ problems }) => problems.length === 0)) return [];
    const sameKind = results.filter(({ option }) => writtenFor(contract, option, value));
    const closest = (sameKind.length ? sameKind : results).reduce((a, b) => (b.problems.length < a.problems.length ? b : a));
    const unsupported = results.flatMap(({ problems }) => problems.filter((problem) => problem.endsWith(UNSUPPORTED)));
    return [...new Set([...closest.problems, ...unsupported])];
};

const hasType = (type: string, value: unknown) => {
    if (type === 'integer') return Number.isInteger(value);
    if (type === 'number') return Number.isFinite(value);
    return kindOf(value) === type;
};

const stringViolations = (schema: Schema, value: string, where: string): string[] => {
    const problems: string[] = [];
    // The server counts characters, so one outside the basic plane is one and not two UTF-16 units.
    const length = [...value].length;
    if (length < (schema.minLength ?? 0)) problems.push(`${where}: length ${length} is less than minLength ${schema.minLength}`);
    if (length > (schema.maxLength ?? Infinity)) problems.push(`${where}: length ${length} is greater than maxLength ${schema.maxLength}`);
    if (schema.pattern !== undefined && compilePattern(schema.pattern)?.test(value) === false) {
        problems.push(`${where}: ${JSON.stringify(value)} does not match pattern ${schema.pattern}`);
    }
    if (schema.format !== undefined && FORMATS[schema.format]?.(value) === false) {
        problems.push(`${where}: ${JSON.stringify(value)} is not a valid ${schema.format}`);
    }
    return problems;
};

const numberViolations = (schema: Schema, value: number, where: string): string[] => {
    const { minimum, maximum, exclusiveMinimum, exclusiveMaximum } = schema;
    const problems: string[] = [];
    if (minimum !== undefined && value < minimum) problems.push(`${where}: ${value} is less than minimum ${minimum}`);
    if (maximum !== undefined && value > maximum) problems.push(`${where}: ${value} is greater than maximum ${maximum}`);
    if (exclusiveMinimum !== undefined && value <= exclusiveMinimum) {
        problems.push(`${where}: ${value} is not greater than exclusiveMinimum ${exclusiveMinimum}`);
    }
    if (exclusiveMaximum !== undefined && value >= exclusiveMaximum) {
        problems.push(`${where}: ${value} is not less than exclusiveMaximum ${exclusiveMaximum}`);
    }
    return problems;
};

const arrayViolations = (contract: ApiContract, schema: Schema, value: unknown[], where: string): string[] => {
    const problems: string[] = [];
    if (value.length < (schema.minItems ?? 0)) problems.push(`${where}: ${value.length} items are fewer than minItems ${schema.minItems}`);
    if (value.length > (schema.maxItems ?? Infinity)) problems.push(`${where}: ${value.length} items are more than maxItems ${schema.maxItems}`);
    return problems.concat(value.flatMap((item, index) => valueViolations(contract, schema.items, item, `${where}[${index}]`)));
};

const valueViolations = (contract: ApiContract, schema: Schema | undefined, value: unknown, where: string): string[] => {
    if (schema === undefined) return [];
    const problems = unsupportedIn(schema, where);
    if (schema.$ref) {
        const name = referenceName(schema.$ref);
        const target = contract.components.schemas[name];
        problems.push(...(target ? valueViolations(contract, target, value, where) : [`${where}: schema ${name} is missing from the contract`]));
    }
    if (schema.anyOf) problems.push(...unionViolations(contract, schema.anyOf, value, where));
    for (const part of schema.allOf ?? []) problems.push(...valueViolations(contract, part, value, where));
    if (schema.const !== undefined && value !== schema.const) {
        return [...problems, `${where}: ${JSON.stringify(value)} is not the constant ${JSON.stringify(schema.const)}`];
    }
    if (schema.enum && !schema.enum.includes(value)) {
        return [...problems, `${where}: ${JSON.stringify(value)} is not one of ${JSON.stringify(schema.enum)}`];
    }
    if (schema.type !== undefined && TYPES.has(schema.type) && !hasType(schema.type, value)) {
        return [...problems, `${where}: expected ${schema.type}, got ${schema.type === 'integer' ? JSON.stringify(value) : kindOf(value)}`];
    }
    if (typeof value === 'string') return problems.concat(stringViolations(schema, value, where));
    if (typeof value === 'number') return problems.concat(numberViolations(schema, value, where));
    if (Array.isArray(value)) return problems.concat(arrayViolations(contract, schema, value, where));
    if (kindOf(value) === 'object') return problems.concat(objectViolations(contract, schema, value as Record<string, unknown>, where));
    return schema.type === undefined && schema.properties ? [...problems, `${where}: expected object, got ${kindOf(value)}`] : problems;
};

const objectViolations = (contract: ApiContract, schema: Schema, record: Record<string, unknown>, where: string): string[] => {
    const properties = schema.properties ?? {};
    const sent = Object.keys(record).filter((key) => record[key] !== undefined);
    const problems = (schema.required ?? [])
        .filter((field) => !sent.includes(field))
        .map((field) => `${where}: required field \`${field}\` is missing`);
    if (sent.length < (schema.minProperties ?? 0)) problems.push(`${where}: ${sent.length} properties are fewer than minProperties ${schema.minProperties}`);
    if (sent.length > (schema.maxProperties ?? Infinity)) problems.push(`${where}: ${sent.length} properties are more than maxProperties ${schema.maxProperties}`);
    const closed = schema.additionalProperties === false || (schema.properties !== undefined && !schema.additionalProperties);
    for (const field of sent.filter((key) => !(key in properties))) {
        if (closed) {
            const accepted = Object.keys(properties);
            const revisions = accepted.filter((name) => name.includes('revision') || name.includes('version'));
            problems.push(field.includes('revision') || field.includes('version')
                ? `${where}: revision field \`${field}\` is not accepted; the route takes ${revisions.length ? revisions.map((name) => `\`${name}\``).join(', ') : 'no revision field'}`
                : `${where}: field \`${field}\` is not accepted (accepted: ${accepted.join(', ')})`);
        } else if (typeof schema.additionalProperties === 'object') {
            problems.push(...valueViolations(contract, schema.additionalProperties, record[field], `${where}.${field}`));
        }
    }
    for (const field of sent.filter((key) => key in properties)) {
        problems.push(...valueViolations(contract, properties[field], record[field], `${where}.${field}`));
    }
    return problems;
};

/** A path or header value travels as text; the server reads it as the declared type. */
const fromText = (schema: Schema | undefined, text: string): unknown => {
    const numeric = (schema?.anyOf ?? [schema]).some((option) => option?.type === 'integer' || option?.type === 'number');
    return numeric && text.trim() !== '' && Number.isFinite(Number(text)) ? Number(text) : text;
};

/** The headers the call really sends, by lower-case name. */
const sentHeaders = (call: ContractCall) => new Map(Object.entries(call.headers ?? {})
    .filter(([, value]) => value !== undefined && value !== null && value !== '')
    .map(([name, value]) => [name.toLowerCase(), String(value)]));

/** The operation a call reaches, as `method /api/path/{template}`. */
export const contractRoute = (contract: ApiContract, call: ContractCall) => {
    const match = matchPath(contract, call.url);
    return match ? `${call.method.toLowerCase()} ${match.template}` : undefined;
};

/** Every construct in the requests of a contract that this check cannot enforce, by operation or schema. */
export const unsupportedConstructs = (contract: ApiContract): string[] => {
    const found: string[] = [];
    const seen = new Set<string>();
    const walk = (schema: Schema | undefined, where: string) => {
        if (schema === undefined) return;
        found.push(...unsupportedIn(schema, where));
        if (schema.$ref) {
            const name = referenceName(schema.$ref);
            if (!seen.has(name)) {
                seen.add(name);
                walk(contract.components.schemas[name], name);
            }
        }
        for (const option of [...(schema.anyOf ?? []), ...(schema.allOf ?? [])]) walk(option, where);
        if (kindOf(schema.items) === 'object') walk(schema.items, `${where}[]`);
        if (typeof schema.additionalProperties === 'object') walk(schema.additionalProperties, `${where}.*`);
        for (const [name, property] of Object.entries(schema.properties ?? {})) walk(property, `${where}.${name}`);
    };
    for (const [path, operations] of Object.entries(contract.paths)) {
        for (const [method, operation] of Object.entries(operations)) {
            const label = `${method.toUpperCase()} ${path}`;
            for (const parameter of operation.parameters ?? []) walk(parameter.schema, `${label} ${parameter.in} \`${parameter.name}\``);
            for (const [type, content] of Object.entries(operation.requestBody?.content ?? {})) {
                if (type === 'application/json') walk(content.schema, `${label} body`);
                else found.push(`${label} body: content type ${type} ${UNSUPPORTED}`);
            }
        }
    }
    return found;
};

/** Where an operation takes the observed planning revisions of a write, as its description says. */
export type RevisionContextPlace = 'header' | 'header or body' | 'body' | 'none';

const isRecord = (value: unknown) => kindOf(value) === 'object';
const isJsonObject = (text: string | undefined) => {
    try {
        return isRecord(JSON.parse(text ?? ''));
    } catch {
        return false;
    }
};

/**
 * A write that has to say which planning revisions it observed, and sends none. The contracts declare the
 * header as optional because a server setting decides whether it is demanded, so the caller states the
 * place here; a header the contract marks as required needs no such statement.
 */
export const revisionContextViolations = (call: ContractCall, place: RevisionContextPlace): string[] => {
    if (place === 'none') return [];
    const inHeader = isJsonObject(sentHeaders(call).get('x-expected-revisions'));
    const inBody = isRecord((call.data as { expected_revisions?: unknown } | undefined)?.expected_revisions);
    const taken = { header: inHeader, body: inBody, 'header or body': inHeader || inBody };
    const wanted = { header: 'header `X-Expected-Revisions`', body: 'body.expected_revisions', 'header or body': 'header `X-Expected-Revisions` or body.expected_revisions' };
    return taken[place] ? [] : [`${call.method.toUpperCase()} ${API_BASE}${call.url}: no observed revision context in ${wanted[place]}`];
};

/** Every way the call departs from the contract; empty when it conforms. */
export const contractViolations = (contract: ApiContract, call: ContractCall): string[] => {
    const method = call.method.toLowerCase();
    const label = `${method.toUpperCase()} ${API_BASE}${call.url}`;
    const match = matchPath(contract, call.url);
    if (!match) return [`${label}: no contract route matches this path`];
    const operation = contract.paths[match.template][method];
    if (!operation) {
        return [`${label}: ${match.template} does not accept ${method.toUpperCase()} (it accepts ${Object.keys(contract.paths[match.template]).join(', ').toUpperCase()})`];
    }
    const problems: string[] = [];
    const parameters = operation.parameters ?? [];
    for (const parameter of parameters.filter((item) => item.in === 'path')) {
        const raw = match.values[parameter.name];
        if (raw === undefined) problems.push(`${label}: path parameter \`${parameter.name}\` is missing`);
        else if (parameter.schema?.type === 'integer' && !/^-?\d+$/.test(raw)) {
            problems.push(`${label}: path parameter \`${parameter.name}\` must be an integer, got ${JSON.stringify(raw)}`);
        } else {
            problems.push(...valueViolations(contract, parameter.schema, fromText(parameter.schema, raw), `${label} path \`${parameter.name}\``));
        }
    }
    const query = Object.fromEntries(Object.entries(call.params ?? {}).filter(([, value]) => value !== undefined));
    const declared = new Map(parameters.filter((item) => item.in === 'query').map((item) => [item.name, item]));
    for (const [name, value] of Object.entries(query)) {
        const parameter = declared.get(name);
        if (!parameter) problems.push(`${label}: query parameter \`${name}\` is not declared (declared: ${[...declared.keys()].join(', ') || 'none'})`);
        else problems.push(...valueViolations(contract, parameter.schema, value, `${label} query \`${name}\``));
    }
    for (const parameter of declared.values()) {
        if (parameter.required && !(parameter.name in query)) problems.push(`${label}: required query parameter \`${parameter.name}\` is missing`);
    }
    const headers = sentHeaders(call);
    for (const parameter of parameters.filter((item) => item.in === 'header')) {
        const value = headers.get(parameter.name.toLowerCase());
        if (value !== undefined) {
            problems.push(...valueViolations(contract, parameter.schema, fromText(parameter.schema, value), `${label} header \`${parameter.name}\``));
        } else if (parameter.required) problems.push(`${label}: required header \`${parameter.name}\` is missing`);
    }
    const content = operation.requestBody?.content ?? {};
    if (call.data === undefined) {
        if (operation.requestBody?.required) problems.push(`${label}: the route requires a body`);
    } else if (!operation.requestBody) {
        problems.push(`${label}: the route takes no body`);
    } else if (!content['application/json']) {
        problems.push(`${label} body: content type ${Object.keys(content).join(', ')} ${UNSUPPORTED}`);
    } else {
        problems.push(...valueViolations(contract, content['application/json'].schema, call.data, `${label} body`));
    }
    return problems;
};

/** Throws with every violation, so a test names exactly what the call got wrong. */
export const expectContractCall = (contract: ApiContract, call: ContractCall) => {
    const problems = contractViolations(contract, call);
    if (problems.length) throw new Error(`The call does not match the contract:\n- ${problems.join('\n- ')}`);
};
