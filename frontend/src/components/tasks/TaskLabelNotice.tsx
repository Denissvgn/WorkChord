import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { LabelLookupNotice } from '../labels/LabelLookupNotice';
import { lookupFailed, retryOf } from '../labels/labelLookups';
import type { useTaskLabels } from './useTaskLabels';

interface TaskLabelNoticeProps {
    labels: ReturnType<typeof useTaskLabels>;
    /** The rows wait for the active labels, without which a label group filter cannot be applied. */
    withheld: boolean;
    onClearFilters?: () => void;
    onLeaveWithFocus: () => void;
}

/**
 * The one label notice of the task list. It names what the missing lookup limits: the rows of a label
 * group filter, or else the colours of archived labels. Its filter bar reports the active labels alone.
 */
export const TaskLabelNotice = ({ labels: { active, all }, withheld, onClearFilters, onLeaveWithFocus }: TaskLabelNoticeProps) => {
    const { t } = useTranslation();
    const blocked = withheld && lookupFailed(active);
    const named = blocked ? active : all;
    if (!lookupFailed(named)) return null;
    // Counted per read that ended, whoever started it; one read repeats its request once.
    const again = named.errorUpdateCount > 1;

    return (
        <LabelLookupNotice
            {...retryOf([active, all])}
            title={t('taskLabels.title')}
            message={blocked
                ? t(again ? 'taskLabels.groupFilterAgain' : 'taskLabels.groupFilter')
                : t(again ? 'taskLabels.colorsAgain' : 'taskLabels.colors')}
            retryLabel={t('taskLabels.retry')}
            onLeaveWithFocus={onLeaveWithFocus}
        >
            {blocked && onClearFilters && (
                <Button variant="secondary" size="sm" onClick={onClearFilters}>{t('emptyStates.filtered.clear')}</Button>
            )}
        </LabelLookupNotice>
    );
};
