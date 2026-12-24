"""Team API router."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.not_found import is_plain_lookup_error
from app.database import get_db
from app.schemas.team import (
    TeamMemberCreate, TeamMemberUpdate, TeamMemberResponse, TeamMemberDetailResponse,
    TeamMemberOptionResponse,
    VacationCreate, VacationResponse, MemberCapacity, MemberWorkload,
    VacationImportRequest, VacationImportResponse,
    TeamImportRequest, TeamImportResponse,
    TeamMemberProfileCreate, TeamMemberProfileResponse,
    TeamMemberProfileSkillCreate, TeamMemberProfileSkillResponse,
    TeamMemberProfileSkillUpdate, TeamMemberProfileUpdate,
    CapacityAdjustmentCommand, CapacityAdjustmentResponse, CapacityAdjustmentResult,
    CapacityTransferCommand, CapacityTransferRecord, CapacityTransferResult, CapacityTransferWithdrawal,
    TeamMemberProfileSeedKeyBind,
    TeamMemberProfileMerge, TeamMemberProfileMergePreview, TeamMemberProfileMergeResult,
)
from app.schemas.team import AgentDeletionPreview, BindingCleanupPreview, ModelCleanupPreview, TeamCleanupConfirmation, TeamCleanupPreview
from app.schemas.common import MessageResponse
from app.http_authority import require_workspace_admin
from app.routers.revision_headers import (
    CLEANUP_CONTEXT, HEADER_CONTEXT, HEADER_OR_BODY_CONTEXT,
    MERGE_CROSS_CHECK, PREVIEW_CONTEXT,
)
from app.services.profile_merge_service import ProfileMergeService
from app.services.team_service import TeamService

from app.routers import operating_teams

router = APIRouter()
router.include_router(operating_teams.router)


async def get_team_service(db: Annotated[AsyncSession, Depends(get_db, scope="function")]) -> TeamService:
    """Dependency for team service."""
    return TeamService(db)


@router.get(
    "/iterations/{iteration_id}/team",
    response_model=list[TeamMemberDetailResponse]
)
async def get_team_members(
    iteration_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Get all team members for an iteration, each with its active dated adjustments."""
    members = await service.get_by_iteration(iteration_id)
    await service.attach_active_adjustments(members)
    return members


async def cleanup_operator(db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    from app.authority import AuthorityError
    from app.http_authority import require_workspace_admin_authority
    from app.routers.agent import workspace_admin_actor

    authority = require_workspace_admin_authority(db.info.get("authority"))
    if authority.kind == "agent":
        raise AuthorityError("operator_required", "Team cleanup requires a workspace operator.")
    return await workspace_admin_actor(db, authority)


@router.get("/team-directory/cleanup", response_model=TeamCleanupPreview)
async def preview_team_cleanup(
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.team_cleanup import observe_team_cleanup
    preview, _, _ = await observe_team_cleanup(db, operator)
    return preview


@router.post(
    "/team-directory/cleanup", response_model=TeamCleanupPreview,
    dependencies=[CLEANUP_CONTEXT],
)
async def clean_team_directory(
    confirmation: TeamCleanupConfirmation,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.team_cleanup import apply_team_cleanup
    return await apply_team_cleanup(db, operator, confirmation)


@router.get("/team-directory/agents/{actor_id}/deletion", response_model=AgentDeletionPreview)
async def preview_agent_deletion(
    actor_id: int,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.agent_deletion import agent_deletion
    return await agent_deletion(db, actor_id)


@router.post("/team-directory/agents/{actor_id}/deletion", response_model=AgentDeletionPreview)
async def delete_disabled_agent(
    actor_id: int,
    confirmation: TeamCleanupConfirmation,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.agent_deletion import agent_deletion
    return await agent_deletion(db, actor_id, confirmation)


@router.post("/team-directory/agents/{actor_id}/archive", response_model=AgentDeletionPreview)
async def archive_disabled_agent(
    actor_id: int,
    confirmation: TeamCleanupConfirmation,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.agent_deletion import agent_deletion
    return await agent_deletion(db, actor_id, confirmation, operation="archive")


@router.get("/team-directory/model-cleanup", response_model=ModelCleanupPreview)
async def preview_model_cleanup(
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.model_catalog_cleanup import model_cleanup
    return await model_cleanup(db)


@router.post("/team-directory/model-cleanup", response_model=ModelCleanupPreview)
async def apply_model_cleanup(
    confirmation: TeamCleanupConfirmation,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.model_catalog_cleanup import model_cleanup
    return await model_cleanup(db, confirmation)


@router.get("/team-directory/binding-cleanup", response_model=BindingCleanupPreview)
async def preview_binding_cleanup(
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.model_binding_cleanup import binding_cleanup
    return await binding_cleanup(db)


@router.post("/team-directory/binding-cleanup", response_model=BindingCleanupPreview)
async def apply_binding_cleanup(
    confirmation: TeamCleanupConfirmation,
    operator: Annotated[object, Depends(cleanup_operator)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    from app.services.model_binding_cleanup import binding_cleanup
    return await binding_cleanup(db, confirmation)


@router.get("/employees/unique", response_model=list[dict])
async def get_unique_employees(
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Get unique employees from all iterations for reuse."""
    return await service.get_all_unique_members()


@router.get("/team-members", response_model=list[TeamMemberOptionResponse])
async def list_team_member_options(
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """List all team members for owner and assignee selectors."""
    return await service.list_member_options()


@router.get("/team-member-profiles", response_model=list[TeamMemberProfileResponse])
async def list_team_member_profiles(
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """List reusable capability profiles."""
    return await service.list_profiles()


@router.post(
    "/team-member-profiles",
    response_model=TeamMemberProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_team_member_profile(
    data: TeamMemberProfileCreate,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Create a reusable capability profile."""
    return await service.create_profile(data)


@router.get("/team-member-profiles/{profile_id}", response_model=TeamMemberProfileResponse)
async def get_team_member_profile(
    profile_id: int,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Get a reusable capability profile."""
    profile = await service.get_profile(profile_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile with id {profile_id} not found",
        )
    return profile


@router.put(
    "/team-member-profiles/{profile_id}", response_model=TeamMemberProfileResponse,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def update_team_member_profile(
    profile_id: int,
    data: TeamMemberProfileUpdate,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Update a reusable capability profile."""
    profile = await service.update_profile(profile_id, data)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile with id {profile_id} not found",
        )
    return profile


@router.post("/team-member-profiles/{profile_id}/seed-key", response_model=TeamMemberProfileResponse)
async def bind_team_member_profile_seed_key(
    profile_id: int,
    data: TeamMemberProfileSeedKeyBind,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Operator-only: bind a seed key once to an existing profile that has none."""
    profile = await service.bind_profile_seed_key(profile_id, data)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile with id {profile_id} not found",
        )
    return profile


@router.get(
    "/team-member-profiles/{profile_id}/merge-preview",
    response_model=TeamMemberProfileMergePreview,
    dependencies=[Depends(require_workspace_admin)],
)
async def preview_team_member_profile_merge(
    profile_id: int,
    source_profile_id: Annotated[int, Query(gt=0)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Operator-only: everything merging the source profile into this one would move, and every conflict."""
    try:
        return await ProfileMergeService(db).preview(profile_id, source_profile_id)
    except LookupError as error:
        if not is_plain_lookup_error(error):
            raise
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.post(
    "/team-member-profiles/{profile_id}/merge",
    response_model=TeamMemberProfileMergeResult,
    dependencies=[Depends(require_workspace_admin), MERGE_CROSS_CHECK],
)
async def merge_team_member_profile(
    profile_id: int,
    data: TeamMemberProfileMerge,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Operator-only: merge the source profile into this one, as previewed; the source stays as a tombstone."""
    try:
        result = await ProfileMergeService(db).merge(profile_id, data)
    except LookupError as error:
        if not is_plain_lookup_error(error):
            raise
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    survivor = await TeamService(db).get_profile(result["survivor_id"])
    return TeamMemberProfileMergeResult(
        survivor=survivor, merged_profile_id=result["merged_profile_id"], audit_id=result["audit_id"],
        preview=result["preview"])


@router.delete(
    "/team-member-profiles/{profile_id}", response_model=MessageResponse,
    dependencies=[HEADER_CONTEXT],
)
async def delete_team_member_profile(
    profile_id: int,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Delete a reusable capability profile and detach linked team members."""
    deleted = await service.delete_profile(profile_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile with id {profile_id} not found",
        )
    return MessageResponse(message=f"Team member profile {profile_id} deleted", success=True)


@router.post(
    "/team-member-profiles/{profile_id}/skills",
    response_model=TeamMemberProfileSkillResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def create_team_member_profile_skill(
    profile_id: int,
    data: TeamMemberProfileSkillCreate,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Add a skill or weakness to a reusable capability profile."""
    skill = await service.add_profile_skill(profile_id, data)
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile with id {profile_id} not found",
        )
    return skill


@router.put(
    "/team-member-profiles/{profile_id}/skills/{skill_id}",
    response_model=TeamMemberProfileSkillResponse,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def update_team_member_profile_skill(
    profile_id: int,
    skill_id: int,
    data: TeamMemberProfileSkillUpdate,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Update a skill or weakness on a reusable capability profile."""
    skill = await service.update_profile_skill(profile_id, skill_id, data)
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile skill with id {skill_id} not found",
        )
    return skill


@router.delete(
    "/team-member-profiles/{profile_id}/skills/{skill_id}",
    response_model=MessageResponse,
    dependencies=[HEADER_CONTEXT],
)
async def delete_team_member_profile_skill(
    profile_id: int,
    skill_id: int,
    service: Annotated[TeamService, Depends(get_team_service)],
):
    """Delete a skill or weakness from a reusable capability profile."""
    deleted = await service.delete_profile_skill(profile_id, skill_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member profile skill with id {skill_id} not found",
        )
    return MessageResponse(message=f"Team member profile skill {skill_id} deleted", success=True)


@router.post(
    "/iterations/{iteration_id}/team",
    response_model=TeamMemberResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def create_team_member(
    iteration_id: int,
    data: TeamMemberCreate,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Add a team member to an iteration."""
    try:
        member = await service.create(iteration_id, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    return await service.get_by_id(member.id)


@router.get("/team-members/{member_id}", response_model=TeamMemberDetailResponse)
async def get_team_member(
    member_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Get team member by ID, with its active dated adjustments."""
    member = await service.get_by_id(member_id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    await service.attach_active_adjustments([member])
    return member


@router.put(
    "/team-members/{member_id}", response_model=TeamMemberResponse,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def update_team_member(
    member_id: int,
    data: TeamMemberUpdate,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Update a team member."""
    try:
        member = await service.update(member_id, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return member


@router.delete(
    "/team-members/{member_id}", response_model=MessageResponse,
    dependencies=[HEADER_CONTEXT],
)
async def delete_team_member(
    member_id: int,
    service: Annotated[TeamService, Depends(get_team_service)],
    unused_only: bool = False,
):
    """Delete a team member. Set unused_only to refuse removal of a referenced allocation."""
    deleted = await service.delete(member_id, unused_only=unused_only)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return MessageResponse(message=f"Team member {member_id} deleted", success=True)


@router.get(
    "/team-members/{member_id}/capacity-adjustments",
    response_model=list[CapacityAdjustmentResponse],
)
async def list_capacity_adjustments(
    member_id: int,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    include_withdrawn: bool = False,
):
    """List a capacity row's dated adjustments; include withdrawn ones to read their history."""
    from app.services.capacity_adjustments import CapacityAdjustmentService
    return await CapacityAdjustmentService(db).list_adjustments(member_id, include_withdrawn=include_withdrawn)


@router.post(
    "/team-members/{member_id}/capacity-adjustments/preview",
    response_model=CapacityAdjustmentResult,
    dependencies=[PREVIEW_CONTEXT],
)
async def preview_capacity_adjustment(
    member_id: int,
    data: CapacityAdjustmentCommand,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Show effective capacity on the changed dates without changing anything."""
    from app.services.capacity_adjustments import CapacityAdjustmentService
    return await CapacityAdjustmentService(db).preview(member_id, data)


@router.post(
    "/team-members/{member_id}/capacity-adjustments",
    response_model=CapacityAdjustmentResult,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def apply_capacity_adjustment(
    member_id: int,
    data: CapacityAdjustmentCommand,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Record or withdraw dated adjustments. Send the member context's complete X-Expected-Revisions."""
    from app.services.capacity_adjustments import CapacityAdjustmentService
    return await CapacityAdjustmentService(db).apply(member_id, data)


@router.post(
    "/team-capacity-transfers/preview", response_model=CapacityTransferResult,
    dependencies=[PREVIEW_CONTEXT],
)
async def preview_capacity_transfer(
    data: CapacityTransferCommand,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Show every row's effective capacity with a temporary transfer without changing anything."""
    from app.services.capacity_transfers import CapacityTransferService
    return await CapacityTransferService(db).preview(data)


@router.post(
    "/team-capacity-transfers", response_model=CapacityTransferResult,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def apply_capacity_transfer(
    data: CapacityTransferCommand,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Lend capacity between rows of one person until a return date. Send the preview's complete X-Expected-Revisions."""
    from app.services.capacity_transfers import CapacityTransferService
    return await CapacityTransferService(db).apply(data)


@router.get("/team-capacity-transfers/{group_token}", response_model=CapacityTransferRecord)
async def get_capacity_transfer(
    group_token: Annotated[str, Path(max_length=36)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Read every row of one capacity transfer and whether it is still active."""
    from app.services.capacity_transfers import CapacityTransferService
    return await CapacityTransferService(db).get(group_token)


@router.post(
    "/team-capacity-transfers/{group_token}/withdraw/preview", response_model=CapacityTransferResult,
    dependencies=[PREVIEW_CONTEXT],
)
async def preview_capacity_transfer_withdrawal(
    group_token: Annotated[str, Path(max_length=36)],
    data: CapacityTransferWithdrawal,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Show the capacity every row of a transfer gets back without changing anything."""
    from app.services.capacity_transfers import CapacityTransferService
    return await CapacityTransferService(db).preview_withdrawal(group_token, data)


@router.post(
    "/team-capacity-transfers/{group_token}/withdraw", response_model=CapacityTransferResult,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def withdraw_capacity_transfer(
    group_token: Annotated[str, Path(max_length=36)],
    data: CapacityTransferWithdrawal,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Return the lent capacity of every row of a transfer together; elapsed dates keep it."""
    from app.services.capacity_transfers import CapacityTransferService
    return await CapacityTransferService(db).withdraw(group_token, data)


@router.get("/team-members/{member_id}/capacity", response_model=MemberCapacity)
async def get_member_capacity(
    member_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Calculate capacity for a team member."""
    capacity = await service.calculate_capacity(member_id)
    if not capacity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return capacity


@router.get("/team-members/{member_id}/workload", response_model=MemberWorkload)
async def get_member_workload(
    member_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Get workload information for a team member."""
    workload = await service.get_workload(member_id)
    if not workload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return workload


@router.get(
    "/team-members/{member_id}/vacations",
    response_model=list[VacationResponse]
)
async def get_vacations(
    member_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Get vacations for a team member."""
    member = await service.get_by_id(member_id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return member.vacations


@router.post(
    "/team-members/{member_id}/vacations",
    response_model=VacationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def add_vacation(
    member_id: int,
    data: VacationCreate,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Add vacation for a team member."""
    vacation = await service.add_vacation(member_id, data)
    if not vacation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team member with id {member_id} not found"
        )
    return vacation


@router.delete(
    "/vacations/{vacation_id}", response_model=MessageResponse,
    dependencies=[HEADER_CONTEXT],
)
async def delete_vacation(
    vacation_id: int,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Delete a vacation."""
    deleted = await service.delete_vacation(vacation_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vacation with id {vacation_id} not found"
        )
    return MessageResponse(message=f"Vacation {vacation_id} deleted", success=True)


@router.post(
    "/iterations/{iteration_id}/team/vacations/import",
    response_model=VacationImportResponse,
    dependencies=[HEADER_CONTEXT],
)
async def import_team_vacations(
    iteration_id: int,
    data: VacationImportRequest,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Import vacation periods for iteration team members from CSV text."""
    try:
        return await service.import_vacations(iteration_id, data.csv_text)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/iterations/{iteration_id}/team/import",
    response_model=TeamImportResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[HEADER_OR_BODY_CONTEXT],
)
async def import_team_members(
    iteration_id: int,
    data: TeamImportRequest,
    service: Annotated[TeamService, Depends(get_team_service)]
):
    """Import team members from text format."""
    try:
        members = await service.import_members(iteration_id, data.text, profile_ids=data.profile_ids, agent_ids=data.agent_ids,
            expected_revisions=data.expected_revisions if "expected_revisions" in data.model_fields_set else None)
        # Re-fetch members with vacations loaded
        full_members = []
        for member in members:
            full_member = await service.get_by_id(member.id)
            full_members.append(full_member)

        return TeamImportResponse(
            imported_count=len(full_members),
            members=full_members
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
