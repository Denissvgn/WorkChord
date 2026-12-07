import { useId } from 'react';
import type { ReactNode } from 'react';
import clsx from 'clsx';
import { LockKeyhole } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAdminView } from '../../hooks/useAdminView';
import { useAdminUnlockPath } from '../../features/identity/adminUnlockPath';
import { AdminUnlockButton } from './AdminUnlockButton';
import { useAdminUnlock } from './useAdminUnlock';

/** The admin-only surfaces that share the explanation. Each has a name and a line on what is hidden. */
export type AdminSurface =
    | 'connect' | 'models' | 'members' | 'memberConnection' | 'profileLink'
    | 'quotas' | 'setup' | 'pipeline' | 'evidence' | 'snapshots' | 'settings';

/**
 * Stands where an admin-only surface would be while the admin view is off: it names the surface,
 * says what is hidden and why, says the feature exists, and carries the one unlock action. The
 * unlock opens in place, so the person stays in the same tab, drawer or step.
 */
export const AdminLockedSurface = ({
    surface,
    headingLevel = 3,
    returnFocusTo,
    defaultOpen = false,
    saveVariant,
    compact = false,
    unlockElsewhere = false,
    unlockVariant = 'secondary',
    extra,
    className,
}: {
    surface: AdminSurface;
    headingLevel?: 2 | 3 | 4;
    returnFocusTo?: string;
    defaultOpen?: boolean;
    saveVariant?: 'primary' | 'secondary';
    /** Smaller type and padding, for a section inside a drawer or dialog. */
    compact?: boolean;
    /** The page carries one unlock control for all of its sections, so this card points to it instead of repeating it. */
    unlockElsewhere?: boolean;
    /** Primary when the surface is the only thing on its page to act on. */
    unlockVariant?: 'primary' | 'secondary';
    /** Extra recovery content placed under the explanation. */
    extra?: ReactNode;
    className?: string;
}) => {
    const { t } = useTranslation();
    const id = useId();
    const { on, agentReadOnly } = useAdminView();
    const titleId = `${id}-title`;
    const copyId = `${id}-copy`;
    const { path, reason } = useAdminUnlockPath();
    const unlock = useAdminUnlock({ returnFocusTo, defaultOpen, headingLevel: headingLevel === 2 ? 2 : 3, saveVariant });
    const Heading = (`h${headingLevel}`) as 'h2' | 'h3' | 'h4';
    return (
        <section
            aria-labelledby={titleId}
            data-testid="admin-locked-surface"
            data-surface={surface}
            className={clsx('admin-locked space-y-3', compact && 'admin-locked-compact', className)}
        >
            <div className="admin-locked-card">
                <span className="admin-locked-icon" aria-hidden="true"><LockKeyhole className="h-4 w-4" /></span>
                <div className="admin-locked-copy" id={copyId}>
                    <Heading id={titleId}>{t('adminView.locked.title', { surface: t(`adminView.surfaces.${surface}.name`) })}</Heading>
                    <p>{t(`adminView.surfaces.${surface}.hidden`)}</p>
                    <p>{t(agentReadOnly ? 'adminView.agentSession.lockedWhy' : on ? 'adminView.locked.whyRefused' : 'adminView.locked.why')}</p>
                    {!agentReadOnly && <p>{t(path === 'none'
                        ? `adminView.unlockHow.${reason === 'on' ? 'refused' : reason === 'observer' ? 'observer' : 'request'}`
                        : unlockElsewhere ? 'adminView.unlockAbove' : `adminView.unlockHow.${path === 'sign_in' ? 'signIn' : 'local'}`)}</p>}
                    {extra}
                    {!unlockElsewhere && (path !== 'none' || agentReadOnly) && <div className="admin-locked-actions">
                        <AdminUnlockButton controls={unlock.controls} describedBy={copyId} variant={unlockVariant} />
                    </div>}
                </div>
            </div>
            {!unlockElsewhere && unlock.panel}
        </section>
    );
};
