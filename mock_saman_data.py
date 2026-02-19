"""Mock data for Saman Assadi's weekly AE prep email demo."""

from datetime import datetime, timedelta

NOW = datetime.utcnow()


def _date(days_offset: int) -> str:
    return (NOW + timedelta(days=days_offset)).strftime("%Y-%m-%dT%H:%M:%SZ")


PIPELINE_STAGES = {
    "appointmentscheduled": {"label": "Appointment Scheduled", "display_order": 0, "probability": "20"},
    "qualifiedtobuy":       {"label": "Qualified to Buy",        "display_order": 1, "probability": "40"},
    "presentationscheduled":{"label": "Presentation Scheduled",  "display_order": 2, "probability": "60"},
    "decisionmakerboughtin":{"label": "Decision Maker Bought-In","display_order": 3, "probability": "80"},
    "contractsent":         {"label": "Contract Sent",           "display_order": 4, "probability": "90"},
}

OPEN_DEALS = [
    {
        "id": "sa-001",
        "name": "Atlan — Data Catalog Enterprise License",
        "stage": "decisionmakerboughtin",
        "amount": "240000",
        "close_date": _date(14),
        "pipeline": "default",
        "created": _date(-55),
        "next_step": "Legal reviewing MSA — final redlines expected this week",
        "description": "Enterprise-wide data catalog for 800-seat analytics team. CDO is champion.",
        "stage_probability": "80",
        "last_modified": _date(-1),
    },
    {
        "id": "sa-002",
        "name": "Stripe — Metadata Management Pilot",
        "stage": "presentationscheduled",
        "amount": "115000",
        "close_date": _date(28),
        "pipeline": "default",
        "created": _date(-18),
        "next_step": "Demo with Data Platform team on Thursday",
        "description": "Pilot for 150 data engineers. Competing with Collibra on governance features.",
        "stage_probability": "60",
        "last_modified": _date(-2),
    },
    {
        "id": "sa-003",
        "name": "Figma — Analytics Governance Suite",
        "stage": "qualifiedtobuy",
        "amount": "88000",
        "close_date": _date(42),
        "pipeline": "default",
        "created": _date(-12),
        "next_step": "Schedule technical deep-dive with Head of Data",
        "description": "Governance suite for fast-growing analytics team (70 analysts). Timeline Q2.",
        "stage_probability": "40",
        "last_modified": _date(-4),
    },
    {
        "id": "sa-004",
        "name": "Rippling — Data Lineage Module",
        "stage": "contractsent",
        "amount": "67000",
        "close_date": _date(6),
        "pipeline": "default",
        "created": _date(-75),
        "next_step": "Awaiting CFO signature",
        "description": "Data lineage module for compliance team. Contract sent last week.",
        "stage_probability": "90",
        "last_modified": _date(-1),
    },
    {
        "id": "sa-005",
        "name": "Notion — Data Discovery Expansion",
        "stage": "appointmentscheduled",
        "amount": "42000",
        "close_date": _date(58),
        "pipeline": "default",
        "created": _date(-4),
        "next_step": "Discovery call booked for Wednesday",
        "description": "Expansion from existing data team into ops and product analytics.",
        "stage_probability": "20",
        "last_modified": _date(-1),
    },
]

NEW_DEALS = [
    {
        "id": "sa-005",
        "name": "Notion — Data Discovery Expansion",
        "stage": "appointmentscheduled",
        "amount": "42000",
        "close_date": _date(58),
        "pipeline": "default",
        "created": _date(-4),
        "next_step": "Discovery call booked for Wednesday",
        "description": "Expansion from existing data team into ops and product analytics.",
        "stage_probability": "20",
        "last_modified": _date(-1),
    },
]

DEAL_CONTACTS = {
    "sa-001": [
        {"name": "Maya Patel",    "email": "maya.patel@atlan.com",   "title": "Chief Data Officer",     "company": "Atlan"},
        {"name": "Raj Nair",      "email": "raj.nair@atlan.com",     "title": "VP of Engineering",      "company": "Atlan"},
        {"name": "Sophie Wu",     "email": "sophie.wu@atlan.com",    "title": "Legal Counsel",          "company": "Atlan"},
    ],
    "sa-002": [
        {"name": "Carlos Diaz",   "email": "c.diaz@stripe.com",      "title": "Head of Data Platform",  "company": "Stripe"},
        {"name": "Lisa Chen",     "email": "l.chen@stripe.com",      "title": "Sr. Data Engineer",      "company": "Stripe"},
    ],
    "sa-003": [
        {"name": "Aaron Levy",    "email": "a.levy@figma.com",       "title": "Head of Data",           "company": "Figma"},
    ],
    "sa-004": [
        {"name": "Dana Kim",      "email": "d.kim@rippling.com",     "title": "VP Finance & Compliance","company": "Rippling"},
        {"name": "Ben Torres",    "email": "b.torres@rippling.com",  "title": "Head of Data",           "company": "Rippling"},
    ],
    "sa-005": [
        {"name": "Priya Mehta",   "email": "p.mehta@notion.so",      "title": "Analytics Lead",         "company": "Notion"},
    ],
}

DEAL_NOTES = {
    "sa-001": [
        {"body": "Maya confirmed full board approval — $240K budget locked. Sophie flagged two open MSA items: data residency addendum and indemnification cap. Raj wants migration plan before EOW.", "created": _date(-2)},
        {"body": "Raj asked about API-first access for their internal tooling team. Sent SE deep-dive doc. He's aligned technically — just waiting on legal.", "created": _date(-5)},
    ],
    "sa-002": [
        {"body": "Carlos said Collibra came in at $90K but has weaker lineage coverage. We need to lead with that in the demo. Lisa will be the technical evaluator.", "created": _date(-3)},
    ],
    "sa-003": [
        {"body": "Aaron wants to see ISO 27001 compliance docs before moving to POC. Flagged to legal team.", "created": _date(-6)},
    ],
    "sa-004": [
        {"body": "Contract sent to Dana on Monday. Ben confirmed CFO review is in progress — no open issues. Expect signature by Friday.", "created": _date(-3)},
    ],
    "sa-005": [],
}

MEETINGS_PAST_WEEK = [
    {
        "id": "se-001",
        "summary": "Atlan — Legal MSA Sync",
        "start": _date(-5),
        "end": _date(-5),
        "attendees": [
            {"email": "saman.assadi@company.com", "name": "Saman Assadi",    "response": "accepted"},
            {"email": "maya.patel@atlan.com",      "name": "Maya Patel",      "response": "accepted"},
            {"email": "sophie.wu@atlan.com",       "name": "Sophie Wu",       "response": "accepted"},
        ],
        "organizer": "saman.assadi@company.com",
        "location": "Zoom",
        "description": "Reviewing MSA redlines with legal",
        "status": "confirmed",
    },
    {
        "id": "se-002",
        "summary": "Stripe — Demo Prep Alignment",
        "start": _date(-4),
        "end": _date(-4),
        "attendees": [
            {"email": "saman.assadi@company.com", "name": "Saman Assadi", "response": "accepted"},
            {"email": "c.diaz@stripe.com",         "name": "Carlos Diaz",  "response": "accepted"},
        ],
        "organizer": "saman.assadi@company.com",
        "location": "Google Meet",
        "description": "Pre-demo scope alignment",
        "status": "confirmed",
    },
    {
        "id": "se-003",
        "summary": "Rippling — Contract Follow-up",
        "start": _date(-2),
        "end": _date(-2),
        "attendees": [
            {"email": "saman.assadi@company.com", "name": "Saman Assadi", "response": "accepted"},
            {"email": "b.torres@rippling.com",     "name": "Ben Torres",   "response": "accepted"},
        ],
        "organizer": "b.torres@rippling.com",
        "location": "Phone",
        "description": "Check-in on CFO signature timeline",
        "status": "confirmed",
    },
    {
        "id": "se-004",
        "summary": "Weekly 1:1 — Saman & Cody",
        "start": _date(-3),
        "end": _date(-3),
        "attendees": [
            {"email": "cody.dahlman@atlan.com",    "name": "Cody Dahlman",  "response": "accepted"},
            {"email": "saman.assadi@company.com",  "name": "Saman Assadi",  "response": "accepted"},
        ],
        "organizer": "cody.dahlman@atlan.com",
        "location": "Zoom",
        "description": "Weekly manager 1:1",
        "status": "confirmed",
    },
]

GONG_CALLS = {
    "sa-001": [
        {"id": "gc-001", "title": "Atlan — MSA Negotiation", "started": _date(-5), "duration_seconds": 3300,
         "direction": "OUTBOUND", "parties": [
             {"name": "Saman Assadi", "email": "saman.assadi@company.com", "affiliation": "Internal"},
             {"name": "Maya Patel",   "email": "maya.patel@atlan.com",     "affiliation": "External"},
             {"name": "Sophie Wu",    "email": "sophie.wu@atlan.com",      "affiliation": "External"},
         ], "url": "https://app.gong.io/call/gc-001"},
    ],
    "sa-002": [
        {"id": "gc-002", "title": "Stripe — Data Platform Demo Prep", "started": _date(-4), "duration_seconds": 1800,
         "direction": "OUTBOUND", "parties": [
             {"name": "Saman Assadi", "email": "saman.assadi@company.com", "affiliation": "Internal"},
             {"name": "Carlos Diaz",  "email": "c.diaz@stripe.com",        "affiliation": "External"},
         ], "url": "https://app.gong.io/call/gc-002"},
    ],
    "sa-003": [],
    "sa-004": [
        {"id": "gc-003", "title": "Rippling — Pre-Close Check-in", "started": _date(-2), "duration_seconds": 900,
         "direction": "INBOUND", "parties": [
             {"name": "Saman Assadi", "email": "saman.assadi@company.com", "affiliation": "Internal"},
             {"name": "Ben Torres",   "email": "b.torres@rippling.com",    "affiliation": "External"},
         ], "url": "https://app.gong.io/call/gc-003"},
    ],
    "sa-005": [],
}

GMAIL_THREADS = {
    "sa-001": [
        {"id": "gt-001", "subject": "Re: MSA — Indemnification Cap & Data Residency", "from": "sophie.wu@atlan.com", "to": "saman.assadi@company.com", "date": _date(-2).replace("T", " ").replace("Z", ""), "message_count": 6, "snippet": "We're aligned on the data residency addendum. The only remaining item is the indemnification cap — our legal team is proposing $500K. Please confirm if that works."},
        {"id": "gt-002", "subject": "Migration Plan — Request from Raj", "from": "raj.nair@atlan.com", "to": "saman.assadi@company.com", "date": _date(-3).replace("T", " ").replace("Z", ""), "message_count": 3, "snippet": "Can you share a draft migration plan before the week is out? I need to review it with the infra team before Maya signs."},
    ],
    "sa-002": [
        {"id": "gt-003", "subject": "Collibra Comparison — Questions from Carlos", "from": "c.diaz@stripe.com", "to": "saman.assadi@company.com", "date": _date(-3).replace("T", " ").replace("Z", ""), "message_count": 4, "snippet": "Two questions before Thursday's demo: (1) How do you handle dbt lineage natively? (2) What's the ingestion latency for real-time sources?"},
    ],
    "sa-003": [],
    "sa-004": [
        {"id": "gt-004", "subject": "Re: Contract — CFO Timeline", "from": "d.kim@rippling.com", "to": "saman.assadi@company.com", "date": _date(-1).replace("T", " ").replace("Z", ""), "message_count": 2, "snippet": "CFO has the contract. Expecting signature by EOD Friday. No changes needed — legal already cleared it."},
    ],
    "sa-005": [],
}

GLEAN_RESULTS = {
    "sa-001": [
        {"title": "Atlan Account Plan — Q1 2026", "url": "https://docs.google.com/document/d/atlan-plan", "snippet": "Strategic account plan: phase 1 is analytics team (800 seats), phase 2 expansion to ops team (400 seats) in Q3.", "source": "Google Drive", "author": "Saman Assadi", "updated": _date(-10)},
        {"title": "Atlan — Data Residency Requirements", "url": "https://confluence.company.com/atlan-residency", "snippet": "Customer requires US-East data residency for PII columns. Supported via workspace-level region pinning.", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-8)},
    ],
    "sa-002": [
        {"title": "Stripe — Competitive Analysis vs Collibra", "url": "https://docs.google.com/document/d/stripe-compete", "snippet": "Key win areas: native dbt lineage (Collibra requires connector), 3x faster setup, usage-based pricing.", "source": "Google Drive", "author": "Product Marketing", "updated": _date(-12)},
    ],
    "sa-003": [
        {"title": "Figma — Discovery Notes & ISO 27001 Status", "url": "https://docs.google.com/document/d/figma-disco", "snippet": "ISO 27001 certification expected in 6 weeks per Head of Security. Aaron wants to proceed on trust with an NDA in the meantime.", "source": "Google Drive", "author": "Saman Assadi", "updated": _date(-6)},
    ],
    "sa-004": [
        {"title": "Rippling — Implementation Kickoff Plan", "url": "https://confluence.company.com/rippling-impl", "snippet": "Phase 1: lineage for 5 core pipelines. Go-live target: 3 weeks post-signature. SE assigned.", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-18)},
    ],
    "sa-005": [],
}
