# QuotaCoverageService_report

**Entry point:** `quota_coverage.QuotaCoverageService.report`
**Modules involved:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [quota_coverage](../modules/quota_coverage.md), [time](../modules/time.md)

> Include unbound and disabled directory actors. Archived identities retain their ledger only.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `app_authority.internal_authority`
3. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `quota_coverage.QuotaCoverageService.report`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
