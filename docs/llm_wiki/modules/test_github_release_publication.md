# test_github_release_publication Module

**Path:** `backend/tests/test_github_release_publication.py`

## Description

A published GitHub release ships the one eligible WorkChord release its tag names, once.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.outbound_webhook` | `OutboundWebhookEvent` |
| `app.models.release` | `Release`, `release_tasks` |
| `app.models.triage` | `TriageItem` |
| `app.services.project_github_repository_service` | `ProjectGitHubRepositoryService` |
| `app.services.release_service` | `ReleaseRefusal`, `ReleaseService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date`, `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_github_release_publication.py"]
    n1 --> n0
    click n1 "../modules/test_github_release_publication.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_client` | `()` | — | — |
| `webhook_secret` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `_payload` | `(tag = 'v1.10.0', *, action = 'published', draft = False, prerelease = False, repo = REPO, published_at = PUBLISHED)` | — | — |
| `_deliver` | *(async)* `(payload, *, delivery = 'delivery-1', signature = True, event = 'release')` | — | — |
| `_release` | *(async)* `(db, project_id, *, version = '1.10.0', status = 'building', task_ids = (), **fields)` | — | — |
| `_map` | *(async)* `(project_id, *repositories)` | — | — |
| `_state` | *(async)* `(factory, release_id)` | — | — |
| `test_a_published_release_of_a_mapped_repository_ships_the_matching_release` | *(async)* `(delivery_store)` | — | — |
| `test_the_tag_names_the_version_with_or_without_a_leading_v` | *(async)* `(delivery_store)` | — | — |
| `test_drafts_prereleases_other_actions_and_unmapped_repositories_ship_nothing` | *(async)* `(delivery_store, payload, reason)` | `@pytest.mark.parametrize('payload,reason', [(_payload(draft=True), 'draft_release'), (_payload(prerelease=True), 'prerelease'), (_payload(action='created'), 'unsupported_action'), (_payload(action='edited'), 'unsupported_action'), (_payload(action='released'), 'unsupported_action'), (_payload(repo='other-org/other-repo'), 'repository_not_mapped')])` | — |
| `test_a_bad_signature_or_a_malformed_publication_changes_nothing` | *(async)* `(delivery_store)` | — | — |
| `test_missing_canceled_only_archived_only_and_ambiguous_matches_are_diagnosable` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `test_diagnosed_matches_raise_no_triage_item_unless_enabled` | *(async)* `(delivery_store)` | — | — |
| `test_repeated_and_redelivered_events_converge_on_one_shipment_and_one_link` | *(async)* `(delivery_store)` | — | — |
| `test_a_release_shipped_by_hand_keeps_its_shipment_and_gains_one_link` | *(async)* `(delivery_store)` | — | — |
| `test_a_release_canceled_or_moved_after_the_lookup_is_never_shipped` | *(async)* `(delivery_store)` | — | — |
| `test_repository_mapping_is_unique_case_insensitive_and_needs_management_permission` | *(async)* `(delivery_store)` | — | — |
| `test_replaying_a_delivery_after_the_release_was_reset_ships_nothing` | *(async)* `(delivery_store)` | — | — |
| `test_the_v_prefix_is_tried_only_when_the_exact_tag_matches_no_release_at_all` | *(async)* `(delivery_store)` | — | — |
| `test_a_version_edited_after_the_lookup_is_refused_under_the_lock` | *(async)* `(delivery_store)` | — | — |
