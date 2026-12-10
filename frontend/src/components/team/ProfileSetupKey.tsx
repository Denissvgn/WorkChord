import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { teamService } from '../../services/teamService';
import { getApiErrorMessage } from '../../utils/apiError';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import type { TeamMemberProfile } from '../../types/team';

export function ProfileSetupKey({ profile }: { profile: TeamMemberProfile }) {
    const { t } = useTranslation();
    const [key, setKey] = useState('');
    const client = useQueryClient();
    // feedback-policy: mutation pending,inline - preserve the input on conflicts and refresh both profile views.
    const save = useMutation({
        mutationFn: () => teamService.bindProfileKey(profile.id, key),
        onSettled: async () => {
            await Promise.all(['team-member-profiles', 'teamMemberProfiles'].map(root => client.invalidateQueries({ queryKey: [root] })));
        },
    });
    return <form className="max-w-md space-y-3" onSubmit={event => {
        event.preventDefault();
        if (!save.isPending) save.mutate();
    }}>
        <p>{t('teamPage.bindKeyHelp', { name: profile.display_name })}</p>
        <Input label={t('teamProfiles.seedKey')} value={key} onChange={event => setKey(event.target.value)} required
            maxLength={100} disabled={save.isPending} />
        {save.isError && <p role="alert">{getApiErrorMessage(save.error, t('teamPage.recordUnavailable'))}</p>}
        <Button type="submit" disabled={save.isPending || !/^[a-z0-9](?:[a-z0-9._-]{0,98}[a-z0-9])?$/.test(key)}>{t('teamPage.bindKey')}</Button>
    </form>;
}
