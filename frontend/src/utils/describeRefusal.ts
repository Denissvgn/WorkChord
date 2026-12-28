import i18n from '../i18n/i18n';
import type { RefusalNextStep } from '../types/task';
import { getApiNextStep, normalizeApiError } from './apiError';
import { inRussian, mergeSentences, refusalSentence, withNamedTask } from './refusalSentences';

/** The server's own words, kept where support can read them when the page says something else. */
export interface RefusalDetails { code?: string | null; message: string }

export interface DescribedRefusal {
    message: string;
    details: RefusalDetails | null;
    /** The message already says what to do next, so no next-step note belongs beside it. */
    carriesStep?: boolean;
}

/** A blocker of a review or acceptance, in the person's language. */
export const describeBlocker = (blocker: { code: string; message: string; next_step?: RefusalNextStep | null }): DescribedRefusal => {
    // Every blocker the server sends has a code; without one there is nothing to translate it by.
    if (!blocker.code) return { message: blocker.message, details: null };
    const sentence = refusalSentence(blocker.code, blocker.next_step);
    const details = { code: blocker.code, message: blocker.message };
    if (sentence) return { message: withNamedTask(blocker.code, sentence), details };
    if (!inRussian()) return { message: blocker.message, details: null };
    return { message: i18n.t('deliveryRefusals.unknownRefusal'), details };
};

/** A refused review, rejection, owner acceptance or acceptance record. */
export const describeRefusal = (error: unknown, fallback: string): DescribedRefusal => {
    const refusal = normalizeApiError(error, fallback);
    if (refusal.kind !== 'response') return { message: refusal.message, details: null };
    const serverMessage = refusal.serverMessage ?? refusal.message;
    const details = { code: refusal.code, message: serverMessage };
    const step = getApiNextStep(error);
    if (refusal.code === 'delivery_merge_pending') {
        const sentences = mergeSentences(step);
        if (sentences) return { message: sentences, details, carriesStep: true };
    } else {
        const sentence = refusal.code ? refusalSentence(refusal.code, step) : null;
        if (sentence) return { message: withNamedTask(refusal.code!, sentence), details };
    }
    // A translation the page had before, such as a read-only session's.
    if (refusal.serverMessage !== undefined) return { message: refusal.message, details: null };
    if (!inRussian()) return { message: serverMessage, details: null };
    return { message: refusal.code ? i18n.t('deliveryRefusals.unknownRefusal') : fallback, details };
};

/** A refused read of GitHub asked for by the person: English keeps the server's words. */
export const describeFailedRead = (error: unknown, fallback: string): DescribedRefusal => {
    const refusal = normalizeApiError(error, fallback);
    if (refusal.kind !== 'response' || refusal.serverMessage !== undefined || !inRussian()) {
        return { message: refusal.message, details: null };
    }
    return { message: fallback, details: { code: refusal.code, message: refusal.message } };
};
