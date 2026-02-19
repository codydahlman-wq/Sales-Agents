#!/usr/bin/env python3
"""Run the Regional Director Prep Agent in demo mode with mock data.

Generates one Slack canvas per AE and writes each to output/.
When real credentials are configured, switch to main_manager.py for live data.
"""

import os
import logging
from datetime import datetime

from jinja2 import Environment, FileSystemLoader

from mock_manager_data import (
    MANAGER, AE_TEAM, PIPELINE_STAGES, ALL_MEETINGS,
    ADAM_OPEN_DEALS, ADAM_NEW_DEALS, ADAM_CONTACTS, ADAM_NOTES,
    ADAM_GONG_CALLS, ADAM_GMAIL_THREADS, ADAM_GLEAN,
    PRIYA_OPEN_DEALS, PRIYA_NEW_DEALS, PRIYA_CONTACTS, PRIYA_NOTES,
    PRIYA_GONG_CALLS, PRIYA_GMAIL_THREADS, PRIYA_GLEAN,
    MARCUS_OPEN_DEALS, MARCUS_NEW_DEALS, MARCUS_CONTACTS, MARCUS_NOTES,
    MARCUS_GONG_CALLS, MARCUS_GMAIL_THREADS, MARCUS_GLEAN,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

STAGE_PLAYBOOK = {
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

# Map AE id → their mock data bundles
AE_DATA = {
    "ae-001": {
        "open_deals": ADAM_OPEN_DEALS,
        "new_deals": ADAM_NEW_DEALS,
        "contacts": ADAM_CONTACTS,
        "notes": ADAM_NOTES,
        "gong_calls": ADAM_GONG_CALLS,
        "gmail_threads": ADAM_GMAIL_THREADS,
        "glean": ADAM_GLEAN,
    },
    "ae-002": {
        "open_deals": PRIYA_OPEN_DEALS,
        "new_deals": PRIYA_NEW_DEALS,
        "contacts": PRIYA_CONTACTS,
        "notes": PRIYA_NOTES,
        "gong_calls": PRIYA_GONG_CALLS,
        "gmail_threads": PRIYA_GMAIL_THREADS,
        "glean": PRIYA_GLEAN,
    },
    "ae-003": {
        "open_deals": MARCUS_OPEN_DEALS,
        "new_deals": MARCUS_NEW_DEALS,
        "contacts": MARCUS_CONTACTS,
        "notes": MARCUS_NOTES,
        "gong_calls": MARCUS_GONG_CALLS,
        "gmail_threads": MARCUS_GMAIL_THREADS,
        "glean": MARCUS_GLEAN,
    },
}


def build_deal_briefings(ae_id, open_deals, all_meetings):
    data = AE_DATA[ae_id]
    briefings = []
    for deal in open_deals:
        did = deal["id"]
        stage_info = PIPELINE_STAGES.get(deal["stage"], {})
        contacts = data["contacts"].get(did, [])
        notes = data["notes"].get(did, [])
        glean_results = data["glean"].get(did, [])
        gong_calls = data["gong_calls"].get(did, [])
        email_threads = data["gmail_threads"].get(did, [])

        contact_emails = {c["email"].lower() for c in contacts if c.get("email")}
        related_meetings = [
            m for m in all_meetings
            if any(att.get("email", "").lower() in contact_emails for att in m.get("attendees", []))
        ]

        recommended = STAGE_PLAYBOOK.get(deal["stage"], DEFAULT_ACTIONS)[:]
        if not related_meetings and not gong_calls:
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

    stale = [b for b in briefings if not b["meetings"] and not b.get("gong_calls") and b not in top_deals]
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


def render_ae_canvas(jinja, ae, ae_id, all_meetings):
    ae_name = f"{ae['firstName']} {ae['lastName']}"
    data = AE_DATA[ae_id]
    open_deals = data["open_deals"]
    new_deals = data["new_deals"]

    for deal in new_deals:
        deal["stage_label"] = PIPELINE_STAGES.get(deal["stage"], {}).get("label", deal["stage"])

    briefings = build_deal_briefings(ae_id, open_deals, all_meetings)
    agenda_items = build_agenda(briefings, new_deals)

    total_value = sum(float(d.get("amount") or 0) for d in open_deals)
    probabilities = [float(d.get("stage_probability") or 0) for d in open_deals if d.get("stage_probability")]
    avg_prob = round(sum(probabilities) / len(probabilities), 1) if probabilities else 0

    ae_email = ae["email"]
    ae_meetings = [
        m for m in all_meetings
        if any(ae_email.lower() in att.get("email", "").lower() for att in m.get("attendees", []))
    ]

    template = jinja.get_template("manager_1on1_prep.md.j2")
    return template.render(
        ae_name=ae_name,
        ae_email=ae_email,
        week_of=datetime.utcnow().strftime("%B %d, %Y"),
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        agenda_items=agenda_items,
        closing_time="0:27–0:30",
        open_deals=open_deals,
        new_deals=new_deals,
        ae_meetings=ae_meetings,
        deal_briefings=briefings,
        total_pipeline_value=f"{total_value:,.0f}",
        avg_probability=avg_prob,
    )


def main():
    manager_name = f"{MANAGER['firstName']} {MANAGER['lastName']}"
    logger.info("Running Regional Director Prep Agent (DEMO) for %s", manager_name)
    logger.info("AE team: %s", ", ".join(f"{ae['firstName']} {ae['lastName']}" for ae in AE_TEAM))

    jinja = Environment(
        loader=FileSystemLoader(os.path.join(os.path.dirname(__file__), "templates")),
        autoescape=False,
    )

    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)

    total_pipeline = 0
    for ae in AE_TEAM:
        ae_id = ae["id"]
        ae_name = f"{ae['firstName']} {ae['lastName']}"
        canvas_md = render_ae_canvas(jinja, ae, ae_id, ALL_MEETINGS)

        output_path = os.path.join(output_dir, f"manager_prep_{ae['lastName'].lower()}.md")
        with open(output_path, "w") as f:
            f.write(canvas_md)
        logger.info("Canvas for %s written to %s", ae_name, output_path)

        ae_pipeline = sum(float(d.get("amount") or 0) for d in AE_DATA[ae_id]["open_deals"])
        total_pipeline += ae_pipeline
        print(f"\n{'='*60}")
        print(f"AE: {ae_name}  |  Pipeline: ${ae_pipeline:,.0f}")
        print(f"Deals: {len(AE_DATA[ae_id]['open_deals'])}  |  New this week: {len(AE_DATA[ae_id]['new_deals'])}")
        print(f"Canvas saved to: {output_path}")

    print(f"\n{'='*60}")
    print(f"DEMO COMPLETE — {len(AE_TEAM)} AEs | Team pipeline: ${total_pipeline:,.0f}")
    print(f"To send to Slack: configure .env and run `python main_manager.py`")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
