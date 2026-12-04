import { useTranslation } from 'react-i18next';
import type { MemberConnection } from '../../features/agentTeamSetup/connectAgent';

const P = 'agentTeamSetup.connectionState';

/**
 * A team member's connection state, what remains to do and any runtime identity condition, in the words
 * Members, the member drawer and Connect share. The state comes from `memberConnection`.
 */
export const MemberConnectionSummary = ({ connection, announce = false }: { connection: MemberConnection; announce?: boolean }) => {
    const { t } = useTranslation();
    return <div data-connection-state={connection.state} className="space-y-1">
        <p role={announce ? 'status' : undefined} className="font-medium">{t(`${P}.states.${connection.state}`)}</p>
        <p className="text-sm text-content-secondary">{t(`${P}.next.${connection.state}`)}</p>
        {connection.identity && <p className="text-sm" data-identity-condition={connection.identity}>{t(`${P}.identity.${connection.identity}`)}</p>}
    </div>;
};
