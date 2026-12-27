import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const kinds = (JSON.parse(readFileSync(resolve(process.cwd(), '../config/refusal-next-step-kinds.json'), 'utf8')) as {
    kinds: Record<string, { authority: string; message: string }>;
}).kinds;

/** The error a read of GitHub gets where the server is not set up for it, with the server's own next step. */
export const githubReadsRefusal = (cause: 'not_configured' | 'demo') => {
    const kind = cause === 'demo' ? 'demo_reads_no_github' : 'configure_github_reads';
    return { response: { status: 409, data: { detail: {
        code: 'github_reads_not_configured', message: 'GitHub was not contacted and nothing was changed.',
        next_step: { kind, ...kinds[kind], commands: {}, ui_action: null },
    } } } };
};
