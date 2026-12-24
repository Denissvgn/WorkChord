# github_links Module

**Path:** `backend/app/utils/github_links.py`

## Description

Parse GitHub URLs that trace delivery work: pull requests, issues, branches, commits and tags.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `dataclasses` | `dataclass` |
| `re` | `re` |
| `typing` | `Any`, `Optional` |
| `urllib.parse` | `urlparse` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/utils/github_links.py"]
    n0 --> n1
    click n1 "../modules/github_links.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (25) |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHubLinkError](../entities/GitHubLinkError.md) | 17 | `ValueError` | Raised when a URL is not a supported GitHub link. |
| [ParsedGitHubLink](../entities/ParsedGitHubLink.md) | 22 | — | Normalized GitHub link details ready for persistence. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `full_commit_sha` | `(value: Any) -> Optional[str]` | — | The canonical spelling of a full commit SHA; None for a missing, short or malformed one. |
| `_commit` | `(owner: str, repo: str, raw_sha: str) -> ParsedGitHubLink` | — | — |
| `parse_github_url` | `(raw_url: str) -> ParsedGitHubLink` | — | Parse a GitHub pull request, issue, branch, commit, or release tag URL. |
| `require_github_link` | `(raw_url: str, github_type: str) -> str` | — | Return the normalized URL when it is a GitHub link of the given type. |
| `commit_url_sha` | `(url: Any) -> Optional[str]` | — | The canonical SHA a GitHub commit URL names; None for anything else. |
| `pull_request_key` | `(url: Optional[str]) -> Optional[str]` | — | Return the case-insensitive identity of a GitHub pull request URL. |
| `normalize_target_branch` | `(value: str) -> str` | — | Normalize a configured branch to the short ref GitHub reports. |
