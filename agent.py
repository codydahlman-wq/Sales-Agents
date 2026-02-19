"""Weekly AE Prep Agent — orchestrates data collection and canvas generation."""

import os
import logging
from datetime import datetime

from jinja2 import Environment, FileSystemLoader

from integrations.hubspot_client import HubSpotClient
from integrations.google_calendar_client import GoogleCalendarClient
from integrations.gmail_client import GmailClient
from integrations.gong_client import GongClient
from integrations.glean_client import GleanClient
from integrations.slack_client import SlackClient

logger = logging.getLogger(__name__)

# Stage progression recommendations keyed by common HubSpot stage names.
STAGE_PLAYBOOK: dict[str, list[str]] = {
    "appointmentscheduled": [
        "Confirm meeting is booked with decision-maker",
        "Send pre-meeting agenda and discovery questions",
        "Research the account in Glean for recent activity",
    ],
    "qualifiedtobuy": [
        "Validate BANT criteria (Budget, Authority, Need, Timeline)",
        "Identify and engage the economic buyer",
        "Schedule a technical deep-dive or demo",
    ],
    "presentationscheduled": [
        "Tailor the demo to their stated pain points",
        "Prepare ROI / business case materials",
        "Confirm all key stakeholders are attending",
    ],
    "decisionmakerboughtin": [
        "Send proposal or SOW for review",
        "Address any remaining objections or procurement requirements",
        "Align on implementation timeline",
    ],
    "contractsent": [
        "Follow up on contract status — identify any legal red-lines",
        "Confirm signature authority and process",
        "Prepare hand-off materials for post-sale team",
    ],
}

DEFAULT_ACTIONS = [
    "Review recent activity and update CRM notes",
    "Schedule a follow-up touchpoint this week",
    "Confirm next step in the sales process",
]


class WeeklyAEPrepAgent:
    """Collects data from HubSpot, Google Calendar, Gmail, Gong, Glean, and
    publishes a Slack canvas or sends an email with a structured 1:1 prep briefing."""

    def __init__(
        self,
        ae_name: str,
        hubspot_owner_id: str,
        slack_channel_id: str | None = None,
        email_recipient: str | None = None,
    ):
        self.ae_name = ae_name
        self.hubspot_owner_id = hubspot_owner_id
        self.slack_channel_id = slack_channel_id
        self.email_recipient = email_recipient

        self.hubspot = HubSpotClient()
        self.calendar = GoogleCalendarClient()
        self.glean = GleanClient()
        self.slack = SlackClient() if slack_channel_id else None

        # Optional integrations — gracefully disabled if credentials are absent.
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

    def run(self) -> dict:
        """Execute the full prep workflow and return the result."""
        logger.info("Starting Weekly AE Prep for %s", self.ae_name)

        # 1. Pull data from all sources
        open_deals = self._fetch_open_deals()
        new_deals = self._fetch_new_deals()
        meetings = self._fetch_meetings()
        gong_calls = self._fetch_gong_calls()
        pipeline_stages = self._fetch_pipeline_stages(open_deals)

        # 2. Build deal-by-deal briefings
        deal_briefings = self._build_deal_briefings(open_deals, meetings, gong_calls, pipeline_stages)

        # 3. Compute summary metrics
        total_value = sum(float(d.get("amount") or 0) for d in open_deals)
        probabilities = [float(d.get("stage_probability") or 0) for d in open_deals if d.get("stage_probability")]
        avg_prob = round(sum(probabilities) / len(probabilities), 1) if probabilities else 0

        # 4. Build the meeting agenda
        agenda_items = self._build_agenda(deal_briefings, new_deals)

        # 5. Enrich new deals with stage labels
        for deal in new_deals:
            deal["stage_label"] = pipeline_stages.get(deal["stage"], {}).get("label", deal["stage"])

        # Shared template context
        template_ctx = dict(
            ae_name=self.ae_name,
            week_of=datetime.utcnow().strftime("%B %d, %Y"),
            generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
            agenda_items=agenda_items,
            closing_time="0:27–0:30",
            open_deals=open_deals,
            new_deals=new_deals,
            meetings_past_week=meetings,
            deal_briefings=deal_briefings,
            total_pipeline_value=f"{total_value:,.0f}",
            avg_probability=avg_prob,
        )

        delivery: dict = {}

        # 6a. Email delivery
        if self.email_recipient:
            delivery["email"] = self._deliver_email(template_ctx)

        # 6b. Slack canvas delivery
        if self.slack_channel_id and self.slack:
            canvas_md = self.jinja.get_template("weekly_prep.md.j2").render(**template_ctx)
            canvas_title = f"1:1 Prep — {self.ae_name} — Week of {datetime.utcnow().strftime('%b %d')}"
            canvas_result = self.slack.create_canvas(self.slack_channel_id, canvas_title, canvas_md)
            if canvas_result.get("ok"):
                logger.info("Canvas created: %s", canvas_result["canvas_id"])
                self.slack.post_message(
                    self.slack_channel_id,
                    f":clipboard: Weekly 1:1 prep for *{self.ae_name}* is ready! Check the canvas above.",
                )
            else:
                logger.warning("Canvas creation failed (%s), falling back to message", canvas_result.get("error"))
                self.slack.post_message(self.slack_channel_id, canvas_md)
            delivery["slack"] = canvas_result

        return {
            "ae_name": self.ae_name,
            "open_deals": len(open_deals),
            "new_deals": len(new_deals),
            "meetings": len(meetings),
            "briefings": len(deal_briefings),
            "delivery": delivery,
        }

    def _deliver_email(self, template_ctx: dict) -> dict:
        """Render HTML email and send via Gmail."""
        if self.gmail is None:
            logger.error("Email delivery requested but Gmail client unavailable")
            return {"ok": False, "error": "gmail_unavailable"}
        try:
            html_body = self.jinja.get_template("weekly_prep_email.html.j2").render(**template_ctx)
            subject = (
                f"1:1 Prep — {self.ae_name} — Week of "
                f"{datetime.utcnow().strftime('%b %d, %Y')}"
            )
            result = self.gmail.send_email(
                to=self.email_recipient,
                subject=subject,
                body_html=html_body,
            )
            logger.info("Email sent to %s (message id: %s)", self.email_recipient, result.get("id"))
            return {"ok": True, "message_id": result.get("id"), "to": self.email_recipient}
        except Exception as e:
            logger.error("Failed to send email: %s", e)
            return {"ok": False, "error": str(e)}

    # --- Data fetching ---

    def _fetch_open_deals(self) -> list[dict]:
        logger.info("Fetching open deals from HubSpot...")
        try:
            return self.hubspot.get_open_deals(self.hubspot_owner_id)
        except Exception as e:
            logger.error("Failed to fetch open deals: %s", e)
            return []

    def _fetch_new_deals(self) -> list[dict]:
        logger.info("Fetching new deals from the past week...")
        try:
            return self.hubspot.get_deals_created_this_week(self.hubspot_owner_id)
        except Exception as e:
            logger.error("Failed to fetch new deals: %s", e)
            return []

    def _fetch_meetings(self) -> list[dict]:
        logger.info("Fetching meeting activity from Google Calendar...")
        try:
            return self.calendar.get_meetings_past_week()
        except Exception as e:
            logger.error("Failed to fetch meetings: %s", e)
            return []

    def _fetch_gong_calls(self) -> list[dict]:
        if self.gong is None:
            return []
        logger.info("Fetching call activity from Gong...")
        try:
            return self.gong.get_calls_past_week()
        except Exception as e:
            logger.error("Failed to fetch Gong calls: %s", e)
            return []

    def _fetch_pipeline_stages(self, deals: list[dict]) -> dict[str, dict]:
        pipeline_ids = {d.get("pipeline", "default") for d in deals}
        stages: dict[str, dict] = {}
        for pid in pipeline_ids:
            try:
                stages.update(self.hubspot.get_pipeline_stages(pid))
            except Exception as e:
                logger.error("Failed to fetch pipeline stages for %s: %s", pid, e)
        return stages

    # --- Briefing assembly ---

    def _build_deal_briefings(
        self, deals: list[dict], meetings: list[dict], gong_calls: list[dict], stages: dict[str, dict]
    ) -> list[dict]:
        briefings = []
        for deal in deals:
            stage_info = stages.get(deal["stage"], {})
            contacts = self._safe_call(self.hubspot.get_deal_contacts, deal["id"])
            notes = self._safe_call(self.hubspot.get_recent_notes, deal["id"])

            # Match meetings and Gong calls to deal contacts
            contact_emails = {c["email"].lower() for c in contacts if c.get("email")}
            related_meetings = [
                m for m in meetings
                if any(att.get("email", "").lower() in contact_emails for att in m.get("attendees", []))
            ]
            related_calls = [
                c for c in gong_calls
                if any(p.get("email", "").lower() in contact_emails for p in c.get("parties", []))
            ]

            # Gmail threads with deal contacts
            email_threads: list[dict] = []
            if self.gmail is not None:
                for email in list(contact_emails)[:3]:  # limit to 3 contacts to avoid rate limits
                    threads = self._safe_call(self.gmail.get_threads_for_contact, email)
                    email_threads.extend(threads)
                # Deduplicate by thread id
                seen: set[str] = set()
                deduped: list[dict] = []
                for t in email_threads:
                    if t["id"] not in seen:
                        seen.add(t["id"])
                        deduped.append(t)
                email_threads = deduped[:5]

            # Glean context
            glean_results = self._safe_call(self.glean.search_deal_intel, deal["name"])

            # Recommended actions based on stage
            recommended = STAGE_PLAYBOOK.get(deal["stage"], DEFAULT_ACTIONS)[:]
            if not related_meetings and not related_calls:
                recommended.insert(0, "No meetings or calls this week — schedule a touchpoint ASAP")
            if not notes:
                recommended.append("Update CRM with latest deal status and next steps")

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
        """Generate a suggested 30-minute meeting agenda based on the data."""
        items = []
        minute = 3

        # Top deals by amount (max 3)
        top_deals = sorted(briefings, key=lambda b: float(b["amount"].replace(",", "") or 0), reverse=True)[:3]
        for b in top_deals:
            duration = 5
            items.append({
                "time": f"0:{minute:02d}–0:{minute + duration:02d}",
                "topic": f"Deal Review: {b['deal_name']}",
                "notes": f"${b['amount']} — {b['stage_label']}. {b['recommended_actions'][0] if b['recommended_actions'] else ''}",
            })
            minute += duration

        # New opps
        if new_deals:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + 4:02d}",
                "topic": f"New Opportunities ({len(new_deals)})",
                "notes": "Review qualification, discuss strategy",
            })
            minute += 4

        # Deals needing attention (no meetings, stale)
        stale = [b for b in briefings if not b["meetings"] and not b.get("gong_calls") and b not in top_deals]
        if stale:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + 4:02d}",
                "topic": f"Stale Deals ({len(stale)})",
                "notes": "No meeting activity this week — discuss re-engagement plan",
            })
            minute += 4

        # Skill development / coaching
        remaining = 27 - minute
        if remaining >= 3:
            items.append({
                "time": f"0:{minute:02d}–0:{minute + remaining:02d}",
                "topic": "Coaching & Development",
                "notes": "Skills focus, pipeline generation strategy, wins to celebrate",
            })

        return items

    @staticmethod
    def _safe_call(fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            logger.warning("Call to %s failed: %s", fn.__name__, e)
            return []
