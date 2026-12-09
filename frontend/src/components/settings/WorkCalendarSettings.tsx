import { useEffect, useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { eachDayOfInterval, format, parseISO } from 'date-fns';
import type { Locale } from 'date-fns';
import {
    CalendarDays,
    CalendarRange,
    Download,
    Grid,
    List,
    Plus,
    Save,
    Trash2,
    Upload,
    X,
} from 'lucide-react';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { DisabledReason } from '../common/DisabledReason';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { buttonClassName } from '../common/buttonStyles';
import { Input } from '../common/Input';
import { Modal } from '../common/Modal';
import { useConfirmDialog } from '../common/useConfirmDialog';
import { UnsavedLeaveGuard } from '../common/UnsavedLeaveGuard';
import { QueryErrorState } from '../feedback/QueryState';
import { CalendarPeriodNavigator, InteractiveCalendar } from '../calendar/InteractiveCalendar';
import { OverflowMenu } from '../ui';
import type { ComponentProps } from 'react';
import { PlanningWorkbenchFrame as OriginalFrame } from '../planning/PlanningWorkbenchFrame';
import { calendarService } from '../../services/calendarService';
import { dateFnsLocale } from '../../i18n/dateLocale';
import type { Calendar as WorkCalendar, CalendarCreate, CalendarUpdate } from '../../types/calendar';
import { usePlanningObservation } from '../../features/usePlanningObservation';
import { getApiErrorMessage } from '../../utils/apiError';
import { planningInputService } from '../../services/planningInputService';

import { Select } from '../../components/common/Select';
const PlanningWorkbenchFrame = ({ contextControl, secondaryActions, primaryAction, overflowAction, state, children }: ComponentProps<typeof OriginalFrame>) => (
    <div className="space-y-4">
        {(contextControl || secondaryActions || primaryAction || overflowAction) && <div className="flex flex-wrap items-center gap-2">
            {contextControl}{secondaryActions}<div className="ml-auto flex items-center gap-2">{primaryAction}{overflowAction}</div>
        </div>}
        {state}{children}
    </div>
);

interface CalendarDraft {
    year: number;
    holidays: string[];
    weekend_days: number[];
    short_days: string[];
}

const makeDraft = (calendar: WorkCalendar): CalendarDraft => ({
    year: calendar.year,
    holidays: [...(calendar.holidays || [])].sort(),
    weekend_days: [...(calendar.weekend_days || [5, 6])].sort(),
    short_days: [...(calendar.short_days || [])].sort(),
});

const apiErrorMessage = (error: unknown, fallback: string) => {
    if (typeof error === 'object' && error !== null && 'response' in error) {
        const response = (error as { response?: { data?: { detail?: string } } }).response;
        return typeof response?.data?.detail === 'string' ? response.data.detail : getApiErrorMessage(error, fallback);
    }
    return fallback;
};

const toDateKey = (date: Date) => format(date, 'yyyy-MM-dd');

const getPythonWeekday = (date: Date) => {
    const day = date.getDay();
    return day === 0 ? 6 : day - 1;
};

const isDateInYear = (dateKey: string, year: number) => {
    try {
        return parseISO(dateKey).getFullYear() === year;
    } catch {
        return false;
    }
};

const formatDate = (dateKey: string, locale: Locale) => {
    try {
        return format(parseISO(dateKey), 'PP', { locale });
    } catch {
        return dateKey;
    }
};

const mergeDate = (values: string[], dateKey: string) => (
    Array.from(new Set([...values, dateKey])).sort()
);

const WorkCalendarSettings = () => {
    const { t, i18n } = useTranslation();
    const [searchParams, setSearchParams] = useSearchParams();
    const requestedYear = searchParams.get('year');
    // A read-only session reads the calendars and moves through them; it creates, imports, edits and saves nothing,
    // and a link that asks for the create form (?create=1) does not open it.
    const readOnly = useReadOnly();
    const createRequested = searchParams.get('create') === '1' && !readOnly.readOnly;
    const validYear = requestedYear && /^\d{4}$/.test(requestedYear) && Number(requestedYear) >= 2000 && Number(requestedYear) <= 2100 ? requestedYear : String(new Date().getFullYear());
    const locale = dateFnsLocale(i18n.language);
    const queryClient = useQueryClient();
    const { requestConfirmation, confirmationDialog } = useConfirmDialog();
    const calendarContext = usePlanningObservation<WorkCalendar>();

    const [draft, setDraft] = useState<CalendarDraft | null>(null);
    const draftGeneration = useRef(0);
    const activeCalendar = useRef<number | undefined>(undefined);
    const editDraft: typeof setDraft = value => { draftGeneration.current += 1; setDraft(value); };
    const currentCompletion = (context?: { calendarId: number; generation: number }) => Boolean(context &&
        activeCalendar.current === context.calendarId && draftGeneration.current === context.generation);
    const [selectedCalendarId, setSelectedCalendarId] = useState<number | null>(null);
    const [isCreatingCalendar, setIsCreatingCalendar] = useState(createRequested);
    const [newCalendarName, setNewCalendarName] = useState(() => createRequested && validYear ? t('calendar.defaultCalendarName', { year: validYear }) : '');
    const [newCalendarYear, setNewCalendarYear] = useState(createRequested ? validYear : '');
    useEffect(() => {
        if (!createRequested) return;
        const next = new URLSearchParams(searchParams);
        next.delete('create');
        next.delete('year');
        setSearchParams(next, { replace: true });
    }, [createRequested, searchParams, setSearchParams]);
    const [viewMode, setViewMode] = useState<'calendar' | 'list'>('calendar');
    const [visibleMonth, setVisibleMonth] = useState(0);
    const [manualDate, setManualDate] = useState('');
    const [rangeStart, setRangeStart] = useState('');
    const [rangeEnd, setRangeEnd] = useState('');
    const [publicCountry, setPublicCountry] = useState('US');
    const [calendarSummary, setCalendarSummary] = useState('');
    const [calendarError, setCalendarError] = useState('');
    // feedback-policy: query loading,error,retry,empty
    const { data: calendars = [], isLoading: isLoadingCalendars, error: calendarsError, refetch: refetchCalendars } = useQuery({
        queryKey: ['calendars'],
        queryFn: calendarService.getAll,
    });
    const calendar = calendars.find(item => item.id === selectedCalendarId) ?? calendars[0] ?? null;

    // One save model: day marks, weekends and the year stay a draft until Save.
    const savedDraft = useMemo(
        () => (calendarContext.observation ? makeDraft(calendarContext.observation.resource) : null),
        [calendarContext.observation],
    );
    const hasUnsavedDays = Boolean(draft && savedDraft && JSON.stringify(draft) !== JSON.stringify(savedDraft));
    const discardDayChanges = () => { if (savedDraft) editDraft(savedDraft); };

    const calendarId = calendar?.id;
    const readCalendarContext = calendarContext.read;
    useEffect(() => {
        activeCalendar.current = calendarId;
        if (!calendarId) return;
        const generation = ++draftGeneration.current;
        let cancelled = false;
        queueMicrotask(() => {
            if (cancelled) return;
            void readCalendarContext('calendar', calendarId).then(observed => {
                if (!cancelled && generation === draftGeneration.current && observed) {
                    setDraft(makeDraft(observed.resource));
                    // Open on the current month when the calendar covers this year.
                    const today = new Date();
                    setVisibleMonth(observed.resource.year === today.getFullYear() ? today.getMonth() : 0);
                }
            });
            setVisibleMonth(0);
            setCalendarSummary('');
            setCalendarError('');
        });
        return () => {
            cancelled = true;
            activeCalendar.current = undefined;
        };
    }, [calendarId, readCalendarContext]);

    // feedback-policy: mutation pending,inline
    const updateCalendarMutation = useMutation({
        mutationFn: ({ calendarId, data }: { calendarId: number; data: CalendarUpdate }) =>
            calendarService.update(calendarId, data, calendarContext.observation!.expected_revisions),
        onMutate: ({ calendarId }) => ({ calendarId, generation: ++draftGeneration.current }),
        onSuccess: (data, _variables, context) => {
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            if (!currentCompletion(context)) return;
            setDraft(makeDraft(data));
            void calendarContext.read('calendar', data.id);
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            setCalendarError('');
            setCalendarSummary(t('calendar.settingsSaved'));
        },
        onError: (error: unknown, _variables, context) => {
            if (context && !currentCompletion(context)) return;
            setCalendarSummary('');
            setCalendarError(apiErrorMessage(error, t('calendar.saveFailed')));
        },
    });

    // feedback-policy: mutation pending,inline
    const createCalendarMutation = useMutation({
        mutationFn: (data: CalendarCreate) => calendarService.create(data),
        onMutate: () => { draftGeneration.current += 1; },
        onSuccess: (created) => {
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            setSelectedCalendarId(created.id);
            setIsCreatingCalendar(false);
            setNewCalendarName('');
            setNewCalendarYear('');
            setCalendarError('');
            setCalendarSummary(t('calendar.calendarCreated', { name: created.name }));
        },
        onError: (error: unknown) => {
            setCalendarSummary('');
            setCalendarError(apiErrorMessage(error, t('calendar.createFailed')));
        },
    });

    // feedback-policy: mutation pending,inline
    const deleteCalendarMutation = useMutation({
        mutationFn: ({ id, revisions }: { id: number; revisions: Record<number, number> }) => calendarService.delete(id, revisions),
        onMutate: () => { draftGeneration.current += 1; },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            setSelectedCalendarId(null);
            setCalendarError('');
            setCalendarSummary(t('calendar.calendarDeleted'));
        },
        onError: (error: unknown) => {
            setCalendarSummary('');
            setCalendarError(apiErrorMessage(error, t('calendar.deleteFailed')));
        },
    });

    // feedback-policy: mutation pending,inline
    const publicImportMutation = useMutation({
        mutationFn: ({ calendarId, country, year }: { calendarId: number; country: string; year: number }) =>
            calendarService.importPublicHolidays(calendarId, country, year, calendarContext.observation!.expected_revisions),
        onMutate: ({ calendarId }) => ({ calendarId, generation: ++draftGeneration.current }),
        onSuccess: (data, _variables, context) => {
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            if (!currentCompletion(context)) return;
            setDraft(prev => prev ? ({
                ...prev,
                holidays: data.calendar.holidays,
                weekend_days: data.calendar.weekend_days,
                short_days: data.calendar.short_days,
            }) : makeDraft(data.calendar));
            void calendarContext.read('calendar', data.calendar.id);
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            setCalendarError(data.errors.length ? data.errors.map(err => `${err.row}: ${err.message}`).join('; ') : '');
            setCalendarSummary(t('calendar.importSummary', {
                imported: data.imported_count,
                skipped: data.skipped_count,
            }));
        },
        onError: (error: unknown, _variables, context) => {
            if (context && !currentCompletion(context)) return;
            setCalendarSummary('');
            setCalendarError(apiErrorMessage(error, t('calendar.importFailed')));
        },
    });

    // feedback-policy: mutation pending,inline
    const holidayCsvImportMutation = useMutation({
        mutationFn: ({ calendarId, csvText }: { calendarId: number; csvText: string }) =>
            calendarService.importHolidayCsv(calendarId, csvText, calendarContext.observation!.expected_revisions),
        onMutate: ({ calendarId }) => ({ calendarId, generation: ++draftGeneration.current }),
        onSuccess: (data, _variables, context) => {
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            if (!currentCompletion(context)) return;
            setDraft(prev => prev ? ({
                ...prev,
                holidays: data.calendar.holidays,
                weekend_days: data.calendar.weekend_days,
                short_days: data.calendar.short_days,
            }) : makeDraft(data.calendar));
            void calendarContext.read('calendar', data.calendar.id);
            queryClient.invalidateQueries({ queryKey: ['calendars'] });
            setCalendarError(data.errors.length ? data.errors.map(err => `${err.row}: ${err.message}`).join('; ') : '');
            setCalendarSummary(t('calendar.importSummary', {
                imported: data.imported_count,
                skipped: data.skipped_count,
            }));
        },
        onError: (error: unknown, _variables, context) => {
            if (context && !currentCompletion(context)) return;
            setCalendarSummary('');
            setCalendarError(apiErrorMessage(error, t('calendar.importFailed')));
        },
    });

    const calendarBusy = updateCalendarMutation.isPending || publicImportMutation.isPending ||
        holidayCsvImportMutation.isPending || createCalendarMutation.isPending || deleteCalendarMutation.isPending;

    const displayYear = draft?.year ?? new Date().getFullYear();
    const yearDays = useMemo(() => eachDayOfInterval({
        start: new Date(displayYear, 0, 1),
        end: new Date(displayYear, 11, 31),
    }), [displayYear]);

    const selectedYearHolidays = useMemo(
        () => (draft?.holidays || []).filter(day => isDateInYear(day, displayYear)).sort(),
        [draft?.holidays, displayYear],
    );

    const selectedYearShortDays = useMemo(
        () => (draft?.short_days || []).filter(day => isDateInYear(day, displayYear)).sort(),
        [draft?.short_days, displayYear],
    );

    const yearSummary = useMemo(() => {
        const holidaySet = new Set(selectedYearHolidays);
        const weekendSet = new Set(draft?.weekend_days || []);
        const weekendDates = yearDays.filter(day => weekendSet.has(getPythonWeekday(day)));
        const workingDays = yearDays.filter(day => {
            const key = toDateKey(day);
            return !holidaySet.has(key) && !weekendSet.has(getPythonWeekday(day));
        });
        return {
            totalDays: yearDays.length,
            weekendDays: weekendDates.length,
            companyDays: selectedYearHolidays.length,
            shortDays: selectedYearShortDays.length,
            workingDays: workingDays.length,
        };
    }, [draft?.weekend_days, selectedYearHolidays, selectedYearShortDays, yearDays]);

    const dayNames = (t('calendar.dayNames', { returnObjects: true }) as string[]) || [];
    const weekdayNames = dayNames.length === 7 ? dayNames : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

    const setDraftYear = (year: number) => {
        if (!Number.isFinite(year)) return;
        editDraft(prev => prev ? { ...prev, year } : prev);
    };

    const setCalendarMonth = (month: number) => {
        if (!Number.isFinite(month)) return;
        setVisibleMonth(Math.min(11, Math.max(0, month)));
    };

    const toggleWeekend = (day: number) => {
        if (readOnly.readOnly) return;
        editDraft(prev => {
            if (!prev) return prev;
            const exists = prev.weekend_days.includes(day);
            return {
                ...prev,
                weekend_days: exists
                    ? prev.weekend_days.filter(value => value !== day)
                    : [...prev.weekend_days, day].sort(),
            };
        });
    };

    const addCompanyDay = (dateKey: string) => {
        if (!dateKey || readOnly.readOnly) return;
        editDraft(prev => prev ? ({
            ...prev,
            holidays: mergeDate(prev.holidays, dateKey),
            short_days: prev.short_days.filter(day => day !== dateKey),
        }) : prev);
    };

    const removeCompanyDay = (dateKey: string) => {
        if (readOnly.readOnly) return;
        editDraft(prev => prev ? ({
            ...prev,
            holidays: prev.holidays.filter(day => day !== dateKey),
        }) : prev);
    };

    const addShortDay = (dateKey: string) => {
        if (!dateKey || readOnly.readOnly) return;
        editDraft(prev => prev && !prev.holidays.includes(dateKey) ? ({
            ...prev,
            short_days: mergeDate(prev.short_days, dateKey),
        }) : prev);
    };

    const removeShortDay = (dateKey: string) => {
        if (readOnly.readOnly) return;
        editDraft(prev => prev ? ({
            ...prev,
            short_days: prev.short_days.filter(day => day !== dateKey),
        }) : prev);
    };

    const addManualDate = () => {
        addCompanyDay(manualDate);
        setManualDate('');
    };

    const addManualRange = () => {
        if (!rangeStart || !rangeEnd || rangeStart > rangeEnd || readOnly.readOnly) return;
        const days = eachDayOfInterval({
            start: parseISO(rangeStart),
            end: parseISO(rangeEnd),
        })
            .map(toDateKey)
            .filter(day => isDateInYear(day, displayYear));
        editDraft(prev => prev ? ({
            ...prev,
            holidays: Array.from(new Set([...prev.holidays, ...days])).sort(),
            short_days: prev.short_days.filter(day => !days.includes(day)),
        }) : prev);
        setRangeStart('');
        setRangeEnd('');
    };

    const handleHolidayCsvFile = async (file: File | null) => {
        if (calendarBusy || !file || !calendar || !calendarContext.observation || calendarContext.loading) return;
        const context = { calendarId: calendar.id, generation: draftGeneration.current };
        const csvText = await file.text();
        if (!currentCompletion(context) || calendarBusy) return;
        holidayCsvImportMutation.mutate({ calendarId: context.calendarId, csvText });
    };

    const saveSettings = () => {
        if (calendarBusy || !calendar || !draft || !calendarContext.observation || calendarContext.loading) return;
        updateCalendarMutation.mutate({
            calendarId: calendar.id,
            data: {
                year: draft.year,
                holidays: draft.holidays,
                weekend_days: draft.weekend_days,
                short_days: draft.short_days,
            },
        });
    };

    const startCreateCalendar = () => {
        const suggestedYear = (draft?.year ?? new Date().getFullYear()) + 1;
        setNewCalendarYear(String(suggestedYear));
        setNewCalendarName(t('calendar.defaultCalendarName', { year: suggestedYear }));
        setIsCreatingCalendar(true);
    };

    const submitCreateCalendar = () => {
        const year = Number(newCalendarYear);
        if (!newCalendarName.trim() || !Number.isInteger(year) || year < 2000 || year > 2100) {
            setCalendarSummary('');
            setCalendarError(t('calendar.createValidation'));
            return;
        }
        createCalendarMutation.mutate({
            name: newCalendarName.trim(),
            year,
            holidays: [],
            weekend_days: draft?.weekend_days ?? [5, 6],
            short_days: [],
        });
    };

    const confirmDeleteCalendar = async () => {
        if (!calendar) return;
        const observed = await planningInputService.readInitial<WorkCalendar>('calendar', calendar.id).catch(cause => {
            setCalendarError(getApiErrorMessage(cause, t('calendar.loadFailed'))); return null;
        });
        if (!observed) return;
        requestConfirmation({
            title: t('calendar.deleteCalendar'),
            description: t('calendar.deleteCalendarConfirm', { name: calendar.name, year: calendar.year }),
            confirmLabel: t('actions.delete'),
            cancelLabel: t('actions.cancel'),
            closeLabel: t('actions.close'),
            onConfirm: () => deleteCalendarMutation.mutateAsync({ id: observed.resource_id, revisions: observed.expected_revisions }),
        });
    };

    const queryError = calendarsError;
    if (queryError) {
        return (
            <PlanningWorkbenchFrame
                title={t('calendar.workCalendar')}
                description={t('calendar.persistentDescription')}
            >
                <QueryErrorState
                    error={queryError}
                    onRetry={() => {
                        void refetchCalendars();
                    }}
                />
            </PlanningWorkbenchFrame>
        );
    }

    if (isLoadingCalendars) {
        return (
            <PlanningWorkbenchFrame
                title={t('calendar.workCalendar')}
                description={t('calendar.persistentDescription')}
            >
                <div className="banner muted" role="status">{t('common.loading')}</div>
            </PlanningWorkbenchFrame>
        );
    }

    if (!calendar) {
        return (
            <PlanningWorkbenchFrame
                title={t('calendar.workCalendar')}
                description={t('calendar.persistentDescription')}
            >
                <div className="empty">
                    <h4>{t('calendar.unavailable')}</h4>
                    <p>{t('calendar.noCalendarsBody')}</p>
                    <div className="empty-actions">
                        {isCreatingCalendar ? (
                            <Modal open title={t('calendar.newCalendar')} closeLabel={t('actions.close')} closeDisabled={calendarBusy} onClose={() => setIsCreatingCalendar(false)}>
                            <div className="row" style={{gap:8, flexWrap:'wrap', justifyContent:'center'}}>
                                <Input
                                    aria-label={t('calendar.calendarName')}
                                    placeholder={t('calendar.calendarName')}
                                    value={newCalendarName}
                                disabled={calendarBusy}
                                    onChange={event => setNewCalendarName(event.target.value)}
                                />
                                <Input
                                    aria-label={t('calendar.calendarYear')}
                                    placeholder={t('calendar.calendarYear')}
                                    type="number"
                                    min="2000"
                                    max="2100"
                                    value={newCalendarYear}
                                disabled={calendarBusy}
                                    onChange={event => setNewCalendarYear(event.target.value)}
                                />
                                <Button type="button" onClick={submitCreateCalendar} isLoading={createCalendarMutation.isPending}>
                                    {t('calendar.createCalendar')}
                                </Button>
                                <Button type="button" variant="ghost" disabled={calendarBusy} onClick={() => setIsCreatingCalendar(false)}>
                                    {t('actions.cancel')}
                                </Button>
                            </div>
                            </Modal>
                        ) : (
                            <DisabledControl reason={readOnly.reason} showReason>
                                {props => <Button {...props} type="button" onClick={startCreateCalendar}>
                                    <Plus className="w-4 h-4" />
                                    {t('calendar.newCalendar')}
                                </Button>}
                            </DisabledControl>
                        )}
                    </div>
                    {(calendarError || Boolean(calendarContext.error)) && <div className="banner warn" style={{marginTop:12}}>{calendarError}</div>}
                </div>
            </PlanningWorkbenchFrame>
        );
    }

    if (!draft) {
        return (
            <PlanningWorkbenchFrame
                title={t('calendar.workCalendar')}
                description={t('calendar.persistentDescription')}
            >
                <div className="banner muted" role="status">{t('common.loading')}</div>
            </PlanningWorkbenchFrame>
        );
    }

    return (
        <PlanningWorkbenchFrame
            title={t('calendar.workCalendar')}
            description={t('calendar.persistentDescription')}
            facts={[
                {
                    id: 'calendar',
                    label: t('calendar.calendarName'),
                    value: `${calendar.name} · ${calendar.year}`,
                },
                {
                    id: 'working-days',
                    label: t('calendar.workingDays'),
                    value: yearSummary.workingDays,
                },
                {
                    id: 'company-days',
                    label: t('calendar.companyDays'),
                    value: yearSummary.companyDays,
                },
                {
                    id: 'short-days',
                    label: t('calendar.shortDays'),
                    value: yearSummary.shortDays,
                },
            ]}
            contextControl={calendars.length > 1 ? (
                <Select
                    className="input planning-workbench-select"
                    value={calendar.id}
                    onChange={event => {
                        const nextId = Number(event.target.value);
                        if (!hasUnsavedDays) { setSelectedCalendarId(nextId); return; }
                        requestConfirmation({
                            title: t('calendar.unsavedSwitchTitle'),
                            description: t('calendar.unsavedSwitchBody'),
                            confirmLabel: t('calendar.discardAndSwitch'),
                            cancelLabel: t('calendar.keepEditing'),
                            closeLabel: t('actions.close'),
                            tone: 'danger',
                            onConfirm: () => setSelectedCalendarId(nextId),
                        });
                    }}
                    aria-label={t('calendar.selectCalendar')}
                    disabled={calendarBusy || calendarContext.loading}
                >
                    {calendars.map(item => (
                        <option key={item.id} value={item.id}>
                            {item.name} ({item.year})
                        </option>
                    ))}
                </Select>
            ) : undefined}
            secondaryActions={(
                <>
                    {hasUnsavedDays && <span role="status" className="pill warn"><span className="pdot" />{t('calendar.unsavedChanges')}</span>}
                    {hasUnsavedDays && (
                        <Button type="button" variant="ghost" disabled={calendarBusy} onClick={discardDayChanges}>
                            {t('calendar.discardChanges')}
                        </Button>
                    )}
                </>
            )}
            primaryAction={(
                <DisabledControl reason={readOnly.reason} disabled={!hasUnsavedDays || calendarBusy || !calendarContext.observation || calendarContext.loading}>
                    {props => <Button
                        type="button"
                        onClick={saveSettings}
                        title={hasUnsavedDays ? undefined : t('calendar.nothingToSave')}
                        {...props}
                        isLoading={updateCalendarMutation.isPending}
                    >
                        <Save className="h-4 w-4" />
                        {t('calendar.saveSettings')}
                    </Button>}
                </DisabledControl>
            )}
            overflowAction={(
                <OverflowMenu
                    label={t('actions.moreActions')}
                    alwaysMenu
                    items={[
                        { label: t('calendar.newCalendar'), icon: <Plus className="h-4 w-4" />, onSelect: startCreateCalendar, disabled: calendarBusy, disabledReason: readOnly.reason },
                        {
                            label: calendars.length <= 1 ? (
                                <span>
                                    {t('calendar.deleteCalendar')}
                                    <span className="block text-xs font-normal text-content-secondary">
                                        {t('calendar.deleteLastCalendarHint')}
                                    </span>
                                </span>
                            ) : t('calendar.deleteCalendar'),
                            icon: <Trash2 className="h-4 w-4" aria-hidden="true" />,
                            onSelect: confirmDeleteCalendar,
                            disabled: calendars.length <= 1 || calendarBusy,
                            disabledReason: readOnly.reason,
                            tone: 'danger',
                        },
                    ]}
                />
            )}
            state={(isCreatingCalendar || calendarSummary || calendarError || calendarContext.loading || Boolean(calendarContext.error)) ? (
                <>
            {isCreatingCalendar && (
                <Modal open title={t('calendar.newCalendar')} closeLabel={t('actions.close')} closeDisabled={calendarBusy} onClose={() => setIsCreatingCalendar(false)}>
                    <div className="calendar-create-row">
                        <label className="field calendar-create-name">
                            <span className="field-lbl">{t('calendar.calendarName')}</span>
                            <Input
                                value={newCalendarName}
                                disabled={calendarBusy}
                                onChange={event => setNewCalendarName(event.target.value)}
                                placeholder={t('calendar.calendarName')}
                            />
                        </label>
                        <label className="field calendar-create-year">
                            <span className="field-lbl">{t('calendar.calendarYear')}</span>
                            <Input
                                type="number"
                                min="2000"
                                max="2100"
                                value={newCalendarYear}
                                disabled={calendarBusy}
                                onChange={event => setNewCalendarYear(event.target.value)}
                                placeholder={t('calendar.calendarYear')}
                            />
                        </label>
                        <Button type="button" onClick={submitCreateCalendar} isLoading={createCalendarMutation.isPending}>
                            {t('calendar.createCalendar')}
                        </Button>
                        <Button type="button" variant="ghost" disabled={calendarBusy} onClick={() => setIsCreatingCalendar(false)}>
                            {t('actions.cancel')}
                        </Button>
                    </div>
                    <p className="muted" style={{margin:'8px 0 0', fontSize:12.5}}>{t('calendar.newCalendarHint')}</p>
                </Modal>
            )}

            {(calendarSummary || calendarError || calendarContext.loading || Boolean(calendarContext.error)) && (
                <div className={`banner ${calendarError ? 'warn' : 'done'}`}>
                    {calendarSummary}
                    {(calendarContext.loading || Boolean(calendarContext.error)) && <p role="status">{calendarContext.loading ? t('common.loading') : getApiErrorMessage(calendarContext.error, t('calendar.loadFailed'))}</p>}
                    {(calendarError || Boolean(calendarContext.error)) && <div className="banner warn" style={{marginTop:12}}>{calendarError}
                        <Button type="button" variant="secondary" disabled={calendarBusy || calendarContext.loading} onClick={() => {
                            if (!calendar) return;
                            const context = { calendarId: calendar.id, generation: draftGeneration.current };
                            void calendarContext.read('calendar', calendar.id).then(value => { if (value && currentCompletion(context)) setDraft(makeDraft(value.resource)); });
                        }}>{t('taskEditor.reload')}</Button>
                        <Button type="button" variant="secondary" disabled={calendarBusy || calendarContext.loading} onClick={() => { if (calendar) void calendarContext.read('calendar', calendar.id, true); }}>{t('taskEditor.keepDraftWithCurrentVersion')}</Button>
                    </div>}

                </div>
            )}
                </>
            ) : undefined}
        >

            <fieldset disabled={calendarBusy || calendarContext.loading} className="min-w-0 space-y-4">
            <DisabledReason reason={readOnly.reason} />
            <section className="wc-content-rail">
                <div className="card card-pad">
                    <div className="between wrap" style={{marginBottom:16}}>
                        <div>
                            <h2 className="row" style={{margin:0, fontSize:16, fontWeight:600}}>
                                <CalendarDays className="h-5 w-5 text-action" />
                                {t('calendar.companyNonWorkingDays')}
                            </h2>
                            <p className="muted" style={{margin:0, fontSize:12.5}}>
                                {t('calendar.yearVisibleSummary', {
                                    year: displayYear,
                                    holidays: selectedYearHolidays.length,
                                    shortDays: selectedYearShortDays.length,
                                })}
                            </p>
                        </div>
                        <div className="seg">
                            <Button
                                type="button"
                                onClick={() => setViewMode('calendar')}
                                aria-pressed={viewMode === 'calendar'}
                             variant="plain">
                                <Grid className="h-4 w-4" />
                                {t('calendar.calendarView')}
                            </Button>
                            <Button
                                type="button"
                                onClick={() => setViewMode('list')}
                                aria-pressed={viewMode === 'list'}
                             variant="plain">
                                <List className="h-4 w-4" />
                                {t('calendar.listView')}
                            </Button>
                        </div>
                    </div>

                    <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="wc-toolbar m-0 min-w-0 border-0 p-0" style={{marginBottom:16}}>
                        <label className="field" style={{minWidth:150}}>
                            <span className="field-lbl">{t('calendar.country')}</span>
                            <Select
                                value={publicCountry}
                                onChange={event => setPublicCountry(event.target.value)}
                                className="input"
                                aria-label={t('calendar.country')}
                            >
                                <option value="US">{t('calendar.countryUS')}</option>
                                <option value="ES">{t('calendar.countryES')}</option>
                                <option value="RU">{t('calendar.countryRU')}</option>
                            </Select>
                        </label>
                        <Button
                            type="button"
                            variant="secondary"
                            onClick={() => publicImportMutation.mutate({
                                calendarId: calendar.id,
                                country: publicCountry,
                                year: displayYear,
                            })}
                            disabled={calendarBusy || !calendarContext.observation || calendarContext.loading}
                            isLoading={publicImportMutation.isPending}
                        >
                            <Download className="w-4 h-4" />
                            {t('calendar.loadPublicHolidays')}
                        </Button>
                        <p className="w-full text-xs text-content-secondary">{t('calendar.importsSaveImmediately')}</p>
                        <label className={buttonClassName('secondary', 'md', readOnly.readOnly ? 'cursor-not-allowed opacity-70' : 'cursor-pointer')}
                            aria-disabled={readOnly.readOnly || undefined}>
                            <Upload className="w-4 h-4" />
                            {t('calendar.importHolidayCsv')}
                            <input
                                type="file"
                                accept=".csv,text/csv"
                                className="hidden"
                                onChange={event => {
                                    handleHolidayCsvFile(event.target.files?.[0] || null);
                                    event.currentTarget.value = '';
                                }}
                            />
                        </label>
                    </fieldset>

                    <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="field m-0 min-w-0 border-0 p-0" style={{marginBottom:16}}>
                        <span className="field-lbl">{t('calendar.weekendDays')}</span>
                        <div className="row wrap">
                            {weekdayNames.map((day, index) => (
                                <Button
                                    key={day}
                                    type="button"
                                    onClick={() => toggleWeekend(index)}
                                    className={`pill ${draft.weekend_days.includes(index) ? 'accent' : 'opt'}`}
                                 variant="plain">
                                    {day}
                                </Button>
                            ))}
                        </div>
                    </fieldset>

                    {viewMode === 'calendar' ? (
                        <InteractiveCalendar
                            year={displayYear}
                            month={visibleMonth}
                            holidays={draft.holidays}
                            shortDays={draft.short_days}
                            weekendDays={draft.weekend_days}
                            onYearChange={setDraftYear}
                            onMonthChange={setCalendarMonth}
                            onAddHoliday={addCompanyDay}
                            onRemoveHoliday={removeCompanyDay}
                            onAddShortDay={addShortDay}
                            onRemoveShortDay={removeShortDay}
                            onToggleWeekend={toggleWeekend}
                        />
                    ) : (
                        <div className="calendar-list-surface">
                            <CalendarPeriodNavigator
                                year={displayYear}
                                month={visibleMonth}
                                holidays={draft.holidays}
                                weekendDays={draft.weekend_days}
                                onYearChange={setDraftYear}
                                onMonthChange={setCalendarMonth}
                            />
                            <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="m-0 min-w-0 border-0 p-0">
                                <DateList
                                    holidays={selectedYearHolidays}
                                    shortDays={selectedYearShortDays}
                                    locale={locale}
                                    onRemoveHoliday={removeCompanyDay}
                                    onRemoveShortDay={removeShortDay}
                                />
                            </fieldset>
                        </div>
                    )}
                </div>

                <fieldset disabled={readOnly.readOnly} title={readOnly.reason ?? undefined} className="wc-panel-stack m-0 min-w-0 border-0 p-0">
                    <section className="card card-pad">
                        <h2 className="row" style={{margin:0, fontSize:14, fontWeight:600}}>
                            <Plus className="h-4 w-4 text-action" />
                            {t('calendar.manualCompanyDays')}
                        </h2>
                        <div className="wc-form-grid" style={{marginTop:12}}>
                            <Input
                                type="date"
                                label={t('calendar.date')}
                                value={manualDate}
                                onChange={event => setManualDate(event.target.value)}
                            />
                            <div>
                                <Button
                                    type="button"
                                    variant="secondary"
                                    onClick={addManualDate}
                                    disabled={!manualDate}
                                >
                                    <Plus className="w-4 h-4" />
                                    {t('calendar.addDay')}
                                </Button>
                                {!manualDate && <p className="mt-1 text-xs text-content-secondary">{t('calendar.addDayHint')}</p>}
                            </div>
                            <Input
                                type="date"
                                label={t('calendar.startDate')}
                                value={rangeStart}
                                onChange={event => setRangeStart(event.target.value)}
                            />
                            <Input
                                type="date"
                                label={t('calendar.endDate')}
                                value={rangeEnd}
                                min={rangeStart}
                                onChange={event => setRangeEnd(event.target.value)}
                            />
                            <div>
                                <Button
                                    type="button"
                                    variant="secondary"
                                    onClick={addManualRange}
                                    disabled={!rangeStart || !rangeEnd || rangeStart > rangeEnd}
                                >
                                    <CalendarRange className="w-4 h-4" />
                                    {t('calendar.addRange')}
                                </Button>
                                {(!rangeStart || !rangeEnd || rangeStart > rangeEnd) && (
                                    <p className="mt-1 text-xs text-content-secondary">{t('calendar.addRangeHint')}</p>
                                )}
                            </div>
                        </div>
                    </section>

                    <section className="card card-pad">
                        <h2 style={{margin:0, fontSize:14, fontWeight:600}}>{t('calendar.shortDayOverrides')}</h2>
                        <div className="wc-panel-stack" style={{marginTop:12, maxHeight:192, overflowY:'auto'}}>
                            {selectedYearShortDays.map(day => (
                                <DateChip
                                    key={day}
                                    dateKey={day}
                                    locale={locale}
                                    label={t('calendar.shortDay')}
                                    onRemove={() => removeShortDay(day)}
                                />
                            ))}
                            {selectedYearShortDays.length === 0 && (
                                <div className="empty" style={{padding:16}}>
                                    {t('calendar.noShortDays')}
                                </div>
                            )}
                        </div>
                    </section>
                </fieldset>
            </section>

            </fieldset>
            <UnsavedLeaveGuard
                when={hasUnsavedDays}
                blockSearchChanges
                title={t('calendar.unsavedLeaveTitle')}
                description={t('calendar.unsavedLeaveBody')}
                leaveLabel={t('calendar.leaveWithoutSaving')}
                stayLabel={t('calendar.keepEditing')}
                closeLabel={t('actions.close')}
            />
            {confirmationDialog}
        </PlanningWorkbenchFrame>
    );
};

interface DateListProps {
    holidays: string[];
    shortDays: string[];
    locale: Locale;
    onRemoveHoliday: (dateKey: string) => void;
    onRemoveShortDay: (dateKey: string) => void;
}

const DateList = ({
    holidays,
    shortDays,
    locale,
    onRemoveHoliday,
    onRemoveShortDay,
}: DateListProps) => {
    const { t } = useTranslation();

    return (
        <div className="grid gap-4 md:grid-cols-2">
            <div>
                <h3 className="mb-3 mt-0 text-sm font-medium text-content-primary">{t('calendar.companyDays')}</h3>
                <div className="max-h-72 space-y-2 overflow-y-auto">
                    {holidays.map(day => (
                        <DateChip
                            key={day}
                            dateKey={day}
                            locale={locale}
                            label={t('calendar.companyDay')}
                            onRemove={() => onRemoveHoliday(day)}
                        />
                    ))}
                    {holidays.length === 0 && (
                        <div className="rounded-lg border border-dashed bg-surface-muted p-6 text-center text-sm text-content-tertiary">
                            {t('calendar.noCompanyDays')}
                        </div>
                    )}
                </div>
            </div>
            <div>
                <h3 className="mb-3 mt-0 text-sm font-medium text-content-primary">{t('calendar.shortDays')}</h3>
                <div className="max-h-72 space-y-2 overflow-y-auto">
                    {shortDays.map(day => (
                        <DateChip
                            key={day}
                            dateKey={day}
                            locale={locale}
                            label={t('calendar.shortDay')}
                            onRemove={() => onRemoveShortDay(day)}
                        />
                    ))}
                    {shortDays.length === 0 && (
                        <div className="rounded-lg border border-dashed bg-surface-muted p-6 text-center text-sm text-content-tertiary">
                            {t('calendar.noShortDays')}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

interface DateChipProps {
    dateKey: string;
    locale: Locale;
    label: string;
    onRemove: () => void;
}

export const DateChip = ({ dateKey, locale, label, onRemove }: DateChipProps) => (
    <div className="flex items-center justify-between rounded-lg border bg-surface-card p-2 text-sm text-content-primary">
        <span>
            <span className="mr-2 inline-flex h-2.5 w-2.5 rounded-full border border-border bg-surface-subtle" />
            {formatDate(dateKey, locale)}
            <span className="ml-2 text-xs text-content-tertiary">{label}</span>
        </span>
        <Button
            type="button"
            onClick={onRemove}
            className="rounded p-1 text-feedback-danger hover:bg-feedback-danger-muted hover:text-feedback-danger-foreground"
            aria-label={label} title={label}
         variant="plain">
            <X className="h-4 w-4" />
        </Button>
    </div>
);

export default WorkCalendarSettings;
