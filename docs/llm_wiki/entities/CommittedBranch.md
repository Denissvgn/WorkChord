# CommittedBranch

**Location:** `scripts/ci/tests/test_check_markdown_links.py:175`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_check_markdown_links](../modules/test_check_markdown_links.md)

## Description

The link check diffs a committed branch against its base, from a real git repository.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `tearDown` | `()` | — | — |
| `_git` | `(*args)` | — | — |
| `_commit` | `(relative, text, message)` | — | — |
| `_run` | `(argv)` | — | — |
| `test_base_option_checks_markdown_committed_on_branch` | `()` | — | — |
| `test_unknown_flag_exits_with_usage_error` | `()` | — | — |
| `test_unresolvable_base_exits_nonzero` | `()` | — | — |
| `test_default_uses_merge_base_with_origin_main` | `()` | — | — |
| `test_missing_upstream_reports_how_to_supply_a_base` | `()` | — | — |
| `test_unrelated_history_reports_how_to_restore_a_merge_base` | `()` | — | — |
| `test_environment_base_and_head_are_used_without_origin_main` | `()` | — | — |
| `test_paths_with_spaces_ignore_environment_and_git_history` | `()` | — | — |
| `test_explicit_and_diff_modes_anchor_links_at_checkout_root` | `()` | — | — |
| `test_requested_head_content_is_used_after_the_guide_is_fixed` | `()` | — | — |
| `test_pull_request_head_checks_targets_from_its_own_tree` | `()` | — | — |
| `test_requested_tree_resolves_file_and_directory_symlinks` | `()` | — | — |
| `test_diff_reads_markdown_through_a_file_symlink` | `()` | — | — |
| `test_unreadable_selected_document_fails` | `()` | — | — |
| `test_diff_ignores_deleted_documents_wiki_and_non_markdown` | `()` | — | — |
| `_main_has` | `(files)` | — | — |
| `test_renamed_heading_is_found_through_an_unchanged_link` | `()` | — | — |
| `test_renamed_heading_fails_the_script_the_documentation_job_runs` | `()` | — | — |
| `test_sections_come_from_the_requested_head_not_the_working_copy` | `()` | — | — |
| `test_sections_broken_before_the_change_are_listed_without_failing` | `()` | — | — |
| `test_the_baseline_is_the_merge_base` | `()` | — | — |
| `test_range_skips_wiki_sources_deleted_files_and_documents_out_of_scope` | `()` | — | — |
| `test_changed_documents_outside_the_scanned_folders_have_their_sections_checked` | `()` | — | — |
| `test_range_resolves_sections_through_symlinks` | `()` | — | — |
| `test_unreadable_destinations_and_git_failures_fail_the_run` | `()` | — | — |
| `test_a_document_unreadable_at_the_base_does_not_excuse_a_missing_section` | `()` | — | — |
| `test_every_spelling_excludes_generated_pages_and_counts_other_documents` | `()` | — | — |
| `test_missing_positional_path_exits_nonzero` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CommittedBranch (scripts/ci/tests/test_check_markdown_links.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_check_markdown_links.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_markdown_links](../modules/test_check_markdown_links.md) | 33 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
