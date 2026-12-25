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
    whyDays: 'The scheduler reserves whole days, one task per day for each person or agent, so many short tasks occupy more days than their hours suggest. A task that waits for another can add waiting days on top; waiting days are not occupied days.',
    whatCounts: 'Tasks are the ones behind the effort hours, without parent tasks. A blocked task or one without dates occupies no day. Implemented work keeps its days until it is accepted; accepted, postponed, deferred and canceled tasks are not counted.',
};
