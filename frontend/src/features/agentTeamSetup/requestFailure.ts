import { useCallback } from 'react';
import axios from 'axios';
import type { i18n as I18n, TFunction } from 'i18next';
import { useTranslation } from 'react-i18next';
import { applyOutcomeUnknown } from './connectAgent';
import { ManifestDraftError } from './manifest';
import { ruleItems, ruleText, type RuleItem } from './manifestLocations';

/** What the page shows for a team request that failed. */
export interface RequestFailure {
    /** What happened and what to do, one sentence or short phrase to a line, in the reader's language. */
    lines: string[];
    /** The codes the server sent, for the disclosure. */
    codes: string[];
    /** The server's own words and status, shown in the disclosure when the lines cannot say the particular. */
    messages: string[];
    /** A change may or may not have been made, so nothing shown beside these lines may say either. */
    unknownOutcome?: boolean;
}

const R = 'agentTeamSetup.requestFailure';
const KEY_SHAPE = /^[a-z][a-z0-9_]*$/;
/** Codes that name only the kind of refusal: the server's message holds the particular, so it is kept. */
const KIND_ONLY = new Set(['agent_state_conflict', 'agent_resource_not_found', 'agent_validation_error', 'agent_permission_denied', 'permission_denied']);
/** The server answers with these before it starts on a request, so a change refused this way was not made. */
const REFUSED_BEFORE_WORK = new Set(['maintenance_mode', 'identity_migration_required']);

/** The page's words for a server code: a request refusal or a blocker. Null when it has none. */
export const codeLines = (t: TFunction, i18n: I18n, code: string): string[] | null => {
    if (!KEY_SHAPE.test(code)) return null;
    for (const group of ['refusals', 'codes']) {
        const key = `agentTeamSetup.${group}.${code}`;
        if (i18n.exists(`${key}.label`)) return [t(`${key}.label`), t(`${key}.recovery`)];
    }
    return null;
};

const itemText = (t: TFunction, item: RuleItem): { line: string; message: string | null } => {
    const worded = ruleText(t, item);
    if (worded !== null) return { line: worded, message: null };
    return { line: t(item.path ? `${R}.unknownItem` : `${R}.unknownItemNoPath`, { path: item.path }), message: item.serverMessage || null };
};

/** The sentences for the broken rules a server listed, with their codes. */
export const describeRuleItems = (t: TFunction, items: RuleItem[]): RequestFailure => {
    const worded = items.map(item => itemText(t, item));
    return {
        lines: [...new Set(worded.map(item => item.line))],
        codes: [...new Set(items.flatMap(item => item.code ?? []))],
        messages: worded.flatMap(item => item.message ?? []),
    };
};

/** The sentences for an answer without a code, from its status alone. */
const statusKeys = (status: number, write: boolean): string[] => {
    if (status === 401) return ['signedOut', 'restoreAccess'];
    if (status === 403) return ['notAllowed', 'restoreAccess'];
    if (status === 404) return ['notFound'];
    if (status === 408 || status === 429 || status >= 500) return [write ? 'unavailableWrite' : 'unavailable'];
    return ['refused'];
};

const only = (line: string): RequestFailure => ({ lines: [line], codes: [], messages: [] });

/**
 * `write` marks a request that changes something: when its answer is lost, the page says that the outcome is unknown.
 * A string is the page's own sentence, and an error that is not from a request keeps its message.
 */
export const describeRequestFailure = (t: TFunction, i18n: I18n, error: unknown, write = false): RequestFailure => {
    if (typeof error === 'string') return only(error);
    if (error instanceof ManifestDraftError) {
        return only(error.rule === 'manifest_not_object' ? t(`${R}.notAnObject`)
            : t(`agentTeamSetup.schemaErrors.rules.${error.rule}`, { path: error.path.replace(/^\$\.?/, '') || '/' }));
    }
    if (error instanceof SyntaxError) {
        return { lines: [t('agentTeamSetup.schemaErrors.types.json_invalid')], codes: [], messages: [error.message] };
    }
    if (!axios.isAxiosError(error)) return only(error instanceof Error ? error.message : String(error));
    if (!error.response) return { ...only(t(write ? `${R}.noAnswerWrite` : `${R}.noAnswer`)), unknownOutcome: write };
    const { status } = error.response;
    const detail: unknown = (error.response.data as { detail?: unknown } | null | undefined)?.detail;
    if (Array.isArray(detail) && ruleItems(detail).length) return describeRuleItems(t, ruleItems(detail));
    const fields = detail && typeof detail === 'object' ? detail as { code?: unknown; message?: unknown; errors?: unknown } : {};
    const said = typeof detail === 'string' ? detail : typeof fields.message === 'string' ? fields.message : null;
    const reason = said && said.trim() ? [t('agentTeamSetup.connect.serverReason', { reason: said.trim().slice(0, 300) })] : [];
    if (typeof fields.code !== 'string' || !fields.code) {
        return {
            lines: statusKeys(status, write).map(key => t(`${R}.${key}`)), codes: [], messages: [`HTTP ${status}`, ...reason],
            unknownOutcome: write && applyOutcomeUnknown(error),
        };
    }
    const { code } = fields;
    const items = describeRuleItems(t, ruleItems(fields.errors));
    // A 400 that names its broken rules needs no envelope sentence above them.
    if (code === 'agent_validation_error' && items.lines.length) return { ...items, codes: [code, ...items.codes] };
    const words = codeLines(t, i18n, code);
    const unknownOutcome = write && applyOutcomeUnknown(error) && !REFUSED_BEFORE_WORK.has(code);
    const lines = words ?? [t(`${R}.unknownCode`)];
    return {
        // Beside an unknown outcome the code says only what happened: its "try again" could make the change twice.
        lines: [...(unknownOutcome ? [lines[0], t(`${R}.unknownOutcome`)] : lines), ...items.lines],
        codes: [code, ...items.codes],
        messages: [...(words && !KIND_ONLY.has(code) ? [] : reason), ...items.messages],
        unknownOutcome,
    };
};

export const useRequestFailure = () => {
    const { t, i18n } = useTranslation();
    return useCallback((error: unknown, write = false) => describeRequestFailure(t, i18n, error, write), [t, i18n]);
};
