from functools import lru_cache

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from langchain_core.tools import tool

from app import config

# Read-only on purpose: the agent can never send, delete or modify email.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


@lru_cache(maxsize=1)
def _service():
    creds = Credentials.from_authorized_user_file(config.GMAIL_TOKEN_PATH, SCOPES)
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


@tool
def read_gmail(query: str = "", max_results: int = 10) -> str:
    """Read the user's own Gmail emails. Use ONLY for questions about the user's
    inbox or emails. `query` uses Gmail search syntax, e.g. 'from:amazon is:unread'.
    Returns sender, subject, date and a short snippet for each email."""
    max_results = max(1, min(int(max_results), 10))

    try:
        service = _service()
        refs = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
            .get("messages", [])
        )

        emails = []
        for ref in refs:
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=ref["id"],
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"],
                )
                .execute()
            )
            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
            emails.append(
                {
                    "from": headers.get("From"),
                    "subject": headers.get("Subject"),
                    "date": headers.get("Date"),
                    "snippet": msg.get("snippet"),
                }
            )
    except Exception as exc:  # missing token, expired auth, API error...
        return f"Gmail read failed: {exc}"

    return str(emails) if emails else "No emails matched that query."
