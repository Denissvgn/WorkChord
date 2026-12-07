# AgentPipelineTask

**Location:** `frontend/src/types/agent.ts:815`
**Kind:** Interface
**Bases:** `Task`
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentPipelineTask` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `rework_handoff` | <pre><code>&#123;&#10;        state&#58; &#39;held&#39; &#124; &#39;ready&#39;&#59;&#10;        owner&#95;role&#58; &#39;pm&#39; &#124; &#39;worker&#39;&#59;&#10;        owner&#95;actor&#95;id&#58; number &#124; null&#59;&#10;        worker&#95;actor&#95;id&#58; number &#124; null&#59;&#10;        effective&#95;mode&#58; &#39;off&#39; &#124; &#39;shadow&#39; &#124; &#39;enforced&#39;&#59;&#10;        reason&#95;codes&#58; string&#91;&#93;&#59;&#10;        rejected&#95;candidates&#58; number &#124; null&#59;&#10;        failed&#95;run&#95;limit&#58; number &#124; null&#59;&#10;    &#125;</code></pre> | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelineTask (frontend/src/types/agent.ts)"]
    n1["Task (frontend/src/types/task.ts)"]
    n2["frontend/src/components/tasks/PipelineView.tsx"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/types_task.md"
    click n2 "../modules/PipelineView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `rework_handoff` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Task` | [types_task](../modules/types_task.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PipelineView` | import | [PipelineView](../modules/PipelineView.md) | — |
