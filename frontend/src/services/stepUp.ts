/**
 * The one place that asks a person to confirm a sensitive admin change. The API client reports a
 * refused write here, the prompt component shows the question, and the write is sent again once the
 * person has confirmed, so the form that made it stays exactly as it was.
 */

/** Where a completed sign-in confirmation lands: a page that only says it is done and closes. */
export const ELEVATION_COMPLETE_PATH = '/elevation-complete';

export type StepUpKind = 'sign_in' | 'local_code';

export interface StepUpRequest {
    kind: StepUpKind;
    /** Where a sign-in confirmation starts. Absent for a local code. */
    elevateUrl?: string;
}

const isRecord = (value: unknown): value is Record<string, unknown> => Boolean(value) && typeof value === 'object' && !Array.isArray(value);

/** What the server asks for when it refused a write with `step_up_required`; null for any other refusal. */
export const stepUpRequestFrom = (error: unknown): StepUpRequest | null => {
    const response = isRecord(error) && isRecord(error.response) ? error.response : null;
    if (response?.status !== 403 || !isRecord(response.data)) return null;
    const detail = isRecord(response.data.detail) ? response.data.detail : response.data;
    if (detail.code !== 'step_up_required') return null;
    if (typeof detail.local_confirm_url === 'string') return { kind: 'local_code' };
    return { kind: 'sign_in', elevateUrl: typeof detail.elevate_url === 'string' ? detail.elevate_url : undefined };
};

/** The confirmation sign-in address, sent back to the completion page whatever page the server named. */
export const elevationSignInUrl = (elevateUrl?: string) => {
    const url = new URL(elevateUrl ?? '/api/auth/elevate', window.location.origin);
    url.searchParams.set('return_to', ELEVATION_COMPLETE_PATH);
    return `${url.pathname}${url.search}`;
};

interface Pending {
    request: StepUpRequest;
    settle: Array<(confirmed: boolean) => void>;
}

let pending: Pending | null = null;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(listener => listener());

export const subscribeStepUp = (listener: () => void) => {
    listeners.add(listener);
    return () => { listeners.delete(listener); };
};

export const currentStepUp = (): StepUpRequest | null => pending?.request ?? null;

/** Ask for confirmation; resolves true once the person confirmed and false if they set it aside. Concurrent asks share one prompt. */
export const requestStepUp = (request: StepUpRequest) => new Promise<boolean>(resolve => {
    if (pending) {
        pending.settle.push(resolve);
        return;
    }
    pending = { request, settle: [resolve] };
    emit();
});

export const settleStepUp = (confirmed: boolean) => {
    const current = pending;
    pending = null;
    emit();
    current?.settle.forEach(resolve => resolve(confirmed));
};
