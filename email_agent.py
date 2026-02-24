"""Email Response Agent — drafts context-aware replies using Claude + 6 data sources."""

import json
import logging
import os
from datetime import datetime

import anthropic

from integrations.hubspot_client import HubSpotClient
from integrations.google_calendar_client import GoogleCalendarClient
from integrations.glean_client import GleanClient
from integrations.slack_client import SlackClient

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an expert sales assistant helping a sales representative craft thoughtful, \
context-aware email responses. You have access to tools that pull information from \
the rep's CRM (HubSpot), call recordings (Gong), email history (Gmail), calendar \
(Google Calendar), enterprise knowledge base (Glean), and team Slack channels.

## Your workflow
1. Analyze the incoming email — understand the sender, company, and what they need.
2. Call the available tools to build context. At minimum gather:
   - HubSpot contact profile and associated deals
   - Gong call history with this contact
   - The full Gmail thread (if a thread_id is provided)
   - Upcoming/past calendar meetings with them
3. Use Glean and Slack when the email references specific topics, concerns, or asks \
   that would benefit from internal documents or team context.
4. Draft a reply that is warm, specific, and naturally references the context you found. \
   Never use filler phrases like "I hope this finds you well." \
   Sound like a knowledgeable rep writing a real email — not a template.
5. Output only the email body text (no metadata, no subject line).

Always prioritize information gathered from Gong transcripts and HubSpot notes over \
general assumptions.
"""


class EmailResponseAgent:
    """Gathers multi-source context and drafts email replies using Claude."""

    def __init__(
        self,
        rep_name: str,
        rep_email: str,
        slack_deals_channel_id: str = "",
        use_mock: bool = False,
    ):
        self.rep_name = rep_name
        self.rep_email = rep_email
        self.slack_deals_channel_id = slack_deals_channel_id
        self.use_mock = use_mock

        self.anthropic_client = anthropic.Anthropic()

        if not use_mock:
            # Lazy imports so demo mode works without all credentials set
            from integrations.gmail_client import GmailClient
            from integrations.gong_client import GongClient

            self.gmail = GmailClient()
            self.gong = GongClient()
            self.hubspot = HubSpotClient()
            self.calendar = GoogleCalendarClient()
            self.glean = GleanClient()
            self.slack = SlackClient()
        else:
            self.gmail = None
            self.gong = None
            self.hubspot = None
            self.calendar = None
            self.glean = None
            self.slack = None

    # -------------------------------------------------------------------------
    # Public API
    # -------------------------------------------------------------------------

    def get_unread_emails(self) -> list[dict]:
        """Return unread inbox emails (mock or live)."""
        if self.use_mock:
            from mock_email_data import MOCK_EMAILS
            return MOCK_EMAILS
        return self.gmail.get_unread_emails()

    def draft_reply(self, email: dict) -> dict:
        """
        Accept an incoming email dict and return a drafted reply.

        email dict keys: from, subject, date, body, thread_id, snippet
        Returns: draft (str), subject, to, thread_id, iterations (int)
        """
        logger.info(
            "Drafting reply to '%s' from %s",
            email.get("subject"),
            email.get("from"),
        )

        tools = self._build_tool_definitions()
        messages: list[dict] = [
            {"role": "user", "content": self._build_user_message(email)}
        ]

        for iteration in range(12):
            logger.info("Agent turn %d", iteration + 1)

            with self.anthropic_client.messages.stream(
                model="claude-opus-4-6",
                max_tokens=8192,
                thinking={"type": "adaptive"},
                system=SYSTEM_PROMPT,
                tools=tools,
                messages=messages,
            ) as stream:
                response = stream.get_final_message()

            if response.stop_reason == "end_turn":
                draft_text = next(
                    (b.text for b in response.content if b.type == "text"), ""
                )
                return {
                    "draft": draft_text,
                    "subject": f"Re: {email.get('subject', '')}",
                    "to": email.get("from", ""),
                    "thread_id": email.get("thread_id"),
                    "iterations": iteration + 1,
                    "generated_at": datetime.utcnow().isoformat() + "Z",
                }

            # Execute all tool calls and feed results back
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    logger.info("Tool call: %s(%s)", block.name, block.input)
                    result = self._dispatch_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result, default=str),
                    })

            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

        raise RuntimeError("Agent exceeded maximum turns without completing a draft.")

    def save_draft(self, draft_result: dict) -> dict:
        """Save the drafted reply as a Gmail draft."""
        if self.use_mock:
            logger.info(
                "[DEMO] Draft saved (mock):\nTo: %s\nSubject: %s\n\n%s",
                draft_result["to"],
                draft_result["subject"],
                draft_result["draft"],
            )
            return {"draft_id": "mock-draft-001", "ok": True}
        return self.gmail.create_draft(
            to=draft_result["to"],
            subject=draft_result["subject"],
            body=draft_result["draft"],
            thread_id=draft_result.get("thread_id"),
        )

    # -------------------------------------------------------------------------
    # Tool definitions
    # -------------------------------------------------------------------------

    def _build_tool_definitions(self) -> list[dict]:
        return [
            {
                "name": "get_contact_from_hubspot",
                "description": (
                    "Look up a contact in HubSpot CRM by email address. Returns their "
                    "profile (name, title, company, lifecycle stage) and a list of "
                    "associated open deals with stage, amount, close date, and recent CRM notes."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "email": {
                            "type": "string",
                            "description": "The contact's email address.",
                        }
                    },
                    "required": ["email"],
                },
            },
            {
                "name": "get_email_thread",
                "description": (
                    "Retrieve the full Gmail thread history for a given thread ID. "
                    "Returns all prior emails in the conversation so you can see "
                    "what has already been discussed."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "thread_id": {
                            "type": "string",
                            "description": "The Gmail thread ID from the incoming email.",
                        }
                    },
                    "required": ["thread_id"],
                },
            },
            {
                "name": "get_gong_calls",
                "description": (
                    "Retrieve recent Gong call recordings involving a contact. "
                    "Returns call title, date, duration, and participants. "
                    "Use this to understand call cadence and when you last spoke."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "email": {
                            "type": "string",
                            "description": "The contact's email address.",
                        },
                        "days": {
                            "type": "integer",
                            "description": "How many days back to search (default 90).",
                        },
                    },
                    "required": ["email"],
                },
            },
            {
                "name": "get_gong_transcript",
                "description": (
                    "Fetch the full transcript for a specific Gong call. Returns "
                    "speaker-labeled segments. Use this after get_gong_calls to read "
                    "what was discussed in the most relevant recent call."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "call_id": {
                            "type": "string",
                            "description": "The Gong call ID from get_gong_calls.",
                        }
                    },
                    "required": ["call_id"],
                },
            },
            {
                "name": "get_calendar_meetings",
                "description": (
                    "Get recent past and upcoming calendar meetings with a specific contact. "
                    "Returns meeting titles, dates, attendees, and descriptions."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "contact_email": {
                            "type": "string",
                            "description": "The contact's email address.",
                        }
                    },
                    "required": ["contact_email"],
                },
            },
            {
                "name": "search_glean",
                "description": (
                    "Search the company's internal knowledge base (Glean) for relevant "
                    "documents, proposals, pricing sheets, case studies, or account plans. "
                    "Use this when the email asks about specific features, pricing, "
                    "compliance requirements, or anything that may be in internal docs."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": (
                                "Search query, e.g. 'Meridian Health pricing', "
                                "'HIPAA compliance data residency'."
                            ),
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum results to return (default 5).",
                        },
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "get_slack_messages",
                "description": (
                    "Fetch recent messages from a Slack channel. Use the channel name "
                    "matching the deal or account (e.g. 'deal-meridian-health', "
                    "'account-novatech'). Returns recent team discussions about the deal."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "channel_name": {
                            "type": "string",
                            "description": (
                                "Slack channel name (without #), e.g. 'deal-meridian-health'."
                            ),
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Number of messages to fetch (default 30).",
                        },
                    },
                    "required": ["channel_name"],
                },
            },
        ]

    # -------------------------------------------------------------------------
    # Tool dispatch
    # -------------------------------------------------------------------------

    def _dispatch_tool(self, name: str, inputs: dict) -> dict | list:
        try:
            if name == "get_contact_from_hubspot":
                return self._tool_hubspot_contact(inputs["email"])
            if name == "get_email_thread":
                return self._tool_email_thread(inputs["thread_id"])
            if name == "get_gong_calls":
                return self._tool_gong_calls(inputs["email"], inputs.get("days", 90))
            if name == "get_gong_transcript":
                return self._tool_gong_transcript(inputs["call_id"])
            if name == "get_calendar_meetings":
                return self._tool_calendar_meetings(inputs["contact_email"])
            if name == "search_glean":
                return self._tool_glean_search(inputs["query"], inputs.get("max_results", 5))
            if name == "get_slack_messages":
                return self._tool_slack_messages(inputs["channel_name"], inputs.get("limit", 30))
            return {"error": f"Unknown tool: {name}"}
        except Exception as exc:
            logger.error("Tool %s raised: %s", name, exc)
            return {"error": str(exc)}

    # -------------------------------------------------------------------------
    # Tool implementations
    # -------------------------------------------------------------------------

    def _tool_hubspot_contact(self, email: str) -> dict:
        if self.use_mock:
            from mock_email_data import MOCK_HUBSPOT_CONTACTS
            return MOCK_HUBSPOT_CONTACTS.get(email, {"error": f"No contact found for {email}"})

        contact = self.hubspot.search_contact_by_email(email)
        if not contact:
            return {"error": f"No HubSpot contact found for {email}"}

        deals = self.hubspot.get_deals_for_contact(contact["id"])
        recent_notes: list[dict] = []
        if deals:
            recent_notes = self.hubspot.get_recent_notes(deals[0]["id"], days=30)

        return {**contact, "deals": deals, "recent_notes": recent_notes[:5]}

    def _tool_email_thread(self, thread_id: str) -> list[dict]:
        if self.use_mock:
            from mock_email_data import MOCK_EMAIL_THREADS
            return MOCK_EMAIL_THREADS.get(thread_id, [])
        return self.gmail.get_thread(thread_id)

    def _tool_gong_calls(self, email: str, days: int = 90) -> list[dict]:
        if self.use_mock:
            from mock_email_data import MOCK_GONG_CALLS
            return MOCK_GONG_CALLS.get(email, [])
        return self.gong.get_calls_for_contact(email, days=days)

    def _tool_gong_transcript(self, call_id: str) -> list[dict]:
        if self.use_mock:
            from mock_email_data import MOCK_GONG_TRANSCRIPTS
            return MOCK_GONG_TRANSCRIPTS.get(call_id, [])
        return self.gong.get_call_transcript(call_id)

    def _tool_calendar_meetings(self, contact_email: str) -> dict:
        if self.use_mock:
            from mock_email_data import MOCK_CALENDAR_MEETINGS
            return MOCK_CALENDAR_MEETINGS.get(
                contact_email, {"past": [], "upcoming": []}
            )
        past = self.calendar.get_meetings_for_contact(contact_email)
        upcoming = [
            m for m in self.calendar.get_upcoming_meetings(days=14)
            if any(
                contact_email.lower() in att.get("email", "").lower()
                for att in m.get("attendees", [])
            )
        ]
        return {"past": past, "upcoming": upcoming}

    def _tool_glean_search(self, query: str, max_results: int = 5) -> list[dict]:
        if self.use_mock:
            from mock_email_data import mock_glean_search
            return mock_glean_search(query, max_results)
        return self.glean.search(query, max_results=max_results)

    def _tool_slack_messages(self, channel_name: str, limit: int = 30) -> list[dict]:
        if self.use_mock:
            from mock_email_data import MOCK_SLACK_MESSAGES
            return MOCK_SLACK_MESSAGES.get(channel_name, [])
        channel_id = self.slack.find_channel_by_name(channel_name)
        if not channel_id:
            return []
        return self.slack.get_channel_messages(channel_id, limit=limit)

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------

    def _build_user_message(self, email: dict) -> str:
        thread_note = (
            f"**Gmail Thread ID:** {email['thread_id']}"
            if email.get("thread_id")
            else "**Gmail Thread ID:** Not available"
        )
        return (
            f"I received the following email and need your help drafting a reply. "
            f"Please gather context using the tools first, then write the draft.\n\n"
            f"---\n"
            f"**From:** {email.get('from', '')}\n"
            f"**Subject:** {email.get('subject', '')}\n"
            f"**Date:** {email.get('date', '')}\n"
            f"{thread_note}\n\n"
            f"**Email Body:**\n{email.get('body') or email.get('snippet', '')}\n"
            f"---\n\n"
            f"Please:\n"
            f"1. Look up the sender in HubSpot to understand who they are and our deal status\n"
            f"2. Check Gong for recent call history — pull the transcript if there's a recent call\n"
            f"3. Retrieve the email thread history if a thread ID is available\n"
            f"4. Check their calendar meetings (past and upcoming)\n"
            f"5. Search Glean if their email asks about something specific (pricing, compliance, features)\n"
            f"6. Check Slack if the company name suggests a deal channel exists\n"
            f"7. Then draft a reply that references what you found and is signed by: {self.rep_name}\n"
        )
