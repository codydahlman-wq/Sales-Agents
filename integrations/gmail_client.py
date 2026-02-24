"""Gmail API client — read threads, fetch messages, and create draft replies."""

import os
import base64
from email.mime.text import MIMEText

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.modify",
]
GMAIL_TOKEN_PATH = "gmail_token.json"


class GmailClient:
    """Read emails and create draft replies via the Gmail API."""

    def __init__(self):
        self.service = build("gmail", "v1", credentials=self._get_credentials())

    def get_unread_emails(self, max_results: int = 10) -> list[dict]:
        """Fetch recent unread emails from the inbox."""
        response = self.service.users().messages().list(
            userId="me",
            labelIds=["INBOX", "UNREAD"],
            maxResults=max_results,
        ).execute()

        messages = response.get("messages", [])
        return [self.get_email(msg["id"]) for msg in messages]

    def get_email(self, message_id: str) -> dict:
        """Fetch a single email by message ID."""
        msg = self.service.users().messages().get(
            userId="me",
            id=message_id,
            format="full",
        ).execute()
        return self._format_message(msg)

    def get_thread(self, thread_id: str) -> list[dict]:
        """Fetch all emails in a thread, oldest first."""
        thread = self.service.users().threads().get(
            userId="me",
            id=thread_id,
            format="full",
        ).execute()
        return [self._format_message(msg) for msg in thread.get("messages", [])]

    def create_draft(
        self,
        to: str,
        subject: str,
        body: str,
        thread_id: str | None = None,
    ) -> dict:
        """Create a draft email reply saved in Gmail Drafts."""
        mime_msg = MIMEText(body, "plain")
        mime_msg["to"] = to
        mime_msg["subject"] = subject

        raw = base64.urlsafe_b64encode(mime_msg.as_bytes()).decode()
        draft_body: dict = {"message": {"raw": raw}}
        if thread_id:
            draft_body["message"]["threadId"] = thread_id

        draft = self.service.users().drafts().create(
            userId="me",
            body=draft_body,
        ).execute()
        return {"draft_id": draft["id"], "thread_id": thread_id, "ok": True}

    def _format_message(self, msg: dict) -> dict:
        headers = {
            h["name"].lower(): h["value"]
            for h in msg.get("payload", {}).get("headers", [])
        }
        body = self._extract_body(msg.get("payload", {}))
        return {
            "id": msg["id"],
            "thread_id": msg.get("threadId", ""),
            "subject": headers.get("subject", ""),
            "from": headers.get("from", ""),
            "to": headers.get("to", ""),
            "date": headers.get("date", ""),
            "snippet": msg.get("snippet", ""),
            "body": body,
            "labels": msg.get("labelIds", []),
        }

    def _extract_body(self, payload: dict) -> str:
        """Recursively extract plain-text body from a Gmail message payload."""
        mime_type = payload.get("mimeType", "")
        if mime_type == "text/plain":
            data = payload.get("body", {}).get("data", "")
            if data:
                return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")

        for part in payload.get("parts", []):
            text = self._extract_body(part)
            if text:
                return text
        return ""

    def _get_credentials(self) -> Credentials:
        creds = None
        if os.path.exists(GMAIL_TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_PATH, SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                creds_path = os.environ.get(
                    "GMAIL_CREDENTIALS_PATH",
                    os.environ.get("GOOGLE_CREDENTIALS_PATH", "credentials.json"),
                )
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
                creds = flow.run_local_server(port=0)
            with open(GMAIL_TOKEN_PATH, "w") as token_file:
                token_file.write(creds.to_json())
        return creds
