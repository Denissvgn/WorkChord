"""Parse GitHub URLs that trace delivery work: pull requests, issues, branches, commits and tags."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Optional
from urllib.parse import urlparse

SUPPORTED_GITHUB_LINKS_MESSAGE = (
    "Only GitHub pull request, issue, branch, commit, and tag URLs are supported"
)
# A full SHA-1 or SHA-256 object name. A short SHA can become ambiguous, and two
# spellings of one commit would defeat duplicate detection.
_FULL_COMMIT_SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


class GitHubLinkError(ValueError):
    """Raised when a URL is not a supported GitHub link."""


@dataclass(frozen=True)
class ParsedGitHubLink:
    """Normalized GitHub link details ready for persistence."""

    github_type: str
    owner: str
    repo: str
    repo_full_name: str
    number: Optional[int]
    branch: Optional[str]
    external_key: str
    url: str
    title: str
    sha: Optional[str] = None
    tag: Optional[str] = None

    @property
    def metadata_json(self) -> dict[str, Any]:
        """Return the public metadata stored with the external link."""
        metadata: dict[str, Any] = {
            "github_type": self.github_type,
            "owner": self.owner,
            "repo": self.repo,
            "repo_full_name": self.repo_full_name,
        }
        if self.number is not None:
            metadata["number"] = self.number
        if self.branch is not None:
            metadata["branch"] = self.branch
        if self.sha is not None:
            metadata["sha"] = self.sha
        if self.tag is not None:
            metadata["tag"] = self.tag
        return metadata


def full_commit_sha(value: Any) -> Optional[str]:
    """The canonical spelling of a full commit SHA; None for a missing, short or malformed one.

    Two unusable values never name the same commit, so test for None before comparing results.
    """
    sha = value.lower() if isinstance(value, str) else ""
    return sha if _FULL_COMMIT_SHA.fullmatch(sha) else None


def _commit(owner: str, repo: str, raw_sha: str) -> ParsedGitHubLink:
    sha = full_commit_sha(raw_sha)
    if sha is None:
        raise GitHubLinkError("GitHub commit URLs must use the full commit SHA")
    repo_full_name = f"{owner}/{repo}"
    return ParsedGitHubLink(
        github_type="commit",
        owner=owner,
        repo=repo,
        repo_full_name=repo_full_name,
        number=None,
        branch=None,
        sha=sha,
        external_key=f"{repo_full_name}@{sha}",
        url=f"https://github.com/{repo_full_name}/commit/{sha}",
        title=f"{repo_full_name} commit {sha[:12]}",
    )


def parse_github_url(raw_url: str) -> ParsedGitHubLink:
    """Parse a GitHub pull request, issue, branch, commit, or release tag URL."""
    url = (raw_url or "").strip()
    if not url:
        raise GitHubLinkError("GitHub URL is required")

    try:
        parsed = urlparse(url if "://" in url else f"https://{url}")
        hostname = (parsed.hostname or "").lower()
    except ValueError as exc:  # for example an unclosed IPv6 bracket
        raise GitHubLinkError(SUPPORTED_GITHUB_LINKS_MESSAGE) from exc
    if parsed.scheme not in {"http", "https"} or hostname not in {
        "github.com",
        "www.github.com",
    }:
        raise GitHubLinkError(SUPPORTED_GITHUB_LINKS_MESSAGE)

    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) < 4:
        raise GitHubLinkError(SUPPORTED_GITHUB_LINKS_MESSAGE)

    owner, repo, link_type = parts[0], parts[1], parts[2]
    repo_full_name = f"{owner}/{repo}"

    if link_type == "pull" and parts[3].isdecimal():
        if len(parts) >= 6 and parts[4] == "commits":
            return _commit(owner, repo, parts[5])
        number = int(parts[3])
        return ParsedGitHubLink(
            github_type="pull_request",
            owner=owner,
            repo=repo,
            repo_full_name=repo_full_name,
            number=number,
            branch=None,
            external_key=f"{repo_full_name}#{number}",
            url=f"https://github.com/{repo_full_name}/pull/{number}",
            title=f"{repo_full_name} PR #{number}",
        )

    if link_type == "issues" and parts[3].isdecimal():
        number = int(parts[3])
        return ParsedGitHubLink(
            github_type="issue",
            owner=owner,
            repo=repo,
            repo_full_name=repo_full_name,
            number=number,
            branch=None,
            external_key=f"{repo_full_name}#{number}",
            url=f"https://github.com/{repo_full_name}/issues/{number}",
            title=f"{repo_full_name} issue #{number}",
        )

    if link_type == "commit" and len(parts) == 4:
        return _commit(owner, repo, parts[3])

    if link_type == "releases" and len(parts) >= 5 and parts[3] == "tag":
        tag = "/".join(parts[4:]).strip("/")
        if tag:
            return ParsedGitHubLink(
                github_type="tag",
                owner=owner,
                repo=repo,
                repo_full_name=repo_full_name,
                number=None,
                branch=None,
                tag=tag,
                external_key=f"{repo_full_name}@refs/tags/{tag}",
                url=f"https://github.com/{repo_full_name}/releases/tag/{tag}",
                title=f"{repo_full_name} tag {tag}",
            )

    if link_type == "tree":
        branch = "/".join(parts[3:]).strip("/")
        if branch:
            return ParsedGitHubLink(
                github_type="branch",
                owner=owner,
                repo=repo,
                repo_full_name=repo_full_name,
                number=None,
                branch=branch,
                external_key=f"{repo_full_name}@{branch}",
                url=f"https://github.com/{repo_full_name}/tree/{branch}",
                title=f"{repo_full_name} branch {branch}",
            )

    raise GitHubLinkError(SUPPORTED_GITHUB_LINKS_MESSAGE)


def require_github_link(raw_url: str, github_type: str) -> str:
    """Return the normalized URL when it is a GitHub link of the given type."""
    parsed = parse_github_url(raw_url)
    if parsed.github_type != github_type:
        raise GitHubLinkError(
            f"Expected a GitHub {github_type.replace('_', ' ')} URL, got a {parsed.github_type.replace('_', ' ')} URL"
        )
    return parsed.url


def commit_url_sha(url: Any) -> Optional[str]:
    """The canonical SHA a GitHub commit URL names; None for anything else.

    Every reader of a submitted commit uses this one: the merge check, approvals, the GitHub
    reconciliation and the delivery evidence.
    """
    try:
        parsed = parse_github_url(url) if isinstance(url, str) else None
    except ValueError:
        return None
    return parsed.sha if parsed is not None and parsed.github_type == "commit" else None


def pull_request_key(url: Optional[str]) -> Optional[str]:
    """Return the case-insensitive identity of a GitHub pull request URL."""
    try:
        parsed = parse_github_url(url) if isinstance(url, str) else None
    except ValueError:
        return None
    return parsed.external_key.casefold() if parsed and parsed.github_type == "pull_request" else None


def normalize_target_branch(value: str) -> str:
    """Normalize a configured branch to the short ref GitHub reports."""
    branch = value.strip().removeprefix("refs/heads/")
    if not branch or len(branch) > 255 or any(char.isspace() for char in branch):
        raise ValueError("Use a branch name without spaces")
    return branch
