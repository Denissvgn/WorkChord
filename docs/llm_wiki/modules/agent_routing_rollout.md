# agent_routing_rollout Module

**Path:** `backend/app/services/agent_routing_rollout.py`

## Description

Fail-closed rollout controls for model-aware agent routing.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `contextvars` | `ContextVar`, `Token` |
| `dataclasses` | `dataclass` |
| `enum` | `StrEnum` |
| `re` | `re` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/agent_routing_rollout.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_routing_rollout.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (11) |
| Outbound | `backend` (1) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentRoutingRolloutMode](../entities/AgentRoutingRolloutMode.md) | Enum | 22 | `StrEnum` | Deployment-owned model-aware routing rollout modes. |
| [AgentRoutingTopologyReadinessStatus](../entities/AgentRoutingTopologyReadinessStatus.md) | Enum | 30 | `StrEnum` | Closed readiness states supplied by the setup authority. |
| [AgentRoutingTopologyReadinessSource](../entities/AgentRoutingTopologyReadinessSource.md) | Enum | 38 | `StrEnum` | Closed authorities allowed to supply topology readiness. |
| [AgentRoutingTopologyReadiness](../entities/AgentRoutingTopologyReadiness.md) | Class | 46 | — | Narrow, secret-free input supplied by a server-side topology authority. |
| [AgentRoutingRolloutStatus](../entities/AgentRoutingRolloutStatus.md) | Class | 204 | — | Effective server state after applying fail-closed readiness controls. |
| [AgentRoutingRolloutError](../entities/AgentRoutingRolloutError.md) | Class | 225 | `RuntimeError` | Typed guard failure for preview or enforced dispatch. |
| [AgentRoutingRolloutService](../entities/AgentRoutingRolloutService.md) | Class | 234 | — | Resolve deployment mode against authoritative topology readiness. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `set_agent_routing_topology_readiness` | `(readiness: AgentRoutingTopologyReadiness) -> Token[AgentRoutingTopologyReadiness \| None]` | — | Inject server-derived readiness for the current request/task context. |
| `reset_agent_routing_topology_readiness` | `(token: Token[AgentRoutingTopologyReadiness \| None]) -> None` | — | Restore the prior request/task readiness input. |
