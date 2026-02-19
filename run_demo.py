#!/usr/bin/env python3
"""Run the Weekly AE Prep Agent in demo mode with mock data.

Generates the full Slack canvas markdown and prints it to stdout.
When real credentials are configured, switch to main.py for live data.
"""

import os
import sys
import logging
from datetime import datetime

from jinja2 import Environment, FileSystemLoader

from mock_data import (
    OPEN_DEALS, NEW_DEALS, DEAL_CONTACTS, DEAL_NOTES,
    MEETINGS_PAST_WEEK, GLEAN_RESULTS, PIPELINE_STAGES,
    GONG_CALLS, GMAIL_THREADS,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

AE_NAME = "Adam Del Carlo"

# Stage progression recommendations
STAGE_PLAYBOOK = {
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


def build_deal_briefings(deals, meetings, stages):
    briefings = []
    for deal in deals:
        stage_info = stages.get(deal["stage"], {})
        contacts = DEAL_CONTACTS.get(deal["id"], [])
        notes = DEAL_NOTES.get(deal["id"], [])
        glean_results = GLEAN_RESULTS.get(deal["id"], [])
        gong_calls = GONG_CALLS.get(deal["id"], [])
        email_threads = GMAIL_THREADS.get(deal["id"], [])

        # Match meetings to deal contacts
        contact_emails = {c["email"].lower() for c in contacts if c.get("email")}
        related_meetings = [
            m for m in meetings
            if any(att.get("email", "").lower() in contact_emails for att in m.get("attendees", []))
        ]

        # Recommended actions based on stage
        recommended = STAGE_PLAYBOOK.get(deal["stage"], DEFAULT_ACTIONS)[:]
        if not related_meetings and not gong_calls:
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
            "gong_calls": gong_calls,
            "email_threads": email_threads,
            "notes": notes,
            "glean_results": glean_results[:3],
            "recommended_actions": recommended,
        })
    return briefings


def build_agenda(briefings, new_deals):
    items = []
    minute = 3

    top_deals = sorted(briefings, key=lambda b: float(b["amount"].replace(",", "") or 0), reverse=True)[:3]
    for b in top_deals:
        duration = 5
        items.append({
            "time": f"0:{minute:02d}–0:{minute + duration:02d}",
            "topic": f"Deal Review: {b['deal_name']}",
            "notes": f"${b['amount']} — {b['stage_label']}. {b['recommended_actions'][0] if b['recommended_actions'] else ''}",
        })
        minute += duration

    if new_deals:
        items.append({
            "time": f"0:{minute:02d}–0:{minute + 4:02d}",
            "topic": f"New Opportunities ({len(new_deals)})",
            "notes": "Review qualification, discuss strategy",
        })
        minute += 4

    stale = [b for b in briefings if not b["meetings"] and not b.get("gong_calls") and b not in top_deals]
    if stale:
        items.append({
            "time": f"0:{minute:02d}–0:{minute + 4:02d}",
            "topic": f"Stale Deals ({len(stale)})",
            "notes": "No meeting activity this week — discuss re-engagement plan",
        })
        minute += 4

    remaining = 27 - minute
    if remaining >= 3:
        items.append({
            "time": f"0:{minute:02d}–0:{minute + remaining:02d}",
            "topic": "Coaching & Development",
            "notes": "Skills focus, pipeline generation strategy, wins to celebrate",
        })

    return items


def main():
    logger.info("Running Weekly AE Prep Agent in DEMO mode for %s", AE_NAME)

    # Enrich new deals with stage labels
    for deal in NEW_DEALS:
        deal["stage_label"] = PIPELINE_STAGES.get(deal["stage"], {}).get("label", deal["stage"])

    deal_briefings = build_deal_briefings(OPEN_DEALS, MEETINGS_PAST_WEEK, PIPELINE_STAGES)
    agenda_items = build_agenda(deal_briefings, NEW_DEALS)

    total_value = sum(float(d.get("amount") or 0) for d in OPEN_DEALS)
    probabilities = [float(d.get("stage_probability") or 0) for d in OPEN_DEALS if d.get("stage_probability")]
    avg_prob = round(sum(probabilities) / len(probabilities), 1) if probabilities else 0

    jinja = Environment(
        loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), "templates")),
        autoescape=False,
    )
    template = jinja.get_template("weekly_prep.md.j2")
    canvas_md = template.render(
        ae_name=AE_NAME,
        week_of=datetime.utcnow().strftime("%B %d, %Y"),
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        agenda_items=agenda_items,
        closing_time="0:27–0:30",
        open_deals=OPEN_DEALS,
        new_deals=NEW_DEALS,
        meetings_past_week=MEETINGS_PAST_WEEK,
        deal_briefings=deal_briefings,
        total_pipeline_value=f"{total_value:,.0f}",
        avg_probability=avg_prob,
    )

    print(canvas_md)

    # Write to file for reference
    output_path = os.path.join(os.path.dirname(__file__), "output", "weekly_prep_canvas.md")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        f.write(canvas_md)
    logger.info("Canvas markdown written to %s", output_path)

    print(f"\n{'='*60}")
    print(f"DEMO COMPLETE — {len(OPEN_DEALS)} open deals, {len(NEW_DEALS)} new this week, {len(MEETINGS_PAST_WEEK)} meetings")
    print(f"Canvas saved to: {output_path}")
    print(f"To send to Slack for real: configure .env and run `python main.py`")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
