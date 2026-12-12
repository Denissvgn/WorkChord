"""Models package."""
from app.models.agent import (
    AgentActor,
    AgentHarnessSession,
    AgentIdempotencyRecord,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentRun,
    AgentRunEvent,
    AgentTeamActionReceipt,
    AgentTeamApplyRun,
    AgentTeamManagedObject,
    AgentTeamTopology,
    AgentTeamTopologyMember,
    AgentTaskAssignment,
    ImmutableRoutingAssessmentError,
    TaskEvent,
    TaskRoutingAssessment,
)
from app.models.operating_teams import OperatingTeam, OperatingTeamMember, OperatingTeamEvent
from app.models.calendar import Calendar
from app.models.pm import PMHarnessInstallation, PMHarnessSession, PMProjectOwner
from app.models.autonomy import (
    AgentAutonomyTopology,
    AgentAutonomyTopologyMember,
    AgentObservationJob,
    AgentVerificationEvent,
    AgentVerificationRequirement,
    AgentWorkPackage,
    ImmutableAutonomyEventError,
)
from app.models.database_migration import DatabaseMigrationGate
from app.models.external_link import ExternalLink, ExternalLinkEntityType, ExternalLinkProvider
from app.models.github import GitHubStatusAutomationRule, ProjectGitHubRepository
from app.models.iteration import Iteration
from app.models.label import Label, LabelGroup
from app.models.maintenance import MaintenanceWindow, MaintenanceWindowReceipt
from app.models.outbound_webhook import (
    OutboundDeliveryChannel,
    OutboundWebhookDelivery,
    OutboundWebhookDeliveryStatus,
    OutboundWebhookEvent,
    OutboundWebhookTarget,
)
from app.models.plan_share import PlanShare
from app.models.project import (
    Initiative,
    Project,
    ProjectHealth,
    ProjectMilestone,
    ProjectMilestoneStatus,
    ProjectStatus,
    ProjectUpdateEntry,
)
from app.models.release import (
    Release,
    ReleaseDeployment,
    ReleaseHistoryEntry,
    ReleaseStatus,
    release_tasks,
)
from app.models.request_source import RequestSource, RequestSourceLink, RequestSourceType
from app.models.saved_view import SavedView, SavedViewScope, SavedViewType
from app.models.system_settings import SystemSetting
from app.models.team_member import TeamMember, TeamMemberCapacityAdjustment, TeamMemberProfile, TeamMemberProfileSkill, Vacation
from app.models.template import TemplateType, WorkTemplate
from app.models.task import Task, TaskDependency, TaskStatus
from app.models.task_status_log import TaskStatusLog
from app.models.task_replacement import TaskReplacement
from app.models.task_postponement import TaskPostponement, TaskReactivationRequirement
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.models.routing_qualification import RoutingQualificationKey, RoutingQualificationKeyRevision
from app.models.routing_calibration import RoutingCalibrationContract, RoutingCalibrationContractRevision
from app.models.triage import (
    TriageClassificationSuggestion,
    TriageItem,
    TriageItemStatus,
)
from app.models.user_session import UserSession
from app.models.identity import Principal, IdentitySubject, WorkspaceMembership, ProjectMembership, PrincipalProfileLink, OIDCLoginAttempt, OwnershipTransfer, CommandAudit
from app.models.recovery import ApplicationSnapshot, LegacySnapshotImport, TaskScheduleBaseline, TaskDeletionFence

__all__ = [
    "OperatingTeam", "OperatingTeamMember", "OperatingTeamEvent",
    "PMHarnessInstallation",
    "PMHarnessSession",
    "PMProjectOwner",
    "AgentActor",
    "AgentHarnessSession",
    "AgentIdempotencyRecord",
    "AgentModelBinding",
    "AgentModelCatalogEntry",
    "AgentRun",
    "AgentRunEvent",
    "AgentTeamActionReceipt",
    "AgentTeamApplyRun",
    "AgentTeamManagedObject",
    "AgentTeamTopology",
    "AgentTeamTopologyMember",
    "AgentTaskAssignment",
    "AgentAutonomyTopology",
    "AgentAutonomyTopologyMember",
    "AgentObservationJob",
    "AgentVerificationEvent",
    "AgentVerificationRequirement",
    "AgentWorkPackage",
    "ImmutableAutonomyEventError",
    "ImmutableRoutingAssessmentError",
    "Calendar",
    "DatabaseMigrationGate",
    "ExternalLink",
    "ExternalLinkEntityType",
    "ExternalLinkProvider",
    "GitHubStatusAutomationRule",
    "ProjectGitHubRepository",
    "Iteration",
    "Label",
    "LabelGroup",
    "MaintenanceWindow",
    "MaintenanceWindowReceipt",
    "OutboundDeliveryChannel",
    "OutboundWebhookDelivery",
    "OutboundWebhookDeliveryStatus",
    "OutboundWebhookEvent",
    "OutboundWebhookTarget",
    "PlanShare",
    "Initiative",
    "Project",
    "ProjectHealth",
    "ProjectMilestone",
    "ProjectMilestoneStatus",
    "ProjectStatus",
    "ProjectUpdateEntry",
    "Release",
    "ReleaseDeployment",
    "ReleaseHistoryEntry",
    "ReleaseStatus",
    "release_tasks",
    "RequestSource",
    "RequestSourceLink",
    "RequestSourceType",
    "SavedView",
    "SavedViewScope",
    "SavedViewType",
    "SystemSetting",
    "TeamMember",
    "TeamMemberProfile",
    "TeamMemberProfileSkill",
    "TemplateType",
    "TaskEvent",
    "TaskRoutingAssessment",
    "Vacation",
    "TeamMemberCapacityAdjustment",
    "Task",
    "TaskDependency",
    "TaskStatus",
    "TaskStatusLog",
    "TaskReplacement",
    "TaskPostponement",
    "TaskReactivationRequirement",
    "ModelCard",
    "ModelCardCatalogLink",
    "RoutingQualificationKey",
    "RoutingQualificationKeyRevision",
    "RoutingCalibrationContract",
    "RoutingCalibrationContractRevision",
    "WorkTemplate",
    "TriageClassificationSuggestion",
    "TriageItem",
    "TriageItemStatus",
    "UserSession",
]

from app.models.task_brief import TaskBriefRevision, TaskProgressRecord, TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.models.task_approval import TaskApproval

from app.models import task_acceptance  # Register the derived verdict projection on Task.

from app.models.capacity import PlanningState, ProfileAvailability, ProfileAbsence
from app.models.delivery_dependency import DeliveryDependency
from app.models.discussion import TaskComment, TaskCommentRevision, TaskSubscription, InboxNotification
from app.models.native_connection import NativeConnection
from app.models.delivery_observation import DeliveryObservation
from app.models.execution_usage import ExecutionUsageRecord
from app.models.supplier_quota import (
    IterationModelTarget,
    SupplierAccount,
    SupplierCostAllocation,
    SupplierDispatchHold,
    SupplierLimitNotice,
    SupplierModelSetting,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
    SupplierRunCharge,
    SupplierWeightSample,
)
from app.models.runtime_observation import AgentRuntimeObservation
from app.models.time_entry import TimeEntry, TimeEntryRevision
