# AgentService

**Location:** `backend/app/services/agent_service.py:239`
**Kind:** Class
**Bases:** —
**Module:** [agent_service](../modules/agent_service.md)

## Description

Service for agent authentication, task control, and run tracing.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `authenticate` | *(async)* `(api_key: str, *, touch: bool = True) -> Optional[AgentActor]` | — | Authenticate an API key against stored enabled agent actors. |
| `_runtime_instance_refused` | *(async)* `(actor_id: int) -> bool` | — | Whether the actor's team seat has a refused runtime instance on record. |
| `authenticate_onboarding` | *(async)* `(api_key: str) -> Optional[AgentActor]` | — | Authenticate only a disabled onboarding identity for setup acknowledgement. |
| `authenticate_bootstrap_key` | `(api_key: str) -> Optional[AgentActor]` | — | Return a transient provisioning actor for the bootstrap API key. |
| `create_actor` | *(async)* `(data: AgentActorCreate, *, principal: AgentActor \| None = None) -> tuple[AgentActor, str, AgentModelBinding \| None]` | `@atomic_command` | Create an actor and optional secret-free model binding atomically. |
| `list_ready_tasks` | *(async)* `(actor: AgentActor, iteration_id: Optional[int] = None, tags: Optional[list[str]] = None, priority_min: Optional[int] = None, priority_max: Optional[int] = None, assignee_id: Optional[int] = None, capabilities: Optional[list[str]] = None, limit: int = 50) -> list[Task]` | — | Return claimable tasks with dependencies satisfied. |
| `_active_capability_slugs` | *(async)* `() -> Optional[set[str]]` | — | Return active capability label slugs, falling back when taxonomy is absent. |
| `_parse_tags` | `(tags_value: Optional[str]) -> set[str]` | — | — |
| `claim_task` | *(async)* `(task_id: int, actor: AgentActor, data: TaskClaimRequest, idempotency_key: Optional[str] = None) -> Optional[Task]` | `@atomic_command` | Claim a task lease for an agent. |
| `renew_claim` | *(async)* `(task_id: int, actor: AgentActor, data: TaskClaimRequest, idempotency_key: Optional[str] = None) -> Optional[Task]` | — | Renew a task lease. |
| `release_claim` | *(async)* `(task_id: int, actor: AgentActor, idempotency_key: Optional[str] = None) -> Optional[Task]` | — | Release a task lease. |
| `create_task` | *(async)* `(iteration_id: int, actor: AgentActor, data: AgentTaskCreate, idempotency_key: Optional[str] = None) -> TaskResponse` | — | Create a task on behalf of an agent, honoring idempotency. |
| `patch_task` | *(async)* `(task_id: int, actor: AgentActor, data: AgentTaskPatch, idempotency_key: Optional[str] = None) -> Optional[TaskResponse]` | — | Patch a task with optimistic concurrency and audited status handling. |
| `_command_receipt_replay` | *(async)* `(actor: AgentActor, operation: str, target_type: str, target_id: int, idempotency_key: Optional[str], request_payload: dict[str, Any]) -> Optional[dict[str, Any]]` | — | Return an exact durable command receipt or reject key reuse. |
| `_record_command_receipt` | `(actor: AgentActor, operation: str, target_type: str, target_id: int, idempotency_key: Optional[str], request_payload: dict[str, Any], response_payload: dict[str, Any]) -> None` | — | Stage one durable response snapshot in the surrounding transaction. |
| `_command_request_hash` | `(payload: dict[str, Any]) -> str` | `@staticmethod` | — |
| `_task_from_idempotency` | *(async)* `(actor: AgentActor, event_type: str, idempotency_key: Optional[str]) -> Optional[Task]` | — | Return an existing task for a prior idempotent task event. |
| `_task_event_from_idempotency` | *(async)* `(actor: AgentActor, event_type: str, idempotency_key: Optional[str], *, task_id: Optional[int] = None) -> Optional[TaskEvent]` | — | Return a prior agent task event for an idempotent operation. |
| `append_task_event` | *(async)* `(task_id: int, actor: AgentActor, data: TaskEventCreate, idempotency_key: Optional[str] = None) -> Optional[TaskEvent]` | `@atomic_command` | Append an agent-authored task event. |
| `_task_event_matches` | `(event: TaskEvent, data: TaskEventCreate) -> bool` | — | Compare the persisted, non-secret task-event request fields. |
| `_refuse_legacy_run_start` | `(actor: AgentActor, *, writing: bool = False) -> None` | — | Answer every caller that may not start a legacy run with one coded refusal. |
| `start_run` | *(async)* `(actor: AgentActor, data: AgentRunCreate, idempotency_key: Optional[str] = None) -> AgentRun` | — | Start an agent run. |
| `append_run_event` | *(async)* `(run_id: int, actor: AgentActor, data: AgentRunEventCreate) -> Optional[AgentRunEvent]` | — | Append an event to an agent run. |
| `declare_run_harness_session` | *(async)* `(run_id: int, actor: AgentActor, session: AgentHarnessSession) -> AgentRunHarnessSessionResponse` | — | Record a runtime session the owning actor works in while its run is running. |
| `_run_event_matches` | `(event: AgentRunEvent, run: AgentRun, data: AgentRunEventCreate) -> bool` | — | Compare a replay request with the already persisted event payload. |
| `finish_run` | *(async)* `(run_id: int, actor: AgentActor, data: AgentRunFinish) -> Optional[AgentRun]` | — | Finish an agent run and attach final trace metadata. |
| `_validate_task_fence` | `(task: Task, actor: AgentActor, claim_id: Optional[str], claim_generation: Optional[int]) -> None` | `@staticmethod` | Reject execution writes that do not own the current live fence. |
| `_validate_run_fence` | *(async)* `(run: AgentRun, actor: AgentActor, *, claim_id: Optional[str] = None, claim_generation: Optional[int] = None) -> None` | — | Validate the task fence for assignment-bound run writes. |
| `get_run` | *(async)* `(run_id: int) -> Optional[AgentRun]` | — | Get an agent run by ID. |
| `event_to_payload` | `(value: Optional[str]) -> dict[str, Any]` | — | Parse event payloads. |
| `list_to_payload` | `(value: Optional[str]) -> list[str]` | — | Parse JSON string lists. |
| `_loads` | `(value: Optional[str], fallback: Any) -> Any` | — | — |
| `get_task_timeline` | *(async)* `(task_id: int) -> list[dict[str, Any]]` | — | Return merged task event, status log, run, and run-event timeline items. |
| `_run_payload` | `(run: AgentRun) -> dict[str, Any]` | — | — |
| `get_pipeline` | *(async)* `() -> dict[str, list[TaskResponse]]` | — | Return the existing bounded whole-board representation. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentService (backend/app/services/agent_service.py)"]
    n1["_seed_team (backend/app/cli/demo_workspace.py)"]
    n2["resolve_http_identity (backend/app/http_authority.py)"]
    n3["append_run_event (backend/app/mcp_agent_tools.py)"]
    n4["append_task_event (backend/app/mcp_agent_tools.py)"]
    n5["claim_task (backend/app/mcp_agent_tools.py)"]
    n6["create_task (backend/app/mcp_agent_tools.py)"]
    n7["declare_run_harness_session (backend/app/mcp_agent_tools.py)"]
    n8["finish_agent_run (backend/app/mcp_agent_tools.py)"]
    n9["get_agent_pipeline (backend/app/mcp_agent_tools.py)"]
    n10["get_agent_run_detail (backend/app/mcp_agent_tools.py)"]
    n11["get_task (backend/app/mcp_agent_tools.py)"]
    n12["get_task_context (backend/app/mcp_agent_tools.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/agent_service.md"
    click n1 "../modules/demo_workspace.md"
    click n2 "../modules/http_authority.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/mcp_agent_tools.md"
    click n7 "../modules/mcp_agent_tools.md"
    click n8 "../modules/mcp_agent_tools.md"
    click n9 "../modules/mcp_agent_tools.md"
    click n10 "../modules/mcp_agent_tools.md"
    click n11 "../modules/mcp_agent_tools.md"
    click n12 "../modules/mcp_agent_tools.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_service](../modules/agent_service.md) | 36 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `resolve_http_identity` | call | [http_authority](../modules/http_authority.md) | 1 |
| `append_run_event` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `append_task_event` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `claim_task` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `create_task` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `declare_run_harness_session` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `finish_agent_run` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_pipeline` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_run_detail` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_task` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_task_context` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |

> References: showing 12 of 83 logical references; 71 omitted by the 12-row generated summary limit.
