import os
import base64
import requests
from datetime import datetime, timedelta


class GongClient:
    """Fetches call activity and insights from Gong for AE prep briefings."""

    BASE_URL = "https://api.gong.io"

    def __init__(self):
        access_key = os.environ["GONG_ACCESS_KEY"]
        access_key_secret = os.environ["GONG_ACCESS_KEY_SECRET"]
        token = base64.b64encode(f"{access_key}:{access_key_secret}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
        }

    def get_calls_past_week(self) -> list[dict]:
        """Fetch all Gong calls from the past 7 days."""
        now = datetime.utcnow()
        week_ago = now - timedelta(days=7)
        params = {
            "fromDateTime": week_ago.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "toDateTime": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        calls = []
        cursor = None
        while True:
            if cursor:
                params["cursor"] = cursor
            response = requests.get(
                f"{self.BASE_URL}/v2/calls",
                headers=self.headers,
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            calls.extend([self._format_call(c) for c in data.get("calls", [])])
            cursor = data.get("records", {}).get("cursor")
            if not cursor:
                break

        return calls

    def get_calls_for_contact(self, contact_email: str) -> list[dict]:
        """Find Gong calls involving a specific contact email in the past week."""
        all_calls = self.get_calls_past_week()
        return [
            c for c in all_calls
            if any(
                contact_email.lower() in p.get("emailAddress", "").lower()
                for p in c.get("parties", [])
            )
        ]

    def get_call_highlights(self, call_ids: list[str]) -> dict[str, list[str]]:
        """Fetch brief transcript excerpts for a list of call IDs.

        Returns a mapping of call_id -> list of key snippets (first 5 lines max).
        """
        if not call_ids:
            return {}

        response = requests.post(
            f"{self.BASE_URL}/v2/calls/transcript",
            headers=self.headers,
            json={"filter": {"callIds": call_ids}},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()

        highlights: dict[str, list[str]] = {}
        for call_transcript in data.get("callTranscripts", []):
            call_id = call_transcript.get("callId", "")
            sentences = []
            for monologue in call_transcript.get("transcript", []):
                for sentence in monologue.get("sentences", []):
                    text = sentence.get("text", "").strip()
                    if text:
                        sentences.append(text)
                    if len(sentences) >= 5:
                        break
                if len(sentences) >= 5:
                    break
            highlights[call_id] = sentences
        return highlights

    def get_user_id_by_email(self, email: str) -> str | None:
        """Look up a Gong user ID by email address."""
        response = requests.get(
            f"{self.BASE_URL}/v2/users",
            headers=self.headers,
            timeout=30,
        )
        response.raise_for_status()
        for user in response.json().get("users", []):
            if user.get("emailAddress", "").lower() == email.lower():
                return user.get("id")
        return None

    def _format_call(self, call: dict) -> dict:
        return {
            "id": call.get("id", ""),
            "title": call.get("title", "No title"),
            "started": call.get("started", ""),
            "duration_seconds": call.get("duration", 0),
            "direction": call.get("direction", ""),
            "parties": [
                {
                    "name": p.get("name", ""),
                    "email": p.get("emailAddress", ""),
                    "affiliation": p.get("affiliation", ""),
                }
                for p in call.get("parties", [])
            ],
            "url": call.get("url", ""),
        }
