import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { QueryClientProvider, useQuery, useQueryClient } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { LogIn } from 'lucide-react';
import { Button } from '../../components/common/Button';
import { getApiErrorMessage } from '../../utils/apiError';
import { AGENT_API_KEY_CHANGED_EVENT, clearAgentApiKey, type AgentApiKeyChange } from '../../utils/agentAccess';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../workspaceQueryPolicy';
import { setSessionIntegrity, IDENTITY_EXPIRED_EVENT } from '../../services/api';
import { setAgentAdminSessionMode } from '../../utils/sessionMode';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { identityService } from './identityService';
import { useScopeStore } from '../scope/scopeStore';
import type { WorkspaceIdentity } from './identityService';

import { IdentityContext } from './identityContext';
import { MutationSuccessFeedback } from '../MutationSuccessFeedback';
import { StepUpPrompt } from './StepUpPrompt';
import { IdentityBanners } from './IdentityBanners';
import { ElevationComplete } from './ElevationComplete';
import { ELEVATION_COMPLETE_PATH } from '../../services/stepUp';

const clearDrafts = (scope?: string) => {
    for (const key of Object.keys(sessionStorage)) {
        if (key.startsWith(`workchord-draft:${scope ? `${scope}:` : ''}`)) sessionStorage.removeItem(key);
    }
};

const principalScope = (identity: WorkspaceIdentity) => identity.principal ? String(identity.principal.id)
    : identity.mode === 'trusted_local' ? 'local' : null;

export const IdentityProvider = ({ children, navigateAfterSignOut = target => window.location.assign(target) }:
    { children: ReactNode; navigateAfterSignOut?: (target: string) => void }) => {
    const { t } = useTranslation();
    const location = useLocation();
    const queryClient = useQueryClient();
    const [expired, setExpired] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [bannerHosts, setBannerHosts] = useState(0);
    const [credentialEpoch, setCredentialEpoch] = useState(0);
    const firstRunLandingDecided = useRef(false);
    const tryDecideFirstRunLanding = useCallback(() => {
        if (firstRunLandingDecided.current) return false;
        firstRunLandingDecided.current = true;
        return true;
    }, []);
    const expiryRefresh = useRef<Promise<unknown> | null>(null);
    const lastAuthenticated = useRef<WorkspaceIdentity | null>(null);
    const [verified, setVerified] = useState<{
        identity: WorkspaceIdentity;
        workspaceLanguage: WorkspaceIdentity['ui_language'];
        retainExpiredAccess: boolean;
    }>();
    const previous = useRef(sessionStorage.getItem('workchord-principal-scope'));
    const fetchIdentity = useCallback(async ({ signal }: { signal: AbortSignal }) => {
        const result = await identityService.get(signal);
        if (signal.aborted) throw new DOMException('Request cancelled', 'AbortError');
        const sessionExpired = result.authentication_error === 'session_expired';
        if (result.authenticated) lastAuthenticated.current = result;
        else if (!sessionExpired) lastAuthenticated.current = null;
        const retained = sessionExpired ? lastAuthenticated.current : null;
        const identity = retained
            ? { ...retained, authenticated: false, csrf_token: null, authentication_error: 'session_expired' }
            : result;
        const scope = principalScope(identity);

        // Settle transport and discard the previous scope before mounting workspace queries and drafts.
        // A person's session and an agent's read-only admin session use session credentials alone.
        setSessionIntegrity(identity.csrf_token, identity.principal?.kind === 'human' || Boolean(identity.agent_admin_session));
        setAgentAdminSessionMode(identity.principal?.kind === 'agent' && Boolean(identity.agent_admin_session));
        const previousScope = previous.current;
        if (previousScope && scope && scope !== previousScope) {
            queryClient.removeQueries({ predicate: query => query.queryKey[0] !== 'workspaceIdentity' });
            clearDrafts(previousScope);
            clearAgentApiKey('scope-cleanup');
            useScopeStore.getState().remember({ project: null, iteration: null });
        } else if (previousScope && !result.authenticated && result.mode === 'managed' && !sessionExpired) {
            clearDrafts(previousScope);
        }
        if (scope) {
            previous.current = scope;
            sessionStorage.setItem('workchord-principal-scope', scope);
        }
        setVerified({ identity, workspaceLanguage: result.ui_language, retainExpiredAccess: retained !== null });
        setExpired(sessionExpired);
        return result;
    }, [queryClient]);
    // feedback-policy: query loading,error,retry,empty
    const identityQuery = useQuery({ queryKey: ['workspaceIdentity'], queryFn: fetchIdentity,
        retry: false, staleTime: 15000, refetchInterval: 30000, refetchOnWindowFocus: true });
    const { refetch: refreshIdentity } = identityQuery;
    const identity = verified?.identity;
    const expiredSession = identity?.authentication_error === 'session_expired';
    const scope = identity ? principalScope(identity) : null;
    const accessKey = JSON.stringify([scope, identity?.workspace_role, identity?.projects, identity?.profile?.id, credentialEpoch]);
    const workClient = useMemo(() => createWorkspaceQueryClient(accessKey), [accessKey]);
    // Every session, including the locked sign-in screen, uses the workspace language. It is applied only when the
    // identity reports a new value: react-i18next hands out a new i18n object on each language change, so depending
    // on that object would undo every change that did not come from this identity response.
    const workspaceLanguage = verified?.workspaceLanguage;
    useEffect(() => {
        if (workspaceLanguage && (i18n.resolvedLanguage || i18n.language).split('-')[0] !== workspaceLanguage) {
            void changeAppLanguage(workspaceLanguage);
        }
    }, [workspaceLanguage]);
    useEffect(() => {
        return installWorkspaceQueryPolicy(workClient);
    }, [workClient]);
    useEffect(() => {
        const changed = (event: Event) => {
            // A scope change already rebuilds the workspace with a new access key.
            if ((event as CustomEvent<AgentApiKeyChange>).detail === 'scope-cleanup') return;
            tryDecideFirstRunLanding();
            setCredentialEpoch(value => value + 1);
        };
        window.addEventListener(AGENT_API_KEY_CHANGED_EVENT, changed);
        return () => {
            window.removeEventListener(AGENT_API_KEY_CHANGED_EVENT, changed);
        };
    }, [tryDecideFirstRunLanding]);
    useEffect(() => {
        const handleExpiry = () => {
            if (expiryRefresh.current || expiredSession) return;
            setExpired(true);
            setSessionIntegrity(null, identity?.principal?.kind === 'human' || Boolean(identity?.agent_admin_session));
            queryClient.removeQueries({ predicate: query => query.queryKey[0] !== 'workspaceIdentity' && query.getObserversCount() === 0 });
            expiryRefresh.current = refreshIdentity({ cancelRefetch: false }).finally(() => {
                expiryRefresh.current = null;
            });
        };
        window.addEventListener(IDENTITY_EXPIRED_EVENT, handleExpiry);
        return () => window.removeEventListener(IDENTITY_EXPIRED_EVENT, handleExpiry);
    }, [queryClient, refreshIdentity, identity?.principal?.kind, identity?.agent_admin_session, expiredSession]);
    const performSignOut = async () => {
        try {
            await identityService.logout();
            setSessionIntegrity(null, false);
            clearDrafts();
            clearAgentApiKey();
            useScopeStore.getState().remember({ project: null, iteration: null });
            sessionStorage.removeItem('workchord-principal-scope');
            previous.current = null;
            queryClient.clear();
            workClient.clear();
            const request = new URLSearchParams(location.search).get('request');
            const destination = location.pathname === '/mobile/connect' && request && /^[A-Za-z0-9_-]{43}$/.test(request)
                ? `/mobile/connect?request=${encodeURIComponent(request)}` : '/';
            navigateAfterSignOut(destination);
        } catch (cause) { setError(getApiErrorMessage(cause, t('identity.logoutFailed'))); }
    };
    const signOut = async () => {
        const event = new CustomEvent('workchord-before-signout', { cancelable: true, detail: () => { void performSignOut(); } });
        if (window.dispatchEvent(event)) await performSignOut();
    };
    const claimBanners = useCallback(() => {
        setBannerHosts(count => count + 1);
        return () => setBannerHosts(count => count - 1);
    }, []);
    const bannersClaimed = bannerHosts > 0;
    const retrySignIn = location.pathname === '/sign-in/retry';
    const returnTo = retrySignIn ? '/' : location.pathname + location.search;
    const login = `/api/auth/login?return_to=${encodeURIComponent(returnTo)}`;
    const publicRoute = location.pathname === '/welcome' || location.pathname.startsWith('/plan/share/');
    const mayEnter = identity?.mode === 'trusted_local' || identity?.authenticated || verified?.retainExpiredAccess;
    // The second window of a confirmation sign-in lands here, says it is done and closes.
    if (location.pathname === ELEVATION_COMPLETE_PATH) return <ElevationComplete />;
    if (retrySignIn || (!publicRoute && !mayEnter)) {
        return <main className="wc min-h-screen bg-surface-canvas px-6 py-16 text-content-primary">
            <section className="mx-auto max-w-lg space-y-5">
                <h1 className="text-2xl font-semibold">{t('identity.signInTitle')}</h1>
                {identityQuery.isPending ? <p role="status">{t('common.loading')}</p> : <>
                    <p className="text-content-secondary">{t(retrySignIn
                        ? 'identity.signInExpired' : identity?.configured ? 'identity.signInBody' : 'identity.setupRequired')}</p>
                    {identityQuery.isError && <p role="alert">{getApiErrorMessage(identityQuery.error, t('identity.unavailable'))}</p>}
                    <div className="flex flex-wrap items-center gap-3">
                        {identity?.configured && <a className="inline-flex min-h-11 items-center gap-2 rounded-md bg-action px-4 py-2 font-medium text-content-inverse" href={login}>
                            <LogIn aria-hidden="true" className="h-4 w-4" />{t('identity.signIn')}
                        </a>}
                        <Button variant="secondary" onClick={() => { void identityQuery.refetch(); }}>{t('taskEditor.retry')}</Button>
                    </div>
                </>}
            </section>
        </main>;
    }
    const banners = {
        expired: expired || expiredSession,
        error,
        membershipMissing: Boolean(identity?.authenticated && !identity.workspace_role && Object.keys(identity.projects).length === 0 && !identity.agent_admin_session),
        signInHref: login,
    };
    return <IdentityContext.Provider value={{ identity, refresh: () => { void identityQuery.refetch(); }, signOut, banners, claimBanners, tryDecideFirstRunLanding }}>
        {!bannersClaimed && <IdentityBanners />}
        <QueryClientProvider client={workClient}><MutationSuccessFeedback /><StepUpPrompt /><div key={accessKey}>{children}</div></QueryClientProvider>
    </IdentityContext.Provider>;
};
