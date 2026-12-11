# PMHarnessService

**Location:** `backend/app/services/pm_harness_service.py:106`
**Kind:** Class
**Bases:** —
**Module:** [pm_harness_service](../modules/pm_harness_service.md)

## Description

_Auto-generated from `PMHarnessService` in `backend/app/services/pm_harness_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db, *, setup = None)` | — | — |
| `contract_digest` | `(member, actor, model_binding_key, profile_revision, binding_revisions)` | `@staticmethod` | — |
| `_contract` | *(async)* `(member, actor, model_binding_key)` | — | — |
| `_member` | *(async)* `(actor_id, *, locked = False, require_runtime = True)` | — | — |
| `_installation` | *(async)* `(actor, installation_id)` | — | — |
| `_current_key` | `(actor, installation)` | `@staticmethod` | — |
| `_audit` | *(async)* `(action, actor_id, installation_id, **details)` | — | — |
| `attach` | *(async)* `(actor_id, data)` | — | — |
| `_handoff` | `(installation_id, contract, expiry, ref)` | `@staticmethod` | — |
| `enroll` | *(async)* `(actor_id, installation_id, data, *, raw_key)` | — | — |
| `activate` | *(async)* `(actor_id, installation_id, data)` | — | — |
| `revoke` | *(async)* `(actor_id, installation_id)` | — | — |
| `_session` | *(async)* `(actor)` | — | — |
| `_writer` | `(session)` | `@staticmethod` | — |
| `_writer_conflict` | *(async)* `(actor, message)` | — | — |
| `require_writer` | *(async)* `(member, actor)` | — | Check already-locked current actor state even for requests with an old PM key. |
| `_view` | `(installation, *, current)` | `@staticmethod` | — |
| `status` | *(async)* `(actor_id)` | — | — |
| `status_for_member` | *(async)* `(member, actor, profile_revision, binding_revisions)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessService (backend/app/services/pm_harness_service.py)"]
    n1["activate_my_pm_harness (backend/app/routers/agent.py)"]
    n2["attach_actor_pm_harness (backend/app/routers/agent.py)"]
    n3["enroll_my_pm_harness (backend/app/routers/agent.py)"]
    n4["get_my_pm_harnesses (backend/app/routers/agent.py)"]
    n5["list_actor_pm_harnesses (backend/app/routers/agent.py)"]
    n6["revoke_actor_pm_harness (backend/app/routers/agent.py)"]
    n7["AgentTeamSetupService._status_for_topology (backend/app/services/agent_team_setup_service.py)"]
    n8["begin_pm_command (backend/app/services/pm_ownership_service.py)"]
    n9["backend/tests/test_pm_harnesses_and_ownership.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/pm_harness_service.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/routers_agent.md"
    click n6 "../modules/routers_agent.md"
    click n7 "../modules/agent_team_setup_service.md"
    click n8 "../modules/pm_ownership_service.md"
    click n9 "../modules/test_pm_harnesses_and_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pm_harness_service](../modules/pm_harness_service.md) | 19 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate_my_pm_harness` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `attach_actor_pm_harness` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `enroll_my_pm_harness` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `get_my_pm_harnesses` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `list_actor_pm_harnesses` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `revoke_actor_pm_harness` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `AgentTeamSetupService._status_for_topology` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `begin_pm_command` | call | [pm_ownership_service](../modules/pm_ownership_service.md) | 1 |
| `test_pm_harnesses_and_ownership` | import | [test_pm_harnesses_and_ownership](../modules/test_pm_harnesses_and_ownership.md) | — |
