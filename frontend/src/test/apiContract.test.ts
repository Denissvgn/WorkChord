import { describe, expect, it } from 'vitest';
import {
    contractViolations,
    loadContract,
    revisionContextViolations,
    unsupportedConstructs,
    type ApiContract,
    type ContractCall,
    type ContractName,
} from './apiContract';

const contractOf = (operation: object, schemas: object = {}, path = '/api/things/{thing_id}') => (
    { paths: { [path]: { post: operation } }, components: { schemas } }
) as unknown as ApiContract;
const jsonBody = (schema: object) => ({ requestBody: { content: { 'application/json': { schema } } } });
const at = (where: string) => `POST /api/things/1 ${where}`;

/** The violations of one value sent as `body.value`, without the operation and field in front. */
const check = (schema: object, value: unknown, schemas: object = {}) => contractViolations(
    contractOf(jsonBody({ type: 'object', properties: { value: schema } }), schemas),
    { method: 'post', url: '/things/1', data: { value } },
).map((problem) => problem.replace(at('body.value'), ''));

type Limit = { rule: string; schema: object; valid: unknown[]; invalid: [unknown, string][] };

const family = '\u{1F468}\u200D\u{1F469}\u200D\u{1F467}';
const limits: Limit[] = [
    { rule: 'minLength', schema: { type: 'string', minLength: 2 }, valid: ['ab'], invalid: [['a', ': length 1 is less than minLength 2'], ['', ': length 0 is less than minLength 2']] },
    { rule: 'maxLength', schema: { type: 'string', maxLength: 3 }, valid: ['abc', ''], invalid: [['abcd', ': length 4 is greater than maxLength 3']] },
    // One emoji is one character to the server and two UTF-16 units to JavaScript.
    { rule: 'maxLength of an emoji', schema: { type: 'string', maxLength: 1 }, valid: ['\u{1F600}'], invalid: [['\u{1F600}\u{1F600}', ': length 2 is greater than maxLength 1']] },
    { rule: 'minLength of an emoji', schema: { type: 'string', minLength: 2 }, valid: ['\u{1F600}\u{1F600}'], invalid: [['\u{1F600}', ': length 1 is less than minLength 2']] },
    { rule: 'length of a joined emoji', schema: { type: 'string', minLength: 5, maxLength: 5 }, valid: [family], invalid: [[`${family}a`, ': length 6 is greater than maxLength 5']] },
    { rule: 'pattern', schema: { type: 'string', pattern: '^[a-z]+$' }, valid: ['abc'], invalid: [['ab1', ': "ab1" does not match pattern ^[a-z]+$'], ['abc\n', ': "abc\\n" does not match pattern ^[a-z]+$']] },
    { rule: 'a pattern searched anywhere in the text', schema: { type: 'string', pattern: '\\S' }, valid: [' a '], invalid: [['   ', ': "   " does not match pattern \\S']] },
    { rule: 'a pattern over whole characters', schema: { type: 'string', pattern: '^.$' }, valid: ['\u{1F600}'], invalid: [['ab', ': "ab" does not match pattern ^.$']] },
    { rule: 'minimum', schema: { type: 'integer', minimum: 1 }, valid: [1], invalid: [[0, ': 0 is less than minimum 1']] },
    { rule: 'maximum', schema: { type: 'integer', maximum: 5 }, valid: [5], invalid: [[6, ': 6 is greater than maximum 5']] },
    { rule: 'exclusiveMinimum', schema: { type: 'number', exclusiveMinimum: 0 }, valid: [0.001], invalid: [[0, ': 0 is not greater than exclusiveMinimum 0']] },
    { rule: 'exclusiveMaximum', schema: { type: 'number', exclusiveMaximum: 10 }, valid: [9.999], invalid: [[10, ': 10 is not less than exclusiveMaximum 10']] },
    { rule: 'minItems', schema: { type: 'array', minItems: 1 }, valid: [['a']], invalid: [[[], ': 0 items are fewer than minItems 1']] },
    { rule: 'maxItems', schema: { type: 'array', maxItems: 2 }, valid: [['a', 'b']], invalid: [[['a', 'b', 'c'], ': 3 items are more than maxItems 2']] },
    { rule: 'minProperties', schema: { type: 'object', minProperties: 1 }, valid: [{ a: 1 }], invalid: [[{}, ': 0 properties are fewer than minProperties 1'], [{ a: undefined }, ': 0 properties are fewer than minProperties 1']] },
    { rule: 'maxProperties', schema: { type: 'object', maxProperties: 1 }, valid: [{ a: 1 }, { a: 1, b: undefined }], invalid: [[{ a: 1, b: 2 }, ': 2 properties are more than maxProperties 1']] },
    { rule: 'enum', schema: { type: 'string', enum: ['a', 'b'] }, valid: ['a', 'b'], invalid: [['c', ': "c" is not one of ["a","b"]']] },
    { rule: 'const', schema: { type: 'integer', const: 1 }, valid: [1], invalid: [[2, ': 2 is not the constant 1']] },
    { rule: 'a boolean const', schema: { type: 'boolean', const: true }, valid: [true], invalid: [[false, ': false is not the constant true']] },
    { rule: 'format date', schema: { type: 'string', format: 'date' }, valid: ['2027-02-28', '2028-02-29'], invalid: [['2027-02-29', ': "2027-02-29" is not a valid date'], ['2027-2-1', ': "2027-2-1" is not a valid date'], ['', ': "" is not a valid date']] },
    {
        rule: 'format date-time', schema: { type: 'string', format: 'date-time' },
        valid: ['2027-01-04T10:00:00Z', '2027-01-04T23:59:59.123456+02:00', '2027-01-04 10:00'],
        invalid: [['2027-01-04', ': "2027-01-04" is not a valid date-time'], ['2027-01-04T24:00:00Z', ': "2027-01-04T24:00:00Z" is not a valid date-time'], ['2027-02-30T10:00:00Z', ': "2027-02-30T10:00:00Z" is not a valid date-time']],
    },
    { rule: 'format uuid', schema: { type: 'string', format: 'uuid' }, valid: ['0b0f7c1e-1f2a-4c3b-9d4e-5f6a7b8c9d0e'], invalid: [['0b0f7c1e', ': "0b0f7c1e" is not a valid uuid']] },
    { rule: 'format password', schema: { type: 'string', format: 'password', writeOnly: true }, valid: ['anything'], invalid: [[1, ': expected string, got number']] },
    { rule: 'type integer', schema: { type: 'integer' }, valid: [3], invalid: [[3.5, ': expected integer, got 3.5'], ['3', ': expected integer, got "3"']] },
    { rule: 'type number', schema: { type: 'number' }, valid: [3.5], invalid: [[Number.NaN, ': expected number, got number'], ['3', ': expected number, got string']] },
    { rule: 'type boolean', schema: { type: 'boolean' }, valid: [false], invalid: [['false', ': expected boolean, got string']] },
    { rule: 'type array', schema: { type: 'array' }, valid: [[]], invalid: [[{}, ': expected array, got object']] },
    { rule: 'type object', schema: { type: 'object' }, valid: [{ any: 'field' }], invalid: [[[], ': expected object, got array']] },
    { rule: 'no declared limit', schema: {}, valid: ['', 0, null, [], {}], invalid: [] },
];

describe('the limits a value is held to', () => {
    it.each(limits)('$rule', ({ schema, valid, invalid }) => {
        for (const value of valid) expect(check(schema, value)).toEqual([]);
        for (const [value, problem] of invalid) expect(check(schema, value)).toEqual([problem]);
    });
});

describe('nullable fields, optional fields, unions and references', () => {
    const nullableText = { anyOf: [{ type: 'string', maxLength: 3 }, { type: 'null' }] };

    it('accepts null and a value within the limit, and names the limit a value breaks', () => {
        expect(check(nullableText, null)).toEqual([]);
        expect(check(nullableText, 'abc')).toEqual([]);
        expect(check(nullableText, 'abcd')).toEqual([': length 4 is greater than maxLength 3']);
        expect(check(nullableText, 7)).toEqual([': expected string, got number']);
    });

    it('names every field of a nullable list that breaks a limit, not the null branch', () => {
        const list = { anyOf: [{ type: 'array', items: { type: 'string', maxLength: 1 } }, { type: 'null' }] };
        expect(check(list, ['ab', 'cd'])).toEqual([
            '[0]: length 2 is greater than maxLength 1',
            '[1]: length 2 is greater than maxLength 1',
        ]);
    });

    it('holds each kind of value to the branch written for it', () => {
        const amount = { anyOf: [{ type: 'number', maximum: 100 }, { type: 'string', pattern: '^[0-9]+$' }] };
        expect(check(amount, 100)).toEqual([]);
        expect(check(amount, '7')).toEqual([]);
        expect(check(amount, 101)).toEqual([': 101 is greater than maximum 100']);
        expect(check(amount, 'x')).toEqual([': "x" does not match pattern ^[0-9]+$']);
    });

    it('accepts an omitted optional field and reports an omitted required one', () => {
        const contract = contractOf(jsonBody({
            type: 'object', required: ['name'], properties: { name: { type: 'string', minLength: 1 }, note: nullableText },
        }));
        const send = (data: object) => contractViolations(contract, { method: 'post', url: '/things/1', data });
        expect(send({ name: 'a' })).toEqual([]);
        expect(send({ name: 'a', note: undefined })).toEqual([]);
        expect(send({ note: null })).toEqual([at('body: required field `name` is missing')]);
    });

    it('names the path through lists and referenced schemas', () => {
        const schemas = { Skill: { type: 'object', properties: { level: { type: 'integer', maximum: 5 } } } };
        const contract = contractOf(jsonBody({
            type: 'object', properties: { skills: { type: 'array', items: { $ref: '#/components/schemas/Skill' } } },
        }), schemas);
        const send = (level: number) => contractViolations(contract, { method: 'post', url: '/things/1', data: { skills: [{ level }] } });
        expect(send(5)).toEqual([]);
        expect(send(6)).toEqual([at('body.skills[0].level: 6 is greater than maximum 5')]);
    });

    it('enforces both a reference and what stands beside it, and reports a reference to nothing', () => {
        const schemas = { Name: { type: 'string', minLength: 2 } };
        const named = { $ref: '#/components/schemas/Name', maxLength: 3, default: 'ab', description: 'A name' };
        expect(check(named, 'ab', schemas)).toEqual([]);
        expect(check(named, 'a', schemas)).toEqual([': length 1 is less than minLength 2']);
        expect(check(named, 'abcd', schemas)).toEqual([': length 4 is greater than maxLength 3']);
        expect(check({ $ref: '#/components/schemas/Gone' }, 'a')).toEqual([': schema Gone is missing from the contract']);
    });

    it('holds the values of a map to their schema, and closes an object that accepts no field', () => {
        const revisions = { type: 'object', additionalProperties: { type: 'integer', exclusiveMinimum: 0 } };
        expect(check(revisions, { 4: 1 })).toEqual([]);
        expect(check(revisions, { 4: 0 })).toEqual(['.4: 0 is not greater than exclusiveMinimum 0']);
        expect(check({ type: 'object', additionalProperties: false }, {})).toEqual([]);
        expect(check({ type: 'object', additionalProperties: false }, { a: 1 })).toEqual([': field `a` is not accepted (accepted: )']);
    });
});

describe('constructs the check does not support', () => {
    const unsupported: [string, object, unknown, string][] = [
        ['oneOf', { oneOf: [{ type: 'string' }] }, 'a', 'keyword `oneOf`'],
        ['not', { type: 'string', not: { const: 'a' } }, 'a', 'keyword `not`'],
        ['multipleOf', { type: 'integer', multipleOf: 2 }, 3, 'keyword `multipleOf`'],
        ['uniqueItems', { type: 'array', uniqueItems: true }, ['a', 'a'], 'keyword `uniqueItems`'],
        ['propertyNames', { type: 'object', propertyNames: { maxLength: 1 } }, { ab: 1 }, 'keyword `propertyNames`'],
        ['patternProperties', { type: 'object', patternProperties: { '^a': {} } }, {}, 'keyword `patternProperties`'],
        ['prefixItems', { type: 'array', prefixItems: [{}] }, [], 'keyword `prefixItems`'],
        ['a list of types', { type: ['string', 'null'] }, 'a', 'type `["string","null"]`'],
        ['a schema that refuses everything', false as unknown as object, 'a', 'a schema that is not an object'],
        ['an unknown format', { type: 'string', format: 'email' }, 'a', 'format `email`'],
        ['a pattern only Python reads', { type: 'string', pattern: '(?P<name>a)' }, 'a', 'pattern `(?P<name>a)`'],
        ['a class JavaScript reads narrower', { type: 'string', pattern: '^\\w+$' }, 'a', 'pattern `^\\w+$`'],
        ['one schema per list place', { type: 'array', items: [{ type: 'string' }] }, [], 'keyword `items` that is not one schema'],
        ['a boolean bound', { type: 'integer', minimum: 0, exclusiveMinimum: true }, 1, 'keyword `exclusiveMinimum` that is not a number'],
    ];

    it.each(unsupported)('fails on %s with its name and field', (_name, schema, value, construct) => {
        expect(check(schema, value)).toContain(`: ${construct} is not supported by the contract check`);
    });

    it('names a construct in a union branch only when no branch accepts the value', () => {
        const schema = { anyOf: [{ type: 'string', format: 'email' }, { type: 'null' }] };
        expect(check(schema, null)).toEqual([]);
        expect(check(schema, 'a')).toEqual([': format `email` is not supported by the contract check']);
        expect(check(schema, 1)).toContain(': format `email` is not supported by the contract check');
    });

    it('refuses to pass a body it cannot read', () => {
        const contract = contractOf({ requestBody: { content: { 'multipart/form-data': { schema: {} } } } });
        expect(contractViolations(contract, { method: 'post', url: '/things/1', data: {} })).toEqual([
            at('body: content type multipart/form-data is not supported by the contract check'),
        ]);
    });

    it('lists them for a whole contract, by operation or referenced schema', () => {
        const contract = contractOf({
            parameters: [{ name: 'q', in: 'query', schema: { type: 'string', format: 'email' } }],
            ...jsonBody({ $ref: '#/components/schemas/Thing' }),
        }, { Thing: { type: 'object', properties: { tags: { type: 'array', items: { type: 'string', multipleOf: 2 } }, none: false } } });
        expect(unsupportedConstructs(contract)).toEqual([
            'POST /api/things/{thing_id} query `q`: format `email` is not supported by the contract check',
            'Thing.tags[]: keyword `multipleOf` is not supported by the contract check',
            'Thing.none: a schema that is not an object is not supported by the contract check',
        ]);
    });
});

describe('limits on path, query and header values', () => {
    const contract = contractOf({
        parameters: [
            { name: 'thing_id', in: 'path', required: true, schema: { type: 'integer', exclusiveMinimum: 0 } },
            { name: 'limit', in: 'query', schema: { type: 'integer', maximum: 100 } },
            { name: 'X-Reason', in: 'header', required: true, schema: { type: 'string', maxLength: 3 } },
            { name: 'X-Count', in: 'header', schema: { anyOf: [{ type: 'integer', minimum: 1 }, { type: 'null' }] } },
        ],
    });
    const send = (call: Partial<ContractCall>) => contractViolations(contract, { method: 'post', url: '/things/1', headers: { 'x-reason': 'why' }, ...call });

    it('accepts values within their limits, whatever the letter case of a header name', () => {
        expect(send({ params: { limit: 100 } })).toEqual([]);
        expect(send({ headers: { 'X-REASON': 'why', 'x-count': '2' } })).toEqual([]);
    });

    it('names the place of a value that breaks one', () => {
        expect(send({ url: '/things/0' })).toEqual(['POST /api/things/0 path `thing_id`: 0 is not greater than exclusiveMinimum 0']);
        expect(send({ params: { limit: 101 } })).toEqual([at('query `limit`: 101 is greater than maximum 100')]);
        expect(send({ headers: { 'x-reason': 'because' } })).toEqual([at('header `X-Reason`: length 7 is greater than maxLength 3')]);
        expect(send({ headers: { 'x-reason': 'why', 'X-Count': 0 } })).toEqual([at('header `X-Count`: 0 is less than minimum 1')]);
    });

    it('counts an empty or unset header as not sent', () => {
        for (const value of ['', null, undefined]) {
            expect(send({ headers: { 'X-Reason': value } })).toEqual(['POST /api/things/1: required header `X-Reason` is missing']);
        }
    });
});

describe('the observed revision context of a write', () => {
    const call = (more: Partial<ContractCall>): ContractCall => ({ method: 'put', url: '/things/1', ...more });
    const header = { headers: { 'x-expected-revisions': '{"4":2}' } };
    const body = { data: { expected_revisions: { 4: 2 } } };
    const missing = (where: string) => [`PUT /api/things/1: no observed revision context in ${where}`];

    it('is found where the operation takes it, an empty object included', () => {
        expect(revisionContextViolations(call(header), 'header')).toEqual([]);
        expect(revisionContextViolations(call(header), 'header or body')).toEqual([]);
        expect(revisionContextViolations(call(body), 'header or body')).toEqual([]);
        expect(revisionContextViolations(call(body), 'body')).toEqual([]);
        expect(revisionContextViolations(call({ data: { expected_revisions: {} } }), 'body')).toEqual([]);
        expect(revisionContextViolations(call({}), 'none')).toEqual([]);
    });

    it('is reported when a call sends none, or sends it where the operation does not read it', () => {
        expect(revisionContextViolations(call({}), 'header')).toEqual(missing('header `X-Expected-Revisions`'));
        expect(revisionContextViolations(call(body), 'header')).toEqual(missing('header `X-Expected-Revisions`'));
        expect(revisionContextViolations(call({}), 'body')).toEqual(missing('body.expected_revisions'));
        expect(revisionContextViolations(call(header), 'body')).toEqual(missing('body.expected_revisions'));
        expect(revisionContextViolations(call({ data: {} }), 'header or body')).toEqual(missing('header `X-Expected-Revisions` or body.expected_revisions'));
    });

    it('is not a header the server cannot read as an object', () => {
        for (const value of ['', 'undefined', '[1]', '2']) {
            expect(revisionContextViolations(call({ headers: { 'X-Expected-Revisions': value } }), 'header'))
                .toEqual(missing('header `X-Expected-Revisions`'));
        }
    });
});

describe.each<ContractName>(['admin-client-contract-v1', 'client-contract-v1'])('the requests of %s', (name) => {
    const contract = loadContract(name);

    // A file upload is the one thing left out: a call that sends one fails rather than passing unread.
    it('use no schema construct the check cannot enforce, file uploads aside', () => {
        expect(unsupportedConstructs(contract).filter((problem) => !problem.includes('content type multipart/form-data'))).toEqual([]);
    });

    const required = Object.entries(contract.paths).flatMap(([path, operations]) => Object.entries(operations).flatMap(([method, operation]) => {
        const headers = (operation.parameters ?? []).filter((parameter) => parameter.in === 'header' && parameter.required).map((parameter) => parameter.name);
        return headers.length ? [{ operation: `${method} ${path}`, method, url: path.slice('/api'.length).replace(/\{[^}]+\}/g, '1'), headers }] : [];
    }));

    it('has operations that require headers', () => {
        expect(required.length).toBeGreaterThan(0);
    });

    it.each(required)('$operation fails without each header it requires, whatever the letter case', ({ method, url, headers }) => {
        const missing = (sent: string[]) => contractViolations(contract, { method, url, headers: Object.fromEntries(sent.map((header) => [header, 'value'])) })
            .filter((problem) => problem.includes('required header'));
        expect(missing(headers)).toEqual([]);
        expect(missing(headers.map((header) => header.toLowerCase()))).toEqual([]);
        expect(missing(headers.map((header) => header.toUpperCase()))).toEqual([]);
        for (const left of headers) {
            expect(missing(headers.filter((header) => header !== left)))
                .toEqual([`${method.toUpperCase()} /api${url}: required header \`${left}\` is missing`]);
        }
    });
});
