import { useTranslation } from 'react-i18next';
import { RequestSourceLinksPanel } from '../requestSources/RequestSourceLinksPanel';
import { useReadOnly } from '../../features/identity/useReadOnly';
export const ProjectRequestsTab = ({ projectId, count, onChanged }: { projectId: number; count: number; onChanged: () => void }) => {
    const { t } = useTranslation();
    const readOnly = useReadOnly();
    return <RequestSourceLinksPanel targetType="project" targetId={projectId} initialCount={count} title={t('surfaces.projectDetail.projectRequests')} onChanged={onChanged}
        readOnlyReason={readOnly.reason} />;
};
