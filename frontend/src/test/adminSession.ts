import type { WorkspaceIdentity } from '../features/identity/identityService';
import { confirmedLocalIdentity } from './identityFixtures';

let granted: WorkspaceIdentity | null = null;

/**
 * Makes `renderWithProviders` supply an admin session to everything it renders, the way the
 * identity provider does for a person the server has made an admin. Reset it after each test.
 */
export const grantTestAdmin = (identity: WorkspaceIdentity = confirmedLocalIdentity()) => { granted = identity; };
export const revokeTestAdmin = () => { granted = null; };
export const testAdminIdentity = () => granted;

/** Supplies any identity (for example a locked trusted-local browser) as the default for `renderWithProviders`. */
export const setTestIdentity = (identity: WorkspaceIdentity | null) => { granted = identity; };
