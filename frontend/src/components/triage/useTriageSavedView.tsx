import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router-dom';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { savedViewDisplay } from '../../i18n/seedDisplay';
import { savedViewService } from '../../services/savedViewService';
import { sessionService } from '../../services/sessionService';
import type { SavedView } from '../../types/savedView';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { ownsSavedView } from '../../utils/savedViewState';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { DeleteViewDialog, SaveViewDialog } from '../tasks/SavedViewDialogs';
import { SavedViewPicker, type SavedViewMenu } from '../tasks/SavedViewsControl';
import {
    DEFAULT_TRIAGE_STATE, partialTriageViewNote, sameTriageFilters, savedViewFiltersFromTriage,
    triageFiltersFromSavedView, type TriageViewState,
} from './triageUtils';
import { readTriageViewDraft, removeTriageViewDraft, writeTriageViewDraft } from './triageViewDraft';
import {
    nameTriageView, readTriageViews, TRIAGE_VIEWS_KEY, triageViewReads, triageViewReadStart, type NamedTriageView,
} from './triageViewList';
import { TriageViewMeta, TriageViewNotices, type TriageViewStatus } from './TriageViewMessages';
import { useFocusAfterRender } from './useFocusAfterRender';
import { useViewAddress } from './useViewAddress';

const comparable = (name: string) => name.trim().normalize('NFC').toLowerCase();

/**
 * The filters of the Triage page and the saved views over them: the view named by the link, the
 * title menu, saving, updating and deleting a view, and what the page says about each.
 */
export const useTriageSavedView = () => {
    const { t } = useTranslation();
    const queryClient = useQueryClient();
    const [searchParams, setSearchParams] = useSearchParams();
    const raw = searchParams.get('view');
    const readOnly = useReadOnly();
    const identity = useIdentity()?.identity;
    const person = identity?.principal?.kind === 'human' ? identity.principal.id : null;
    const refusal = readOnly.reason ?? (person === null ? t('triageViews.needsPerson') : null);

    const [restored] = useState(() => {
        const draft = person === null ? null : readTriageViewDraft(person);
        return draft && draft.view === raw ? draft : null;
    });
    const [filters, setFilters] = useState<TriageViewState>(() => restored?.filters ?? DEFAULT_TRIAGE_STATE);
    const [naming, setNaming] = useState<NamedTriageView>(() => (
        restored && raw !== null ? { raw, after: triageViewReads(), phase: 'applied' } : nameTriageView(raw)
    ));
    // A view just saved here is shown as it is: its filters are the ones on screen.
    const [adopted, setAdopted] = useState<string | null>(null);
    // The record the save answered with, while no list read has brought it yet.
    const [held, setHeld] = useState<SavedView | null>(null);
    const [status, setStatus] = useState<TriageViewStatus | null>(null);
    const [signedOut, setSignedOut] = useState<{ name: string | null } | null>(
        () => (restored && !identity?.authenticated ? { name: restored.name } : null),
    );
    const [keptName, setKeptName] = useState(() => restored?.name ?? null);
    const [isDialogOpen, setIsDialogOpen] = useState(false);
    const [formName, setFormName] = useState('');
    const [formDescription, setFormDescription] = useState('');
    const [nameError, setNameError] = useState<string | null>(null);
    const [formError, setFormError] = useState<string | null>(null);
    const [saving, setSaving] = useState<'view' | 'changes' | null>(null);
    const [deleteTarget, setDeleteTarget] = useState<number | null>(null);
    const focusAfterRender = useFocusAfterRender();

    const triggerRef = useRef<HTMLButtonElement>(null);
    const nameRef = useRef<HTMLInputElement>(null);
    const inFlightRef = useRef<'checking' | 'sending' | null>(null);
    const dialogTokenRef = useRef<number | null>(null);
    const dialogCountRef = useRef(0);
    const mountedRef = useRef(true);
    const nameReturnedView = useCallback((view: string) => {
        setAdopted(null);
        setNaming(nameTriageView(view));
    }, []);
    const urlViewRef = useViewAddress(raw, nameReturnedView);
    const draftCheckedRef = useRef(false);

    // feedback-policy: query loading,error,retry,empty - a notice says while the named view is read, and a failed read with Retry; the menu always offers the default filters.
    const { data: list, isSuccess, isError, isLoading, error: listError, fetchStatus, dataUpdatedAt, refetch } = useQuery({
        queryKey: TRIAGE_VIEWS_KEY,
        queryFn: readTriageViews,
        structuralSharing: false,
    });
    // feedback-policy: query loading,error,retry,empty - the view menu shows the failure with retry; Save changes and Delete stay unavailable until it loads.
    const { data: session, error: sessionError, refetch: refetchSession } = useQuery({
        queryKey: ['session', 'whoami'],
        queryFn: sessionService.getWhoAmI,
    });

    if (raw !== naming.raw) {
        const own = raw !== null && raw === adopted;
        setNaming(own ? { raw, after: triageViewReads(), phase: 'applied' } : nameTriageView(raw));
        if (raw !== null && !own) setStatus(null);
        if (adopted !== null) setAdopted(null);
    } else if (naming.phase === 'pending' && isSuccess && dataUpdatedAt > 0 && triageViewReadStart(list) > naming.after) {
        const view = list.find(candidate => candidate.id === Number(naming.raw));
        if (view && view.view_type === 'triage' && view.is_valid) {
            setFilters(triageFiltersFromSavedView(view));
            setNaming({ ...naming, phase: 'applied' });
        } else {
            setNaming({ ...naming, phase: 'unavailable' });
        }
    }

    useEffect(() => {
        mountedRef.current = true;
        return () => { mountedRef.current = false; };
    }, []);

    useEffect(() => {
        if (naming.phase !== 'pending') return;
        // A read that started after the link named the view is under way: it decides.
        if (queryClient.getQueryState(TRIAGE_VIEWS_KEY)?.fetchStatus === 'fetching' && triageViewReads() > naming.after) return;
        void queryClient.cancelQueries({ queryKey: TRIAGE_VIEWS_KEY, exact: true }).then(() => refetch());
    }, [naming, queryClient, refetch]);

    // A kept draft goes once it is shown to a signed-in person, or when the link now names another view.
    useEffect(() => {
        if (draftCheckedRef.current || person === null) return;
        draftCheckedRef.current = true;
        const draft = readTriageViewDraft(person);
        if (draft && (draft.view !== raw || identity?.authenticated)) removeTriageViewDraft(person);
    }, [identity?.authenticated, person, raw]);
    useEffect(() => {
        if (signedOut && person !== null) writeTriageViewDraft(person, { view: raw, name: signedOut.name, filters });
    }, [filters, person, raw, signedOut]);

    const writeViewParam = useCallback((value: string | null) => {
        // From this update on the page acts on what it asked for, not on the view the address still names.
        setNaming(current => ({ ...current, phase: 'none' }));
        setAdopted(null);
        urlViewRef.current = value;
        setSearchParams(current => {
            const next = new URLSearchParams(current);
            if (value === null) next.delete('view');
            else next.set('view', value);
            return next;
        }, { replace: true });
    }, [setSearchParams, urlViewRef]);

    // A view just saved shows before the address names it.
    const viewId = adopted !== null ? Number(adopted) : naming.phase === 'applied' ? Number(naming.raw) : null;
    const listed = viewId === null ? undefined : list?.find(view => view.id === viewId);
    const record = listed ?? (held && held.id === viewId ? held : undefined);
    const selectedView = record && record.is_valid && record.view_type === 'triage' ? record : null;
    // Deleted or broken since it was applied.
    const gone = viewId !== null && selectedView === null && (record !== undefined || list !== undefined);
    const unavailable = naming.phase === 'unavailable' || gone;
    const pending = naming.phase === 'pending';
    const baseline = selectedView ? triageFiltersFromSavedView(selectedView) : DEFAULT_TRIAGE_STATE;
    const modified = !sameTriageFilters(filters, baseline);
    const canMutate = Boolean(selectedView && selectedView.scope !== 'system' && ownsSavedView(selectedView, session));
    const views = held && !(list ?? []).some(view => view.id === held.id) ? [...(list ?? []), held] : list ?? [];

    const partial = selectedView ? partialTriageViewNote(selectedView) : null;

    /** A filter the person sets: it wins over a view asked for or still being read, and marks an applied one as changed. */
    const changeFilters = (change: Partial<TriageViewState>) => {
        setFilters(current => ({ ...current, ...change }));
        setStatus(null);
        const asked = urlViewRef.current;
        const stays = asked === adopted || (asked === raw && naming.phase === 'applied' && !gone);
        if (asked !== null && !stays) writeViewParam(null);
    };
    const showDefaults = () => {
        setFilters(DEFAULT_TRIAGE_STATE);
        setStatus(null);
        if (urlViewRef.current !== null) writeViewParam(null);
    };
    const chooseView = (id: number | null) => {
        if (id === null) {
            showDefaults();
            return;
        }
        setStatus(null);
        if (String(id) !== raw) {
            writeViewParam(String(id));
            return;
        }
        // The view of the address is named anew; another one asked for meanwhile is taken back.
        if (urlViewRef.current !== raw) writeViewParam(raw);
        setAdopted(null);
        setNaming(nameTriageView(raw));
    };

    /** Puts a saved or removed record into the list without letting an older read answer over it. */
    const keep = async (id: number, saved: SavedView | null) => {
        await queryClient.cancelQueries({ queryKey: TRIAGE_VIEWS_KEY, exact: true });
        const cached = queryClient.getQueryData<SavedView[]>(TRIAGE_VIEWS_KEY);
        if (cached) {
            queryClient.setQueryData(TRIAGE_VIEWS_KEY, [...cached.filter(view => view.id !== id), ...(saved ? [saved] : [])]);
        }
        setHeld(current => (saved && !cached ? saved : current?.id === id ? null : current));
        void queryClient.invalidateQueries({ queryKey: ['saved-views'] }).then(() => {
            if (queryClient.getQueryState(TRIAGE_VIEWS_KEY)?.status === 'success') setHeld(null);
        });
    };

    const startSaving = (kind: 'view' | 'changes') => {
        setSaving(kind);
        setStatus(null);
    };
    const finishSaving = () => {
        inFlightRef.current = null;
        setSaving(null);
    };
    const forgetDraft = () => {
        setSignedOut(null);
        setKeptName(null);
        if (person !== null) removeTriageViewDraft(person);
    };

    const openSaveAs = () => {
        if (refusal) return;
        dialogCountRef.current += 1;
        dialogTokenRef.current = dialogCountRef.current;
        setFormName(keptName ?? '');
        setFormDescription('');
        setNameError(null);
        setFormError(null);
        setIsDialogOpen(true);
    };
    const closeDialog = () => {
        dialogTokenRef.current = null;
        // Nothing has been sent yet: closing ends the save.
        if (inFlightRef.current === 'checking') finishSaving();
        setIsDialogOpen(false);
    };

    // feedback-policy: mutation pending,inline - the save dialog shows progress and keeps its fields with the error; a closed dialog leaves the failure on the page.
    const createMutation = useMutation({ mutationFn: savedViewService.create });
    // feedback-policy: mutation pending,inline - Save changes shows progress; a failure is announced on the page.
    const updateMutation = useMutation({
        mutationFn: ({ id, data }: { id: number; data: Parameters<typeof savedViewService.update>[1] }) =>
            savedViewService.update(id, data),
    });
    // feedback-policy: mutation pending,inline - the confirmation stays open while deleting and shows a failure.
    const deleteMutation = useMutation({ mutationFn: savedViewService.delete });

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (inFlightRef.current || refusal) return;
        const name = formName.trim();
        if (!name) {
            setNameError(t('surfaces.savedViews.nameIsRequired'));
            focusAfterRender(nameRef.current);
            return;
        }
        const token = dialogTokenRef.current;
        const submitFilters = filters;
        // A view asked for or still being read is given up: it must not replace what is being saved.
        const asked = urlViewRef.current;
        const unsettled = asked !== null && asked !== adopted && (asked !== raw || pending);
        const submitView = unsettled ? null : asked;
        if (unsettled) writeViewParam(null);
        inFlightRef.current = 'checking';
        startSaving('view');
        setNameError(null);
        setFormError(null);
        const dialogIsOpen = () => dialogTokenRef.current === token;

        const fail = (error: unknown, sent: boolean) => {
            const code = getApiErrorStatus(error);
            let message = t('triageViews.saveFailed');
            if (code === 401) {
                setSignedOut({ name });
                message = t('triageViews.signedOut');
            } else if (sent && (code === undefined || code >= 500)) {
                message = t('triageViews.saveUnknown');
                void queryClient.invalidateQueries({ queryKey: ['saved-views'] });
            }
            if (dialogIsOpen()) {
                setFormError(message);
                focusAfterRender(nameRef.current);
            } else {
                setStatus({ message, isError: true });
            }
        };

        let current: SavedView[];
        try {
            current = await savedViewService.getAll({ view_type: 'triage' });
        } catch (error) {
            if (!dialogIsOpen() || !mountedRef.current) return;
            finishSaving();
            fail(error, false);
            return;
        }
        if (!dialogIsOpen() || !mountedRef.current) return;
        const taken = current.find(view => [view.name, savedViewDisplay(view).name].some(other => comparable(other) === comparable(name)));
        if (taken) {
            finishSaving();
            setNameError(t('triageViews.duplicateName', { name: savedViewDisplay(taken).name }));
            focusAfterRender(nameRef.current);
            return;
        }

        inFlightRef.current = 'sending';
        let created: SavedView;
        try {
            created = await createMutation.mutateAsync({
                name,
                description: formDescription.trim() || null,
                view_type: 'triage',
                scope: 'personal',
                filters_json: savedViewFiltersFromTriage(submitFilters),
                sort_json: {},
                columns_json: {},
            });
        } catch (error) {
            finishSaving();
            if (mountedRef.current) fail(error, true);
            return;
        }
        finishSaving();
        await keep(created.id, created);
        // Another page, or another view since the save: the new view is only listed.
        if (!mountedRef.current || urlViewRef.current !== submitView) return;
        forgetDraft();
        writeViewParam(String(created.id));
        setAdopted(String(created.id));
        setStatus({ message: t('surfaces.savedViews.savedViewCreated'), isError: false });
        if (dialogIsOpen()) {
            dialogTokenRef.current = null;
            setIsDialogOpen(false);
            focusAfterRender(triggerRef.current);
        }
    };

    const saveChanges = async () => {
        if (!selectedView || !canMutate || refusal || inFlightRef.current) return;
        const { id } = selectedView;
        const control = document.activeElement instanceof HTMLElement ? document.activeElement : null;
        const submitView = urlViewRef.current;
        inFlightRef.current = 'sending';
        startSaving('changes');
        let updated: SavedView;
        try {
            updated = await updateMutation.mutateAsync({
                id,
                data: { filters_json: savedViewFiltersFromTriage(filters), sort_json: {}, columns_json: {} },
            });
        } catch (error) {
            finishSaving();
            if (!mountedRef.current) return;
            const code = getApiErrorStatus(error);
            let message = t('triageViews.saveFailed');
            if (code === 404) {
                message = t('triageViews.viewGone');
                if (urlViewRef.current === submitView) writeViewParam(null);
                await keep(id, null);
            } else if (code === 401) {
                setSignedOut({ name: null });
                message = t('triageViews.signedOut');
            } else if (code === undefined || code >= 500) {
                message = t('triageViews.changeUnknown');
                void queryClient.invalidateQueries({ queryKey: ['saved-views'] });
            }
            setStatus({ message, isError: true });
            focusAfterRender(control?.isConnected ? control : triggerRef.current);
            return;
        }
        finishSaving();
        await keep(id, updated);
        if (!mountedRef.current || urlViewRef.current !== submitView) return;
        forgetDraft();
        setStatus({ message: t('surfaces.savedViews.savedViewUpdated'), isError: false });
        // The header button goes away with the change it saved.
        if (document.activeElement === document.body || document.activeElement === control) focusAfterRender(triggerRef.current);
    };

    const requestDelete = () => {
        if (!selectedView || !canMutate || refusal) return;
        deleteMutation.reset();
        setDeleteTarget(selectedView.id);
    };
    const closeDelete = () => {
        if (deleteMutation.isPending) return;
        deleteMutation.reset();
        setDeleteTarget(null);
    };
    const confirmDelete = async () => {
        const id = deleteTarget;
        if (id === null || deleteMutation.isPending) return;
        try {
            await deleteMutation.mutateAsync(id);
        } catch (error) {
            // Already gone is the same as deleted.
            if (getApiErrorStatus(error) !== 404) return;
        }
        if (mountedRef.current && urlViewRef.current === String(id)) writeViewParam(null);
        if (mountedRef.current) setDeleteTarget(null);
        await keep(id, null);
        if (mountedRef.current) setStatus({ message: t('surfaces.savedViews.savedViewDeleted'), isError: false });
    };

    const menu: SavedViewMenu = {
        savedViews: views,
        selectedView,
        modified,
        canMutateSelected: canMutate,
        isLoading,
        loadError: sessionError ?? listError,
        retryLoad: () => { void refetchSession(); void refetch(); },
        isSaving: saving !== null,
        isDeleting: deleteMutation.isPending,
        chooseView,
        openSaveAs,
        saveChanges,
        requestDelete,
        resetView: () => {
            if (!selectedView) return;
            setFilters(triageFiltersFromSavedView(selectedView));
            setStatus(null);
        },
    };

    const title = (
        <SavedViewPicker
            manager={menu}
            label={selectedView ? savedViewDisplay(selectedView).name : t('surfaces.triagePage.triageIntake')}
            allViewsLabel={t('triageViews.defaultFilters')}
            readOnlyReason={refusal}
            triggerRef={triggerRef}
        />
    );

    const action = modified && !pending ? (
        <DisabledControl reason={refusal}>
            {props => (
                <Button
                    {...props}
                    variant="secondary"
                    onClick={canMutate ? () => void saveChanges() : openSaveAs}
                    isLoading={canMutate && saving === 'changes'}
                >
                    {t(canMutate ? 'teamwork.saveChanges' : 'teamwork.saveAs')}
                </Button>
            )}
        </DisabledControl>
    ) : undefined;

    const help = selectedView ? t('triageViews.unsavedChanges') : refusal ? null : t('triageViews.unsavedFilters');
    const showModified = modified && !pending && !unavailable;
    const meta = showModified || status
        ? <TriageViewMeta modified={showModified} help={help} status={status} />
        : undefined;

    // While a new read is under way, an earlier failure is not shown.
    const failed = isError && fetchStatus !== 'fetching';
    const notices = (
        <TriageViewNotices
            loading={pending && !failed}
            unavailable={unavailable}
            failed={failed && (!list || pending)}
            partial={partial}
            onRetry={() => void refetch()}
        />
    );

    const dialogs = (
        <>
            <SaveViewDialog
                open={isDialogOpen}
                title={t('surfaces.savedViews.saveCurrentView')}
                submitLabel={t('surfaces.savedViews.save')}
                pending={saving !== null}
                name={formName}
                onNameChange={value => { setFormName(value); setNameError(null); }}
                description={formDescription}
                onDescriptionChange={setFormDescription}
                nameError={nameError}
                error={formError}
                errorRole="alert"
                notes={[t('triageViews.stores'), t('triageViews.ownAccount'), ...(partial ? [partial] : [])]}
                nameRef={nameRef}
                onSubmit={event => void submit(event)}
                onClose={closeDialog}
            />
            <DeleteViewDialog
                open={deleteTarget !== null}
                pending={deleteMutation.isPending}
                error={deleteMutation.isError && getApiErrorStatus(deleteMutation.error) !== 404
                    ? getApiErrorMessage(deleteMutation.error, t('surfaces.savedViews.failedToDeleteView'))
                    : null}
                onConfirm={() => void confirmDelete()}
                onCancel={closeDelete}
            />
        </>
    );

    return { filters, changeFilters, showDefaults, title, action, meta, notices, dialogs };
};
