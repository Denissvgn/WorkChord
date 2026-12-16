import { createContext, useContext, useLayoutEffect } from 'react';
import type { WorkspaceIdentity } from './identityService';

/** What the identity banners show: the session ended, a sign-out failed, or a sign-in without any access. */
export type IdentityBannerState = {
    expired: boolean;
    error: string | null;
    membershipMissing: boolean;
    signInHref: string;
};

type IdentityContextValue = {
    identity: WorkspaceIdentity | undefined;
    refresh: () => void;
    signOut: () => Promise<void>;
    banners?: IdentityBannerState;
    /** Records the first-visit decision across workspace cache rebuilds and returns true only the first time. */
    tryDecideFirstRunLanding?: () => boolean;
    /** A page layout that shows the banners itself claims them; the provider then stops showing its own copy. */
    claimBanners?: () => () => void;
};
export const IdentityContext = createContext<IdentityContextValue | null>(null);
export const useIdentity = () => useContext(IdentityContext);

/** Called by the app shell: while it is mounted, the banners belong to its main area. */
export const useClaimIdentityBanners = () => {
    const claim = useIdentity()?.claimBanners;
    useLayoutEffect(() => claim?.(), [claim]);
};
