import type { useAdminAccess, useKeylessReader } from '../hooks/useAdminAccess';

type AdminAccess = ReturnType<typeof useAdminAccess>;
type KeylessReader = ReturnType<typeof useKeylessReader>;

/**
 * A typed return value for a mocked `useAdminAccess`. Without overrides it is a session without the admin view.
 * Prefer `grantTestAdmin` from `adminSession` when the real hook can supply the session.
 */
export const adminAccess = (overrides: Partial<AdminAccess> = {}): AdminAccess => ({ hasAdminAccess: false, ...overrides });

/**
 * A typed return value for a mocked `useKeylessReader`. Without overrides no settings or work views are readable.
 */
export const keylessReader = (overrides: Partial<KeylessReader> = {}): KeylessReader => ({ settings: false, workViews: false, ...overrides });
