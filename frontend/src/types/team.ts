export interface Vacation {
    id: number;
    start_date: string;
    end_date: string;
}

export interface VacationCreate {
    start_date: string;
    end_date: string;
}

export interface VacationImportError {
    row: number;
    message: string;
}

export interface VacationImportResponse {
    imported_count: number;
    skipped_count: number;
    errors: VacationImportError[];
    vacations: Vacation[];
}

export interface TeamMemberProfileSkill {
    id: number;
    profile_id: number;
    skill_key: string;
    skill_name: string;
    category?: string | null;
    level: number;
    interest: number;
    is_weakness: boolean;
    keywords_json: string[];
    notes?: string | null;
    created_at: string;
    updated_at: string;
}

export interface TeamMemberProfileSkillCreate {
    skill_key: string;
    skill_name: string;
    category?: string | null;
    level: number;
    interest: number;
    is_weakness: boolean;
    keywords_json?: string[];
    notes?: string | null;
}

export type TeamMemberProfileSkillUpdate = Partial<TeamMemberProfileSkillCreate>;

export type TeamMemberProfileKind = 'human' | 'agent' | 'hybrid';

export type TeamMemberAssignmentMode =
    | 'ownership'
    | 'execution'
    | 'verification'
    | 'design_handoff';

export interface TeamMemberProfile {
    id: number;
    seed_key?: string | null;
    display_name: string;
    email?: string | null;
    headline?: string | null;
    summary?: string | null;
    notes?: string | null;
    automation_enabled: boolean;
    profile_kind: TeamMemberProfileKind;
    assignment_modes: TeamMemberAssignmentMode[];
    skills: TeamMemberProfileSkill[];
    /** Set on a merged profile: the profile it was merged into. A merged profile takes no new work or links. */
    merged_into_profile_id?: number | null;
    merged_at?: string | null;
    created_at: string;
    updated_at: string;
}

/** One finding of a profile merge preview; a blocking one must be resolved before the merge applies. */
export interface TeamMemberProfileMergeConflict {
    code: string;
    blocking: boolean;
    message: string;
    iteration_id?: number | null;
    iteration_name?: string | null;
    row_ids: number[];
    details: Record<string, unknown>;
}

/** Everything merging one profile into another would move, every conflict, and the revisions to apply it at. */
export interface TeamMemberProfileMergePreview {
    survivor_profile_id: number;
    survivor_name: string;
    source_profile_id: number;
    source_name: string;
    can_apply: boolean;
    conflicts: TeamMemberProfileMergeConflict[];
    rows: { id: number; iteration_id?: number | null; iteration_name?: string | null; name: string; availability_percent: number; vacations: number; adjustments: number }[];
    actors: { id: number; name: string; display_name: string; role: string; enabled: boolean; models: string[]; supplier_account_id?: number | null; live_assignments: number }[];
    tasks: { id: number; title: string; status: string; iteration_id?: number | null; references: ('owner' | 'assignee' | 'reviewer')[] }[];
    tasks_total: number;
    tasks_truncated: boolean;
    owned_project_ids: number[];
    owned_initiative_ids: number[];
    absences: number;
    skills_added: string[];
    skills_kept_on_merged_profile: string[];
    assignment_modes_added: string[];
    models_after: string[];
    models_added: string[];
    seed_key_moves?: string | null;
    merged_profiles_repointed: number[];
    expected_revisions: Record<number, number>;
    preview_digest: string;
}

export interface TeamMemberProfileMergeResult {
    survivor: TeamMemberProfile;
    merged_profile_id: number;
    audit_id: number;
    preview: TeamMemberProfileMergePreview;
}

export interface TeamMemberProfileCompact {
    id: number;
    display_name: string;
    email?: string | null;
    headline?: string | null;
    automation_enabled: boolean;
    profile_kind: TeamMemberProfileKind;
    assignment_modes: TeamMemberAssignmentMode[];
    skills: TeamMemberProfileSkill[];
    /** An enabled agent is bound to this profile; missing from servers that do not report it. */
    agent_connected?: boolean;
}

export interface TeamMemberProfileCreate {
    seed_key?: string | null;
    display_name: string;
    email?: string | null;
    headline?: string | null;
    summary?: string | null;
    notes?: string | null;
    automation_enabled: boolean;
    profile_kind: TeamMemberProfileKind;
    assignment_modes: TeamMemberAssignmentMode[];
}

export interface TeamMemberProfileUpdate {
    display_name?: string;
    email?: string | null;
    headline?: string | null;
    summary?: string | null;
    notes?: string | null;
    automation_enabled?: boolean;
    profile_kind?: TeamMemberProfileKind;
    assignment_modes?: TeamMemberAssignmentMode[];
}

export interface TeamMember {
    id: number;
    iteration_id: number;
    profile_id?: number | null;
    name: string;
    position: string;
    email?: string;
    availability_percent: number;
    professionalism_coefficient: number;
    operational_utilization: number;
    profile?: TeamMemberProfileCompact | null;
    vacations: Vacation[];
    /** Dated adjustments not withdrawn, in date order; given by the iteration team list and the single-row read. */
    active_adjustments?: CapacityAdjustment[];
}

/** A dated replacement of a capacity row's availability percentage. */
export interface CapacityAdjustment {
    id: number | null;
    team_member_id: number;
    start_date: string;
    end_date: string;
    availability_percent: number;
    base_availability_percent: number;
    reason: string;
    active: boolean;
}

export interface TeamMemberOption {
    id: number;
    iteration_id?: number | null;
    iteration_name?: string | null;
    name: string;
    position: string;
    email?: string | null;
}

export interface TeamMemberCreate {
    agent_id?: number;
    name: string;
    position: string;
    email?: string;
    profile_id?: number | null;
    availability_percent: number;
    professionalism_coefficient: number;
    operational_utilization: number;
}

export interface MemberWorkload {
    team_member_id: number;
    name: string;
    capacity_days: number;
    allocated_days: number;
    free_days: number;
    workload_status: 'green' | 'yellow' | 'red';
    workload_percent: number;
    /** Hours are the unit people compare; one day is nominal_day_hours on the member's calendar. */
    capacity_hours?: number;
    allocated_hours?: number;
    free_hours?: number;
    nominal_day_hours?: number;
}

/** Detailed capacity breakdown from GET /team-members/{id}/capacity. */
export interface MemberCapacity {
    team_member_id: number;
    working_days: number;
    vacation_days: number;
    available_days: number;
    effective_days: number;
    adjusted_days: number;
    hours: number;
}

export interface AssigneeRecommendation {
    team_member_id: number;
    name: string;
    position: string;
    profile_id?: number | null;
    score: number;
    confidence: number;
    matched_skills: string[];
    weakness_matches: string[];
    workload_warnings: string[];
    rationale: string;
}
