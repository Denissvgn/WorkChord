import { useAdminAccess } from './useAdminAccess';
import { useIdentity } from '../features/identity/identityContext';

/**
 * Whether the admin view is on in this browser tab. Every surface that explains why it is
 * locked, and the indicator in the page chrome, read this one answer. The server's own answer
 * (`admin` on the identity) wins when it gives one; otherwise it follows key presence or role.
 */
export const useAdminView = () => {
    const { hasAdminAccess } = useAdminAccess();
    const admin = useIdentity()?.identity?.admin;
    return { on: admin ?? hasAdminAccess };
};
