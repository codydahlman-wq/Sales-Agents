import os
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
TOKEN_PATH = "token.json"


class GoogleCalendarClient:
    """Reads meeting activity from Google Calendar for the past week."""

    def __init__(self):
        self.service = build("calendar", "v3", credentials=self._get_credentials())

    def get_meetings_past_week(self, calendar_id: str = "primary") -> list[dict]:
        """Fetch all meetings from the past 7 days."""
        now = datetime.utcnow()
        week_ago = now - timedelta(days=7)

        events_result = self.service.events().list(
            calendarId=calendar_id,
            timeMin=week_ago.isoformat() + "Z",
            timeMax=now.isoformat() + "Z",
            singleEvents=True,
            orderBy="startTime",
            maxResults=200,
        ).execute()

        return [self._format_event(e) for e in events_result.get("items", [])]

    def get_meetings_for_contact(self, contact_email: str, calendar_id: str = "primary") -> list[dict]:
        """Find meetings involving a specific contact in the past week."""
        all_meetings = self.get_meetings_past_week(calendar_id)
        return [
            m for m in all_meetings
            if any(contact_email.lower() in att.get("email", "").lower() for att in m["attendees"])
        ]

    def get_upcoming_meetings(self, calendar_id: str = "primary", days: int = 7) -> list[dict]:
        """Fetch upcoming meetings for the next N days."""
        now = datetime.utcnow()
        future = now + timedelta(days=days)

        events_result = self.service.events().list(
            calendarId=calendar_id,
            timeMin=now.isoformat() + "Z",
            timeMax=future.isoformat() + "Z",
            singleEvents=True,
            orderBy="startTime",
            maxResults=200,
        ).execute()

        return [self._format_event(e) for e in events_result.get("items", [])]

    def _format_event(self, event: dict) -> dict:
        start = event.get("start", {})
        end = event.get("end", {})
        return {
            "id": event.get("id", ""),
            "summary": event.get("summary", "No title"),
            "start": start.get("dateTime", start.get("date", "")),
            "end": end.get("dateTime", end.get("date", "")),
            "attendees": [
                {
                    "email": att.get("email", ""),
                    "name": att.get("displayName", ""),
                    "response": att.get("responseStatus", ""),
                }
                for att in event.get("attendees", [])
            ],
            "organizer": event.get("organizer", {}).get("email", ""),
            "location": event.get("location", ""),
            "description": event.get("description", ""),
            "status": event.get("status", ""),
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
