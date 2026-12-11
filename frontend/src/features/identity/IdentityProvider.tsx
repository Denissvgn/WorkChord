import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { QueryClientProvider, useQuery, useQueryClient } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { LogIn } from 'lucide-react';
import { Button } from '../../components/common/Button';
import { getApiErrorMessage } from '../../utils/apiError';
import { clearAgentApiKey } from '../../utils/agentAccess';
import { AGENT_API_KEY_CHANGED_EVENT } from '../../utils/agentAccess';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../workspaceQueryPolicy';
import { setSessionIntegrity, IDENTITY_EXPIRED_EVENT } from '../../services/api';
import { setAgentAdminSessionMode } from '../../utils/sessionMode';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { markCredentialRemount } from './credentialRemount';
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

export const IdentityProvider = ({ children, navigateAfterSignOut = target => window.location.assign(target) }:
    { children: ReactNode; navigateAfterSignOut?: (target: string) => void }) => {
    const { t } = useTranslation();
    const location = useLocation();
    const queryClient = useQueryClient();
    const [expired, setExpired] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [bannerHosts, setBannerHosts] = useState(0);
    const [credentialEpoch, setCredentialEpoch] = useState(0);
    const expiryRefresh = useRef<Promise<unknown> | null>(null);
    const [verified, setVerified] = useState<{ resolved?: WorkspaceIdentity; lastAuthenticated: WorkspaceIdentity | null }>({ lastAuthenticated: null });
    const previous = useRef(sessionStorage.getItem('workchord-principal-scope'));
    const fetchIdentity = useCallback(async ({ signal }: { signal: AbortSignal }) => {
        const result = await identityService.get(signal);
        if (signal.aborted) throw new DOMException('Request cancelled', 'AbortError');
        setVerified(previousValue => ({ resolved: result, lastAuthenticated: result.authenticated ? result
            : result.authentication_error === 'session_expired' ? previousValue.lastAuthenticated : null }));
        setExpired(result.authentication_error === 'session_expired');
        return result;
    }, []);
    // feedback-policy: query loading,error,retry,empty
    const identityQuery = useQuery({ queryKey: ['workspaceIdentity'], queryFn: fetchIdentity,
        retry: false, staleTime: 15000, refetchInterval: 30000, refetchOnWindowFocus: true });
    const { refetch: refreshIdentity } = identityQuery;
    const lastAuthenticated = verified.lastAuthenticated;
    const expiredSession = verified.resolved?.authentication_error === 'session_expired';
    const identity = useMemo(() => expiredSession && lastAuthenticated
        ? { ...lastAuthenticated, authenticated: false, csrf_token: null, authentication_error: 'session_expired' }
        : verified.resolved, [expiredSession, lastAuthenticated, verified.resolved]);
    const scope = identity?.principal ? String(identity.principal.id) : identity?.mode === 'trusted_local' ? 'local' : null;
    const accessKey = JSON.stringify([scope, identity?.workspace_role, identity?.projects, identity?.profile?.id, credentialEpoch]);
    const workClient = useMemo(() => createWorkspaceQueryClient(accessKey), [accessKey]);
    useEffect(() => {
        const current = verified.resolved;
        if (current && !current.authenticated && current.mode === 'managed' && current.authentication_error !== 'session_expired') {
            if (previous.current) clearDrafts(previous.current);
        }
    }, [verified.resolved]);
    // Every session, including the locked sign-in screen, uses the workspace language. It is applied only when the
    // identity reports a new value: react-i18next hands out a new i18n object on each language change, so depending
    // on that object would undo every change that did not come from this identity response.
    const workspaceLanguage = verified.resolved?.ui_language;
    useEffect(() => {
        if (workspaceLanguage && (i18n.resolvedLanguage || i18n.language).split('-')[0] !== workspaceLanguage) {
            void changeAppLanguage(workspaceLanguage);
        }
    }, [workspaceLanguage]);
    useEffect(() => {
        return installWorkspaceQueryPolicy(workClient);
    }, [workClient]);
    useEffect(() => {
        const changed = () => { markCredentialRemount(); setCredentialEpoch(value => value + 1); };
        window.addEventListener(AGENT_API_KEY_CHANGED_EVENT, changed);
        return () => {
            window.removeEventListener(AGENT_API_KEY_CHANGED_EVENT, changed);
        };
    }, []);
    useEffect(() => {
        if (!identity) return;
        // An agent's read-only admin session, like a person's session, never sends a key stored in this tab.
        setSessionIntegrity(identity.csrf_token, identity.principal?.kind === 'human' || Boolean(identity.agent_admin_session));
        setAgentAdminSessionMode(identity.principal?.kind === 'agent' && Boolean(identity.agent_admin_session));
        if (scope && previous.current && scope !== previous.current) {
            queryClient.removeQueries({ predicate: query => query.queryKey[0] !== 'workspaceIdentity' });
            clearDrafts(previous.current);
            clearAgentApiKey();
            // The remembered project and iteration belong to the previous person.
            useScopeStore.getState().remember({ project: null, iteration: null });
        }
        if (scope) {
            previous.current = scope;
            sessionStorage.setItem('workchord-principal-scope', scope);
        }
    }, [identity, queryClient, scope]);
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
    const mayEnter = identity?.mode === 'trusted_local' || identity?.authenticated || expiredSession && lastAuthenticated !== null;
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
    return <IdentityContext.Provider value={{ identity, refresh: () => { void identityQuery.refetch(); }, signOut, banners, claimBanners }}>
        {!bannersClaimed && <IdentityBanners />}
        <QueryClientProvider client={workClient}><MutationSuccessFeedback /><StepUpPrompt /><div key={accessKey}>{children}</div></QueryClientProvider>
    </IdentityContext.Provider>;
};
