# submissions

**Entry point:** `delivery_evidence._submissions`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [github_links](../modules/github_links.md), [services_delivery_evidence](../modules/services_delivery_evidence.md), [time](../modules/time.md)

> Each task's submitted run that still delivers its current evidence, with its commit and pull request key.

A run stops being current once the task went back to work after it, or once a
later evidence revision did not come from it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.as_utc`
3. `time.as_utc`
4. `delivery_merge_gate.submitted_commit`
5. `github_links.pull_request_key`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [github_links](../modules/github_links.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_evidence._submissions`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
