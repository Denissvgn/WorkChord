import { useId, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../../components/common/Button';
import { DisabledControl } from '../../components/common/DisabledControl';
import { DisabledReason } from '../../components/common/DisabledReason';
import { Select } from '../../components/common/Select';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import { identityService } from './identityService';
import type { WorkProfile } from './identityService';
import { useReadOnly } from './useReadOnly';

/**
 * Lets a trusted-local session say which person it works as. The choice is
 * stored on the server session and is never a verified identity.
 */
export const LocalProfilePicker = ({ current, onChosen }: { current: WorkProfile | null; onChosen: () => void }) => {
    const { t } = useTranslation();
    const ids = useId();
    // A read-only session may not choose, add or stop a profile: the choice is stored on the server session.
    const readOnly = useReadOnly();
    const [profileId, setProfileId] = useState(current ? String(current.id) : '');
    const [name, setName] = useState('');
    // A profile created by "Add me" whose choice then failed: a retry chooses it instead of creating another.
    const createdProfile = useRef<number | null>(null);
    // feedback-policy: query loading,error,retry,empty
    const profiles = useQuery({ queryKey: ['teamMemberProfiles'], queryFn: teamService.getProfiles });
    // feedback-policy: mutation pending,inline
    const choose = useMutation({ mutationFn: (id: number | null) => identityService.chooseLocalProfile(id), onSuccess: onChosen });
    // feedback-policy: mutation pending,inline
    const addMe = useMutation({
        mutationFn: async (displayName: string) => {
            createdProfile.current ??= (await teamService.createProfile({ display_name: displayName, profile_kind: 'human', automation_enabled: true, assignment_modes: [] })).id;
            const chosen = await identityService.chooseLocalProfile(createdProfile.current);
            createdProfile.current = null;
            return chosen;
        },
        onSuccess: onChosen,
    });
    const people = (profiles.data ?? []).filter(profile => profile.profile_kind === 'human');
    const pending = choose.isPending || addMe.isPending;
    const failure = choose.error ?? addMe.error;
    const submitChoice = (event: FormEvent) => { event.preventDefault(); if (profileId) choose.mutate(Number(profileId)); };
    const submitName = (event: FormEvent) => { event.preventDefault(); if (name.trim()) addMe.mutate(name.trim()); };

    return <div className="space-y-3 text-sm">
        <p className="text-content-secondary">{t('identity.localProfileHelp')}</p>
        <DisabledReason reason={readOnly.reason} />
        {profiles.isLoading && <p role="status">{t('common.loading')}</p>}
        {profiles.isError && <p role="alert" className="text-feedback-danger-foreground">{t('identity.profilesFailed')}{' '}
            <Button variant="plain" type="button" className="underline" onClick={() => { void profiles.refetch(); }}>{t('taskEditor.retry')}</Button></p>}
        {profiles.isSuccess && people.length === 0 && <p>{t('identity.noPeople')}</p>}
        {people.length > 0 && <form className="space-y-2" onSubmit={submitChoice}>
            <label className="block font-medium" htmlFor={`${ids}-person`}>{t('identity.personProfile')}</label>
            <Select plain id={`${ids}-person`} className="min-h-11 w-full rounded-md border border-border bg-surface-card px-2" value={profileId}
                disabled={readOnly.readOnly} onChange={event => setProfileId(event.target.value)}>
                <option value="">{t('identity.choosePerson')}</option>
                {people.map(profile => <option key={profile.id} value={profile.id}>{profile.display_name}</option>)}
            </Select>
            <DisabledControl reason={readOnly.reason} disabled={!profileId || pending || Number(profileId) === current?.id}>
                {props => <Button {...props} type="submit" size="sm">{t('identity.useProfile')}</Button>}
            </DisabledControl>
        </form>}
        <form className="space-y-2" onSubmit={submitName}>
            <label className="block font-medium" htmlFor={`${ids}-name`}>{t('identity.yourName')}</label>
            <input id={`${ids}-name`} className="min-h-11 w-full rounded-md border border-border bg-surface-card px-2" value={name} maxLength={255}
                autoComplete="name" aria-describedby={`${ids}-name-help`} disabled={readOnly.readOnly} onChange={event => { setName(event.target.value); createdProfile.current = null; }} />
            <p id={`${ids}-name-help`} className="text-xs text-content-secondary">{t('identity.addMeHelp')}</p>
            <DisabledControl reason={readOnly.reason} disabled={!name.trim() || pending}>
                {props => <Button {...props} type="submit" size="sm" variant="secondary">{t('identity.addMe')}</Button>}
            </DisabledControl>
        </form>
        {current && <DisabledControl reason={readOnly.reason} disabled={pending}>
            {props => <Button {...props} size="sm" variant="ghost" onClick={() => choose.mutate(null)}>
                {t('identity.stopWorkingAs', { name: current.display_name })}</Button>}
        </DisabledControl>}
        {failure && <p role="alert" className="text-feedback-danger-foreground">{getApiErrorMessage(failure, t('identity.localProfileFailed'))}</p>}
    </div>;
};
