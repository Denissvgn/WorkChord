# prepare_publication

**Entry point:** `iteration_publish._prepare_publication`
**Modules involved:** [agent_service](../modules/agent_service.md), [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [iteration_publish](../modules/iteration_publish.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `iteration_ci.load_json`
2. `iteration_ci.load_json`
3. `iteration_ci.load_json`
4. `iteration_ci_jobs.Hold`
5. `iteration_ci_jobs.Hold`
6. `iteration_ci_jobs.Hold`
7. `iteration_ci_jobs.Hold`
8. `iteration_ci.project_ci_contract`
9. `iteration_ci_jobs.Hold`
10. `iteration_ci.validate_ci_receipt`
11. `iteration_ci_jobs.Hold`
12. `iteration_ci.verify_qualification`
13. `iteration_ci_jobs.Hold`
14. `iteration_ci_jobs.Hold`
15. `iteration_ci_jobs.Hold`
16. `iteration_ci_jobs.Hold`
17. `iteration_ci_jobs.Hold`
18. `iteration_ci_jobs.Hold`
19. `iteration_ci_jobs.Hold`
20. `iteration_ci_jobs.Hold`
21. `agent_service.validate_idempotency_key`
22. `iteration_ci_jobs.Hold`
23. `iteration_ci_jobs.digest`
24. `iteration_ci_jobs.digest`
25. `iteration_ci_jobs.Hold`

## Touches

- [agent_service](../modules/agent_service.md)
- [iteration_ci](../modules/iteration_ci.md)
- [iteration_ci_jobs](../modules/iteration_ci_jobs.md)
- [iteration_publish](../modules/iteration_publish.md)

## Behavior

This workflow starts at `iteration_publish._prepare_publication`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
