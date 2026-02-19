#!/usr/bin/env python3
"""Generate and email the weekly 1:1 prep brief for Saman Assadi.

In demo mode (no credentials): renders the HTML email and saves it to
output/saman_assadi_prep.html so you can preview exactly what will be sent.

With live Gmail credentials configured:
    python run_saman_email.py --send

Usage:
    python run_saman_email.py              # preview only
    python run_saman_email.py --send       # preview + send via Gmail
    python run_saman_email.py --to other@example.com --send
"""

import argparse
import logging
import os
import sys
from datetime import datetime

from jinja2 import Environment, FileSystemLoader

from mock_saman_data import (
    OPEN_DEALS, NEW_DEALS, DEAL_CONTACTS, DEAL_NOTES,
    MEETINGS_PAST_WEEK, GLEAN_RESULTS, PIPELINE_STAGES,
    GONG_CALLS, GMAIL_THREADS,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

AE_NAME = "Saman Assadi"
DEFAULT_RECIPIENT = "cody.dahlman@atlan.com"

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


def build_deal_briefings():
    briefings = []
    for deal in OPEN_DEALS:
        did = deal["id"]
        stage_info = PIPELINE_STAGES.get(deal["stage"], {})
        contacts = DEAL_CONTACTS.get(did, [])
        notes = DEAL_NOTES.get(did, [])
        glean_results = GLEAN_RESULTS.get(did, [])
        gong_calls = GONG_CALLS.get(did, [])
        email_threads = GMAIL_THREADS.get(did, [])

        contact_emails = {c["email"].lower() for c in contacts if c.get("email")}
        related_meetings = [
            m for m in MEETINGS_PAST_WEEK
            if any(att.get("email", "").lower() in contact_emails for att in m.get("attendees", []))
        ]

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


def build_agenda(briefings):
    items = []
    minute = 3
    top_deals = sorted(briefings, key=lambda b: float(b["amount"].replace(",", "") or 0), reverse=True)[:3]
    for b in top_deals:
        items.append({
            "time": f"0:{minute:02d}–0:{minute + 5:02d}",
            "topic": f"Deal Review: {b['deal_name']}",
            "notes": f"${b['amount']} — {b['stage_label']}. {b['recommended_actions'][0] if b['recommended_actions'] else ''}",
        })
        minute += 5

    if NEW_DEALS:
        items.append({
            "time": f"0:{minute:02d}–0:{minute + 4:02d}",
            "topic": f"New Opportunities ({len(NEW_DEALS)})",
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
    parser = argparse.ArgumentParser(description="Email weekly prep brief for Saman Assadi")
    parser.add_argument("--to", default=DEFAULT_RECIPIENT, help="Recipient email address")
    parser.add_argument("--send", action="store_true", help="Actually send via Gmail (requires credentials)")
    args = parser.parse_args()

    for deal in NEW_DEALS:
        deal["stage_label"] = PIPELINE_STAGES.get(deal["stage"], {}).get("label", deal["stage"])

    briefings = build_deal_briefings()
    agenda_items = build_agenda(briefings)

    total_value = sum(float(d.get("amount") or 0) for d in OPEN_DEALS)
    probabilities = [float(d.get("stage_probability") or 0) for d in OPEN_DEALS if d.get("stage_probability")]
    avg_prob = round(sum(probabilities) / len(probabilities), 1) if probabilities else 0

    jinja = Environment(
        loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), "templates")),
        autoescape=False,
    )

    template_ctx = dict(
        ae_name=AE_NAME,
        week_of=datetime.utcnow().strftime("%B %d, %Y"),
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        agenda_items=agenda_items,
        closing_time="0:27–0:30",
        open_deals=OPEN_DEALS,
        new_deals=NEW_DEALS,
        meetings_past_week=MEETINGS_PAST_WEEK,
        deal_briefings=briefings,
        total_pipeline_value=f"{total_value:,.0f}",
        avg_probability=avg_prob,
    )

    html_body = jinja.get_template("weekly_prep_email.html.j2").render(**template_ctx)

    # Always save the HTML preview
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "saman_assadi_prep.html")
    with open(output_path, "w") as f:
        f.write(html_body)
    logger.info("Email preview saved to %s", output_path)

    subject = f"1:1 Prep — {AE_NAME} — Week of {datetime.utcnow().strftime('%b %d, %Y')}"

    print(f"\n{'='*60}")
    print(f"AE:       {AE_NAME}")
    print(f"To:       {args.to}")
    print(f"Subject:  {subject}")
    print(f"Pipeline: ${total_value:,.0f} across {len(OPEN_DEALS)} open deals")
    print(f"Preview:  {output_path}")

    if args.send:
        try:
            from dotenv import load_dotenv
            load_dotenv()
            from integrations.gmail_client import GmailClient
            gmail = GmailClient()
            result = gmail.send_email(to=args.to, subject=subject, body_html=html_body)
            print(f"Sent!     Message ID: {result.get('id')}")
        except Exception as e:
            logger.error("Send failed: %s", e)
            print(f"Send failed: {e}")
            print("Tip: ensure Gmail credentials are configured and gmail_token.json exists.")
            sys.exit(1)
    else:
        print(f"Status:   Preview only (run with --send to email via Gmail)")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
