// Appends one line when a test file is queued, before its import, and one when it ends, so that
// a stopped run can say which files had not finished. Each line is on disk before the call returns.
import { appendFileSync } from 'node:fs';

export default class ProgressReporter {
    onTestModuleQueued(module) {
        this.note('queued', module);
    }

    onTestModuleEnd(module) {
        const spent = module.diagnostic();
        const milliseconds = spent.environmentSetupDuration + spent.prepareDuration + spent.collectDuration
            + spent.setupDuration + spent.duration;
        this.note('end', module, { seconds: milliseconds / 1000 });
    }

    note(event, module, times = {}) {
        const path = process.env.WORKCHORD_VITEST_PROGRESS;
        if (path) {
            appendFileSync(path, `${JSON.stringify({ event, file: module.relativeModuleId, state: module.state(), ...times })}\n`);
        }
    }
}
