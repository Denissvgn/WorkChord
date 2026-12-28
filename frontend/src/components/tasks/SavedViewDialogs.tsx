import type { FormEvent, ReactNode, RefObject } from 'react';
import i18n from '../../i18n/i18n';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { ConfirmDialog } from '../common/ConfirmDialog';
import { Textarea } from '../common/Textarea';
import { Select } from '../common/Select';
import type { SavedViewScope } from '../../types/savedView';

const t = i18n.t.bind(i18n);

export type EditableScope = Exclude<SavedViewScope, 'system'>;

/** The form that saves or copies a view. A page without a scope choice leaves `scope` out and always saves a personal view. */
export const SaveViewDialog = ({
    open, title, submitLabel, pending, name, onNameChange, description, onDescriptionChange, scope, onScopeChange,
    nameError, error, errorRole, notes, nameRef, onSubmit, onClose,
}: {
    open: boolean;
    title: string;
    submitLabel: string;
    pending: boolean;
    name: string;
    onNameChange: (name: string) => void;
    description: string;
    onDescriptionChange: (description: string) => void;
    scope?: EditableScope;
    onScopeChange?: (scope: EditableScope) => void;
    /** A problem with the name itself; the name field shows it and is marked invalid. */
    nameError?: string | null;
    error?: ReactNode;
    errorRole?: 'alert';
    /** Sentences that say what saving will do, read before the person saves. */
    notes?: string[];
    nameRef: RefObject<HTMLInputElement | null>;
    onSubmit: (event: FormEvent<HTMLFormElement>) => void;
    onClose: () => void;
}) => (
    <Modal
        open={open}
        title={title}
        closeLabel={t('actions.close')}
        onClose={onClose}
        initialFocusRef={nameRef}
        className="max-w-md"
    >
        {open && (
            <form onSubmit={onSubmit} className="space-y-4">
                <div className="space-y-3">
                    <Input
                        ref={nameRef}
                        label={t('surfaces.savedViews.name')}
                        value={name}
                        onChange={event => onNameChange(event.target.value)}
                        maxLength={255}
                        error={nameError ?? undefined}
                    />
                    <Textarea label={t('surfaces.savedViews.description')} value={description} onChange={event => onDescriptionChange(event.target.value)} className="min-h-20" />
                    {scope && onScopeChange && (
                        <Select label={t('surfaces.savedViews.scope')} value={scope} onChange={event => onScopeChange(event.target.value as EditableScope)}><option value="personal">{t('surfaces.savedViews.personal')}</option><option value="shared">{t('surfaces.savedViews.shared')}</option></Select>
                    )}
                    {notes?.map(note => <p key={note} className="text-sm text-content-secondary">{note}</p>)}
                    {error && (
                        <p role={errorRole} className="rounded-md bg-feedback-danger-muted px-3 py-2 text-sm text-feedback-danger-foreground">{error}</p>
                    )}
                </div>

                <div className="mt-5 flex justify-end gap-2">
                    <Button type="button" variant="ghost" onClick={onClose}>
                        {t('surfaces.savedViews.cancel')}
                    </Button>
                    <Button type="submit" isLoading={pending}>
                        {submitLabel}
                    </Button>
                </div>
            </form>
        )}
    </Modal>
);

/** Asks before a saved view is deleted; a failure stays inside the confirmation, where the person is looking. */
export const DeleteViewDialog = ({ open, pending, error, onConfirm, onCancel }: {
    open: boolean;
    pending: boolean;
    error: string | null;
    onConfirm: () => void;
    onCancel: () => void;
}) => (
    <ConfirmDialog
        open={open}
        title={t('surfaces.savedViews.delete')}
        description={(
            <>
                {t('surfaces.savedViews.deleteSelectedSavedView')}
                {error && (
                    <span role="alert" className="mt-2 block text-feedback-danger-foreground">{error}</span>
                )}
            </>
        )}
        confirmLabel={t('surfaces.savedViews.delete')}
        cancelLabel={t('surfaces.savedViews.cancel')}
        closeLabel={t('actions.close')}
        pending={pending}
        onConfirm={onConfirm}
        onCancel={onCancel}
    />
);
