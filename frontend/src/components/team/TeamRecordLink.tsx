import { Link, useLocation, useNavigate } from 'react-router-dom';
import type { ReactNode } from 'react';
import { teamRecordHref, type TeamRecord } from '../../navigation/teamRecords';

interface TeamRecordLinkProps {
    target: TeamRecord;
    taskId?: number;
    children: ReactNode;
    guard?: (next: () => void) => void;
}

export const TeamRecordLink = ({ target, taskId, children, guard }: TeamRecordLinkProps) => {
    const { search, pathname } = useLocation();
    const navigate = useNavigate();
    const origin = new URLSearchParams(search);
    if (pathname === '/plan') origin.set('fromPlanStep', 'team');
    const href = teamRecordHref(target, origin.toString(), taskId);
    return <Link onClick={event => {
        if (!guard || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        guard(() => navigate(href));
    }} className="text-action underline underline-offset-2" to={href}>{children}</Link>;
};
