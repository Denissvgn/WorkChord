/** What each row of Plan's schedule table holds of the calendar. Counts are labelled, so no noun has to agree with a number. */
export const planDaysEnglish = {
    projected: 'Calculated, not saved',
    saved: 'Saved plan',
    tasks: 'Tasks: {{number}}',
    days: 'Occupied working days: {{number}}',
    daysUnknown: 'Occupied working days: unknown',
    withoutDays: 'Tasks without occupied days: {{number}}',
    hoursSaved: 'Effort hours and capacity come from the saved tasks, not from this calculation.',
    outdated: 'The plan changed after this calculation. The rows show the saved plan; calculate again to see the calculated days.',
    why: 'Why days and hours differ',
    whyDays: 'When the scheduler places planned work, it reserves whole days and gives each row one task per day, so many short tasks occupy more days than their hours suggest. A task that waits for another can add waiting days on top; waiting days are not occupied days.',
    whatCounts: 'Tasks are the ones behind the effort hours, without parent tasks. A blocked task or one without dates occupies no day. Planned work occupies only days on which its row has capacity, its own or by supplier quota; absences before the iteration starts are not taken into account.',
    counted: 'Counted: planned, in progress, and implemented until it is accepted. Implemented work keeps its days.',
    notCounted: 'Not counted: accepted, postponed, deferred and canceled.',
    readFailed: 'Tasks and occupied days could not be loaded.',
};
