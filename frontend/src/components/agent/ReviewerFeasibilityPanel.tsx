import { useTranslation } from 'react-i18next';
import type { AgentProfileSkillCatalogItem } from '../../types/agent';
import { Button } from '../common/Button';
import { Select } from '../common/Select';
import { QueryErrorState } from '../feedback/QueryState';
import type { useReviewerFeasibility } from './useReviewerFeasibility';

interface Props {
    check: ReturnType<typeof useReviewerFeasibility>;
    skills: AgentProfileSkillCatalogItem[];
    busy: boolean;
}

export const ReviewerFeasibilityPanel = ({ check, skills, busy }: Props) => {
    const { t } = useTranslation();
    const { required, available, canRead, workers, reviewers, request, query, result, released } = check;
    if (!required) return null;
    const select = (kind: 'worker' | 'reviewer', options: typeof workers) => (
        <Select
            label={t(`teamwork.reviewerCheck.${kind}`)}
            value={check[kind]?.binding.id ?? ''}
            disabled={busy}
            onChange={event => check.select(kind, Number(event.target.value))}
        >
            <option value="">{t('teamwork.reviewerCheck.choose')}</option>
            {options.map(({ actor, binding }) => (
                <option key={binding.id} value={binding.id}>
                    {actor.display_name || actor.name} · {binding.model_catalog?.configured_model_alias ?? binding.model_catalog_key ?? binding.id}
                </option>
            ))}
        </Select>
    );
    return (
        <section className="space-y-2 rounded-md border border-border bg-surface-subtle p-3 text-sm" aria-label={t('teamwork.reviewerCheck.title')}>
            <h5 className="font-semibold text-content-primary">{t('teamwork.reviewerCheck.title')}</h5>
            {!available || !canRead || !workers.length || !reviewers.length ? (
                <p role="alert" className="text-feedback-warning-foreground">
                    {t(!available ? 'teamwork.reviewerCheck.unavailable' : !canRead ? 'teamwork.reviewerCheck.permission' : 'teamwork.reviewerCheck.empty')}
                </p>
            ) : (
                <>
                    <p className="text-content-secondary">{t('teamwork.reviewerCheck.intro')}</p>
                    <div className="grid gap-2 sm:grid-cols-2">
                        {select('worker', workers)}
                        {select('reviewer', reviewers)}
                    </div>
                    {request && query.isFetching && <p role="status">{t('teamwork.reviewerCheck.checking')}</p>}
                    {request && query.isError && !query.isFetching && (
                        <QueryErrorState error={query.error} fallback={t('teamwork.reviewerCheck.failed')} onRetry={() => void query.refetch()} />
                    )}
                    {result && (
                        <div role="status" className="space-y-1">
                            <p className={check.ready ? 'font-medium text-feedback-success-foreground' : 'font-medium text-feedback-warning-foreground'}>
                                {result.status === 'eligible' && !check.ready ? t('teamwork.reviewerCheck.changed') : t(`teamwork.reviewerCheck.${result.status}`)}
                            </p>
                            {Object.entries(result.required_skill_levels).map(([key, required]) => {
                                const observed = result.observed_skill_levels[key];
                                const name = skills.find(row => row.skill_key === key)?.skill_name ?? key;
                                return <p key={key} className={observed >= required ? 'text-content-secondary' : 'font-medium text-feedback-warning-foreground'}>
                                    {t('teamwork.reviewerCheck.skill', { name, required, observed: observed || t('teamwork.reviewerCheck.missing') })}
                                </p>;
                            })}
                            {result.different_publisher_required && <p>{t('teamwork.reviewerCheck.exclusive')}</p>}
                            <p>{t(`teamwork.reviewerCheck.owner.${result.responsible_role}`)} · {t(`teamwork.reviewerCheck.action.${result.next_step_code}`, { defaultValue: result.next_step })}</p>
                            {result.blocker_codes.length > 0 && (
                                <details className="text-xs text-content-secondary">
                                    <summary className="cursor-pointer">{t('teamwork.reviewerCheck.explain')}</summary>
                                    <code className="break-all">{result.blocker_codes.join(' · ')}</code>
                                </details>
                            )}
                            {released && <p>{t('teamwork.reviewerCheck.recovery')}</p>}
                            <Button type="button" size="sm" variant="secondary" disabled={busy} onClick={() => void query.refetch()}>
                                {t('teamwork.reviewerCheck.retry')}
                            </Button>
                        </div>
                    )}
                </>
            )}
        </section>
    );
};
