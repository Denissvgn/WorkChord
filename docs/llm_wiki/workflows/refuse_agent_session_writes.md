# refuse_agent_session_writes

**Entry point:** `http_authority.refuse_agent_session_writes`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [session_service](../modules/session_service.md)

> Refuse every request but a read and its own sign-out on an agent's admin session.

Runs before any route decides, public capabilities and unauthenticated
identity routes included, so the session cannot reach a write that would
otherwise need no credential at all.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `app_authority.internal_authority`
3. `session_service._get_session_by_token`
4. `app_authority.AuthorityError`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `http_authority.refuse_agent_session_writes`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
