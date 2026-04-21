"""Pre-built Slack actions via Composio."""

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


def post_message(channel: str, text: str, *, user_id: str = "default") -> dict:
    """Post a message to a Slack channel."""
    return _session(user_id).execute(
        action="SLACKBOT_SENDS_A_MESSAGE_TO_A_SLACK_CHANNEL",
        params={"channel": channel, "text": text},
    )


def send_dm(slack_user: str, text: str, *, user_id: str = "default") -> dict:
    """Send a direct message to a Slack user."""
    return _session(user_id).execute(
        action="SLACKBOT_SENDS_A_MESSAGE_TO_A_SLACK_CHANNEL",
        params={"channel": slack_user, "text": text},
    )


def list_channels(*, user_id: str = "default") -> list[dict]:
    """List all Slack channels."""
    result = _session(user_id).execute(
        action="SLACK_LIST_CHANNELS",
        params={},
    )
    return result if isinstance(result, list) else [result]
