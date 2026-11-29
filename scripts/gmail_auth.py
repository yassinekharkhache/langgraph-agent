"""One-time OAuth flow that creates token.json for the Gmail tool.

Usage (from the project root):
    python -m scripts.gmail_auth
"""

from google_auth_oauthlib.flow import InstalledAppFlow

from app import config
from app.tools.gmail import SCOPES


def main():
    flow = InstalledAppFlow.from_client_secrets_file(config.GMAIL_CREDENTIALS_PATH, SCOPES)
    creds = flow.run_local_server(port=0)
    with open(config.GMAIL_TOKEN_PATH, "w") as f:
        f.write(creds.to_json())
    print(f"Saved credentials to {config.GMAIL_TOKEN_PATH}")


if __name__ == "__main__":
    main()
