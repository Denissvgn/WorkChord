import { useId } from 'react';
import type { ReactNode } from 'react';
import { LockKeyhole } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAdminAccess, useKeylessReader } from '../../hooks/useAdminAccess';
import { AdminLockedSurface, type AdminSurface } from '../admin/AdminLockedSurface';
import { AdminUnlockButton } from '../admin/AdminUnlockButton';
import { useAdminUnlock } from '../admin/useAdminUnlock';
import { SettingsReadOnlyContext, useSharedUnlock } from './sharedUnlock';

interface AdminAccessGateProps {
    children: ReactNode;
    showPanel?: boolean;
    recovery?: ReactNode;
    accessGranted?: boolean;
    headingLevel?: 2 | 3;
    /** Secondary when the page around the gate already leads with a primary action. */
    saveVariant?: 'primary' | 'secondary';
    /** Show the panel read-only to people who may read it without the key, instead of the gate. */
    readable?: boolean;
    /**
     * The content disables its own editing controls through `useSettingsReadOnly`, so that its
     * view controls (tabs, type lists, filters, expanders) stay usable when it is read-only.
     * Without it, every control inside is disabled.
     */
    managesReadOnly?: boolean;
    /** What the gate hides, named in the explanation it shows while locked. */
    surface?: AdminSurface;
}

export const AdminAccessGate = ({
    children,
    showPanel = true,
    recovery,
    accessGranted,
    headingLevel = 3,
    saveVariant = 'primary',
    readable = false,
    managesReadOnly = false,
    surface = 'settings',
}: AdminAccessGateProps) => {
    const { hasAdminAccess } = useAdminAccess();
    const reader = useKeylessReader();
    const shared = useSharedUnlock();
    const hasAccess = accessGranted ?? hasAdminAccess;

    if (hasAccess) {
        // Same root as the read-only content, so unlocking keeps the panel's own state (open tab, filters).
        return <SettingsReadOnlyContext.Provider value={null}>{children}</SettingsReadOnlyContext.Provider>;
    }
    if (readable && reader.settings) {
        if (shared) {
            // The page's own Unlock editing control serves this section.
            return readOnlyContent(children, shared.noteId, managesReadOnly);
        }
        return <ReadOnlySettings headingLevel={headingLevel} managesReadOnly={managesReadOnly}>{children}</ReadOnlySettings>;
    }
    if (shared) {
        return <AdminLockedSurface surface={surface} headingLevel={headingLevel} unlockElsewhere className="max-w-3xl" />;
    }

    return (
        <AdminLockedSurface
            surface={surface}
            headingLevel={headingLevel}
            defaultOpen={showPanel}
            saveVariant={saveVariant}
            extra={recovery && <div className="mt-3">{recovery}</div>}
            className="max-w-3xl"
        />
    );
};

/**
 * Content that can be read but not changed: either it disables its own editing controls, or all
 * of them are. A plain function, not a component, so its root is the same Provider as the unlocked
 * content's and React keeps the content mounted when the key is entered.
 */
const readOnlyContent = (children: ReactNode, noteId: string, managesReadOnly: boolean) => (
    <SettingsReadOnlyContext.Provider value={{ noteId }}>
        {managesReadOnly ? children : (
            <fieldset disabled aria-describedby={noteId} className="m-0 min-w-0 border-0 p-0">
                {children}
            </fieldset>
        )}
    </SettingsReadOnlyContext.Provider>
);

/** The panel stays readable; its controls are disabled until the admin key is entered in place. */
const ReadOnlySettings = ({ children, headingLevel, managesReadOnly }: { children: ReactNode; headingLevel: 2 | 3; managesReadOnly: boolean }) => {
    const { t } = useTranslation();
    const id = useId();
    const unlock = useAdminUnlock({ headingLevel });
    return (
        <div className="wc-panel-stack">
            <div className="flex flex-wrap items-center gap-3 rounded-md border border-border bg-surface-muted px-4 py-3 text-sm">
                <LockKeyhole aria-hidden="true" className="h-4 w-4 shrink-0" />
                <p id={`${id}-note`} className="min-w-0 flex-1">
                    <strong>{t('settings.readOnlyTitle')}</strong> · {t('settings.readOnlyBody')}
                </p>
                <AdminUnlockButton controls={unlock.controls} size="sm" />
            </div>
            {unlock.panel}
            {readOnlyContent(children, `${id}-note`, managesReadOnly)}
        </div>
    );
};
