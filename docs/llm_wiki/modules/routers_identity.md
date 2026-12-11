# identity Module

**Path:** `backend/app/routers/identity.py`

## Description

Human sign-in, owner bootstrap, membership and session management.

Exposes sign-in, one-time owner bootstrap, scoped membership administration, explicit profile linking, session management and guest ownership recovery. Native pairing can issue a read-only observer session, and native-token renewal keeps access level and the absolute renewal cap. Account enablement and membership are separate from profile/capacity allocation. The anonymous identity response distinguishes missing configuration, missing membership and expired credentials without exposing private work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `ADMIN_READ_SCOPE` |
| `app.authority` | `Authority`, `AuthorityError`, `internal_authority` |
| `app.commands` | `commit_or_flush` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.http_authority` | `is_agent_admin_session`, `is_workspace_admin`, `require_workspace_admin_authority`, `resolve_http_identity` |
| `app.models.identity` | `Principal`, `WorkspaceMembership`, `WorkspaceAuthorityState`, `ProjectMembership`, `PrincipalProfileLink`, `CommandAudit` |
| `app.models.project` | `Project` |
| `app.models.team_member` | `TeamMemberProfile`, `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.project_access` | `NO_PROJECT_MEMBERSHIP`, `NOTICE_HEADER`, `project_access_notice` |
| `app.security` | `admin_api_key_is_valid`, `require_admin_api_key` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `admin_elevation`, `admin_elevation` |
| `app.services.admin_elevation` | `current_elevation`, `end_elevation` |
| `app.services.admin_key_usage` | `admin_key_client_kind`, `admin_key_usage`, `record_admin_key_use` |
| `app.services.identity_service` | `IdentityService`, `local_work_profile`, `renewable_until`, `require_identity_writes`, `session_grant` |
| `app.services.language_service` | `resolve_runtime_ui_language` |
| `app.services.native_session_service` | `NativeSessionService`, `NativeSessionService`, `NativeSessionService`, `NativeSessionService`, `NativeSessionService` |
| `app.services.profile_merge_service` | `refuse_merged_profile` |
| `app.services.session_service` | `_cookie_options`, `_get_session_by_token`, `get_client_ip`, `get_current_session`, `_get_session_by_token` |
| `app.utils.time` | `utc_now` |
| `datetime` | `datetime`, `timedelta` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Request`, `Response`, `Query` |
| `fastapi.responses` | `RedirectResponse` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator` |
| `secrets` | `secrets` |
| `sqlalchemy` | `func`, `select`, `update` |
| `typing` | `Annotated`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/identity.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/routers_identity.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 0 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Database](../entities/routers_identity_Database.md) | Type alias | 31 | `Annotated[object, Depends(get_db, scope='function')]` | — |
| [BootstrapOwner](../entities/BootstrapOwner.md) | Pydantic model | 34 | `BaseModel` | — |
| [NativeConnectionStart](../entities/NativeConnectionStart.md) | Pydantic model | 38 | `BaseModel` | — |
| [NativeConnectionExchange](../entities/NativeConnectionExchange.md) | Pydantic model | 56 | `BaseModel` | — |
| [NativeConnectionApproval](../entities/NativeConnectionApproval.md) | Pydantic model | 62 | `BaseModel` | — |
| [NativeConnectionResponse](../entities/NativeConnectionResponse.md) | Pydantic model | 67 | `BaseModel` | — |
| [NativeConnectionDetails](../entities/NativeConnectionDetails.md) | Pydantic model | 75 | `BaseModel` | — |
| [NativeApprovalResponse](../entities/NativeApprovalResponse.md) | Pydantic model | 83 | `BaseModel` | — |
| [NativeDenialResponse](../entities/NativeDenialResponse.md) | Pydantic model | 87 | `BaseModel` | — |
| [NativePendingResponse](../entities/NativePendingResponse.md) | Pydantic model | 91 | `BaseModel` | — |
| [NativeTokenResponse](../entities/NativeTokenResponse.md) | Pydantic model | 95 | `BaseModel` | — |
| [MembershipChange](../entities/MembershipChange.md) | Pydantic model | 141 | `BaseModel` | — |
| [ProfileLinkRequest](../entities/ProfileLinkRequest.md) | Pydantic model | 147 | `BaseModel` | — |
| [LocalProfileChoice](../entities/LocalProfileChoice.md) | Pydantic model | 152 | `BaseModel` | — |
| [GuestTransferRequest](../entities/GuestTransferRequest.md) | Pydantic model | 157 | `BaseModel` | — |
| [LocalAdminConfirmation](../entities/LocalAdminConfirmation.md) | Pydantic model | 304 | `BaseModel` | — |
| [AdminClaim](../entities/AdminClaim.md) | Pydantic model | 367 | `BaseModel` | — |
| [PrincipalRecoveryRequest](../entities/PrincipalRecoveryRequest.md) | Pydantic model | 696 | `BaseModel` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `start_native_connection` | *(async)* `(data: NativeConnectionStart, request: Request, response: Response, db: Database)` | `@router.post('/native-connections/start', status_code=201, response_model=NativeConnectionResponse)` | — |
| `exchange_native_connection` | *(async)* `(data: NativeConnectionExchange, request: Request, response: Response, db: Database)` | `@router.post('/native-connections/exchange', response_model=NativePendingResponse \| NativeTokenResponse)` | — |
| `describe_native_connection` | *(async)* `(request_id: str, response: Response, db: Database)` | `@router.get('/native-connections/{request_id}', response_model=NativeConnectionDetails)` | — |
| `approve_native_connection` | *(async)* `(request_id: str, data: NativeConnectionApproval, response: Response, db: Database)` | `@router.post('/native-connections/{request_id}/approve', response_model=NativeApprovalResponse)` | — |
| `deny_native_connection` | *(async)* `(request_id: str, response: Response, db: Database)` | `@router.post('/native-connections/{request_id}/deny', response_model=NativeDenialResponse)` | — |
| `me` | *(async)* `(request: Request, response: Response, db: Database)` | `@router.get('/me')` | — |
| `choose_local_profile` | *(async)* `(data: LocalProfileChoice, response: Response, db: Database, session: Annotated[UserSession, Depends(get_current_session)])` | `@router.put('/local-profile')` | Record which person profile a trusted-local session works as; local, not verified. |
| `login` | *(async)* `(request: Request, db: Database, return_to: str = '/')` | `@router.get('/login')` | — |
| `callback` | *(async)* `(request: Request, db: Database, code: str, state: str)` | `@router.get('/callback')` | — |
| `elevate` | *(async)* `(request: Request, db: Database, return_to: str = '/')` | `@router.get('/elevate')` | Start a fresh sign-in that elevates this session for sensitive admin writes. |
| `confirm_local_admin` | *(async)* `(data: LocalAdminConfirmation, response: Response, db: Database, session: Annotated[UserSession, Depends(get_current_session)])` | `@router.post('/local-admin/confirm')` | Confirm this trusted-local browser as workspace admin with a code minted on the server. |
| `bootstrap` | *(async)* `(data: BootstrapOwner, request: Request, db: Database, _operator: Annotated[None, Depends(require_admin_api_key)])` | `@router.post('/bootstrap')` | Make a signed-in person the first owner, with the admin key; only while no person is an admin. |
| `_enabled_human_admins` | *(async)* `(db)` | — | How many enabled people hold an admin role (owner or operator). |
| `claim_admin` | *(async)* `(data: AdminClaim, request: Request, response: Response, db: Database)` | `@router.post('/admin-claim')` | Become the workspace owner by presenting the admin key from your own session. |
| `get_admin_key_usage` | *(async)* `(response: Response, db: Database)` | `@router.get('/admin-key-usage')` | Whether the admin key is configured and when and from what kind of client it was last used. |
| `list_principals` | *(async)* `(db: Database, limit: int = Query(100, ge=1, le=500))` | `@router.get('/principals')` | — |
| `_other_enabled_human_owners` | *(async)* `(db, principal_id)` | — | — |
| `_owner_caller` | `(authority)` | — | A signed-in owner, or the admin key: the only callers that grant or end admin access. |
| `workspace_member` | *(async)* `(principal_id: int, data: MembershipChange, db: Database)` | `@router.put('/workspace-members/{principal_id}')` | Grant, change or revoke a workspace role. |
| `_refuse_agent_role_change` | `(authority, project_id, principal_id, role, current_role)` | — | Keep an agent key's project role changes to other principals and within its own role. |
| `project_member` | *(async)* `(project_id: int, principal_id: int, data: MembershipChange, db: Database)` | `@router.put('/project-members/{project_id}/{principal_id}')` | — |
| `link_profile` | *(async)* `(principal_id: int, data: ProfileLinkRequest, db: Database)` | `@router.put('/principals/{principal_id}/profile')` | — |
| `transfer_guest` | *(async)* `(data: GuestTransferRequest, request: Request, response: Response, db: Database)` | `@router.post('/transfer-guest')` | — |
| `native_token` | *(async)* `(request: Request, response: Response, db: Database)` | `@router.post('/native-token', response_model=NativeTokenResponse)` | Exchange a browser session for a native one, or renew a native or observer session. |
| `agent_admin_session` | *(async)* `(request: Request, response: Response, db: Database)` | `@router.post('/agent-admin-session', status_code=201)` | Exchange an agent key holding admin:read for a short, read-only admin browser session. |
| `_session_row` | `(row, authority)` | — | — |
| `_local_observers` | `(authority)` | — | A trusted-local browser manages the observers paired without a signed-in person. |
| `sessions` | *(async)* `(db: Database)` | `@router.get('/sessions')` | — |
| `revoke_owned_session` | *(async)* `(public_id: str, db: Database)` | `@router.delete('/sessions/{public_id}')` | — |
| `logout` | *(async)* `(response: Response, db: Database)` | `@router.post('/logout')` | — |
| `cleanup` | *(async)* `(db: Database, limit: int = Query(100, ge=1, le=500))` | `@router.post('/sessions/cleanup')` | — |
| `recover_principal` | *(async)* `(principal_id: int, data: PrincipalRecoveryRequest, db: Database)` | `@router.put('/principals/{principal_id}')` | — |
