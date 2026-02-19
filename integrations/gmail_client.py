import os
import base64
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
TOKEN_PATH = "gmail_token.json"


class GmailClient:
    """Reads email threads from Gmail to surface relevant deal correspondence."""

    def __init__(self):
        self.service = build("gmail", "v1", credentials=self._get_credentials())

    def get_recent_threads(self, days: int = 7) -> list[dict]:
        """Fetch email threads from the past N days."""
        after_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y/%m/%d")
        return self._search_threads(f"after:{after_date}")

    def get_threads_for_contact(self, contact_email: str, days: int = 7) -> list[dict]:
        """Fetch email threads involving a specific contact in the past N days."""
        after_date = (datetime.utcnow() - timedelta(days=days)).strftime("%Y/%m/%d")
        query = f"(from:{contact_email} OR to:{contact_email}) after:{after_date}"
        return self._search_threads(query)

    def search_threads(self, query: str, max_results: int = 20) -> list[dict]:
        """Search for email threads matching an arbitrary Gmail query string."""
        return self._search_threads(query, max_results=max_results)

    def _search_threads(self, query: str, max_results: int = 20) -> list[dict]:
        result = self.service.users().threads().list(
            userId="me", q=query, maxResults=max_results
        ).execute()

        threads = []
        for thread_stub in result.get("threads", []):
            thread = self.service.users().threads().get(
                userId="me", id=thread_stub["id"], format="metadata",
                metadataHeaders=["Subject", "From", "To", "Date"],
            ).execute()
            threads.append(self._format_thread(thread))
        return threads

    def _format_thread(self, thread: dict) -> dict:
        messages = thread.get("messages", [])
        first = messages[0] if messages else {}
        last = messages[-1] if messages else {}

        def _header(msg: dict, name: str) -> str:
            for h in msg.get("payload", {}).get("headers", []):
                if h.get("name", "").lower() == name.lower():
                    return h.get("value", "")
            return ""

        return {
            "id": thread.get("id", ""),
            "subject": _header(first, "Subject") or "(no subject)",
            "from": _header(first, "From"),
            "to": _header(first, "To"),
            "date": _header(last, "Date"),
            "message_count": len(messages),
            "snippet": last.get("snippet", ""),
        }

    def _get_credentials(self) -> Credentials:
        creds = None
        if os.path.exists(TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                credentials_path = os.environ.get("GOOGLE_CREDENTIALS_PATH", "credentials.json")
                flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)
            with open(TOKEN_PATH, "w") as token:
                token.write(creds.to_json())
        return creds
