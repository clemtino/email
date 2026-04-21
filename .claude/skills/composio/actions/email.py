"""Pre-built email actions via Composio (Gmail / Outlook)."""

from __future__ import annotations
import os
import sys

try:
    from composio import Composio
except ImportError:
    print("Run: pip install composio")
    sys.exit(1)


def _client() -> Composio:
    key = os.environ.get("COMPOSIO_API_KEY")
    if not key:
        raise EnvironmentError("COMPOSIO_API_KEY not set")
    return Composio(api_key=key)


def send_email(
    to: str,
    subject: str,
    body: str,
    *,
    user_id: str = "default",
    provider: str = "gmail",
) -> dict:
    """Send an email via Gmail or Outlook."""
    composio = _client()
    session = composio.create(user_id=user_id)
    action = "GMAIL_SEND_EMAIL" if provider == "gmail" else "OUTLOOK_SEND_EMAIL"
    return session.execute(
        action=action,
        params={"to": to, "subject": subject, "body": body},
    )


def list_inbox(
    *,
    user_id: str = "default",
    max_results: int = 10,
    query: str = "",
    provider: str = "gmail",
) -> list[dict]:
    """Fetch recent inbox messages."""
    composio = _client()
    session = composio.create(user_id=user_id)
    action = "GMAIL_LIST_THREADS" if provider == "gmail" else "OUTLOOK_LIST_MESSAGES"
    result = session.execute(
        action=action,
        params={"maxResults": max_results, "q": query},
    )
    return result if isinstance(result, list) else [result]


def reply_to_email(
    thread_id: str,
    body: str,
    *,
    user_id: str = "default",
    provider: str = "gmail",
) -> dict:
    """Reply to an existing email thread."""
    composio = _client()
    session = composio.create(user_id=user_id)
    action = "GMAIL_REPLY_TO_THREAD" if provider == "gmail" else "OUTLOOK_REPLY_EMAIL"
    return session.execute(
        action=action,
        params={"threadId": thread_id, "body": body},
    )


if __name__ == "__main__":
    # Quick smoke test
    import json
    msgs = list_inbox(max_results=3)
    print(json.dumps(msgs, indent=2, default=str))
