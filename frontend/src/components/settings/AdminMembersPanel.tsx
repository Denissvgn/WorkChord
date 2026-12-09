import { useContext, useId, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { UserCog } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useIdentity } from '../../features/identity/identityContext';
import { identityService } from '../../features/identity/identityService';
import type { WorkspacePrincipal, WorkspaceRole } from '../../features/identity/identityService';
import { getApiErrorMessage, normalizeApiError } from '../../utils/apiError';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { Modal } from '../common/Modal';
import { Select } from '../common/Select';
import { Textarea } from '../common/Textarea';
import { ToastContext } from '../feedback/toast';

type GrantableRole = 'owner' | 'operator' | 'member';
const ROLES: GrantableRole[] = ['operator', 'owner', 'member'];

/** The changes that mean something from this role: ending admin access only makes sense for an admin. */
const transitionsFrom = (role: WorkspacePrincipal['workspace_role']) => ROLES.filter(next => next !== (role ?? 'none') && (next !== 'member' || role === 'owner' || role === 'operator'));

interface Change { person: WorkspacePrincipal; role: GrantableRole }

/**
 * An owner grants and revokes admin access here. Each change is confirmed in a dialog that names the
 * person and what they will be able to do, and carries a reason for the audit log. Anyone else sees
 * who may do it. The change itself is a sensitive write, so the server may ask for a fresh
 * confirmation first; the dialog and its reason stay as they are while that happens.
 */
export const AdminMembersPanel = () => {
    const { t } = useTranslation();
    const identity = useIdentity()?.identity;
    const toast = useContext(ToastContext);
    const queryClient = useQueryClient();
    const ids = useId();
    const owner = identity?.principal?.kind === 'human' && identity.workspace_role === 'owner';
    // An owner reading through a read-only session sees the members but changes no one's access.
    const readOnly = useReadOnly();
    const operator = identity?.principal?.kind === 'human' && identity.workspace_role === 'operator';
    const [choices, setChoices] = useState<Record<number, GrantableRole | ''>>({});
    const [change, setChange] = useState<Change | null>(null);
    const [reason, setReason] = useState('');
    const [reasonError, setReasonError] = useState(false);
    const reasonRef = useRef<HTMLTextAreaElement>(null);
    // feedback-policy: query loading,error,retry,empty
    const people = useQuery({ queryKey: ['workspace-principals'], enabled: owner, retry: false,
        queryFn: ({ signal }) => identityService.principals(signal),
        select: rows => rows.filter(row => row.kind === 'human' && row.enabled && row.id !== identity?.principal?.id) });
    // feedback-policy: mutation pending,inline - the dialog stays open with its reason and shows the refusal in place.
    const apply = useMutation({
        mutationFn: ({ person, role }: Change) => identityService.setWorkspaceRole(person.id, role as WorkspaceRole, reason.trim()),
        onSuccess: (_result, { person }) => {
            toast?.success(t('adminView.members.done', { name: person.display_name }));
            setChoices(current => ({ ...current, [person.id]: '' }));
            setChange(null);
            void queryClient.invalidateQueries({ queryKey: ['workspace-principals'] });
        },
    });

    const refusal = (error: unknown) => {
        const code = normalizeApiError(error, '').code;
        return code === 'owner_required' || code === 'last_owner_required'
            ? t(`adminView.members.errors.${code}`) : getApiErrorMessage(error, t('adminView.members.failed'));
    };

    if (!owner && !operator) return null;
    if (!owner) {
        return <section className="card max-w-3xl space-y-2" aria-labelledby={`${ids}-title`}>
            <h3 id={`${ids}-title`} className="flex items-center gap-2 text-base font-semibold"><UserCog aria-hidden="true" className="h-4 w-4 shrink-0" />{t('adminView.members.title')}</h3>
            <p className="text-sm text-content-secondary">{t('adminView.members.ownerOnly')}</p>
        </section>;
    }

    const open = (person: WorkspacePrincipal, role: GrantableRole) => {
        apply.reset();
        setReason(t('adminView.members.defaultReason'));
        setReasonError(false);
        setChange({ person, role });
    };
    const confirm = (event: FormEvent) => {
        event.preventDefault();
        if (!change) return;
        if (reason.trim().length < 8) {
            setReasonError(true);
            return;
        }
        apply.mutate(change);
    };
    const confirmCopy = change && t(`adminView.members.confirm${change.role === 'owner' ? 'Owner' : change.role === 'operator' ? 'Operator' : 'Member'}`, { name: change.person.display_name });

    return <section className="card max-w-3xl space-y-3" aria-labelledby={`${ids}-title`}>
        <div>
            <h3 id={`${ids}-title`} className="flex items-center gap-2 text-base font-semibold"><UserCog aria-hidden="true" className="h-4 w-4 shrink-0" />{t('adminView.members.title')}</h3>
            <p className="mt-1 text-sm text-content-secondary">{t('adminView.members.description')}</p>
        </div>
        {people.isPending ? <p role="status" className="text-sm">{t('common.loading')}</p>
            : people.isError ? <div role="alert" className="banner warn space-y-3">
                <p>{t('adminView.members.loadFailed')}</p>
                <Button variant="secondary" onClick={() => void people.refetch()}>{t('taskEditor.retry')}</Button>
            </div>
                : people.data.length === 0 ? <p className="text-sm">{t('adminView.members.empty')}</p>
                    : <ul className="space-y-3">
                        {people.data.map(person => {
                            const choice = choices[person.id] ?? '';
                            return <li key={person.id} className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
                                <div className="min-w-0">
                                    <p className="font-medium wrap-break-word">{person.display_name}</p>
                                    <p className="text-sm text-content-secondary">{t('adminView.members.current', { role: t(`adminView.members.currentRoles.${person.workspace_role ?? 'none'}`) })}</p>
                                </div>
                                <div className="flex flex-col gap-2 sm:flex-row sm:items-end">
                                    <Select
                                        label={t('adminView.members.newAccess')}
                                        aria-label={`${t('adminView.members.newAccess')}: ${person.display_name}`}
                                        value={choice}
                                        disabled={readOnly.readOnly}
                                        onChange={event => setChoices(current => ({ ...current, [person.id]: event.target.value as GrantableRole | '' }))}
                                    >
                                        <option value="">{t('adminView.members.chooseAccess')}</option>
                                        {transitionsFrom(person.workspace_role).map(role => <option key={role} value={role}>{t(`adminView.members.roles.${role}`)}</option>)}
                                    </Select>
                                    <DisabledControl reason={readOnly.reason} disabled={!choice}>
                                        {props => <Button {...props} type="button" variant="secondary"
                                            aria-label={`${t('adminView.members.change')}: ${person.display_name}`}
                                            onClick={() => choice && open(person, choice)}>{t('adminView.members.change')}</Button>}
                                    </DisabledControl>
                                </div>
                            </li>;
                        })}
                    </ul>}
        <Modal
            open={change !== null}
            title={change ? t('adminView.members.confirmTitle', { name: change.person.display_name }) : ''}
            description={confirmCopy}
            onClose={() => { if (!apply.isPending) setChange(null); }}
            closeLabel={t('adminView.stepUp.close')}
            closeDisabled={apply.isPending}
            initialFocusRef={reasonRef}
            className="max-w-lg"
        >
            <form className="space-y-3" onSubmit={confirm}>
                <Textarea
                    ref={reasonRef}
                    label={t('adminView.members.reasonLabel')}
                    value={reason}
                    rows={2}
                    maxLength={2000}
                    error={reasonError ? t('adminView.members.reasonTooShort') : undefined}
                    disabled={apply.isPending}
                    onChange={event => { setReason(event.target.value); setReasonError(false); }}
                />
                {apply.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{refusal(apply.error)}</p>}
                <div className="flex flex-wrap gap-2">
                    <Button type="submit" isLoading={apply.isPending}>{t('adminView.members.confirmAction')}</Button>
                    <Button type="button" variant="outline" disabled={apply.isPending} onClick={() => setChange(null)}>{t('adminView.stepUp.cancel')}</Button>
                </div>
            </form>
        </Modal>
    </section>;
};
