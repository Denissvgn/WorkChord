import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { labelService } from '../../services/labelService';
import type { Label } from '../../types/label';

/** The label lookups of the task list. Neither decides whether the tasks show. */
export const useTaskLabels = () => {
    // feedback-policy: query loading,error,retry,empty - only a label group filter waits for these, in place of the rows; a failure shows a notice with a retry.
    const active = useQuery({ queryKey: ['label-groups'], queryFn: () => labelService.getGroups() });
    // feedback-policy: query loading,error,retry,empty - only the colours of archived labels wait for this; a failure shows a notice with a retry.
    const all = useQuery({ queryKey: ['label-groups', { includeInactive: true }], queryFn: () => labelService.getGroups({ include_inactive: true }) });

    // By slug, from both: an active label keeps its colour without the lookup of all labels.
    const labelsBySlug = useMemo(() => new Map<string, Label>(
        [...active.data ?? [], ...all.data ?? []].flatMap(group => group.labels.map(label => [label.slug, label] as const)),
    ), [active.data, all.data]);

    return { active, all, labelsBySlug };
};
