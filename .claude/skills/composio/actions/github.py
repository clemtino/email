"""Pre-built GitHub actions via Composio."""

from __future__ import annotations
import os
import sys

try:
    from composio import Composio
except ImportError:
    print("Run: pip install composio")
    sys.exit(1)


def _session(user_id: str = "default"):
    key = os.environ.get("COMPOSIO_API_KEY")
    if not key:
        raise EnvironmentError("COMPOSIO_API_KEY not set")
    return Composio(api_key=key).create(user_id=user_id)


def create_issue(
    owner: str,
    repo: str,
    title: str,
    body: str = "",
    labels: list[str] | None = None,
    *,
    user_id: str = "default",
) -> dict:
    """Create a GitHub issue."""
    return _session(user_id).execute(
        action="GITHUB_CREATE_ISSUE",
        params={
            "owner": owner,
            "repo": repo,
            "title": title,
            "body": body,
            "labels": labels or [],
        },
    )


def list_issues(
    owner: str,
    repo: str,
    state: str = "open",
    label: str = "",
    *,
    user_id: str = "default",
) -> list[dict]:
    """List issues for a repository."""
    params: dict = {"owner": owner, "repo": repo, "state": state}
    if label:
        params["labels"] = label
    result = _session(user_id).execute(action="GITHUB_LIST_ISSUES", params=params)
    return result if isinstance(result, list) else [result]


def add_comment(
    owner: str,
    repo: str,
    issue_number: int,
    body: str,
    *,
    user_id: str = "default",
) -> dict:
    """Add a comment to a GitHub issue or PR."""
    return _session(user_id).execute(
        action="GITHUB_CREATE_ISSUE_COMMENT",
        params={"owner": owner, "repo": repo, "issue_number": issue_number, "body": body},
    )
