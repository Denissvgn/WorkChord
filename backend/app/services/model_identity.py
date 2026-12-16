"""Runtime reports are compared with the configured alias, never a storage key."""


def matches_runtime_model(reported: str | None, configured: str | None) -> bool:
    """Keep versions, provider syntax and effort suffixes significant."""
    return bool(configured and configured.strip() and reported == configured)
