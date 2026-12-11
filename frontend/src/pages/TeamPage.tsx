import { useRef, useState } from 'react';
import { recordId, teamCollection, taskReturnHref } from '../navigation/teamRecords';
import clsx from 'clsx';
import { Link, useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Plus } from 'lucide-react';
import { Button } from '../components/common/Button';
import { DisabledControl } from '../components/common/DisabledControl';
import { useReadOnly } from '../features/identity/useReadOnly';
import { PageHeader, PageLayout } from '../components/ui';
import { PlanReturnBar } from '../components/planning/PlanReturnBar';
import { AgentModelAdministration, type ModelHeaderActions } from '../components/team/AgentModelAdministration';
import { TeamDirectory, type DrawerTarget } from '../components/team/TeamDirectory';
import { ModelCardsView } from '../components/team/ModelCardsView';
import { TeamConnect, type ConnectTeamLocation } from '../components/team/TeamConnect';
import { AgentTeams } from '../components/team/AgentTeams';
import { QuotaAdministration } from '../components/team/QuotaAdministration';

const TEAM_TABS = ['members', 'teams', 'models', 'cards', 'quotas', 'connect'] as const;
type TeamTab = (typeof TEAM_TABS)[number];

const parseTab = (value: string | null): TeamTab => (
    TEAM_TABS.find(tab => tab === value) ?? 'members'
);

const TeamPage = () => {
    const { t } = useTranslation();
    const readOnly = useReadOnly();
    const [searchParams, setSearchParams] = useSearchParams();
    const profileId = recordId(searchParams, 'profileId');
    const actorId = recordId(searchParams, 'actorId');
    const returnTask = taskReturnHref(searchParams);
    const drawer: DrawerTarget = profileId !== undefined ? { mode: 'edit', key: `profile-${profileId}` }
        : actorId !== undefined ? { mode: 'edit', key: `actor-${actorId}` }
        : searchParams.has('add') ? { mode: 'add' } : null;
    const setDrawer = (target: DrawerTarget) => {
        const next = teamCollection(searchParams, 'members');
        if (target?.mode === 'add') next.set('add', '1');
        if (target?.mode === 'edit') {
            const [kind, id] = target.key.split('-');
            next.set(kind + 'Id', id);
        }
        setSearchParams(next);
    };
    const [modelActions, setModelActions] = useState<ModelHeaderActions | null>(null);
    // An empty members list offers Add person itself, so the header does not repeat it.
    const [membersEmpty, setMembersEmpty] = useState(false);
    // That header button can disappear while the drawer it opened is still open, so the drawer falls back to Members.
    const membersTabRef = useRef<HTMLAnchorElement>(null);
    const activeTab = parseTab(searchParams.get('tab'));

    const tabParams = (tab: TeamTab) => teamCollection(searchParams, tab);
    // Selecting or leaving a handoff is a navigation step, so Back and Forward move between the list and each actor's handoff.
    const navigateConnect = ({ actorKey, teamKey, creating }: ConnectTeamLocation, options?: { replace?: boolean }) => {
        const next = new URLSearchParams(searchParams);
        if (actorKey) next.set('actor', actorKey);
        else next.delete('actor');
        if (teamKey) next.set('team', teamKey);
        else next.delete('team');
        if (creating) {
            next.set('createTeam', '1');
            next.delete('profileId');
        }
        else next.delete('createTeam');
        setSearchParams(next, { replace: options?.replace });
    };
    const openTab = (tab: TeamTab) => setSearchParams(tabParams(tab));

    return (
        <PageLayout>
            <PageHeader
                title={t('teamPage.title')}
                purpose={t('teamPage.purpose')}
                primaryAction={activeTab === 'models' ? modelActions?.primaryAction : activeTab === 'members' && !membersEmpty && (
                    <DisabledControl reason={readOnly.reason}>
                        {props => <Button {...props} type="button" onClick={() => setDrawer({ mode: 'add' })}>
                            <Plus className="h-4 w-4" aria-hidden="true" />
                            {t('teamPage.addPerson')}
                        </Button>}
                    </DisabledControl>
                )}
                overflowItems={activeTab === 'models' ? modelActions?.overflowItems : undefined}
                secondaryActions={activeTab !== 'connect' && (
                    <Button type="button" variant="secondary" onClick={() => openTab('connect')}>
                        {t('teamPage.connectAgent')}
                    </Button>
                )}
            />
            <PlanReturnBar />
            {returnTask && <Link className="text-action underline" to={returnTask}>{t('teamPage.returnToTask')}</Link>}
            <div
                role="tablist"
                tabIndex={-1}
                aria-label={t('teamPage.tabsLabel')}
                className="flex flex-wrap gap-1 border-b border-border"
                onKeyDown={event => {
                    const offset = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0;
                    if (!offset && event.key !== 'Home' && event.key !== 'End') return;
                    event.preventDefault();
                    const index = event.key === 'Home' ? 0 : event.key === 'End' ? TEAM_TABS.length - 1
                        : (TEAM_TABS.indexOf(activeTab) + offset + TEAM_TABS.length) % TEAM_TABS.length;
                    openTab(TEAM_TABS[index]);
                    document.getElementById(`team-tab-${TEAM_TABS[index]}`)?.focus();
                }}
            >
                {TEAM_TABS.map(tab => (
                    <Link
                        key={tab}
                        ref={tab === 'members' ? membersTabRef : undefined}
                        id={`team-tab-${tab}`}
                        role="tab"
                        aria-selected={activeTab === tab}
                        aria-controls={`team-panel-${tab}`}
                        tabIndex={activeTab === tab ? 0 : -1}
                        to={{ search: tabParams(tab).toString() }}
                        className={clsx(
                            'border-b-2 px-4 py-3 text-sm font-medium focus-visible:outline-solid focus-visible:outline-2 focus-visible:outline-action',
                            activeTab === tab ? 'border-action text-action' : 'border-transparent text-content-secondary hover:bg-surface-muted',
                        )}
                    >
                        {t(tab === 'teams' ? 'agentTeamSetup.teamManagement.tab' : `teamPage.tabs.${tab}`)}
                    </Link>
                ))}
            </div>
            <div role="tabpanel" id={`team-panel-${activeTab}`} aria-labelledby={`team-tab-${activeTab}`} className="space-y-3">
                {activeTab === 'members' && (
                    <>
                        <p className="text-sm text-content-secondary">{t('teamPage.capacityNote')}</p>
                        <TeamDirectory drawer={drawer} onDrawerChange={setDrawer} onEmptyChange={setMembersEmpty} drawerFallbackFocusRef={membersTabRef} />
                    </>
                )}
                {activeTab === 'models' && (
                    <AgentModelAdministration bindingId={recordId(searchParams, 'bindingId')} catalogKey={searchParams.get('catalogKey')} onHeaderActionsChange={setModelActions} />
                )}
                {activeTab === 'cards' && (
                    <section className="space-y-3" aria-label={t('modelCards.title')}>
                        <p className="text-sm text-content-secondary">{t('modelCards.description')}</p>
                        <ModelCardsView cardKey={searchParams.get('cardKey')} />
                    </section>
                )}
                {activeTab === 'quotas' && <QuotaAdministration accountId={recordId(searchParams, 'accountId')} actorId={actorId} />}
                {activeTab === 'teams' && <AgentTeams teamKey={searchParams.get('team') ?? undefined} onTeamRemoved={() => {
                    const next = tabParams('teams');
                    next.delete('team');
                    setSearchParams(next, { replace: true });
                }} />}
                {activeTab === 'connect' && (
                    <TeamConnect key={profileId} profileId={profileId} onNavigate={navigateConnect}
                        location={{ teamKey: searchParams.get('team'), actorKey: searchParams.get('actor'), creating: searchParams.has('createTeam') }} />
                )}
            </div>
        </PageLayout>
    );
};

export default TeamPage;
