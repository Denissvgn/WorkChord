import i18n from '../i18n/i18n';
import type { CapacityIssue } from '../types/gantt';
import type { RefusalNextStep } from '../types/task';
import { isAgentAdminSessionMode } from './sessionMode';
import { reviewOnlyRefusalSentence } from './refusalSentences';

export type ApiErrorKind = 'response' | 'network' | 'unknown';

export interface ApiFieldError {
    field: string | null;
    message: string;
}

export interface NormalizedApiError {
    kind: ApiErrorKind;
    status?: number;
    code?: string;
    message: string;
    fieldErrors: ApiFieldError[];
    details?: unknown;
    /** The server's own sentence, when `message` says it in the app's words instead. */
    serverMessage?: string;
}

interface ApiErrorShape {
    response?: {
        status?: unknown;
        data?: unknown;
    };
    request?: unknown;
    code?: unknown;
}

type UnknownRecord = Record<string, unknown>;

const isRecord = (value: unknown): value is UnknownRecord => (
    Boolean(value) && typeof value === 'object' && !Array.isArray(value)
);

const asApiError = (error: unknown): ApiErrorShape => isRecord(error) ? error : {};

const normalizedStatus = (value: unknown) => (
    typeof value === 'number' && Number.isFinite(value) ? value : undefined
);

const normalizedCode = (value: unknown) => (
    typeof value === 'string' && value.trim() ? value : undefined
);

const normalizedMessage = (value: unknown) => (
    typeof value === 'string' && value.trim() ? value.trim() : null
);

const fieldPath = (value: unknown): string | null => {
    if (typeof value === 'string' && value.trim()) return value.trim();
    if (!Array.isArray(value)) return null;

    const path = value
        .filter(part => part !== 'body' && part !== 'query' && part !== 'path')
        .map(String)
        .filter(Boolean)
        .join('.');
    return path || null;
};

const fieldErrorsFrom = (value: unknown): ApiFieldError[] => {
    if (!Array.isArray(value)) return [];

    return value.flatMap(item => {
        if (typeof item === 'string' && item.trim()) {
            return [{ field: null, message: item.trim() }];
        }
        if (!isRecord(item)) return [];

        const message = normalizedMessage(item.msg) ?? normalizedMessage(item.message);
        if (!message) return [];
        return [{
            field: fieldPath(item.loc) ?? fieldPath(item.field),
            message,
        }];
    });
};

const formatFieldErrors = (fieldErrors: ApiFieldError[]) => (
    fieldErrors
        .map(item => item.field ? `${item.field}: ${item.message}` : item.message)
        .join('; ')
);

const responsePayload = (
    data: unknown,
): Pick<NormalizedApiError, 'code' | 'message' | 'fieldErrors' | 'details'> | null => {
    if (!isRecord(data)) return null;

    // Optional application/domain envelope: { code, message, details }.
    const domainMessage = normalizedMessage(data.message);
    if (domainMessage) {
        return {
            code: normalizedCode(data.code),
            message: domainMessage,
            fieldErrors: fieldErrorsFrom(data.details),
            details: data.details,
        };
    }

    // FastAPI wraps HTTPException and request-validation failures in `detail`.
    const detail = data.detail;
    const stringDetail = normalizedMessage(detail);
    if (stringDetail) {
        return { message: stringDetail, fieldErrors: [] };
    }

    if (Array.isArray(detail)) {
        const fieldErrors = fieldErrorsFrom(detail);
        if (fieldErrors.length > 0) {
            return {
                message: formatFieldErrors(fieldErrors),
                fieldErrors,
                details: detail,
            };
        }
        return null;
    }

    // Structured HTTPException detail, including optimistic-write conflicts.
    if (isRecord(detail)) {
        const message = normalizedMessage(detail.message);
        if (message) {
            return {
                code: normalizedCode(detail.code),
                message,
                fieldErrors: fieldErrorsFrom(detail.details),
                details: detail.details ?? detail,
            };
        }
    }

    return null;
};


const REASON_CODES = new Set(['agent_rationale_malformed', 'agent_rationale_unprintable']);

/**
 * Whether a server text is the command rules' refusal of an empty reason. It has no code of its own, so it is told by
 * three marks together: the model that was validated, the field line `rationale`, and `type=string_too_short` in that
 * field's own entry. The sentence between them may differ between servers.
 */
export const isEmptyReasonText = (text: string): boolean => {
    const lines = text.split('\n');
    if (!/ for AgentPlanningCommandContext$/.test(lines[0])) return false;
    const field = lines.indexOf('rationale');
    // The first bracket of the entry names its type; a quoted input comes after it.
    return field >= 0 && /^ [^[]*\[type=string_too_short,/.test(lines[field + 1] ?? '');
};

/** What the page says for a refusal of the reason of a command, in the words the Team page uses; null for any other. */
const reasonRefusalMessage = (payload: Pick<NormalizedApiError, 'code' | 'message' | 'details'>): string | null => {
    if (payload.code && REASON_CODES.has(payload.code)) {
        return `${i18n.t(`agentTeamSetup.refusals.${payload.code}.label`)}. ${i18n.t(`agentTeamSetup.refusals.${payload.code}.recovery`)}`;
    }
    const notReceived = () => i18n.t('agentTeamSetup.requestFailure.reasonNotReceived');
    if (isEmptyReasonText(payload.message)) return notReceived();
    // A request validation list: the reason header is named as missing, perhaps beside other fields.
    const items = Array.isArray(payload.details) ? payload.details.filter(isRecord) : [];
    const isMissingReason = (item: UnknownRecord) => item.type === 'missing' && fieldPath(item.loc) === 'header.X-Agent-Rationale';
    if (!items.some(isMissingReason)) return null;
    const others = formatFieldErrors(fieldErrorsFrom(items.filter(item => !isMissingReason(item))));
    return others ? `${others}; ${notReceived()}` : notReceived();
};

const routingInconsistentMessage = (details: unknown) => {
    const check = isRecord(details) && isRecord(details.routing_check) ? details.routing_check : null;
    const issues = Array.isArray(check?.issues) ? check.issues.filter(isRecord) : [];
    const conflicts = issues.filter(issue => issue.severity === 'conflict' && typeof issue.code === 'string')
        .map(issue => i18n.t(`taskReassign.issues.${issue.code}`, { defaultValue: typeof issue.message === 'string' ? issue.message : String(issue.code) }));
    return i18n.t('taskReassign.routingInconsistent', { conflicts: conflicts.join(' ') }).trim();
};

export const normalizeApiError = (error: unknown, fallback: string): NormalizedApiError => {
    const apiError = asApiError(error);
    const status = normalizedStatus(apiError.response?.status);
    const payload = responsePayload(apiError.response?.data);

    if (payload) {
        const inAppWords = (message: string): NormalizedApiError => (
            { kind: 'response', status, ...payload, message, serverMessage: payload.message });
        const reasonRefusal = reasonRefusalMessage(payload);
        if (reasonRefusal) return inAppWords(reasonRefusal);
        // The server's refusal of a reviewer conflict is English; say it in the app's language and say where to resolve it.
        if (payload.code === 'routing_inconsistent') return inAppWords(routingInconsistentMessage(payload.details));
        // A read-only session's refused change is said in the app's language, naming the agent's admin view when that is the session.
        // An agent and a person's profile are never newly linked; say why, and what to do, in the app's language.
        if (payload.code === 'agent_profile_is_person') return inAppWords(i18n.t('teamProfiles.agentProfileIsPerson'));
        if (payload.code === 'profile_kind_person_agent_linked') return inAppWords(i18n.t('teamProfiles.profileKindPersonAgentLinked'));
        if (payload.code === 'read_only_credential') {
            return inAppWords(i18n.t(isAgentAdminSessionMode() ? 'adminView.agentSession.writeRefused' : 'adminView.readOnlyRefused'));
        }
        // A refused review or delivery merge is said in the app's language wherever it is shown.
        const review = payload.code ? reviewOnlyRefusalSentence(payload.code, getApiNextStep(error)) : null;
        if (review) return inAppWords(review);
        return { kind: 'response', status, ...payload };
    }

    const isNetworkFailure = !apiError.response && (
        apiError.request !== undefined || apiError.code === 'ERR_NETWORK'
    );
    return {
        kind: isNetworkFailure ? 'network' : 'unknown',
        status,
        message: fallback,
        fieldErrors: [],
    };
};

export const getApiErrorMessage = (error: unknown, fallback: string) => (
    normalizeApiError(error, fallback).message
);

/** The next step a refusal names, from its structured envelope; null when it names none. */
export const getApiNextStep = (error: unknown): RefusalNextStep | null => {
    const data = asApiError(error).response?.data;
    const detail = isRecord(data) && isRecord(data.detail) ? data.detail : data;
    const step = isRecord(detail) ? detail.next_step : null;
    if (!isRecord(step) || typeof step.kind !== 'string' || typeof step.message !== 'string' || !step.message.trim()) return null;
    const commands = isRecord(step.commands)
        ? Object.fromEntries(Object.entries(step.commands).filter((entry): entry is [string, string] => typeof entry[1] === 'string'))
        : {};
    return {
        kind: step.kind, message: step.message, commands,
        authority: typeof step.authority === 'string' ? step.authority : '',
        ui_action: step.ui_action === 'record_provenance' || step.ui_action === 'accept_as_owner' ? step.ui_action : null,
        ...(typeof step.remedy === 'string' ? { remedy: step.remedy } : {}),
        ...(typeof step.reads === 'string' ? { reads: step.reads } : {}),
    };
};

/** Whether a read was refused before any request because the server is not set up to read GitHub. */
export const isGitHubReadsOff = (error: unknown) => normalizeApiError(error, '').code === 'github_reads_not_configured';

/** The capacity issues a refused schedule names, from its structured envelope; empty when it names none. */
export const getApiCapacityIssues = (error: unknown): CapacityIssue[] => {
    const data = asApiError(error).response?.data;
    const detail = isRecord(data) && isRecord(data.detail) ? data.detail : data;
    const issues = isRecord(detail) ? detail.capacity_issues : null;
    return Array.isArray(issues) ? issues.filter((issue): issue is CapacityIssue => isRecord(issue) && typeof issue.code === 'string') : [];
};

export const getApiErrorStatus = (error: unknown) => (
    normalizedStatus(asApiError(error).response?.status)
);

export const getApiFieldErrors = (error: unknown, fallback: string) => (
    normalizeApiError(error, fallback).fieldErrors
);
