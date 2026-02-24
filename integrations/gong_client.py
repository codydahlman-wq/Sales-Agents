"""Gong API client — fetch call recordings, transcripts, and highlights."""

import os
import base64
import requests
from datetime import datetime, timedelta


class GongClient:
    """Retrieve call recordings, transcripts, and deal activity from Gong."""

    BASE_URL = "https://api.gong.io"

    def __init__(self):
        access_key = os.environ["GONG_ACCESS_KEY"]
        access_secret = os.environ["GONG_ACCESS_KEY_SECRET"]
        token = base64.b64encode(f"{access_key}:{access_secret}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
        }

    def get_calls_for_contact(self, email: str, days: int = 90) -> list[dict]:
        """Get recent calls involving a specific contact by email address."""
        from_date = (datetime.utcnow() - timedelta(days=days)).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        response = requests.get(
            f"{self.BASE_URL}/v2/calls",
            headers=self.headers,
            params={
                "fromDateTime": from_date,
                "partyEmailAddresses": email,
            },
            timeout=30,
        )
        response.raise_for_status()
        calls = response.json().get("calls", [])
        return [self._format_call(c) for c in calls]

    def get_call_transcript(self, call_id: str) -> list[dict]:
        """Fetch the full speaker-labeled transcript for a specific call."""
        response = requests.get(
            f"{self.BASE_URL}/v2/calls/{call_id}/transcript",
            headers=self.headers,
            timeout=30,
        )
        response.raise_for_status()
        transcript = response.json().get("transcript", [])
        segments = []
        for seg in transcript:
            sentences = seg.get("sentences", [])
            text = " ".join(s.get("text", "") for s in sentences)
            if text:
                segments.append({
                    "speaker": seg.get("speakerName", "Unknown"),
                    "text": text,
                    "start_seconds": seg.get("startTime", 0),
                })
        return segments

    def get_call_highlights(self, call_id: str) -> dict:
        """Get key highlights (action items, questions, next steps) for a call."""
        response = requests.get(
            f"{self.BASE_URL}/v2/calls/{call_id}/highlights",
            headers=self.headers,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        return {
            "action_items": [item.get("text", "") for item in data.get("actionItems", [])],
            "key_points": [pt.get("text", "") for pt in data.get("keyPoints", [])],
            "next_steps": [s.get("text", "") for s in data.get("nextSteps", [])],
        }

    def search_calls(self, query: str, days: int = 90) -> list[dict]:
        """Search Gong calls by keyword query across transcripts."""
        from_date = (datetime.utcnow() - timedelta(days=days)).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        response = requests.post(
            f"{self.BASE_URL}/v2/calls/search",
            headers=self.headers,
            json={
                "filter": {
                    "fromDateTime": from_date,
                    "callSearchQuery": query,
                },
                "contentSelector": {
                    "exposedFields": {
                        "calls": {
                            "parties": True,
                            "content": {"topics": True},
                        }
                    }
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        calls = response.json().get("calls", [])
        return [self._format_call(c) for c in calls]

    def _format_call(self, call: dict) -> dict:
        duration_secs = call.get("duration", 0)
        duration_min = round(duration_secs / 60, 1) if duration_secs else 0
        return {
            "id": call.get("id", ""),
            "title": call.get("title", ""),
            "date": call.get("startTime", ""),
            "duration_minutes": duration_min,
            "parties": [
                {
                    "name": p.get("name", ""),
                    "email": p.get("emailAddress", ""),
                    "affiliation": p.get("affiliation", ""),
                }
                for p in call.get("parties", [])
            ],
            "url": call.get("url", ""),
            "disposition": call.get("disposition", ""),
        }
