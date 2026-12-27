import { QuotaReading } from '../capacity/QuotaReading';
import type { ProfileSupplierQuota } from '../../types/supplierQuota';
import { useId, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import api from '../../services/api';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { planStepHref } from '../../features/planningMasters/planningReturn';
import { calendarService } from '../../services/calendarService';
import { AnnualCalendarFields } from '../iteration/AnnualCalendarFields';
import { Button } from '../common/Button';
import { DisabledReason } from '../common/DisabledReason';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { QueryErrorState } from '../feedback/QueryState';
import { getApiErrorMessage } from '../../utils/apiError';

import { Select } from '../../components/common/Select';
import { formatDecimal } from '../../utils/workNumbers';
interface Absence { id: number; version: number; start_date: string; end_date: string }
interface Availability { version: number; calendar_id: number | null; additional_calendar_ids?: number[]; calendar_selection_required: boolean; allocation_calendar_conflicts: number[]; absences: Absence[] }
interface Capacity {
    calendar_uncertain: boolean; outside_calendar_year: boolean; timezone: string | null; has_unknown_effort: boolean;
    allocations: { member_id: number; availability_percent: number; operational_utilization: number; professionalism_coefficient: number }[];
    days: { date: string; available_hours: number | null; allocated_hours: number | null; productive_hours: number | null; private_busy_hours: number | null; committed_effort_hours: number; overallocated_hours: number | null }[];
    supplier_quota?: ProfileSupplierQuota | null;
}

const localDate = () => { const now = new Date(); return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`; };

/** `subject` picks the wording. Leave it out where the profile kind is not known, such as the task owner list. */
export const PersonCapacity = ({ profileId, startDate, endDate, manage = false, label, subject }: { profileId: number; startDate?: string; endDate?: string; manage?: boolean; label?: string; subject?: 'person' | 'agent' }) => {
    const { t, i18n } = useTranslation();
    const hours = (value: number | null) => formatDecimal(value, i18n.language, 2) ?? '—';
    const scopeLink = useScopeLink();
    const isAgent = subject === 'agent';
    const chooseCalendarKey = isAgent ? 'teamwork.chooseAgentCalendar' : 'teamwork.chooseCalendar';
    const id = useId();
    const [expanded, setExpanded] = useState(false);
    const client = useQueryClient();
    const [start, setStart] = useState(startDate ?? localDate());
    const [end, setEnd] = useState(endDate ?? startDate ?? localDate());
    const [calendar, setCalendar] = useState('');
    const [annualIds, setAnnualIds] = useState<number[] | null>(null);
    const [calendarVersion, setCalendarVersion] = useState<number | null>(null);
    const [absenceStart, setAbsenceStart] = useState('');
    const [absenceEnd, setAbsenceEnd] = useState('');
    const [editing, setEditing] = useState<Absence | null>(null);
    const [saved, setSaved] = useState<string | null>(null);
    // A read-only session reads the availability but changes neither the calendar nor an absence.
    const readOnly = useReadOnly();
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const capacity = useQuery({ queryKey: ['profile-capacity', profileId, start, end], enabled: expanded && Boolean(start && end),
        queryFn: async () => (await api.get<Capacity>(`/team-member-profiles/${profileId}/capacity`, { params: { start, end } })).data });
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const availability = useQuery({ queryKey: ['profile-availability', profileId], enabled: expanded && manage,
        queryFn: async () => (await api.get<Availability>(`/team-member-profiles/${profileId}/availability`)).data });
    // feedback-policy: query loading,error,retry,empty - scoped results keep explicit loading, retry and empty feedback.
    const calendars = useQuery({ queryKey: ['calendars'], enabled: expanded && manage, queryFn: calendarService.getAll });
    const primaryId = Number(calendar || availability.data?.calendar_id);
    const primary = calendars.data?.find(row => row.id === primaryId);
    const selectedAnnual = annualIds ?? availability.data?.additional_calendar_ids ?? [];
    const refresh = async () => { await client.invalidateQueries({ queryKey: ['profile-capacity'] }); await availability.refetch(); await client.invalidateQueries({ queryKey: ['gantt'] }); };
    // feedback-policy: mutation pending,inline - disable repeat writes and retain the draft on failure.
    const selectCalendar = useMutation({
        mutationFn: async () => api.put(`/team-member-profiles/${profileId}/availability`, {
            calendar_id: primaryId, expected_version: calendarVersion,
            ...(annualIds !== null ? { additional_calendar_ids: annualIds } : {}),
        }),
        onMutate: () => setSaved(null),
        onSuccess: async () => { setCalendar(''); setCalendarVersion(null); setAnnualIds(null); setSaved(t('teamwork.calendarSaved')); await refresh(); },
        onError: async error => { if ((error as { response?: { status?: number } }).response?.status === 409) await availability.refetch(); },
    });
    // feedback-policy: mutation pending,inline - disable repeat writes and retain the draft on failure.
    const absence = useMutation({ mutationFn: async (removed?: Absence) => {
        const current = removed ?? editing;
        const body = { start_date: removed?.start_date ?? absenceStart, end_date: removed?.end_date ?? absenceEnd };
        return current ? api.put(`/team-member-profiles/${profileId}/absences/${current.id}`, { ...body, expected_version: current.version, deleted: Boolean(removed) })
            : api.post(`/team-member-profiles/${profileId}/absences`, body);
    }, onMutate: () => setSaved(null), onSuccess: async (_data, removed) => { setEditing(null); setAbsenceStart(''); setAbsenceEnd(''); setSaved(t(removed ? 'teamwork.absenceRemoved' : 'teamwork.absenceSaved')); await refresh(); } });

    const pending = selectCalendar.isPending || absence.isPending;
    const calendarChanged = calendarVersion !== null && availability.data?.version !== calendarVersion;

    return <details className="space-y-3 rounded-md border border-border p-3" onToggle={event => setExpanded(event.currentTarget.open)}>
        <summary className="cursor-pointer font-medium text-content-primary">{label ?? t(manage ? 'teamwork.myAvailability' : subject === 'agent' ? 'teamwork.agentCapacity' : subject === 'person' ? 'teamwork.personCapacity' : 'teamwork.capacityGeneric')}</summary>
        <p className="text-sm text-content-secondary">{t('teamwork.capacityHelp')}</p>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <label className="text-sm" htmlFor={`${id}-start`}>{t('teamwork.from')}<input id={`${id}-start`} type="date" className="input w-full" value={start} onChange={event => setStart(event.target.value)} /></label>
            <label className="text-sm" htmlFor={`${id}-end`}>{t('teamwork.to')}<input id={`${id}-end`} type="date" className="input w-full" value={end} onChange={event => setEnd(event.target.value)} /></label>
        </div>
        {capacity.isLoading && <p role="status">{t('common.loading')}</p>}
        {capacity.isError && <QueryErrorState error={capacity.error} fallback={t('teamwork.loadFailed')} onRetry={() => void capacity.refetch()} />}
        {capacity.data && <>
            {capacity.data.supplier_quota && <QuotaReading observation={capacity.data.supplier_quota.observation} receivedAt={capacity.dataUpdatedAt}
                accountId={capacity.data.supplier_quota.account_id} subject={capacity.data.supplier_quota.catalog_key} compact />}
            <p className="text-sm text-content-secondary">{t('teamwork.capacityFormula')} · {capacity.data.timezone ?? t('teamwork.unknownCalendar')}</p>
            {capacity.data.allocations.map(item => <p key={item.member_id} className="text-sm text-content-secondary">{t('teamwork.capacityFactors', { availability: item.availability_percent, utilization: item.operational_utilization, coefficient: item.professionalism_coefficient })}</p>)}
            {(capacity.data.calendar_uncertain || capacity.data.outside_calendar_year) && <p role="status" className="text-sm text-feedback-warning-foreground">{t('teamwork.calendarUncertain')}</p>}
            {capacity.data.has_unknown_effort && <p className="text-sm text-feedback-warning-foreground">{t('teamwork.unknownCommitment')}</p>}
            <div className="max-h-64 overflow-auto"><table className="w-full text-left text-sm"><caption className="sr-only">{t('teamwork.capacityHours')}</caption><thead><tr>{['date', 'available', 'allocated', 'productive', 'committed'].map(key => <th key={key} className="px-2 py-2 font-medium">{t(`teamwork.capacity_${key}`)}</th>)}</tr></thead>
                <tbody>{capacity.data.days.map(day => <tr key={day.date} className="border-t border-border"><td className="whitespace-nowrap px-2 py-2">{day.date}</td><td className="px-2">{hours(day.available_hours)}</td><td className="px-2">{hours(day.allocated_hours)}{day.overallocated_hours != null && day.overallocated_hours > 0 && <span className="block text-feedback-warning-foreground">{t('teamwork.overallocated', { hours: hours(day.overallocated_hours) })}</span>}</td><td className="px-2">{hours(day.productive_hours)}</td><td className="px-2">{hours(day.committed_effort_hours)}</td></tr>)}</tbody></table></div>
            <p className="text-xs text-content-secondary">{t('teamwork.capacityRounding')}</p>
        </>}
        {manage && <>
            <p className="text-sm text-content-secondary">{t('teamwork.availabilityScope')} <Link className="text-action underline" to={scopeLink(planStepHref('team'))}>{t('contextHelp.related.openDestination', { destination: t('contextHelp.related.planCapacity') })}</Link></p>
            {(availability.isLoading || calendars.isLoading) && <p role="status">{t('common.loading')}</p>}
            {availability.isError && <QueryErrorState error={availability.error} fallback={t('teamwork.loadFailed')} onRetry={() => void availability.refetch()} />}
            {calendars.isError && <QueryErrorState error={calendars.error} fallback={t('teamwork.loadFailed')} onRetry={() => void calendars.refetch()} />}
            {availability.data && <fieldset disabled={readOnly.readOnly} className="min-w-0 space-y-3" title={readOnly.reason ?? undefined}
                aria-describedby={readOnly.reason ? `${id}-read-only` : undefined}>
                {readOnly.reason && <DisabledReason id={`${id}-read-only`} reason={readOnly.reason} />}
                {(availability.data.calendar_selection_required || availability.data.allocation_calendar_conflicts.length > 0) && <p className="text-sm text-feedback-warning-foreground">{t(chooseCalendarKey)}</p>}
                <label className="field-lbl" htmlFor={`${id}-calendar`}>{t(isAgent ? 'teamwork.agentCalendar' : 'teamwork.personCalendar')}</label>
                <Select id={`${id}-calendar`} className="input w-full" value={calendar || availability.data.calendar_id || ''} disabled={pending} onChange={event => {
                    setSaved(null);
                    if (calendarVersion === null) setCalendarVersion(availability.data!.version);
                    const next = calendars.data?.find(row => row.id === Number(event.target.value));
                    if (next && selectedAnnual.length) setAnnualIds(selectedAnnual.filter(value => calendars.data?.some(row => row.id === value && row.year !== next.year && row.timezone === next.timezone)));
                    setCalendar(event.target.value);
                }}><option value="">{t(chooseCalendarKey)}</option>{calendars.data?.map(item => <option key={item.id} value={item.id}>{item.name} · {item.year} · {item.timezone ?? t('teamwork.unknownCalendar')}</option>)}</Select>
                <AnnualCalendarFields calendars={calendars.data ?? []} primary={primary} startDate={start} endDate={end} selected={selectedAnnual}
                    disabled={pending} onChange={ids => { setSaved(null); if (calendarVersion === null) setCalendarVersion(availability.data!.version); setAnnualIds(ids); }} />
                <Button type="button" size="sm" variant="secondary" disabled={!primaryId || calendarVersion === null || calendarChanged || pending} onClick={() => selectCalendar.mutate()}>{t('teamwork.saveCalendar')}</Button>
                {calendarChanged && <div role="status" className="space-y-2 text-sm text-feedback-warning-foreground"><p>{t('taskEditor.conflictTitle')}</p><p>{calendars.data?.find(item => item.id === availability.data?.calendar_id)?.name ?? t(chooseCalendarKey)}</p><Button type="button" size="sm" variant="secondary" disabled={pending} onClick={() => setCalendarVersion(availability.data!.version)}>{t('taskEditor.keepDraftWithCurrentVersion')}</Button></div>}
                <h4 className="pt-3 font-medium">{t('teamwork.absences')}</h4>
                <ul className="space-y-2">{availability.data.absences.map(item => <li key={item.id} className="flex flex-wrap items-center gap-2 text-sm"><span>{item.start_date} – {item.end_date}</span>
                    <Button type="button" size="sm" variant="ghost" disabled={pending} onClick={() => { setEditing(item); setAbsenceStart(item.start_date); setAbsenceEnd(item.end_date); }}>{t('teamwork.edit')}</Button>
                    <Button type="button" size="sm" variant="ghost" disabled={pending} onClick={() => absence.mutate(item)}>{t('teamwork.remove')}</Button></li>)}</ul>
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2"><label className="text-sm" htmlFor={`${id}-absence-start`}>{t('teamwork.absenceFrom')}<input id={`${id}-absence-start`} type="date" className="input w-full" value={absenceStart} disabled={pending} onChange={event => { setSaved(null); setAbsenceStart(event.target.value); }} /></label><label className="text-sm" htmlFor={`${id}-absence-end`}>{t('teamwork.absenceTo')}<input id={`${id}-absence-end`} type="date" className="input w-full" value={absenceEnd} disabled={pending} onChange={event => { setSaved(null); setAbsenceEnd(event.target.value); }} /></label></div>
                <Button type="button" size="sm" disabled={!absenceStart || !absenceEnd || absenceEnd < absenceStart || pending} onClick={() => absence.mutate(undefined)}>{t(editing ? 'teamwork.updateAbsence' : 'teamwork.addAbsence')}</Button>
            </fieldset>}
            {saved && <p role="status" className="text-sm text-content-secondary">{saved}</p>}
            {(absence.isError || selectCalendar.isError) && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(absence.error ?? selectCalendar.error, t('teamwork.saveFailed'))}</p>}
        </>}
    </details>;
};
