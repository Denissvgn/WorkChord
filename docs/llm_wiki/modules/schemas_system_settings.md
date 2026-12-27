# system_settings Module

**Path:** `backend/app/schemas/system_settings.py`

## Description

Schemas for runtime system settings.

## Imports

| Source | Symbols |
|--------|---------|
| `pydantic` | `BaseModel`, `Field` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/system_settings.py"]
    n2["backend/app/schemas/__init__.py"]
    n3["backend/app/schemas/email_settings.py"]
    n4["backend/app/schemas/system_settings.py"]
    n5["backend/app/services/email_settings_service.py"]
    n6["backend/app/services/github_status_service.py"]
    n7["backend/app/services/system_settings_service.py"]
    n8["backend/tests/test_github_reads_configuration.py"]
    n0 --> n4
    n0 --> n7
    n1 --> n4
    n1 --> n7
    n2 --> n4
    n3 --> n4
    n5 --> n3
    n5 --> n4
    n5 --> n7
    n6 --> n4
    n6 --> n7
    n7 --> n4
    n8 --> n0
    n8 --> n4
    n8 --> n6
    n8 --> n7
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/routers_system_settings.md"
    click n2 "../modules/schemas___init__.md"
    click n3 "../modules/schemas_email_settings.md"
    click n4 "../modules/schemas_system_settings.md"
    click n5 "../modules/email_settings_service.md"
    click n6 "../modules/github_status_service.md"
    click n7 "../modules/system_settings_service.md"
    click n8 "../modules/test_github_reads_configuration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_system_settings](../modules/routers_system_settings.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [schemas_email_settings](../modules/schemas_email_settings.md) |
| Inbound | [email_settings_service](../modules/email_settings_service.md) |
| Inbound | [github_status_service](../modules/github_status_service.md) |
| Inbound | [system_settings_service](../modules/system_settings_service.md) |
| Inbound | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RuntimeSettingSource](../entities/schemas_system_settings_RuntimeSettingSource.md) | Type alias | 7 | `Literal['runtime', 'environment', 'default']` | — |
| [LLMProvider](../entities/schemas_system_settings_LLMProvider.md) | Type alias | 8 | `Literal['openai', 'openrouter', 'nvidia', 'custom']` | — |
| [GitHubReads](../entities/GitHubReads.md) | Type alias | 10 | `Literal['token', 'anonymous', 'off', 'demo']` | — |
| [LanguageCode](../entities/schemas_system_settings_LanguageCode.md) | Type alias | 11 | `Literal['en', 'ru']` | — |
| [AILanguageMode](../entities/schemas_system_settings_AILanguageMode.md) | Type alias | 12 | `Literal['auto', 'en', 'ru']` | — |
| [RuntimeSettingField](../entities/RuntimeSettingField.md) | Pydantic model | 15 | `BaseModel` | One resolved runtime setting field. |
| [RuntimeSecretField](../entities/RuntimeSecretField.md) | Pydantic model | 21 | `RuntimeSettingField` | Resolved secret metadata without exposing the secret. |
| [LLMRuntimeSettingsResponse](../entities/LLMRuntimeSettingsResponse.md) | Pydantic model | 27 | `BaseModel` | Resolved LLM runtime settings. |
| [LLMRuntimeSettingsUpdate](../entities/schemas_system_settings_LLMRuntimeSettingsUpdate.md) | Pydantic model | 39 | `BaseModel` | Update request for LLM runtime settings. |
| [GitHubRuntimeSettingsResponse](../entities/GitHubRuntimeSettingsResponse.md) | Pydantic model | 52 | `BaseModel` | Resolved GitHub runtime settings. |
| [GitHubRuntimeSettingsUpdate](../entities/schemas_system_settings_GitHubRuntimeSettingsUpdate.md) | Pydantic model | 66 | `BaseModel` | Update request for GitHub runtime settings. |
| [WebIntakeRuntimeSettingsResponse](../entities/WebIntakeRuntimeSettingsResponse.md) | Pydantic model | 81 | `BaseModel` | Resolved controlled web-intake runtime settings. |
| [WebIntakeRuntimeSettingsUpdate](../entities/schemas_system_settings_WebIntakeRuntimeSettingsUpdate.md) | Pydantic model | 89 | `BaseModel` | Update request for controlled web-intake runtime settings. |
| [AppRuntimeSettingsResponse](../entities/AppRuntimeSettingsResponse.md) | Pydantic model | 98 | `BaseModel` | Resolved app-wide language behavior. |
| [AppRuntimeSettingsUpdate](../entities/schemas_system_settings_AppRuntimeSettingsUpdate.md) | Pydantic model | 106 | `BaseModel` | Update request for app-wide runtime settings. |
| [RestartRequiredSetting](../entities/schemas_system_settings_RestartRequiredSetting.md) | Pydantic model | 114 | `BaseModel` | Read-only setting that remains environment/startup bound. |
| [SystemSettingsResponse](../entities/SystemSettingsResponse.md) | Pydantic model | 121 | `BaseModel` | Runtime configuration summary. |
