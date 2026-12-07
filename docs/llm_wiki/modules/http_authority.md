# http_authority Module

**Path:** `backend/app/http_authority.py`

## Description

After authentication and request-integrity checks, REST accepts a bounded X-Expected-Revisions JSON map. Values must be positive integer revisions keyed by positive iteration IDs. The header supplies optimistic context and grants no authority; conflicting body/header values are rejected.

Fail-closed HTTP identity resolution and explicit public capability boundaries.

Cookie, native bearer, actor, and operator credentials resolve to one principal; conflicting principals are rejected. An observer session resolves to a read-only authority that must travel alone and may send only reads, sign-out and renewal; a trusted-local observer without a person resolves to a read-only local authority. Cookie writes require request integrity. Private task commands check permission before invoking services. Explicit public capabilities and the safe readiness response retain their separate policy. The backend defaults to managed mode and does not fall back to open collaboration when sign-in fails.

The restricted onboarding acknowledgement has a dedicated token-only boundary. Its existing exact handoff verifier validates the credential before binding integration authority; ambient cookies, bearer sessions, and operator headers cannot be mixed into that request.

Workspace admin checks read the membership role on every request, so a revoked role ends admin access for every existing session at its next request. A GET from an agent key holding `admin:read` (without full `admin`) to a route in the admin-read list is admitted as a read-only admin read, audited, and its JSON response is redacted on the way out. An agent's read-only admin browser session may send only reads and its own sign-out. Sensitive admin writes listed in `STEP_UP_ROUTES` additionally need a live elevation of the admin's session (a fresh sign-in, or a local admin code in a trusted-local workspace) unless step-up is switched off; the admin key and agent keys are not asked. Supplier account and capacity routes need a planning, team or admin scope to read and the admin scope to write, except that a worker reads its own capacity.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `ADMIN_READ_SCOPE`, `admin_read_route`, `record_admin_read` |
| `app.authority` | `AGENT_TASK_READ_SCOPES`, `AGENT_TASK_WRITE_SCOPES`, `Authority`, `AuthorityError`, `internal_authority`, `require_project` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.models.agent` | `AgentActor` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.task` | `Task` |
| `app.models.user_session` | `UserSession` |
| `app.security` | `admin_api_key_is_valid`, `same_secret` |
| `app.services` | `admin_elevation` |
| `app.services.admin_key_usage` | `record_admin_key_use` |
| `app.services.agent_service` | `AgentService` |
| `app.services.identity_service` | `IdentityService`, `safe_return_path`, `digest` |
| `app.services.session_service` | `_get_session_by_token` |
| `app.settings_read` | `READABLE_SETTINGS_PATHS`, `settings_reader` |
| `dataclasses` | `replace` |
| `fastapi` | `Depends`, `Request` |
| `json` | `json` |
| `re` | `re` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select` |
| `typing` | `Annotated` |
| `urllib.parse` | `quote`, `urlsplit`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/http_authority.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/http_authority.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (15) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `observer_may_send` | `(method, relative)` | — | — |
| `agent_session_may_send` | `(method, relative)` | — | — |
| `is_agent_admin_session` | `(authority)` | — | Whether this credential is an agent's read-only admin browser session (not its key). |
| `_agent_admin_session_context` | *(async)* `(identity, db, principal, session)` | — | The authority of an agent's read-only browser session, or a refusal. |
| `refuse_agent_session_writes` | *(async)* `(request, db, relative)` | — | Refuse every request but a read and its own sign-out on an agent's admin session. |
| `is_workspace_admin` | `(authority, *, write = True)` | — | Whether this credential may do workspace admin work. |
| `require_workspace_admin_authority` | `(authority, *, write = True)` | — | Refuse a credential that is not a workspace admin for this read or write. |
| `needs_step_up` | `(method, relative)` | — | — |
| `step_up_refusal` | `(request, authority)` | — | The refusal for a sensitive write without a live elevation, naming how to get one. |
| `require_step_up` | `(request, authority, relative)` | — | Refuse a sensitive admin write from a session without a live elevation. |
| `require_workspace_admin` | *(async)* `(request: Request)` | — | Route dependency: admin reads for GET and HEAD, admin writes for every other method. |
| `public_capability` | `(path, method)` | — | — |
| `local_request_integrity` | `(request, session)` | — | Whether a write from a confirmed trusted-local session carries its CSRF token. |
| `resolve_http_identity` | *(async)* `(request, db)` | — | — |
| `enforce_http_authority` | *(async)* `(request: Request, db: Annotated[object, Depends(get_db, scope='function')])` | — | — |
