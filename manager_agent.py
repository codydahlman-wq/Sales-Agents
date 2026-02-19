"""Regional Director Prep Agent — creates one Slack canvas per AE for weekly 1:1 meetings.

The agent auto-discovers the RD's AE team from HubSpot's owner/team hierarchy, then
for each AE pulls their open pipeline, meeting activity, Gong calls, and Gmail threads
before rendering a coaching-focused briefing canvas in Slack.
"""

import logging
import os
from datetime import datetime

from jinja2 import Environment, FileSystemLoader

from integrations.hubspot_client import HubSpotClient
from integrations.google_calendar_client import GoogleCalendarClient
from integrations.gmail_client import GmailClient
from integrations.gong_client import GongClient
from integrations.glean_client import GleanClient
from integrations.slack_client import SlackClient

logger = logging.getLogger(__name__)

STAGE_PLAYBOOK: dict[str, list[str]] = {
    "appointmentscheduled": [
        "Confirm meeting is booked with decision-maker",
        "Send pre-meeting agenda and discovery questions",
        "Coach AE to research account context before the call",
    ],
    "qualifiedtobuy": [
        "Validate BANT criteria (Budget, Authority, Need, Timeline)",
        "Help AE identify and engage the economic buyer",
        "Schedule a technical deep-dive or demo",
    ],
    "presentationscheduled": [
        "Review demo plan with AE — tailor to stated pain points",
        "Help AE prepare ROI / business case materials",
        "Confirm all key stakeholders are attending",
    ],
    "decisionmakerboughtin": [
        "Review proposal or SOW with AE before sending",
        "Coach AE on addressing remaining objections",
        "Align on implementation timeline and post-sale hand-off",
    ],
    "contractsent": [
        "Check contract status — identify legal red-lines early",
        "Confirm AE knows signature authority and process",
        "Prepare AE for post-sale hand-off and kickoff",
    ],
}

DEFAULT_ACTIONS = [
    "Review recent activity with AE and update CRM notes",
    "Coach AE on scheduling a follow-up touchpoint this week",
    "Confirm next step and owner in the sales process",
]


class RegionalDirectorPrepAgent:
    """Discovers the RD's AE team from HubSpot and creates a per-AE Slack canvas
    with pipeline briefings, activity summaries, and coaching recommendations."""

    def __init__(
        self,
        manager_email: str,
        slack_channel_id: str,
        ae_owner_ids: list[str] | None = None,
    ):
        self.manager_email = manager_email
        self.slack_channel_id = slack_channel_id

        self.hubspot = HubSpotClient()
        self.calendar = GoogleCalendarClient()
        self.glean = GleanClient()
        self.slack = SlackClient()

        try:
            self.gmail: GmailClient | None = GmailClient()
        except Exception as e:
            logger.warning("Gmail integration unavailable: %s", e)
            self.gmail = None

        try:
            self.gong: GongClient | None = GongClient()
        except Exception as e:
            logger.warning("Gong integration unavailable: %s", e)
            self.gong = None

        self.jinja = Environment(
            loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), "templates")),
            autoescape=False,
        )

        # Resolve AE list: explicit override > HubSpot team discovery
        if ae_owner_ids:
            self._ae_owners = self.hubspot.get_owners_by_ids(ae_owner_ids)
        else:
            self._ae_owners = self._discover_ae_team()

    # --- Team discovery ---

    def _discover_ae_team(self) -> list[dict]:
        """Find AE team members by looking up the manager in HubSpot and
        returning all owners who share one of the manager's teams."""
        try:
            manager = self.hubspot.get_owner_by_email(self.manager_email)
            if not manager:
                logger.warning("Manager email %s not found in HubSpot owners", self.manager_email)
                return []
            members = self.hubspot.get_team_members(manager["id"])
            logger.info(
                "Discovered %d AE(s) on team for %s", len(members), self.manager_email
            )
            return members
        except Exception as e:
            logger.error("AE team discovery failed: %s", e)
            return []

    # --- Main workflow ---

    def run(self) -> dict:
        """Run the full prep workflow and create one Slack canvas per AE."""
        logger.info(
            "Starting Regional Director Prep for %s — %d AE(s)",
            self.manager_email,
            len(self._ae_owners),
        )

        if not self._ae_owners:
            logger.error(
                "No AEs found. Set AE_TEAM_OWNER_IDS in .env or verify HubSpot team membership."
            )
            return {"error": "no_ae_team", "manager_email": self.manager_email}

        # Fetch shared data once
        all_meetings = self._fetch_all_meetings()
        all_gong_calls = self._fetch_all_gong_calls()
        pipeline_stages = self._fetch_pipeline_stages_cache()

        results = []
        for ae in self._ae_owners:
            result = self._process_ae(ae, all_meetings, all_gong_calls, pipeline_stages)
            results.append(result)

        total_pipeline = sum(r.get("total_pipeline", 0) for r in results)
        return {
            "manager_email": self.manager_email,
            "ae_count": len(self._ae_owners),
            "canvases_created": sum(1 for r in results if r.get("canvas_ok")),
            "team_pipeline_value": total_pipeline,
            "results": results,
        }

    # --- Per-AE processing ---

    def _process_ae(
        self,
        ae: dict,
        all_meetings: list[dict],
        all_gong_calls: list[dict],
        pipeline_stages: dict[str, dict],
    ) -> dict:
        ae_name = f"{ae['firstName']} {ae['lastName']}".strip() or ae["email"]
        ae_owner_id = ae["id"]
        ae_email = ae["email"]

        logger.info("Processing AE: %s (%s)", ae_name, ae_owner_id)

        # Fetch AE-specific deal data
        open_deals = self._safe_call(self.hubspot.get_open_deals, ae_owner_id)
        new_deals = self._safe_call(self.hubspot.get_deals_created_this_week, ae_owner_id)

        # Enrich new deals with stage labels
        for deal in new_deals:
            deal["stage_label"] = pipeline_stages.get(deal["stage"], {}).get("label", deal["stage"])

        # Filter meetings and calls for this AE's contacts
        deal_briefings = self._build_deal_briefings(
            open_deals, all_meetings, all_gong_calls, pipeline_stages
        )

        # Summary metrics
        total_value = sum(float(d.get("amount") or 0) for d in open_deals)
        probabilities = [
            float(d.get("stage_probability") or 0)
            for d in open_deals
            if d.get("stage_probability")
        ]
        avg_prob = round(sum(probabilities) / len(probabilities), 1) if probabilities else 0

        # AE's own meetings with manager (1:1s and internal)
        ae_meetings = [
            m for m in all_meetings
            if any(ae_email.lower() in att.get("email", "").lower() for att in m.get("attendees", []))
        ]

        # 30-min agenda
        agenda_items = self._build_agenda(deal_briefings, new_deals)

        # Render and publish canvas
        canvas_md = self._render_canvas(
            ae_name=ae_name,
            ae_email=ae_email,
            open_deals=open_deals,
            new_deals=new_deals,
            ae_meetings=ae_meetings,
            deal_briefings=deal_briefings,
            agenda_items=agenda_items,
            total_pipeline_value=f"{total_value:,.0f}",
            avg_probability=avg_prob,
        )

        canvas_title = f"1:1 Prep — {ae_name} — Week of {datetime.utcnow().strftime('%b %d')}"
        canvas_result = self.slack.create_canvas(self.slack_channel_id, canvas_title, canvas_md)

        if canvas_result.get("ok"):
            logger.info("Canvas created for %s: %s", ae_name, canvas_result["canvas_id"])
            self.slack.post_message(
                self.slack_channel_id,
                f":clipboard: Weekly 1:1 prep for *{ae_name}* is ready! Check the canvas above.",
            )
        else:
            logger.warning(
                "Canvas creation failed for %s (%s) — falling back to message",
                ae_name,
                canvas_result.get("error"),
            )
            self.slack.post_message(self.slack_channel_id, canvas_md)

        return {
            "ae_name": ae_name,
            "ae_email": ae_email,
            "open_deals": len(open_deals),
            "new_deals": len(new_deals),
            "meetings": len(ae_meetings),
            "total_pipeline": total_value,
            "canvas_ok": canvas_result.get("ok", False),
        }

    # --- Data fetching ---

    def _fetch_all_meetings(self) -> list[dict]:
        logger.info("Fetching meeting activity from Google Calendar...")
        try:
            return self.calendar.get_meetings_past_week()
        except Exception as e:
            logger.error("Failed to fetch meetings: %s", e)
            return []

    def _fetch_all_gong_calls(self) -> list[dict]:
        if self.gong is None:
            return []
        logger.info("Fetching call activity from Gong...")
        try:
            return self.gong.get_calls_past_week()
        except Exception as e:
            logger.error("Failed to fetch Gong calls: %s", e)
            return []

    def _fetch_pipeline_stages_cache(self) -> dict[str, dict]:
        """Fetch pipeline stages for the default pipeline."""
        try:
            return self.hubspot.get_pipeline_stages("default")
        except Exception as e:
            logger.error("Failed to fetch pipeline stages: %s", e)
            return {}

    # --- Briefing assembly ---

    def _build_deal_briefings(
        self,
        deals: list[dict],
        all_meetings: list[dict],
        all_gong_calls: list[dict],
        stages: dict[str, dict],
    ) -> list[dict]:
        briefings = []
        for deal in deals:
            stage_info = stages.get(deal["stage"], {})
            contacts = self._safe_call(self.hubspot.get_deal_contacts, deal["id"])
            notes = self._safe_call(self.hubspot.get_recent_notes, deal["id"])

            contact_emails = {c["email"].lower() for c in contacts if c.get("email")}

            related_meetings = [
                m for m in all_meetings
                if any(
                    att.get("email", "").lower() in contact_emails
                    for att in m.get("attendees", [])
                )
            ]
            related_calls = [
                c for c in all_gong_calls
                if any(
                    p.get("email", "").lower() in contact_emails
                    for p in c.get("parties", [])
                )
            ]

            email_threads: list[dict] = []
            if self.gmail is not None:
                for email in list(contact_emails)[:3]:
                    threads = self._safe_call(self.gmail.get_threads_for_contact, email)
                    email_threads.extend(threads)
                seen: set[str] = set()
                deduped: list[dict] = []
                for t in email_threads:
                    if t["id"] not in seen:
                        seen.add(t["id"])
                        deduped.append(t)
                email_threads = deduped[:5]

            glean_results = self._safe_call(self.glean.search_deal_intel, deal["name"])

            recommended = STAGE_PLAYBOOK.get(deal["stage"], DEFAULT_ACTIONS)[:]
            if not related_meetings and not related_calls:
                recommended.insert(0, "No customer activity this week — coach AE to schedule a touchpoint")
            if not notes:
                recommended.append("Remind AE to log CRM notes after every customer interaction")

            briefings.append({
                "deal_name": deal["name"],
                "amount": f"{float(deal.get('amount') or 0):,.0f}",
                "stage_label": stage_info.get("label", deal["stage"]),
                "stage_probability": stage_info.get("probability", deal.get("stage_probability", "—")),
                "close_date": deal.get("close_date", ""),
                "next_step": deal.get("next_step", ""),
                "contacts": contacts,
                "meetings": related_meetings,
                "gong_calls": related_calls,
                "email_threads": email_threads,
                "notes": notes,
                "glean_results": glean_results[:3],
                "recommended_actions": recommended,
            })
        return briefings

    def _build_agenda(self, briefings: list[dict], new_deals: list[dict]) -> list[dict]:
        """Generate a suggested 30-minute 1:1 agenda."""
        items = []
        minute = 3

        # Top deals by amount
        top_deals = sorted(
            briefings, key=lambda b: float(b["amount"].replace(",", "") or 0), reverse=True
        )[:3]
        for b in top_deals:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + 5:02d}",
                "topic": f"Deal Review: {b['deal_name']}",
                "notes": f"${b['amount']} — {b['stage_label']}. {b['recommended_actions'][0] if b['recommended_actions'] else ''}",
            })
            minute += 5

        if new_deals:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + 4:02d}",
                "topic": f"New Opportunities ({len(new_deals)})",
                "notes": "Discuss qualification status and pipeline strategy",
            })
            minute += 4

        stale = [
            b for b in briefings
            if not b["meetings"] and not b.get("gong_calls") and b not in top_deals
        ]
        if stale:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + 4:02d}",
                "topic": f"At-Risk Deals ({len(stale)})",
                "notes": "No activity this week — discuss re-engagement strategy",
            })
            minute += 4

        remaining = 27 - minute
        if remaining >= 3:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + remaining:02d}",
                "topic": "Coaching & Career Development",
                "notes": "Skills focus, wins to celebrate, blockers to remove",
            })

        return items

    def _render_canvas(self, **kwargs) -> str:
        template = self.jinja.get_template("manager_1on1_prep.md.j2")
        return template.render(
            generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
            week_of=datetime.utcnow().strftime("%B %d, %Y"),
            closing_time="0:27–0:30",
            **kwargs,
        )

    @staticmethod
    def _safe_call(fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            logger.warning("Call to %s failed: %s", fn.__name__, e)
            return []
