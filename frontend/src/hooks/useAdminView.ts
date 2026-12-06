import { useAdminAccess } from './useAdminAccess';

/**
 * Whether the admin view is on in this browser tab. Every surface that explains why it is
 * locked, and the indicator in the page chrome, read this one answer, so a change in how the
 * view is obtained happens in `useAdminAccess` and the unlock component, not on each surface.
 */
export const useAdminView = () => {
    const { hasAdminAccess } = useAdminAccess();
    return { on: hasAdminAccess };
};
