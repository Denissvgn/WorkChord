import type { ReactNode } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { useAdminUnlockPath } from '../../features/identity/adminUnlockPath';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import type { AdminUnlockState } from './useAdminUnlock';

/** The button that opens the unlock. `describedBy` names the explanation it belongs to. Absent when no unlock could succeed, except in an agent's read-only admin session, where it shows disabled with its reason. */
export const AdminUnlockButton = ({ controls, variant = 'secondary', size, describedBy, children }: {
    controls: AdminUnlockState['controls'];
    variant?: 'primary' | 'secondary';
    size?: 'sm';
    describedBy?: string;
    children?: ReactNode;
}) => {
    const { t } = useTranslation();
    const { path } = useAdminUnlockPath();
    const agentReadOnly = useAgentAdminSession() !== null;
    if (path === 'none' && !agentReadOnly) return null;
    return (
        <Button type="button" variant={variant} size={size} aria-describedby={describedBy} {...controls}>
            {children ?? t(path === 'sign_in' ? 'adminView.signInAction' : 'adminView.unlockAction')}
        </Button>
    );
};
