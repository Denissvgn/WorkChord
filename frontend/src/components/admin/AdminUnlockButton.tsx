import type { ReactNode } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import type { AdminUnlockState } from './useAdminUnlock';

/** The button that opens the unlock. `describedBy` names the explanation it belongs to. */
export const AdminUnlockButton = ({ controls, variant = 'secondary', size, describedBy, children }: {
    controls: AdminUnlockState['controls'];
    variant?: 'primary' | 'secondary';
    size?: 'sm';
    describedBy?: string;
    children?: ReactNode;
}) => {
    const { t } = useTranslation();
    return (
        <Button type="button" variant={variant} size={size} aria-describedby={describedBy} {...controls}>
            {children ?? t('adminView.unlockAction')}
        </Button>
    );
};
