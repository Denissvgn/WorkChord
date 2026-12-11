import { useContext, useEffect, useRef } from 'react';
import { UNSAFE_DataRouterContext, useBlocker, type BlockerFunction } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { useDraftDismissal } from './useDraftDismissal';
import { leaveGuardsBypassed } from '../common/leaveGuardBypass';

type DraftGuard = ReturnType<typeof useDraftDismissal>;

const DraftRouteBlocker = ({ guard, shouldBlock }: { guard: DraftGuard; shouldBlock?: BlockerFunction }) => {
    const blocker = useBlocker(context => !leaveGuardsBypassed() && (guard.status.current.dirty || guard.status.current.pending)
        && (shouldBlock?.(context) ?? true));
    // The router accepts one answer per blocked navigation; a second one is an invalid transition.
    const answered = useRef(false);
    useEffect(() => {
        if (blocker.state !== 'blocked') { answered.current = false; return; }
        if (answered.current) return;
        answered.current = true;
        if (guard.status.current.pending) blocker.reset();
        else guard.request(() => blocker.proceed(), () => blocker.reset());
    }, [blocker, guard]);
    return null;
};

/** `title` names the subject when the draft is not a task. */
export const DraftDismissalDialog = ({ guard, title, description, shouldBlock }: {
    guard: DraftGuard; title?: string; description?: string; shouldBlock?: BlockerFunction;
}) => {
    const { t } = useTranslation();
    const dataRouter = useContext(UNSAFE_DataRouterContext);
    return <>
        {dataRouter && <DraftRouteBlocker guard={guard} shouldBlock={shouldBlock} />}
        <ConfirmDialog open={guard.promptOpen} title={title ?? t('taskEditor.unsavedTitle')}
            description={description ?? t('taskEditor.unsavedBody')} confirmLabel={t('taskEditor.discard')}
            cancelLabel={t('taskEditor.keepEditing')} closeLabel={t('actions.close')} tone="warning"
            pending={guard.pending} onCancel={guard.cancel} onConfirm={guard.discard} />
    </>;
};
