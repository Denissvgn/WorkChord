import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';

type Member = Record<string, unknown>;

const asMember = (value: unknown): value is Member => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const asMembers = (value: unknown): Member[] => Array.isArray(value) ? value.filter(asMember) : [];
const stringField = (value: unknown) => typeof value === 'string' && value.trim() ? value : null;

export const AgentTeamManifestPreview = ({ text, teamKey }: { text: string; teamKey?: string }) => {
    const { t } = useTranslation();
    const parsed = useMemo(() => {
        try {
            const value: unknown = JSON.parse(text);
            return asMember(value) ? value : null;
        } catch { return null; }
    }, [text]);
    if (!parsed) return null;
    const topology = stringField(parsed.topology_key);
    const groups = [
        ['controller', asMember(parsed.controller) ? [parsed.controller] : []],
        ['workers', asMembers(parsed.workers)],
        ['verifiers', asMembers(parsed.verifiers)],
    ] as const;
    return (
        <section className="space-y-2" aria-label={t('agentTeamSetup.preview.title')}>
            {topology && topology !== teamKey && (
                <p className="m-0 wrap-anywhere text-sm font-medium">{t('agentTeamSetup.preview.topology', { key: topology })}</p>
            )}
            <dl className="m-0 grid gap-2 sm:grid-cols-3">
                {groups.map(([group, members]) => (
                    <div className="min-w-0 rounded-md bg-surface-muted px-3 py-2" key={group}>
                        <dt className="text-xs font-medium text-content-secondary">{t(`agentTeamSetup.preview.${group}`, { count: members.length })}</dt>
                        <dd className="m-0 wrap-anywhere text-sm">
                            {members.length ? members.map(member => (
                                stringField(member.display_name) ?? stringField(member.actor_key) ?? t('agentTeamSetup.preview.unnamed')
                            )).join(', ') : t('agentTeamSetup.preview.none')}
                        </dd>
                    </div>
                ))}
            </dl>
        </section>
    );
};
