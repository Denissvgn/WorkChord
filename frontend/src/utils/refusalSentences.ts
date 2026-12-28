import i18n from '../i18n/i18n';
import type { RefusalNextStep } from '../types/task';

/**
 * The sentences for what refuses or holds an acceptance, a delivery merge or a read of GitHub, by the server's keys.
 * For a key this page has no text for, Russian gets a plain sentence that says so and English keeps the server's words.
 */
const TEXTS = 'deliveryRefusals';
/** One next-step kind serves every merge hold; its `remedy` says which sentence it is. */
export const MERGE_STEP_KIND = 'wait_for_delivery_merge';
/** A catch-up does not help with these, so the note lists no command; the server still sends it. */
const WITHOUT_COMMANDS = new Set(['commit_unknown', 'wrong_target', 'stale_head']);
/** A read of GitHub can show that the person's change arrived, so these end by saying how to ask for one. */
const ENDS_WITH_CATCH_UP = new Set(['draft', 'open', 'closed_unmerged', 'unconfirmed', 'not_linked']);
/** Their next step speaks of a task "the refusal names", and only the server's sentence names it. */
const NAMED_IN_DETAILS = new Set(['prerequisites_not_closed', 'task_replaced']);

export const inRussian = () => (i18n.resolvedLanguage ?? i18n.language).startsWith('ru');

export const knownText = (key: string): string | null => (i18n.exists(key) ? i18n.t(key) : null);

/** What is so about a held delivery merge, or null for a remedy this page does not know. */
export const mergeCase = (remedy?: string | null) => (remedy ? knownText(`${TEXTS}.mergeCase.${remedy}`) : null);

/** What to do about it, or null for a remedy or a cause this page does not know. */
export const mergeNext = (remedy?: string | null, reads?: string | null): string | null => {
    const next = remedy ? knownText(`${TEXTS}.mergeNext.${remedy}`) : null;
    if (!remedy || !next) return null;
    if (reads) {
        // Where this server reads no GitHub, the cause takes the place of the advice to read it.
        const cause = knownText(`${TEXTS}.reads.${reads}`);
        return cause ? `${next} ${cause}` : null;
    }
    return ENDS_WITH_CATCH_UP.has(remedy) ? `${next} ${i18n.t(`${TEXTS}.catchUp`)}` : next;
};

/** The whole advice of a merge hold, for a place that shows no next-step note beside it. */
export const mergeSentences = (step?: RefusalNextStep | null): string | null => {
    const [what, next] = [mergeCase(step?.remedy), mergeNext(step?.remedy, step?.reads)];
    return what && next ? `${what} ${next}` : null;
};

/** The page's own sentence for a next step, or null when it has none. */
export const stepSentence = (step: RefusalNextStep) => (step.kind === MERGE_STEP_KIND
    ? mergeNext(step.remedy, step.reads) : knownText(`domain.nextStepKinds.${step.kind}`));

export const nextStepText = (step: RefusalNextStep) => (
    stepSentence(step) ?? (inRussian() ? i18n.t(`${TEXTS}.unknownNextStep`) : step.message)
);

export const stepCommands = (step: RefusalNextStep) => (
    step.kind === MERGE_STEP_KIND && WITHOUT_COMMANDS.has(step.remedy ?? '') ? [] : Object.values(step.commands)
);

/** The page's sentence for why a review or acceptance is refused, or null when it has none. */
export const refusalSentence = (code: string, step?: RefusalNextStep | null): string | null => {
    if (code === 'delivery_merge_pending') return mergeCase(step?.remedy);
    const own = code === 'independent_review_required' && step?.kind === 'accept_own_work_as_owner';
    return knownText(`${TEXTS}.blockers.${own ? `${code}_own` : code}`);
};

/** The sentence, saying where the task it speaks of is named; only for a place that shows the technical details. */
export const withNamedTask = (code: string, sentence: string) => (
    NAMED_IN_DETAILS.has(code) ? `${sentence} ${i18n.t(`${TEXTS}.namedInDetails`)}` : sentence
);

/**
 * Codes that other commands answer with too, so their review sentences are used only where the page knows it asked
 * for a review.
 */
const SHARED_CODES = new Set(['permission_denied', 'composite_task', 'task_canceled', 'invalid_lifecycle', 'task_blocked',
    'task_version_conflict', 'agent_protocol_required', 'task_replaced']);

/** The sentence for a refusal wherever it is shown: only codes that always mean a refused review or merge. */
export const reviewOnlyRefusalSentence = (code: string, step?: RefusalNextStep | null): string | null => {
    if (SHARED_CODES.has(code)) return null;
    return code === 'delivery_merge_pending' ? mergeSentences(step) : refusalSentence(code, step);
};

/** What a failed read of GitHub was: `what` happened and the `advice`. A code the page does not know reads as failed. */
export const githubErrorSentences = (code?: string | null) => {
    const known = code && i18n.exists(`${TEXTS}.githubError.${code}`) ? code : 'failed';
    return { what: i18n.t(`${TEXTS}.githubError.${known}`), advice: i18n.t(`${TEXTS}.githubAdvice.${known}`) };
};
