import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Bot, User } from 'lucide-react';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { Modal } from '../common/Modal';
import { actorRefKey } from '../../services/operatingTeamService';
import { StaffingRosterStatus } from './StaffingRoster';
import { useStaffingRoster } from './useStaffingRoster';
import type { Iteration } from '../../types/iteration';
import type { TeamMember } from '../../types/team';
import { getApiErrorMessage } from '../../utils/apiError';
import { addCapacityRows, refreshCapacity } from './capacityMutations';

/** Adds capacity rows for existing profiles. `disabledReason` (such as a read-only session's) turns the button off and says why. */
export const PlanQuickAddCapacity = ({ iteration, members, primary = true, disabledReason }: {
    iteration: Iteration; members: TeamMember[]; primary?: boolean; disabledReason?: string | null;
}) => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const [open, setOpen] = useState(false);
    const [selection, setSelection] = useState<{ scope: string; actors: Record<number, string> }>();
    const roster = useStaffingRoster(iteration.project_id, open);
    const scope = `${iteration.id}:${iteration.project_id}:${roster.project.data?.team_revision}`;
    const selected = selection?.scope === scope ? selection.actors : {};
    const onIteration = new Set(members.map(member => member.profile_id));
    const available = roster.actors.filter(actor => !onIteration.has(actor.profile_id));
    const chosen = available.filter(actor => selected[actor.profile_id!] === actorRefKey(actor));
    // feedback-policy: mutation pending,inline
    const add = useMutation({
        mutationFn: () => addCapacityRows(iteration.id, chosen.map(actor => ({
            name: actor.display_name,
            position: t(actor.kind === 'agent' ? 'plan.quickCapacity.agentRole' : 'plan.quickCapacity.personRole'),
            profile_id: actor.profile_id,
            ...(actor.kind === 'agent' ? { agent_id: actor.id } : {}),
            availability_percent: 100,
            professionalism_coefficient: 1,
            operational_utilization: actor.kind === 'agent' ? 0 : 20,
        }))),
        onSuccess: () => { setOpen(false); setSelection(undefined); },
        onSettled: () => refreshCapacity(queryClient),
    });
    const close = () => { if (!add.isPending) setOpen(false); };
    return <>
        <DisabledControl reason={disabledReason}>
            {props => <Button {...props} variant={primary ? 'primary' : 'secondary'} onClick={() => { setOpen(true); setSelection(undefined); add.reset(); }}>{t('plan.quickCapacity.add')}</Button>}
        </DisabledControl>
        {open && <Modal open title={t('plan.quickCapacity.add')} onClose={close} closeLabel={t('actions.close')} closeDisabled={add.isPending}
            footer={<div className="flex justify-end gap-2">
                <Button variant="secondary" onClick={close} disabled={add.isPending}>{t('actions.cancel')}</Button>
                <Button onClick={() => add.mutate()} isLoading={add.isPending} disabled={add.isPending || !roster.ready || chosen.length === 0}>{t('capacity.addSelected')}</Button>
            </div>}>
            <p className="mb-4 text-sm text-content-secondary">{t('plan.quickCapacity.help')}</p>
            <StaffingRosterStatus roster={roster} />
            {roster.ready && available.length === 0 && roster.actors.length > 0 && <p>{t('plan.quickCapacity.noProfiles')}</p>}
            <fieldset disabled={add.isPending} className="m-0 min-w-0 space-y-1 border-0 p-0">
                <legend className="sr-only">{t('capacity.chooseMembers')}</legend>
                {available.map(actor => {
                    const agent = actor.kind === 'agent';
                    const key = actorRefKey(actor);
                    const profileId = actor.profile_id!;
                    const Icon = agent ? Bot : User;
                    return <label key={key} className="flex cursor-pointer items-center gap-3 rounded-md px-2 py-3 hover:bg-surface-muted">
                        <input type="checkbox" checked={selected[profileId] === key} onChange={event => setSelection({
                            scope, actors: { ...selected, [profileId]: event.target.checked ? key : '' },
                        })} />
                        <Icon aria-hidden="true" className="h-4 w-4 shrink-0 text-content-secondary" />
                        <span className="min-w-0 wrap-break-word">{t('operatingTeams.actorLabel', { name: actor.display_name, kind: t(`capacity.${actor.kind}`), id: actor.id })}</span>
                        <span className="ml-auto text-xs text-content-secondary">{t(agent ? 'capacity.agent' : 'capacity.person')}</span>
                    </label>;
                })}
            </fieldset>
            {add.isError && <p role="alert" className="mt-3 text-sm text-feedback-danger-foreground">{getApiErrorMessage(add.error, t('capacity.addFailed'))}</p>}
        </Modal>}
    </>;
};
