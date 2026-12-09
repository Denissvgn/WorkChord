import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

/**
 * Checks a request the API client sends against a client contract that the backend exports
 * (`scripts/generate_client_contract.py`): the route and method exist, path and query parameters are
 * declared, every header the route requires is sent, and the body names every required field and no field
 * the route does not accept. A body field the server does not declare is reported, so a misspelt revision
 * such as `revision` in place of `expected_revision` fails instead of being dropped or refused at run time.
 */

type Schema = {
    $ref?: string;
    type?: string;
    enum?: unknown[];
    anyOf?: Schema[];
    oneOf?: Schema[];
    allOf?: Schema[];
    properties?: Record<string, Schema>;
    required?: string[];
    additionalProperties?: boolean | Schema;
    items?: Schema;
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

const valueViolations = (contract: ApiContract, schema: Schema | undefined, value: unknown, where: string): string[] => {
    if (!schema) return [];
    if (schema.$ref) {
        const name = schema.$ref.replace('#/components/schemas/', '');
        const target = contract.components.schemas[name];
        return target ? valueViolations(contract, target, value, where) : [`${where}: schema ${name} is missing from the contract`];
    }
    const options = schema.anyOf ?? schema.oneOf;
    if (options) {
        const results = options.map((option) => valueViolations(contract, option, value, where));
        return results.some((result) => result.length === 0) ? [] : results.reduce((a, b) => (b.length < a.length ? b : a));
    }
    if (schema.allOf) return schema.allOf.flatMap((part) => valueViolations(contract, part, value, where));
    if (schema.enum && !schema.enum.includes(value)) return [`${where}: ${JSON.stringify(value)} is not one of ${JSON.stringify(schema.enum)}`];
    switch (schema.type) {
        case 'null': return value === null ? [] : [`${where}: expected null, got ${kindOf(value)}`];
        case 'string': return typeof value === 'string' ? [] : [`${where}: expected string, got ${kindOf(value)}`];
        case 'boolean': return typeof value === 'boolean' ? [] : [`${where}: expected boolean, got ${kindOf(value)}`];
        case 'integer': return Number.isInteger(value) ? [] : [`${where}: expected integer, got ${JSON.stringify(value)}`];
        case 'number': return typeof value === 'number' && Number.isFinite(value) ? [] : [`${where}: expected number, got ${kindOf(value)}`];
        case 'array':
            return Array.isArray(value)
                ? value.flatMap((item, index) => valueViolations(contract, schema.items, item, `${where}[${index}]`))
                : [`${where}: expected array, got ${kindOf(value)}`];
        case 'object': return objectViolations(contract, schema, value, where);
        default: return schema.properties ? objectViolations(contract, schema, value, where) : [];
    }
};

const objectViolations = (contract: ApiContract, schema: Schema, value: unknown, where: string): string[] => {
    if (typeof value !== 'object' || value === null || Array.isArray(value)) return [`${where}: expected object, got ${kindOf(value)}`];
    const record = value as Record<string, unknown>;
    const properties = schema.properties ?? {};
    const sent = Object.keys(record).filter((key) => record[key] !== undefined);
    const problems = (schema.required ?? [])
        .filter((field) => !sent.includes(field))
        .map((field) => `${where}: required field \`${field}\` is missing`);
    if (schema.properties && !schema.additionalProperties) {
        const accepted = Object.keys(properties);
        for (const field of sent.filter((key) => !(key in properties))) {
            const revisions = accepted.filter((name) => name.includes('revision') || name.includes('version'));
            problems.push(field.includes('revision') || field.includes('version')
                ? `${where}: revision field \`${field}\` is not accepted; the route takes ${revisions.length ? revisions.map((name) => `\`${name}\``).join(', ') : 'no revision field'}`
                : `${where}: field \`${field}\` is not accepted (accepted: ${accepted.join(', ')})`);
        }
    }
    for (const field of sent.filter((key) => key in properties)) {
        problems.push(...valueViolations(contract, properties[field], record[field], `${where}.${field}`));
    }
    return problems;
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
    const sentHeaders = new Set(Object.entries(call.headers ?? {})
        .filter(([, value]) => value !== undefined && value !== '')
        .map(([name]) => name.toLowerCase()));
    for (const parameter of parameters.filter((item) => item.in === 'header' && item.required)) {
        if (!sentHeaders.has(parameter.name.toLowerCase())) problems.push(`${label}: required header \`${parameter.name}\` is missing`);
    }
    const bodySchema = operation.requestBody?.content?.['application/json']?.schema;
    if (call.data === undefined) {
        if (operation.requestBody?.required) problems.push(`${label}: the route requires a body`);
    } else if (!operation.requestBody) {
        problems.push(`${label}: the route takes no body`);
    } else {
        problems.push(...valueViolations(contract, bodySchema, call.data, `${label} body`));
    }
    return problems;
};

/** Throws with every violation, so a test names exactly what the call got wrong. */
export const expectContractCall = (contract: ApiContract, call: ContractCall) => {
    const problems = contractViolations(contract, call);
    if (problems.length) throw new Error(`The call does not match the contract:\n- ${problems.join('\n- ')}`);
};
