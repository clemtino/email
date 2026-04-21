"""
Composio app authorization helper.

Usage:
    python setup.py --app gmail
    python setup.py --app slack --reauth
    python setup.py --list
"""

import os
import sys
import argparse

try:
    from composio import Composio
except ImportError:
    print("Run: pip install composio")
    sys.exit(1)


def get_api_key() -> str:
    key = os.environ.get("COMPOSIO_API_KEY")
    if not key:
        raise EnvironmentError(
            "COMPOSIO_API_KEY not set.\n"
            "Get a free key at https://platform.composio.dev\n"
            "Then: export COMPOSIO_API_KEY='your-key'"
        )
    return key


def authorize_app(app_name: str, user_id: str, reauth: bool) -> None:
    composio = Composio(api_key=get_api_key())

    connected = composio.connected_accounts.list(user_id=user_id)
    already = [a for a in connected if a.app_name.lower() == app_name.lower()]

    if already and not reauth:
        print(f"✓ {app_name} already connected (use --reauth to reconnect)")
        return

    print(f"\nConnecting {app_name}...")
    auth = composio.initiate_connection(app_name=app_name, user_id=user_id)

    if hasattr(auth, "redirect_url") and auth.redirect_url:
        print(f"\nAuthorize here:\n  {auth.redirect_url}\n")
        input("Press Enter after authorizing in your browser...")
        print(f"✓ {app_name} connected successfully")
    else:
        print(f"✓ {app_name} connected (no OAuth required)")


def list_connected(user_id: str) -> None:
    composio = Composio(api_key=get_api_key())
    accounts = composio.connected_accounts.list(user_id=user_id)
    if not accounts:
        print("No apps connected yet.")
        return
    print(f"\nConnected apps for user '{user_id}':")
    for acc in accounts:
        status = getattr(acc, "status", "active")
        print(f"  ✓ {acc.app_name:<20} ({status})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Composio app authorization")
    parser.add_argument("--app", help="App name to authorize (e.g. gmail, slack, github)")
    parser.add_argument("--reauth", action="store_true", help="Force re-authorization")
    parser.add_argument("--user-id", default="default", help="Composio user ID")
    parser.add_argument("--list", action="store_true", help="List connected apps")
    args = parser.parse_args()

    if args.list:
        list_connected(args.user_id)
    elif args.app:
        authorize_app(args.app, args.user_id, args.reauth)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
