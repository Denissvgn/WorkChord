import { savedViewFilters, savedViewModified } from '../../utils/savedViewState';
import { savedViewDisplay } from '../../i18n/seedDisplay';
import i18n from '../../i18n/i18n';
import { useMemo, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { DeleteViewDialog, SaveViewDialog, type EditableScope } from './SavedViewDialogs';
import { savedViewService } from '../../services/savedViewService';
import { sessionService } from '../../services/sessionService';
import { getApiErrorMessage } from '../../utils/apiError';
import { ownsSavedView } from '../../utils/savedViewState';
import type { SavedView } from '../../types/savedView';
import type { TaskFilters } from './TaskFiltersBar';
import type { SortKey } from './TaskList';

const t = i18n.t.bind(i18n);

type FormMode = 'create' | 'duplicate';

interface SavedViewManagerOptions {
    filters: TaskFilters;
    sortKey: SortKey;
    /** Conditions applied for the person, such as a hand-over from Plan; they do not count as a change. */
    systemFilters?: Partial<TaskFilters>;
    selectedViewId: number | null;
    onSelectedViewIdChange: (viewId: number | null) => void;
    onApplyView: (view: SavedView) => void;
}

/**
 * The saved views of the Tasks page and what can be done with the one shown: choose, save as,
 * save changes, duplicate, delete and reset. Render `dialogs` once on the page.
 */
export const useSavedViewManager = ({
    filters,
    sortKey,
    systemFilters,
    selectedViewId,
    onSelectedViewIdChange,
    onApplyView,
}: SavedViewManagerOptions) => {
    const queryClient = useQueryClient();
    const [formMode, setFormMode] = useState<FormMode | null>(null);
    const [formName, setFormName] = useState('');
    const [formDescription, setFormDescription] = useState('');
    const [formScope, setFormScope] = useState<EditableScope>('personal');
    const [formError, setFormError] = useState<string | null>(null);
    // A failure stays visible next to the Modified view notice; a success note gives way to it.
    const [status, setStatus] = useState<{ message: string; isError: boolean } | null>(null);
    const [isDeleteOpen, setIsDeleteOpen] = useState(false);
    const formNameRef = useRef<HTMLInputElement>(null);

    // feedback-policy: query loading,error,retry,empty - the view menu shows the failure and its retry; actions stay unavailable until it loads.
    const { data: session, error: sessionError, refetch: refetchSession } = useQuery({
        queryKey: ['session', 'whoami'],
        queryFn: sessionService.getWhoAmI,
    });

    // feedback-policy: query loading,error,retry,empty - the view menu says while views load, shows a failure with retry, and always offers All tasks.
    const { data: savedViews = [], isLoading, error: viewsError, refetch: refetchViews } = useQuery({
        queryKey: ['saved-views', 'tasks'],
        queryFn: () => savedViewService.getAll({ view_type: 'tasks' }),
    });

    const selectedView = useMemo(
        () => savedViews.find(view => view.id === selectedViewId) ?? null,
        [savedViews, selectedViewId],
    );

    const modified = savedViewModified(selectedView, filters, sortKey, systemFilters);

    const canMutateSelected = Boolean(
        selectedView &&
        selectedView.is_valid &&
        selectedView.scope !== 'system' &&
        ownsSavedView(selectedView, session),
    );

    const currentViewPayload = {
        filters_json: savedViewFilters(filters),
        sort_json: { sortKey },
        columns_json: {},
    };

    // feedback-policy: mutation pending,inline - the save dialog shows progress and keeps its fields with the error.
    const createMutation = useMutation({
        mutationFn: savedViewService.create,
    });

    // feedback-policy: mutation pending,inline - Save changes shows progress; a failure is announced next to the view name.
    const updateMutation = useMutation({
        mutationFn: ({ id, data }: { id: number; data: Parameters<typeof savedViewService.update>[1] }) =>
            savedViewService.update(id, data),
    });

    // feedback-policy: mutation pending,inline - the confirmation stays open while deleting and shows a failure.
    const deleteMutation = useMutation({
        mutationFn: savedViewService.delete,
    });

    // feedback-policy: mutation pending,inline - the duplicate dialog shows progress and keeps its fields with the error.
    const duplicateMutation = useMutation({
        mutationFn: ({ id, data }: { id: number; data: Parameters<typeof savedViewService.duplicate>[1] }) =>
            savedViewService.duplicate(id, data),
    });

    const invalidateSavedViews = async () => {
        await queryClient.invalidateQueries({ queryKey: ['saved-views', 'tasks'] });
    };

    const resetForm = () => {
        setFormMode(null);
        setFormName('');
        setFormDescription('');
        setFormScope('personal');
        setFormError(null);
    };

    const openSaveAs = () => {
        setFormMode('create');
        setFormName('');
        setFormDescription('');
        setFormScope('personal');
        setFormError(null);
    };

    const openDuplicate = () => {
        if (!selectedView) return;
        setFormMode('duplicate');
        setFormName(`Copy of ${selectedView.name}`.slice(0, 255));
        setFormDescription(savedViewDisplay(selectedView).description ?? '');
        setFormScope('personal');
        setFormError(null);
    };

    const chooseView = (viewId: number | null) => {
        if (viewId === null) {
            onSelectedViewIdChange(null);
            setStatus(null);
            return;
        }
        const view = savedViews.find(candidate => candidate.id === viewId);
        if (!view || !view.is_valid) return;
        onApplyView(view);
        setStatus(null);
    };

    const handleSubmitForm = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const name = formName.trim();
        if (!name) {
            setFormError(t('surfaces.savedViews.nameIsRequired'));
            return;
        }

        try {
            const savedView = formMode === 'create'
                ? await createMutation.mutateAsync({
                    name,
                    description: formDescription.trim() || null,
                    view_type: 'tasks',
                    scope: formScope,
                    ...currentViewPayload,
                })
                : selectedView
                    ? await duplicateMutation.mutateAsync({
                        id: selectedView.id,
                        data: {
                            name,
                            description: formDescription.trim() || null,
                            scope: formScope,
                        },
                    })
                    : null;

            if (savedView) {
                await invalidateSavedViews();
                onSelectedViewIdChange(savedView.id);
                setStatus({
                message: formMode === 'create'
                    ? t('surfaces.savedViews.savedViewCreated')
                    : t('surfaces.savedViews.savedViewDuplicated'),
                isError: false,
            });
            }
            resetForm();
        } catch (error) {
            setFormError(getApiErrorMessage(error, t('surfaces.savedViews.failedToSaveView')));
        }
    };

    const saveChanges = async () => {
        if (!selectedView || !canMutateSelected) return;
        try {
            await updateMutation.mutateAsync({
                id: selectedView.id,
                data: currentViewPayload,
            });
            await invalidateSavedViews();
            // The view is not selected again: the address may name another choice made while it was saving.
            setStatus({
                message: t('surfaces.savedViews.savedViewUpdated'),
                isError: false,
            });
        } catch (error) {
            setStatus({ message: getApiErrorMessage(error, t('surfaces.savedViews.failedToUpdateView')), isError: true });
        }
    };

    const requestDelete = () => {
        if (!selectedView || !canMutateSelected) return;
        deleteMutation.reset();
        setIsDeleteOpen(true);
    };

    const closeDelete = () => {
        if (deleteMutation.isPending) return;
        deleteMutation.reset();
        setIsDeleteOpen(false);
    };

    // A failed delete keeps the confirmation open and says why inside it, where the person is looking.
    const confirmDelete = async () => {
        if (!selectedView || deleteMutation.isPending) return;
        try {
            await deleteMutation.mutateAsync(selectedView.id);
        } catch {
            return;
        }
        setIsDeleteOpen(false);
        // Before the views are read again: a choice made meanwhile must not be cleared with the deleted view.
        onSelectedViewIdChange(null);
        await invalidateSavedViews();
        setStatus({ message: t('surfaces.savedViews.savedViewDeleted'), isError: false });
    };

    const resetView = () => {
        if (selectedView) onApplyView(selectedView);
    };

    const dialogs = (
        <>
            <SaveViewDialog
                open={formMode !== null}
                title={t(formMode === 'create' ? 'surfaces.savedViews.saveCurrentView' : 'surfaces.savedViews.duplicateView')}
                submitLabel={t(formMode === 'create' ? 'surfaces.savedViews.save' : 'surfaces.savedViews.duplicate')}
                pending={createMutation.isPending || duplicateMutation.isPending}
                name={formName}
                onNameChange={setFormName}
                description={formDescription}
                onDescriptionChange={setFormDescription}
                scope={formScope}
                onScopeChange={setFormScope}
                error={formError}
                nameRef={formNameRef}
                onSubmit={handleSubmitForm}
                onClose={resetForm}
            />
            <DeleteViewDialog
                open={isDeleteOpen}
                pending={deleteMutation.isPending}
                error={deleteMutation.isError ? getApiErrorMessage(deleteMutation.error, t('surfaces.savedViews.failedToDeleteView')) : null}
                onConfirm={() => void confirmDelete()}
                onCancel={closeDelete}
            />
        </>
    );

    return {
        savedViews,
        isLoading,
        loadError: sessionError ?? viewsError,
        retryLoad: () => { void refetchSession(); void refetchViews(); },
        selectedView,
        modified,
        canMutateSelected,
        isSaving: updateMutation.isPending,
        isDeleting: deleteMutation.isPending,
        statusMessage: status?.message ?? null,
        statusIsError: status?.isError ?? false,
        chooseView,
        openSaveAs,
        saveChanges,
        openDuplicate,
        requestDelete,
        resetView,
        dialogs,
    };
};

export type SavedViewManager = ReturnType<typeof useSavedViewManager>;
