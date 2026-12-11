# pm Module

**Path:** `backend/app/schemas/pm.py`

## Description

PM harness and project ownership API contracts.

## Imports

| Source | Symbols |
|--------|---------|
| `app.autonomy.canonical` | `StrictContractModel`, `ensure_secret_free` |
| `datetime` | `datetime` |
| `pydantic` | `Field`, `SecretStr`, `StringConstraints`, `model_validator` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/autonomy/canonical.py"]
    n1["backend/app/routers/agent.py"]
    n2["backend/app/schemas/agent_team_setup.py"]
    n3["backend/app/schemas/pm.py"]
    n4["backend/app/services/pm_harness_service.py"]
    n5["backend/app/services/pm_ownership_service.py"]
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n0
    n2 --> n3
    n3 --> n0
    n4 --> n3
    n4 --> n5
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/autonomy_canonical.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/schemas_pm.md"
    click n4 "../modules/pm_harness_service.md"
    click n5 "../modules/pm_ownership_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Inbound | [pm_harness_service](../modules/pm_harness_service.md) |
| Inbound | [pm_ownership_service](../modules/pm_ownership_service.md) |
| Outbound | [autonomy_canonical](../modules/autonomy_canonical.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [InstallationId](../entities/InstallationId.md) | Type alias | 10 | `Annotated[str, StringConstraints(pattern='^[a-f0-9]{32}$')]` | — |
| [Digest](../entities/Digest.md) | Type alias | 11 | `Annotated[str, StringConstraints(pattern='^[a-f0-9]{64}$')]` | — |
| [PMHarnessAttach](../entities/schemas_pm_PMHarnessAttach.md) | Pydantic model | 14 | `StrictContractModel` | — |
| [PMHarnessEnrollment](../entities/PMHarnessEnrollment.md) | Pydantic model | 27 | `StrictContractModel` | — |
| [PMHarnessActivation](../entities/PMHarnessActivation.md) | Pydantic model | 33 | `StrictContractModel` | — |
| [PMHarnessHandoff](../entities/schemas_pm_PMHarnessHandoff.md) | Pydantic model | 38 | `StrictContractModel` | — |
| [PMHarnessRead](../entities/PMHarnessRead.md) | Pydantic model | 46 | `StrictContractModel` | — |
| [PMHarnessStatus](../entities/schemas_pm_PMHarnessStatus.md) | Pydantic model | 60 | `StrictContractModel` | — |
| [PMHarnessWriter](../entities/PMHarnessWriter.md) | Pydantic model | 72 | `StrictContractModel` | — |
| [PMProjectOwnerUpdate](../entities/PMProjectOwnerUpdate.md) | Pydantic model | 78 | `StrictContractModel` | — |
| [PMProjectOwnerRead](../entities/PMProjectOwnerRead.md) | Pydantic model | 84 | `StrictContractModel` | — |
| [PMPrimaryTransfer](../entities/PMPrimaryTransfer.md) | Pydantic model | 90 | `StrictContractModel` | — |
