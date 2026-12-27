import i18n from './i18n';
import type { GitHubStatusAutomationRule } from '../types/github';
import type { Label } from '../types/label';
import type { SavedView, SavedViewDashboardCard } from '../types/savedView';
import type { WorkTemplate } from '../types/template';

interface TemplateSeedBaseline {
    name: string;
    description: string;
    default_title: string;
    default_description: string;
    default_checklist: string[];
}

// Mirrors the built-in template seed in backend/app/services/template_service.py. A stored value is localized only when it
// still equals this text, so keep both in step (seedDisplay.test.ts checks this against the backend source).
export const templateBaselines: Record<string, TemplateSeedBaseline> = {
    task_feature: {
        name: 'Feature',
        description: 'Default template for new product capability work.',
        default_title: 'Implement feature',
        default_description: 'Define the user-facing behavior, implement the feature, and verify the outcome.',
        default_checklist: ['Confirm acceptance criteria', 'Implement the scoped behavior', 'Add or update tests'],
    },
    task_bug: {
        name: 'Bug',
        description: 'Default template for defect investigation and fixes.',
        default_title: 'Fix bug',
        default_description: 'Reproduce the defect, identify the cause, implement the fix, and verify the regression path.',
        default_checklist: ['Reproduce', 'Fix', 'Verify'],
    },
    task_technical_task: {
        name: 'Technical task',
        description: 'Default template for maintenance, refactoring, or internal engineering work.',
        default_title: 'Complete technical task',
        default_description: 'Make the internal change while preserving existing behavior and tests.',
        default_checklist: ['Confirm scope', 'Make the change', 'Run relevant checks'],
    },
    task_risk_blocker: {
        name: 'Risk / blocker',
        description: 'Default template for urgent work that blocks delivery or reduces major risk.',
        default_title: 'Resolve blocker',
        default_description: 'Describe the blocked outcome, current impact, mitigation plan, and owner.',
        default_checklist: ['Identify impacted work', 'Choose mitigation', 'Confirm unblock criteria'],
    },
    task_release_task: {
        name: 'Release task',
        description: 'Default template for release preparation and verification.',
        default_title: 'Prepare release task',
        default_description: 'Complete the release step and verify the release criteria before handoff.',
        default_checklist: ['Confirm release scope', 'Complete release step', 'Verify outcome'],
    },
    task_agent_ready: {
        name: 'Agent-ready task',
        description: 'Default template for scoped work that an agent can execute safely.',
        default_title: 'Agent-ready task',
        default_description: [
            '## Goal',
            'State the observable outcome and why it matters.',
            '',
            '## Context and sources',
            'Link the request, relevant files or records, prior decisions, and known evidence.',
            '',
            '## Scope',
            'List the changes or investigation that belong to this task.',
            '',
            '## Out of scope',
            'Name adjacent work the worker must report instead of absorbing.',
            '',
            '## Constraints and risks',
            'Record compatibility, security, migration, rollout, timing, and access limits.',
            '',
            '## Expected deliverables',
            'Name the files, records, artifacts, or decisions that must exist.',
            '',
            '## Acceptance criteria',
            '- State independently checkable completion criteria.',
            '',
            '## Verification',
            'List commands, checks, reviewer expectations, and required evidence.',
            '',
            '## Dependencies and inputs',
            'Name predecessor tasks, external inputs, and satisfied-state requirements.',
            '',
            '## Handoff and escalation',
            'Name the reviewer and conditions that require PM or human input.',
        ].join('\n'),
        default_checklist: [
            'Complete every required task-brief section',
            'Confirm definition-ready before assignment',
            'Record reviewer and verification evidence',
        ],
    },
    triage_customer_request: {
        name: 'Customer request',
        description: 'Default template for customer-originated intake.',
        default_title: 'Customer request',
        default_description: 'Capture the customer need, source context, impact, and expected outcome.',
        default_checklist: ['Link source conversation', 'Identify affected customer', 'Clarify expected outcome'],
    },
};

export const labelGroupBaselines: Record<string, { name: string; description: string }> = {
    group_type: { name: 'Type', description: 'Work classification labels.' },
    group_area: { name: 'Area', description: 'Product or engineering area labels.' },
    group_risk: { name: 'Risk', description: 'Delivery risk and review labels.' },
    group_source: { name: 'Source', description: 'Intake origin labels.' },
    group_capability: { name: 'Capability', description: 'Agent capability labels.' },
};

export const labelBaselines: Record<string, string> = {
    label_feature: 'Feature',
    label_bug: 'Bug',
    label_chore: 'Chore',
    label_incident: 'Incident',
    label_research: 'Research',
    label_release: 'Release',
    label_request: 'Request',
    label_backend: 'Backend',
    label_frontend: 'Frontend',
    label_scheduling: 'Scheduling',
    label_analytics: 'Analytics',
    label_integrations: 'Integrations',
    label_blocked: 'Blocked',
    label_risky: 'Risky',
    label_needs_review: 'Needs review',
    label_customer: 'Customer',
    label_internal: 'Internal',
    label_agent: 'Agent',
    label_import: 'Import',
    label_cap_docs: 'Docs',
    label_cap_code: 'Code',
    label_cap_test: 'Test',
    label_cap_research: 'Research',
};

// Mirrors CAPABILITY_LABEL_DESCRIPTIONS in the backend label service (seedDisplay.test.ts checks this against the
// backend source). A description is localized only while it equals this text, so an edited one stays as it was written.
export const labelDescriptionBaselines: Record<string, string> = {
    label_cap_code: 'Readiness category only; exact routing requires one or more explicit profile skills: backend-go, backend-python, backend-rust, frontend-react, mcp-agent-api.',
    label_cap_docs: 'Readiness category only; exact routing requires one or more explicit profile skills: documentation, status-reporting.',
    label_cap_research: 'Readiness category only; exact routing requires one or more explicit profile skills: agent-discovery-triage, planning-intake.',
    label_cap_test: 'Readiness category only; exact routing requires one or more explicit profile skills: data-integrity-review, quality-verification, security-review.',
};

export const savedViewBaselines: Record<string, { name: string; description: string }> = {
    triage_needs_triage: { name: 'Needs triage', description: 'New requests that need review.' },
    tasks_unassigned: { name: 'Unassigned', description: 'Tasks without an assignee.' },
    tasks_blocked: { name: 'Blocked', description: 'Tasks with a reported blocker.' },
    tasks_overdue: { name: 'Iteration overflow', description: 'Tasks forecast to finish after the iteration ends.' },
    tasks_high_priority: { name: 'High priority', description: 'Priority 1 tasks.' },
    tasks_ready_for_agent: { name: 'Ready for agent', description: 'Tasks that satisfy explicit agent-readiness criteria.' },
    tasks_active_this_iteration: { name: 'Active this iteration', description: 'Active tasks in the selected iteration.' },
    tasks_verification_required: { name: 'Verification required', description: 'Resolved tasks waiting for an independent reviewer.' },
    tasks_executing: { name: 'Executing', description: 'Active work that someone is carrying out now.' },
    triage_agent_discovery: { name: 'Agent discoveries', description: 'Out-of-scope work that agents reported, for the PM to review.' },
    projects_at_risk: { name: 'At risk projects', description: 'Projects with at-risk health.' },
};

// Descriptions that a tagged release seeded and a later one replaced. A server that has not run its repair step, or
// that is older than this client, still sends them. Keep equal to RETIRED_SEED_DESCRIPTIONS in the backend saved view
// service (seedDisplay.test.ts checks this against the backend source).
export const retiredSavedViewDescriptions: Record<string, string[]> = {
    triage_needs_triage: ['New intake items that need review.'],
    tasks_unassigned: ['Tasks without an assigned owner.'],
    tasks_overdue: ['Work forecast beyond its iteration boundary; this retains the legacy view predicate.'],
    tasks_verification_required: ['Resolved tasks waiting for independent verification.'],
    tasks_executing: ['Active work requiring execution supervision.'],
    triage_agent_discovery: ['Out-of-scope work reported by execution agents for PM review.'],
};

export const githubRuleBaselines = [
    {
        seedKey: 'pr_opened_starts_work',
        name: 'PR opened starts work',
        description: 'When a linked pull request opens, move a planned task to active.',
        github_event_type: 'github_pr_opened',
        from_status: 'planned',
        target_status: 'active',
        reason_template: 'GitHub automation: {github_event_type} for {repo} PR #{pr_number}',
    },
    {
        seedKey: 'pr_merged_resolves_work',
        name: 'PR merged resolves work',
        description: 'When a linked pull request is merged, move an active task to resolved.',
        github_event_type: 'github_pr_merged',
        from_status: 'active',
        target_status: 'resolved',
        reason_template: 'GitHub automation: {github_event_type} for {repo} PR #{pr_number}',
    },
];

const seedText = (key: string, fallback: string) => (
    i18n.t(`seedDisplay.${key}`, { defaultValue: fallback })
);

const localizeIfBaseline = (value: string | null | undefined, baseline?: string, key?: string) => (
    value && baseline && key && value === baseline ? seedText(key, value) : value
);

// The embedded group on a label carries only id, key, name and colour, so a seeded group is recognised by its key.
const labelGroupSeedKeyByKey: Record<string, string> = {
    type: 'group_type',
    area: 'group_area',
    risk: 'group_risk',
    source: 'group_source',
    capability: 'group_capability',
};

export const labelGroupDisplay = (group: { seed_key?: string | null; key?: string; name: string; description?: string | null }) => {
    const seedKey = group.seed_key ?? (group.key ? labelGroupSeedKeyByKey[group.key] : undefined);
    const baseline = seedKey ? labelGroupBaselines[seedKey] : undefined;
    return {
        name: localizeIfBaseline(group.name, baseline?.name, `labelGroups.${seedKey}.name`) ?? group.name,
        description: localizeIfBaseline(group.description, baseline?.description, `labelGroups.${seedKey}.description`) ?? group.description,
    };
};

export const labelDisplay = (label: Label | { seed_key?: string | null; name: string; description?: string | null }) => {
    // The API writes some seed keys with hyphens (for example label_needs-review); the bundle keys use underscores.
    const seedKey = label.seed_key?.replace(/-/g, '_');
    const baseline = seedKey ? labelBaselines[seedKey] : undefined;
    return {
        name: localizeIfBaseline(label.name, baseline, `labels.${seedKey}.name`) ?? label.name,
        description: localizeIfBaseline(label.description, seedKey ? labelDescriptionBaselines[seedKey] : undefined, `labels.${seedKey}.description`) ?? label.description,
    };
};

export const templateDisplay = (template: WorkTemplate) => {
    const baseline = template.seed_key ? templateBaselines[template.seed_key] : undefined;
    return {
        name: localizeIfBaseline(template.name, baseline?.name, `templates.${template.seed_key}.name`) ?? template.name,
        description: localizeIfBaseline(template.description, baseline?.description, `templates.${template.seed_key}.description`) ?? template.description,
        default_title: localizeIfBaseline(template.default_title, baseline?.default_title, `templates.${template.seed_key}.default_title`) ?? template.default_title,
        default_description: localizeIfBaseline(template.default_description, baseline?.default_description, `templates.${template.seed_key}.default_description`) ?? template.default_description,
        default_checklist: template.default_checklist.map((item, index) => (
            baseline?.default_checklist[index] === item
                ? seedText(`templates.${template.seed_key}.default_checklist.${index}`, item)
                : item
        )),
    };
};

export const savedViewDisplay = (view: SavedView | SavedViewDashboardCard) => {
    const baseline = view.seed_key ? savedViewBaselines[view.seed_key] : undefined;
    // An untouched earlier default reads as the current one. Only that view's own earlier texts count.
    const isRetired = Boolean(view.seed_key && view.description
        && retiredSavedViewDescriptions[view.seed_key]?.includes(view.description));
    const description = isRetired ? baseline?.description : view.description;
    return {
        name: localizeIfBaseline(view.name, baseline?.name, `savedViews.${view.seed_key}.name`) ?? view.name,
        description: localizeIfBaseline(description, baseline?.description, `savedViews.${view.seed_key}.description`) ?? description,
    };
};

export const githubRuleDisplay = (rule: GitHubStatusAutomationRule) => {
    const baseline = githubRuleBaselines.find(candidate => (
        rule.name === candidate.name &&
        rule.description === candidate.description &&
        rule.github_event_type === candidate.github_event_type &&
        rule.from_status === candidate.from_status &&
        rule.target_status === candidate.target_status &&
        rule.reason_template === candidate.reason_template
    ));
    return {
        name: localizeIfBaseline(rule.name, baseline?.name, `githubRules.${baseline?.seedKey}.name`) ?? rule.name,
        description: localizeIfBaseline(rule.description, baseline?.description, `githubRules.${baseline?.seedKey}.description`) ?? rule.description,
        reason_template: localizeIfBaseline(rule.reason_template, baseline?.reason_template, `githubRules.${baseline?.seedKey}.reason_template`) ?? rule.reason_template,
    };
};
