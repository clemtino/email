---
name: composio
description: >
  Connect Claude to 1000+ external apps and take real actions — send emails via Gmail/Outlook,
  create GitHub issues, post Slack messages, update Notion pages, query databases, and more.
  Use this skill when the user wants Claude to actually DO something in an external service,
  not just generate text about it.
---

# composio — App Integration Router

## When to Use This Skill

Trigger this skill when the user asks Claude to:

- **Email** — "Send an email to...", "Reply to...", "Draft and send..."
- **Slack/Teams** — "Post to #channel", "Send a DM to..."
- **GitHub/GitLab** — "Create an issue", "Open a PR", "Add a comment"
- **Notion/Confluence** — "Add this to my Notion", "Update the page..."
- **Sheets/Airtable** — "Log this to my spreadsheet", "Add a row to..."
- **Calendar** — "Schedule a meeting", "Create an event"
- **CRM** — "Add lead to HubSpot", "Update Salesforce contact"
- **Any cross-app workflow** — "Find GitHub issues labeled bug, summarize, post to Slack"

---

## Setup (one-time)

### 1. Get API Key

```
https://platform.composio.dev
```

Create a free account and copy your API key.

### 2. Set Environment Variable

```bash
export COMPOSIO_API_KEY="your-key-here"
# Add to ~/.bashrc or ~/.zshrc to persist
```

### 3. Install Dependencies

```bash
pip install composio anthropic
```

### 4. Authorize Apps (first use per app)

Run the setup script:

```bash
python .claude/skills/composio/setup.py --app gmail
python .claude/skills/composio/setup.py --app slack
# etc.
```

Or let Claude handle it — on first use of an app, Claude will provide an OAuth link.

---

## Usage Examples

### Send an Email
```
Send an email to alice@example.com — Subject: "Meeting follow-up", Body: "Thanks for the call today, here's a summary..."
```

### Create a GitHub Issue
```
Create a GitHub issue in my-org/my-repo titled "Fix login timeout" with label bug
```

### Post to Slack
```
Post to Slack #engineering: "Deploy v2.4.0 complete — all systems green"
```

### Cross-App Workflow
```
Find all GitHub issues labeled "customer-bug" opened this week, summarize them, and post the summary to Slack #bugs
```

### Update a Database
```
Add a new row to my Airtable "Leads" base: Name=John Smith, Company=Acme, Status=New
```

---

## Supported Apps (1000+)

| Category | Apps |
|----------|------|
| **Email** | Gmail, Outlook, SendGrid, Mailchimp |
| **Chat** | Slack, Discord, Teams, Telegram |
| **Dev** | GitHub, GitLab, Jira, Linear, Notion |
| **Docs** | Google Docs, Confluence, Dropbox |
| **Data** | Google Sheets, Airtable, PostgreSQL, Snowflake |
| **CRM** | HubSpot, Salesforce, Pipedrive, Attio |
| **Calendar** | Google Calendar, Outlook Calendar |
| **Social** | Twitter/X, LinkedIn, Reddit |
| **Storage** | Drive, Dropbox, S3 |
| **AI** | OpenAI, Replicate, ElevenLabs |

Full list: `python .claude/skills/composio/composio_client.py --list-apps`

---

## How It Works

```
User asks → Claude parses intent → Composio Tool Router selects tool
→ OAuth check (one-time per app) → Action executes → Result returned
```

Implementation: see `composio_client.py` for the MCP server setup and `actions/` for pre-built action helpers.

---

## Auth Flow

When Claude needs to use an app for the first time:
```
To send emails via Gmail, I need authorization.
Please visit: https://auth.composio.dev/...
Say "done" when you've authorized.
```

The connection persists afterward — no re-auth needed.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `COMPOSIO_API_KEY not set` | Run `export COMPOSIO_API_KEY="your-key"` |
| `App not authorized` | Click the OAuth link Claude provides |
| `Action failed` | Check app permissions; run `setup.py --app NAME --reauth` |
| `Tool not found` | Be specific: "Gmail" not "email", "Slack #general" not "message" |
