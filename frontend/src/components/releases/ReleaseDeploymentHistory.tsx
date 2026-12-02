import { useTranslation } from 'react-i18next';
import { formatDateTime } from '../../utils/formatDate';
import { pillToneClassName } from '../ui/tone';
import type { ReleaseDeployment } from '../../types/release';

const decisionTone = (decision: string) => {
    switch (decision) {
        case 'accepted':
            return pillToneClassName.green;
        case 'blocked':
            return pillToneClassName.red;
        default:
            return pillToneClassName.gray;
    }
};

const newestFirst = (left: ReleaseDeployment, right: ReleaseDeployment) =>
    Date.parse(right.deployed_at) - Date.parse(left.deployed_at) || right.id - left.id;

/** Group deployments by environment; the environment deployed most recently comes first. */
const groupDeploymentsByEnvironment = (deployments: ReleaseDeployment[]) => {
    const groups = new Map<string, ReleaseDeployment[]>();
    for (const deployment of [...deployments].sort(newestFirst)) {
        const group = groups.get(deployment.environment) ?? [];
        group.push(deployment);
        groups.set(deployment.environment, group);
    }
    return [...groups.entries()];
};

const Fact = ({ label, children }: { label: string; children: React.ReactNode }) => (
    <div className="min-w-0">
        <dt className="text-xs text-content-secondary">{label}</dt>
        <dd className="truncate text-sm text-content-primary">{children}</dd>
    </div>
);

export const ReleaseDeploymentHistory = ({ deployments }: { deployments: ReleaseDeployment[] }) => {
    const { t } = useTranslation();
    if (deployments.length === 0) {
        return (
            <div className="rounded-lg border border-dashed border-border bg-surface-muted py-10 text-center text-content-secondary">
                {t('surfaces.releaseDetail.noDeployments')}
            </div>
        );
    }

    return (
        <div className="flex flex-col gap-4">
            {groupDeploymentsByEnvironment(deployments).map(([environment, items]) => (
                <section key={environment} aria-label={environment}>
                    <h3 className="mb-2 text-sm font-semibold text-content-primary">{environment}</h3>
                    <ol className="divide-y divide-border-subtle rounded-lg border border-border">
                        {items.map(deployment => (
                            <li key={deployment.id} className="px-4 py-3">
                                <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                                    <time dateTime={deployment.deployed_at} className="font-medium text-content-primary">
                                        {formatDateTime(deployment.deployed_at)}
                                    </time>
                                    <span className={`rounded-full border px-2 py-0.5 text-xs font-medium ${decisionTone(deployment.acceptance_decision)}`}>
                                        {t(`surfaces.releaseDetail.acceptanceDecisions.${deployment.acceptance_decision}`, {
                                            defaultValue: deployment.acceptance_decision,
                                        })}
                                    </span>
                                </div>
                                <dl className="grid grid-cols-2 gap-x-4 gap-y-2 sm:grid-cols-4">
                                    <Fact label={t('surfaces.releaseDetail.revision')}>
                                        <code title={deployment.source_revision}>{deployment.source_revision.slice(0, 12)}</code>
                                    </Fact>
                                    <Fact label={t('surfaces.releaseDetail.downtime')}>
                                        {deployment.downtime_seconds == null
                                            ? '—'
                                            : t('surfaces.releaseDetail.downtimeSeconds', { seconds: deployment.downtime_seconds })}
                                    </Fact>
                                    <Fact label={t('surfaces.releaseDetail.recoveryPoint')}>
                                        {deployment.recovery_point_reference
                                            ? <code title={deployment.recovery_point_reference}>{deployment.recovery_point_reference}</code>
                                            : '—'}
                                    </Fact>
                                    <Fact label={t('surfaces.releaseDetail.receiptDigest')}>
                                        {deployment.receipt_digest
                                            ? <code title={deployment.receipt_digest}>{deployment.receipt_digest.slice(0, 12)}</code>
                                            : '—'}
                                    </Fact>
                                </dl>
                            </li>
                        ))}
                    </ol>
                </section>
            ))}
        </div>
    );
};
