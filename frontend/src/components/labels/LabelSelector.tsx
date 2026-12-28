import { useMemo, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Plus, X } from 'lucide-react';
import { Button } from '../common/Button';
import { useTranslation } from 'react-i18next';
import { labelService } from '../../services/labelService';
import type { Label } from '../../types/label';
import { labelDisplay, labelGroupDisplay } from '../../i18n/seedDisplay';
import { QueryLoadingState } from '../feedback/QueryState';
import { LabelChip } from './LabelChip';
import { LabelLookupNotice } from './LabelLookupNotice';
import { lookupFailed, retryOf, useFocusWhenRemoved } from './labelLookups';

import { Select } from '../../components/common/Select';
import { RequiredIndicator } from '../common/Input';
interface LabelSelectorProps {
    value: string[];
    onChange: (labels: string[]) => void;
    label?: string;
    placeholder?: string;
    allowCustom?: boolean;
    className?: string;
    /** Marks the field as required in its label. */
    required?: boolean;
    /** A refusal or validation message shown under the field. */
    error?: string;
}

type LabelOption = Label & {
    groupName: string;
};

const flattenLabels = (groups: Awaited<ReturnType<typeof labelService.getGroups>>): LabelOption[] => (
    groups.flatMap(group => group.labels.map(label => ({
        ...label,
        name: labelDisplay(label).name,
        groupName: labelGroupDisplay(group).name,
    })))
);

const mergeLabels = (current: string[], incoming: string) => {
    const trimmed = incoming.trim();
    if (!trimmed) return current;
    const existing = new Set(current.map(label => label.toLowerCase()));
    if (existing.has(trimmed.toLowerCase())) return current;
    return [...current, trimmed];
};

export const LabelSelector = ({
    value,
    onChange,
    label,
    placeholder,
    allowCustom = true,
    className,
    required = false,
    error,
}: LabelSelectorProps) => {
    const { t } = useTranslation();
    const resolvedLabel = label ?? t('surfaces.labelSelector.labels');
    const resolvedPlaceholder = placeholder ?? t('surfaces.labelSelector.addCustomLabel');
    const [selectedSuggestion, setSelectedSuggestion] = useState('');
    const [customLabel, setCustomLabel] = useState('');

    const activeGroupsQuery = useQuery({
        queryKey: ['label-groups', { includeInactive: false }],
        queryFn: () => labelService.getGroups(),
    });

    const allGroupsQuery = useQuery({
        queryKey: ['label-groups', { includeInactive: true }],
        queryFn: () => labelService.getGroups({ include_inactive: true }),
    });

    const activeGroups = useMemo(() => activeGroupsQuery.data ?? [], [activeGroupsQuery.data]);
    const allGroups = useMemo(() => allGroupsQuery.data ?? [], [allGroupsQuery.data]);
    // Only the active labels are needed to add one; the lookup of all labels never turns the select off.
    const activeMissing = activeGroupsQuery.data === undefined;
    const optionsLoading = [activeGroupsQuery, allGroupsQuery].some(query => query.isLoading && query.errorUpdateCount === 0);
    const selectRef = useRef<HTMLSelectElement>(null);
    const focusSelect = useFocusWhenRemoved(selectRef);

    // Not memoised: the names follow the language, which a memo keyed on the groups would not see change.
    const activeLabels = flattenLabels(activeGroups);
    // An active label keeps its name and colour without the lookup of all labels.
    const labelsBySlug = new Map<string, LabelOption>(
        [...activeLabels, ...flattenLabels(allGroups)].map(option => [option.slug, option]),
    );

    const selectedValues = value ?? [];
    const availableLabels = activeLabels.filter(option => !selectedValues.includes(option.slug));
    // The lookup of all labels matters only for a selected label that is not among the active ones.
    const unnamedSelected = !activeMissing && selectedValues.some(slug => !activeLabels.some(option => option.slug === slug));
    const failure = lookupFailed(activeGroupsQuery)
        ? t('queryFeedback.optionLoadFailed')
        : lookupFailed(allGroupsQuery) && unnamedSelected ? t('taskLabels.editorArchived') : null;

    const addLabel = (slug: string) => {
        onChange(mergeLabels(selectedValues, slug));
        setSelectedSuggestion('');
    };

    const addCustomLabel = () => {
        if (!customLabel.trim()) return;
        const next = mergeLabels(selectedValues, customLabel);
        onChange(next);
        setCustomLabel('');
    };

    const removeLabel = (slug: string) => {
        onChange(selectedValues.filter(labelSlug => labelSlug !== slug));
    };

    return (
        <div className={className}>
            {resolvedLabel && (
                <label className="block text-sm font-medium text-content-primary mb-1">
                    {resolvedLabel}
                    {required && <RequiredIndicator />}
                </label>
            )}

            {optionsLoading && <QueryLoadingState className="mb-2 min-h-16 py-3" />}
            {failure && (
                <LabelLookupNotice
                    className="mb-2"
                    message={failure}
                    {...retryOf([activeGroupsQuery, allGroupsQuery])}
                    onLeaveWithFocus={focusSelect}
                />
            )}

            {selectedValues.length > 0 && (
                <div className="mb-2 flex flex-wrap gap-2">
                    {selectedValues.map(slug => {
                        const option = labelsBySlug.get(slug);
                        const isArchived = option ? !option.is_active || option.group?.is_active === false : false;
                        return (
                            <LabelChip key={slug} color={option?.color} size="md">
                                <span>{option ? labelDisplay(option).name : slug}</span>
                                {option && option.slug !== option.name && (
                                    <span className="text-xs">{option.slug}</span>
                                )}
                                {isArchived && (
                                    <span className="rounded-full bg-surface-subtle px-1.5 py-0.5 text-wc-micro font-medium text-content-secondary">
                                        {t('surfaces.labelSelector.archived')}
                                    </span>
                                )}
                                <Button
                                    type="button"
                                    onClick={() => removeLabel(slug)}
                                    className="rounded-full p-0.5 text-content-secondary hover:bg-surface-card/70 hover:text-content-primary"
                                    aria-label={t('surfaces.labelSelector.removeLabel', { label: option ? labelDisplay(option).name : slug })} title={t('surfaces.labelSelector.removeLabel', { label: option ? labelDisplay(option).name : slug })}
                                 variant="secondary">
                                    <X className="h-3 w-3" aria-hidden="true" />
                                </Button>
                            </LabelChip>
                        );
                    })}
                </div>
            )}

            <div className="grid grid-cols-1 gap-2 sm:grid-cols-[minmax(0,1fr)_auto]">
                <Select
                    ref={selectRef}
                    aria-label={t('surfaces.labelSelector.addGovernedLabel')}
                    disabled={activeMissing}
                    value={selectedSuggestion}
                    onChange={event => {
                        const slug = event.target.value;
                        if (slug) addLabel(slug);
                    }}
                    className="w-full rounded-md border border-border-strong bg-surface-card px-3 py-2 text-sm shadow-xs focus:outline-hidden focus:ring-1 focus:ring-focus"
                >
                    <option value="">{t('surfaces.labelSelector.addGovernedLabel')}</option>
                    {availableLabels.map(option => (
                        <option key={option.slug} value={option.slug}>
                            {option.name} · {option.groupName}
                        </option>
                    ))}
                </Select>

                {allowCustom && (
                    <div className="flex min-w-0 gap-2">
                        <input
                            type="text"
                            aria-label={t('surfaces.labelSelector.addCustomLabel')}
                            value={customLabel}
                            onChange={event => setCustomLabel(event.target.value)}
                            onKeyDown={event => {
                                if (event.key === 'Enter') {
                                    event.preventDefault();
                                    addCustomLabel();
                                }
                            }}
                            placeholder={resolvedPlaceholder}
                            className="min-w-0 flex-1 rounded-md border border-border-strong px-3 py-2 text-sm shadow-xs focus:outline-hidden focus:ring-1 focus:ring-focus"
                        />
                        <Button
                            type="button"
                            variant="secondary"
                            onClick={addCustomLabel}
                            aria-label={t('surfaces.labelSelector.addCustomLabel')}
                        >
                            <Plus className="h-4 w-4" aria-hidden="true" />
                        </Button>
                    </div>
                )}
            </div>
            {error && <p className="field-error mt-1" role="alert">{error}</p>}
        </div>
    );
};
