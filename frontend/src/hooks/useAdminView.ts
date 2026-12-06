import { useAdminAccess } from './useAdminAccess';

/**
 * Whether the admin view is on in this browser tab. Every surface that explains why it is locked,
 * and the indicator in the page chrome, read this one answer, and the surface gates read the same
 * derivation through `useAdminAccess`, so the indicator and the unlocked state cannot disagree.
 */
export const useAdminView = () => {
    const { hasAdminAccess } = useAdminAccess();
    return { on: hasAdminAccess };
};
