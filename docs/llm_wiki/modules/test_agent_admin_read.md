# test_agent_admin_read Module

**Path:** `backend/tests/test_agent_admin_read.py`

## Description

The admin:read agent scope: listed admin reads with an agent's own key, redacted, audited, never writes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `ADMIN_READ_ROUTES`, `ADMIN_READ_SCOPE`, `admin_read_route`, `redact_admin_read`, `secret_field_name` |
| `app.authority` | `Authority` |
| `app.config` | `get_settings` |
| `app.http_authority` | `AGENT_ADMIN_SESSION_ROUTE`, `public_capability` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentRunEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceMembership` |
| `app.models.outbound_webhook` | `OutboundWebhookTarget` |
| `app.routers.agent_catalog` | `get_model_catalog_principal` |
| `app.schemas.agent` | `SUPPORTED_AGENT_SCOPES` |
| `app.schemas.agent_team_setup` | `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS` |
| `app.services.agent_team_setup_service` | `extra_scopes_held`, `preset_scopes_missing` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `starlette.requests` | `Request` |
| `tests.support.routes` | `api_routes`, `api_operations` |
| `tests.test_agent_write_route_authority` | `AGENT_WRITE_ROUTES_WITHOUT_SCOPE` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `local_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_admin_read.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_agent_admin_read.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `client` | `(**headers)` | — | — |
| `key_client` | `()` | — | — |
| `agent_client` | `(api_key)` | — | — |
| `create_agent` | *(async)* `(name, scopes)` | — | — |
| `concrete` | `(template, ids)` | — | — |
| `seed_reads` | *(async)* `(factory, scenario, actor_id)` | — | Seed one row behind each detail route and credential material behind several reads. |
| `seeded_secret_settings` | `(monkeypatch)` | `@pytest.fixture` | — |
| `test_the_scope_is_supported_and_no_preset_holds_it` | `()` | — | — |
| `test_every_listed_admin_read_is_a_real_get_route` | `()` | — | — |
| `test_no_route_with_another_method_is_marked_an_admin_read` | `()` | — | Every route and method of the app, walked: only GET on a listed route qualifies. |
| `test_an_agent_with_the_scope_reads_every_listed_route_and_without_it_is_refused` | *(async)* `(managed_store, seeded_secret_settings)` | — | — |
| `same_agent` | `(body)` | — | A refusal as any agent without a project role gets it: the notice names each agent's own principal. |
| `test_the_scope_never_satisfies_a_write` | *(async)* `(managed_store)` | — | Every route of the app with a method other than GET refuses an agent that holds only admin:read. |
| `test_each_read_is_audited_with_the_agent_and_the_route` | *(async)* `(managed_store)` | — | — |
| `test_grant_and_revoke_are_audited_and_apply_on_the_next_request` | *(async)* `(managed_store)` | — | — |
| `test_the_full_admin_scope_keeps_its_behaviour` | *(async)* `(managed_store)` | — | — |
| `test_redaction_drops_secret_fields_and_credential_shaped_values` | `()` | — | — |
| `test_secret_names_match_whatever_their_case_and_separators` | `(name)` | `@pytest.mark.parametrize('name', ['APIKeys', 'apiKey', 'x-api-key', 'sshKey', 'ssh_key', 'PrivateKey', 'userPwd', 'pwd', 'auth', 'auth_header', 'jwt', 'idJwt', 'bearer', 'bearerValue', 'signature', 'webhookSignature', 'clientSecret', 'refreshToken', 'Cookie', 'otp', 'credentialRef', 'passphrase'])` | — |
| `test_ordinary_names_are_kept` | `(name)` | `@pytest.mark.parametrize('name', ['catalog_key', 'actorKey', 'topology_key', 'key', 'author', 'authority', 'display_name', 'keyboard', 'passed', 'otpimal'])` | — |
| `test_secret_named_fields_holding_objects_go_whole` | `()` | — | — |
| `test_credentials_in_free_text_are_replaced` | `(text, leaked)` | `@pytest.mark.parametrize(('text', 'leaked'), [('charged with sk_live_51HabcdEFGhijkLMNop', 'sk_live_51HabcdEFGhijkLMNop'), ('test key rk_test_abcdefgh12345678 set', 'rk_test_abcdefgh12345678'), ('aws AKIAIOSFODNN7EXAMPLE configured', 'AKIAIOSFODNN7EXAMPLE'), ('session ASIAY34FZKBOKMUTVV7A expires', 'ASIAY34FZKBOKMUTVV7A'), ('got eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U back', 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U'), ('Authorization: Basic dXNlcjpwYXNzd29yZA==', 'dXNlcjpwYXNzd29yZA=='), ('Authorization: Bearer abcdefghij.klmnop', 'abcdefghij.klmnop'), ('login password=hunter2secret now', 'hunter2secret'), ('with token: tok-12345678 ok', 'tok-12345678'), ('retry secret="quoted value"', 'quoted value'), ("set DB_PASSWORD='p@ss w0rd'", 'p@ss w0rd'), ('call ?api_key=abc123&page=2', 'abc123'), ('json {"client_secret": "cs-value"}', 'cs-value'), ('clone https://deploy:s3cr3tpass@git.example.com/repo.git', 's3cr3tpass'), ('notify https://hooks.slack.com/services/T000/B000/XXXXXXXXXXXXXXXX', 'XXXXXXXXXXXXXXXX'), ('notify https://discord.com/api/webhooks/123/abcDEF', 'abcDEF'), ('whsec_abcdefgh12345678 signing', 'whsec_abcdefgh12345678')])` | — |
| `test_ordinary_text_is_kept` | `(text)` | `@pytest.mark.parametrize('text', ['Basic settings were applied', 'The author: Bob', 'Basic Configuration', 'https://git.example.com/repo.git', 'used 1200 input tokens', 'task 42 resolved'])` | — |
| `test_url_user_information_keeps_the_host` | `()` | — | — |
| `test_admin_read_is_not_preset_drift` | `()` | — | — |
| `assert_role_refusal` | `(response, kind, principal_id = None)` | — | — |
| `test_a_signed_in_person_without_the_role_gets_403_and_no_credential_still_gets_401` | *(async)* `(managed_store)` | — | — |
| `test_a_trusted_local_browser_without_admin_access_gets_403_for_the_roster` | *(async)* `(local_store)` | — | — |
| `_uses` | `(dependant, call)` | — | — |
| `_catalog_principal_operations` | `()` | — | — |
| `test_every_catalog_router_route_tells_the_local_browser_whom_to_ask` | *(async)* `(local_store, method, path)` | `@pytest.mark.parametrize(('method', 'path'), CATALOG_PRINCIPAL_OPERATIONS)` | — |
| `test_every_catalog_router_route_answers_401_without_a_credential_when_managed` | *(async)* `(managed_store, method, path)` | `@pytest.mark.parametrize(('method', 'path'), CATALOG_PRINCIPAL_OPERATIONS)` | — |
