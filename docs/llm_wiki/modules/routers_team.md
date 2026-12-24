# team Module

**Path:** `backend/app/routers/team.py`

## Description

Team API router.

The member deletion endpoint accepts the complete affected iteration revision map. Callers can request unused-only removal when another allocation reference would invalidate their intent.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError` |
| `app.database` | `get_db` |
| `app.http_authority` | `require_workspace_admin`, `require_workspace_admin_authority` |
| `app.routers` | `operating_teams` |
| `app.routers.agent` | `workspace_admin_actor` |
| `app.routers.revision_headers` | `CLEANUP_CONTEXT`, `HEADER_CONTEXT`, `HEADER_OR_BODY_CONTEXT`, `MERGE_CROSS_CHECK`, `PREVIEW_CONTEXT` |
| `app.schemas.common` | `MessageResponse` |
| `app.schemas.team` | `TeamMemberCreate`, `TeamMemberUpdate`, `TeamMemberResponse`, `TeamMemberDetailResponse`, `TeamMemberOptionResponse`, `VacationCreate`, `VacationResponse`, `MemberCapacity`, `MemberWorkload`, `VacationImportRequest`, `VacationImportResponse`, `TeamImportRequest`, `TeamImportResponse`, `TeamMemberProfileCreate`, `TeamMemberProfileResponse`, `TeamMemberProfileSkillCreate`, `TeamMemberProfileSkillResponse`, `TeamMemberProfileSkillUpdate`, `TeamMemberProfileUpdate`, `CapacityAdjustmentCommand`, `CapacityAdjustmentResponse`, `CapacityAdjustmentResult`, `CapacityTransferCommand`, `CapacityTransferRecord`, `CapacityTransferResult`, `CapacityTransferWithdrawal`, `TeamMemberProfileSeedKeyBind`, `TeamMemberProfileMerge`, `TeamMemberProfileMergePreview`, `TeamMemberProfileMergeResult`, `AgentDeletionPreview`, `BindingCleanupPreview`, `ModelCleanupPreview`, `TeamCleanupConfirmation`, `TeamCleanupPreview` |
| `app.services.agent_deletion` | `agent_deletion`, `agent_deletion`, `agent_deletion` |
| `app.services.capacity_adjustments` | `CapacityAdjustmentService`, `CapacityAdjustmentService`, `CapacityAdjustmentService` |
| `app.services.capacity_transfers` | `CapacityTransferService`, `CapacityTransferService`, `CapacityTransferService`, `CapacityTransferService`, `CapacityTransferService` |
| `app.services.model_binding_cleanup` | `binding_cleanup`, `binding_cleanup` |
| `app.services.model_catalog_cleanup` | `model_cleanup`, `model_cleanup` |
| `app.services.profile_merge_service` | `ProfileMergeService` |
| `app.services.team_cleanup` | `observe_team_cleanup`, `apply_team_cleanup` |
| `app.services.team_service` | `TeamService` |
| `app.utils.not_found` | `is_plain_lookup_error` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Path`, `Query`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/team.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/routers_team.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_team_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> TeamService` | — | Dependency for team service. |
| `get_team_members` | *(async)* `(iteration_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/iterations/{iteration_id}/team', response_model=list[TeamMemberDetailResponse])` | Get all team members for an iteration, each with its active dated adjustments. |
| `cleanup_operator` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | — | — |
| `preview_team_cleanup` | *(async)* `(operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-directory/cleanup', response_model=TeamCleanupPreview)` | — |
| `clean_team_directory` | *(async)* `(confirmation: TeamCleanupConfirmation, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-directory/cleanup', response_model=TeamCleanupPreview, dependencies=[CLEANUP_CONTEXT])` | — |
| `preview_agent_deletion` | *(async)* `(actor_id: int, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-directory/agents/{actor_id}/deletion', response_model=AgentDeletionPreview)` | — |
| `delete_disabled_agent` | *(async)* `(actor_id: int, confirmation: TeamCleanupConfirmation, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-directory/agents/{actor_id}/deletion', response_model=AgentDeletionPreview)` | — |
| `archive_disabled_agent` | *(async)* `(actor_id: int, confirmation: TeamCleanupConfirmation, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-directory/agents/{actor_id}/archive', response_model=AgentDeletionPreview)` | — |
| `preview_model_cleanup` | *(async)* `(operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-directory/model-cleanup', response_model=ModelCleanupPreview)` | — |
| `apply_model_cleanup` | *(async)* `(confirmation: TeamCleanupConfirmation, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-directory/model-cleanup', response_model=ModelCleanupPreview)` | — |
| `preview_binding_cleanup` | *(async)* `(operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-directory/binding-cleanup', response_model=BindingCleanupPreview)` | — |
| `apply_binding_cleanup` | *(async)* `(confirmation: TeamCleanupConfirmation, operator: Annotated[object, Depends(cleanup_operator)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-directory/binding-cleanup', response_model=BindingCleanupPreview)` | — |
| `get_unique_employees` | *(async)* `(service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/employees/unique', response_model=list[dict])` | Get unique employees from all iterations for reuse. |
| `list_team_member_options` | *(async)* `(service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-members', response_model=list[TeamMemberOptionResponse])` | List all team members for owner and assignee selectors. |
| `list_team_member_profiles` | *(async)* `(service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-member-profiles', response_model=list[TeamMemberProfileResponse])` | List reusable capability profiles. |
| `create_team_member_profile` | *(async)* `(data: TeamMemberProfileCreate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/team-member-profiles', response_model=TeamMemberProfileResponse, status_code=status.HTTP_201_CREATED)` | Create a reusable capability profile. |
| `get_team_member_profile` | *(async)* `(profile_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-member-profiles/{profile_id}', response_model=TeamMemberProfileResponse)` | Get a reusable capability profile. |
| `update_team_member_profile` | *(async)* `(profile_id: int, data: TeamMemberProfileUpdate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.put('/team-member-profiles/{profile_id}', response_model=TeamMemberProfileResponse, dependencies=[HEADER_OR_BODY_CONTEXT])` | Update a reusable capability profile. |
| `bind_team_member_profile_seed_key` | *(async)* `(profile_id: int, data: TeamMemberProfileSeedKeyBind, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/team-member-profiles/{profile_id}/seed-key', response_model=TeamMemberProfileResponse)` | Operator-only: bind a seed key once to an existing profile that has none. |
| `preview_team_member_profile_merge` | *(async)* `(profile_id: int, source_profile_id: Annotated[int, Query(gt=0)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-member-profiles/{profile_id}/merge-preview', response_model=TeamMemberProfileMergePreview, dependencies=[Depends(require_workspace_admin)])` | Operator-only: everything merging the source profile into this one would move, and every conflict. |
| `merge_team_member_profile` | *(async)* `(profile_id: int, data: TeamMemberProfileMerge, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-member-profiles/{profile_id}/merge', response_model=TeamMemberProfileMergeResult, dependencies=[Depends(require_workspace_admin), MERGE_CROSS_CHECK])` | Operator-only: merge the source profile into this one, as previewed; the source stays as a tombstone. |
| `delete_team_member_profile` | *(async)* `(profile_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.delete('/team-member-profiles/{profile_id}', response_model=MessageResponse, dependencies=[HEADER_CONTEXT])` | Delete a reusable capability profile and detach linked team members. |
| `create_team_member_profile_skill` | *(async)* `(profile_id: int, data: TeamMemberProfileSkillCreate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/team-member-profiles/{profile_id}/skills', response_model=TeamMemberProfileSkillResponse, status_code=status.HTTP_201_CREATED, dependencies=[HEADER_OR_BODY_CONTEXT])` | Add a skill or weakness to a reusable capability profile. |
| `update_team_member_profile_skill` | *(async)* `(profile_id: int, skill_id: int, data: TeamMemberProfileSkillUpdate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.put('/team-member-profiles/{profile_id}/skills/{skill_id}', response_model=TeamMemberProfileSkillResponse, dependencies=[HEADER_OR_BODY_CONTEXT])` | Update a skill or weakness on a reusable capability profile. |
| `delete_team_member_profile_skill` | *(async)* `(profile_id: int, skill_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.delete('/team-member-profiles/{profile_id}/skills/{skill_id}', response_model=MessageResponse, dependencies=[HEADER_CONTEXT])` | Delete a skill or weakness from a reusable capability profile. |
| `create_team_member` | *(async)* `(iteration_id: int, data: TeamMemberCreate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/iterations/{iteration_id}/team', response_model=TeamMemberResponse, status_code=status.HTTP_201_CREATED, dependencies=[HEADER_OR_BODY_CONTEXT])` | Add a team member to an iteration. |
| `get_team_member` | *(async)* `(member_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-members/{member_id}', response_model=TeamMemberDetailResponse)` | Get team member by ID, with its active dated adjustments. |
| `update_team_member` | *(async)* `(member_id: int, data: TeamMemberUpdate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.put('/team-members/{member_id}', response_model=TeamMemberResponse, dependencies=[HEADER_OR_BODY_CONTEXT])` | Update a team member. |
| `delete_team_member` | *(async)* `(member_id: int, service: Annotated[TeamService, Depends(get_team_service)], unused_only: bool = False)` | `@router.delete('/team-members/{member_id}', response_model=MessageResponse, dependencies=[HEADER_CONTEXT])` | Delete a team member. Set unused_only to refuse removal of a referenced allocation. |
| `list_capacity_adjustments` | *(async)* `(member_id: int, db: Annotated[AsyncSession, Depends(get_db, scope='function')], include_withdrawn: bool = False)` | `@router.get('/team-members/{member_id}/capacity-adjustments', response_model=list[CapacityAdjustmentResponse])` | List a capacity row's dated adjustments; include withdrawn ones to read their history. |
| `preview_capacity_adjustment` | *(async)* `(member_id: int, data: CapacityAdjustmentCommand, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-members/{member_id}/capacity-adjustments/preview', response_model=CapacityAdjustmentResult, dependencies=[PREVIEW_CONTEXT])` | Show effective capacity on the changed dates without changing anything. |
| `apply_capacity_adjustment` | *(async)* `(member_id: int, data: CapacityAdjustmentCommand, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-members/{member_id}/capacity-adjustments', response_model=CapacityAdjustmentResult, dependencies=[HEADER_OR_BODY_CONTEXT])` | Record or withdraw dated adjustments. Send the member context's complete X-Expected-Revisions. |
| `preview_capacity_transfer` | *(async)* `(data: CapacityTransferCommand, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-capacity-transfers/preview', response_model=CapacityTransferResult, dependencies=[PREVIEW_CONTEXT])` | Show every row's effective capacity with a temporary transfer without changing anything. |
| `apply_capacity_transfer` | *(async)* `(data: CapacityTransferCommand, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-capacity-transfers', response_model=CapacityTransferResult, dependencies=[HEADER_OR_BODY_CONTEXT])` | Lend capacity between rows of one person until a return date. Send the preview's complete X-Expected-Revisions. |
| `get_capacity_transfer` | *(async)* `(group_token: Annotated[str, Path(max_length=36)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/team-capacity-transfers/{group_token}', response_model=CapacityTransferRecord)` | Read every row of one capacity transfer and whether it is still active. |
| `preview_capacity_transfer_withdrawal` | *(async)* `(group_token: Annotated[str, Path(max_length=36)], data: CapacityTransferWithdrawal, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-capacity-transfers/{group_token}/withdraw/preview', response_model=CapacityTransferResult, dependencies=[PREVIEW_CONTEXT])` | Show the capacity every row of a transfer gets back without changing anything. |
| `withdraw_capacity_transfer` | *(async)* `(group_token: Annotated[str, Path(max_length=36)], data: CapacityTransferWithdrawal, db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.post('/team-capacity-transfers/{group_token}/withdraw', response_model=CapacityTransferResult, dependencies=[HEADER_OR_BODY_CONTEXT])` | Return the lent capacity of every row of a transfer together; elapsed dates keep it. |
| `get_member_capacity` | *(async)* `(member_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-members/{member_id}/capacity', response_model=MemberCapacity)` | Calculate capacity for a team member. |
| `get_member_workload` | *(async)* `(member_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-members/{member_id}/workload', response_model=MemberWorkload)` | Get workload information for a team member. |
| `get_vacations` | *(async)* `(member_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.get('/team-members/{member_id}/vacations', response_model=list[VacationResponse])` | Get vacations for a team member. |
| `add_vacation` | *(async)* `(member_id: int, data: VacationCreate, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/team-members/{member_id}/vacations', response_model=VacationResponse, status_code=status.HTTP_201_CREATED, dependencies=[HEADER_OR_BODY_CONTEXT])` | Add vacation for a team member. |
| `delete_vacation` | *(async)* `(vacation_id: int, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.delete('/vacations/{vacation_id}', response_model=MessageResponse, dependencies=[HEADER_CONTEXT])` | Delete a vacation. |
| `import_team_vacations` | *(async)* `(iteration_id: int, data: VacationImportRequest, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/iterations/{iteration_id}/team/vacations/import', response_model=VacationImportResponse, dependencies=[HEADER_CONTEXT])` | Import vacation periods for iteration team members from CSV text. |
| `import_team_members` | *(async)* `(iteration_id: int, data: TeamImportRequest, service: Annotated[TeamService, Depends(get_team_service)])` | `@router.post('/iterations/{iteration_id}/team/import', response_model=TeamImportResponse, status_code=status.HTTP_201_CREATED, dependencies=[HEADER_OR_BODY_CONTEXT])` | Import team members from text format. |
