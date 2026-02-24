"""Mock data for email agent demo — realistic sales email scenarios."""

from datetime import datetime, timedelta

NOW = datetime.utcnow()


def _date(days_offset: int, fmt: str = "%Y-%m-%dT%H:%M:%SZ") -> str:
    return (NOW + timedelta(days=days_offset)).strftime(fmt)


def _rfc_date(days_offset: int) -> str:
    return (NOW + timedelta(days=days_offset)).strftime("%a, %d %b %Y %H:%M:%S +0000")


# ---------------------------------------------------------------------------
# Incoming emails (the ones the agent will draft replies to)
# ---------------------------------------------------------------------------

MOCK_EMAILS = [
    {
        "id": "msg-001",
        "thread_id": "thread-001",
        "subject": "Re: MSA Review — Data Residency Question",
        "from": "Rachel Morrison <rachel.morrison@meridianhealth.com>",
        "to": "adam.delcarlo@company.com",
        "date": _rfc_date(0),
        "snippet": "Hi Adam, following up on our call last week. Our compliance team has reviewed...",
        "body": (
            "Hi Adam,\n\n"
            "Following up on our call last week. Our compliance team has reviewed the MSA draft "
            "and has a few questions before we can sign off:\n\n"
            "1. Can you confirm that patient data will remain in the US-East region specifically "
            "and not replicate to any other region under any failover scenario?\n"
            "2. Our CISO wants to understand your SOC 2 Type II certification scope — "
            "does it cover the full platform or just core infrastructure?\n"
            "3. We'll need a BAA (Business Associate Agreement) signed before we can proceed. "
            "Does your legal team have a standard template or should we send ours?\n\n"
            "If we can get clear answers on these, I think we'll be ready to move forward. "
            "David mentioned he wants to get this wrapped up before end of quarter.\n\n"
            "Thanks,\nRachel\nVP of Operations, Meridian Health Systems"
        ),
        "labels": ["INBOX", "UNREAD"],
    },
    {
        "id": "msg-002",
        "thread_id": "thread-002",
        "subject": "Quick question on pricing — Apex Manufacturing",
        "from": "Marcus Webb <marcus.webb@apexmfg.com>",
        "to": "adam.delcarlo@company.com",
        "date": _rfc_date(-1),
        "snippet": "Adam, great demo on Thursday. The plant managers were impressed...",
        "body": (
            "Adam,\n\n"
            "Great demo on Thursday — the plant managers were genuinely impressed with the "
            "real-time ERP integration. A few things came up in our debrief:\n\n"
            "1. LegacyCorp came back with a revised quote that's about 20% lower than your "
            "initial proposal. Is there any flexibility on pricing for a 3-year commitment "
            "instead of the 1-year we discussed?\n"
            "2. Can you share any ROI case studies from manufacturing customers? The CFO "
            "needs to see payback period before approving.\n"
            "3. What does the implementation timeline look like for 2 plants simultaneously?\n\n"
            "We'd like to make a decision within the next 2 weeks if possible.\n\n"
            "Best,\nMarcus\nDirector of Plant Operations, Apex Manufacturing"
        ),
        "labels": ["INBOX", "UNREAD"],
    },
]

# ---------------------------------------------------------------------------
# Email thread history
# ---------------------------------------------------------------------------

MOCK_EMAIL_THREADS = {
    "thread-001": [
        {
            "id": "msg-001-a",
            "thread_id": "thread-001",
            "subject": "MSA Review — Data Residency Question",
            "from": "adam.delcarlo@company.com",
            "to": "rachel.morrison@meridianhealth.com",
            "date": _rfc_date(-12),
            "body": (
                "Rachel,\n\n"
                "Attached is the MSA draft for your legal team's review. "
                "I've highlighted the data processing addendum in section 8 which covers "
                "our regional data handling commitments.\n\n"
                "Happy to walk through any sections on a call. Let me know what works.\n\n"
                "Best,\nAdam"
            ),
            "snippet": "Attached is the MSA draft for your legal team's review...",
        },
        {
            "id": "msg-001-b",
            "thread_id": "thread-001",
            "subject": "Re: MSA Review — Data Residency Question",
            "from": "rachel.morrison@meridianhealth.com",
            "to": "adam.delcarlo@company.com",
            "date": _rfc_date(-7),
            "body": (
                "Adam,\n\n"
                "Thanks for sending over the MSA. Legal has flagged a few items — "
                "sending our redlines by end of week. Main concern is the data residency "
                "and HIPAA compliance language.\n\n"
                "Rachel"
            ),
            "snippet": "Thanks for sending over the MSA. Legal has flagged a few items...",
        },
        {
            "id": "msg-001-c",
            "thread_id": "thread-001",
            "subject": "Re: MSA Review — Data Residency Question",
            "from": "adam.delcarlo@company.com",
            "to": "rachel.morrison@meridianhealth.com, david.chen@meridianhealth.com",
            "date": _rfc_date(-5),
            "body": (
                "Rachel, David,\n\n"
                "Looking forward to the redlines. For reference: our platform does support "
                "US-East region pinning and we are SOC 2 Type II certified. "
                "I'll loop in our legal team as well.\n\n"
                "Adam"
            ),
            "snippet": "Looking forward to the redlines. For reference: our platform...",
        },
    ],
    "thread-002": [
        {
            "id": "msg-002-a",
            "thread_id": "thread-002",
            "subject": "Apex Manufacturing — Demo Follow-up",
            "from": "adam.delcarlo@company.com",
            "to": "marcus.webb@apexmfg.com",
            "date": _rfc_date(-14),
            "body": (
                "Marcus,\n\n"
                "Really enjoyed our discovery call — looking forward to the demo. "
                "I'll be focusing on the ERP integration and real-time dashboards you mentioned.\n\n"
                "Confirm Thursday at 2pm CT?\n\n"
                "Adam"
            ),
            "snippet": "Really enjoyed our discovery call — looking forward to the demo.",
        },
        {
            "id": "msg-002-b",
            "thread_id": "thread-002",
            "subject": "Re: Apex Manufacturing — Demo Follow-up",
            "from": "marcus.webb@apexmfg.com",
            "to": "adam.delcarlo@company.com",
            "date": _rfc_date(-13),
            "body": "Confirmed for Thursday. Will have Sarah Patel from Procurement joining as well.\n\nMarcus",
            "snippet": "Confirmed for Thursday. Will have Sarah Patel from Procurement joining as well.",
        },
    ],
}

# ---------------------------------------------------------------------------
# HubSpot contact data
# ---------------------------------------------------------------------------

MOCK_HUBSPOT_CONTACTS = {
    "rachel.morrison@meridianhealth.com": {
        "id": "contact-101",
        "name": "Rachel Morrison",
        "email": "rachel.morrison@meridianhealth.com",
        "title": "VP of Operations",
        "company": "Meridian Health Systems",
        "phone": "+1-555-0101",
        "lead_status": "IN_PROGRESS",
        "lifecycle_stage": "opportunity",
        "deals": [
            {
                "id": "deal-001",
                "name": "Meridian Health Systems — Enterprise Platform",
                "stage": "decisionmakerboughtin",
                "amount": "185000",
                "close_date": _date(18),
                "pipeline": "default",
                "created": _date(-45),
                "next_step": "Legal review of MSA — waiting on redlines",
                "description": "Full platform deployment across 12 regional clinics. VP of Ops is champion.",
                "stage_probability": "80",
                "last_modified": _date(-1),
            }
        ],
        "recent_notes": [
            {
                "body": "Rachel confirmed board approved the $185K budget. Legal is reviewing our MSA — "
                        "she expects redlines back by EOW. Flagged data residency requirements for patient data.",
                "created": _date(-2),
            },
            {
                "body": "Call with David Chen (IT). Aligned on technical architecture. "
                        "Wants migration plan before signing. Offered to connect us with compliance officer.",
                "created": _date(-5),
            },
        ],
    },
    "david.chen@meridianhealth.com": {
        "id": "contact-102",
        "name": "David Chen",
        "email": "david.chen@meridianhealth.com",
        "title": "IT Director",
        "company": "Meridian Health Systems",
        "phone": "+1-555-0102",
        "lead_status": "IN_PROGRESS",
        "lifecycle_stage": "opportunity",
        "deals": [
            {
                "id": "deal-001",
                "name": "Meridian Health Systems — Enterprise Platform",
                "stage": "decisionmakerboughtin",
                "amount": "185000",
                "close_date": _date(18),
                "pipeline": "default",
                "created": _date(-45),
                "next_step": "Legal review of MSA",
                "description": "Full platform deployment across 12 regional clinics.",
                "stage_probability": "80",
                "last_modified": _date(-1),
            }
        ],
        "recent_notes": [],
    },
    "marcus.webb@apexmfg.com": {
        "id": "contact-201",
        "name": "Marcus Webb",
        "email": "marcus.webb@apexmfg.com",
        "title": "Director of Plant Operations",
        "company": "Apex Manufacturing",
        "phone": "+1-555-0201",
        "lead_status": "IN_PROGRESS",
        "lifecycle_stage": "opportunity",
        "deals": [
            {
                "id": "deal-002",
                "name": "Apex Manufacturing — Pilot Program",
                "stage": "presentationscheduled",
                "amount": "72000",
                "close_date": _date(30),
                "pipeline": "default",
                "created": _date(-21),
                "next_step": "Demo with plant managers on Thursday",
                "description": "Pilot for 2 plants, expand to 8 if successful. Competing with LegacyCorp.",
                "stage_probability": "60",
                "last_modified": _date(-2),
            }
        ],
        "recent_notes": [
            {
                "body": "Marcus mentioned LegacyCorp gave a lower quote. "
                        "Need to emphasize our integration advantage and ROI timeline. "
                        "Sarah Patel (Procurement) needs a formal proposal.",
                "created": _date(-3),
            }
        ],
    },
}

# ---------------------------------------------------------------------------
# Gong call data
# ---------------------------------------------------------------------------

MOCK_GONG_CALLS = {
    "rachel.morrison@meridianhealth.com": [
        {
            "id": "gong-call-001",
            "title": "Meridian Health — MSA Review & Compliance Discussion",
            "date": _date(-5),
            "duration_minutes": 42.0,
            "parties": [
                {"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"},
                {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "affiliation": "External"},
                {"name": "David Chen", "email": "david.chen@meridianhealth.com", "affiliation": "External"},
            ],
            "url": "https://app.gong.io/call/gong-call-001",
            "disposition": "Completed",
        },
        {
            "id": "gong-call-002",
            "title": "Meridian Health — Discovery & Demo",
            "date": _date(-30),
            "duration_minutes": 58.0,
            "parties": [
                {"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"},
                {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "affiliation": "External"},
            ],
            "url": "https://app.gong.io/call/gong-call-002",
            "disposition": "Completed",
        },
    ],
    "marcus.webb@apexmfg.com": [
        {
            "id": "gong-call-003",
            "title": "Apex Mfg — Pre-Demo Alignment",
            "date": _date(-4),
            "duration_minutes": 28.0,
            "parties": [
                {"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"},
                {"name": "Marcus Webb", "email": "marcus.webb@apexmfg.com", "affiliation": "External"},
            ],
            "url": "https://app.gong.io/call/gong-call-003",
            "disposition": "Completed",
        },
        {
            "id": "gong-call-004",
            "title": "Apex Mfg — Full Platform Demo",
            "date": _date(-1),
            "duration_minutes": 65.0,
            "parties": [
                {"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"},
                {"name": "Marcus Webb", "email": "marcus.webb@apexmfg.com", "affiliation": "External"},
                {"name": "Sarah Patel", "email": "sarah.patel@apexmfg.com", "affiliation": "External"},
            ],
            "url": "https://app.gong.io/call/gong-call-004",
            "disposition": "Completed",
        },
    ],
}

MOCK_GONG_TRANSCRIPTS = {
    "gong-call-001": [
        {"speaker": "Adam Del Carlo", "text": "Rachel, thanks for hopping on. I wanted to walk through the MSA data processing addendum with you and David.", "start_seconds": 10},
        {"speaker": "Rachel Morrison", "text": "Thanks Adam. Our compliance team flagged two main areas — data residency and the BAA. We can't move forward without those resolved.", "start_seconds": 25},
        {"speaker": "David Chen", "text": "The main technical concern is about region failover. If US-East goes down, we can't have patient data replicating to EU or Asia.", "start_seconds": 55},
        {"speaker": "Adam Del Carlo", "text": "Completely understood. Our platform does support strict US-East pinning with no cross-region replication. I'll get our solutions engineer to document that formally.", "start_seconds": 80},
        {"speaker": "Rachel Morrison", "text": "That would be helpful. On the BAA — does your legal team have a standard template? Ours is pretty standard HIPAA language.", "start_seconds": 110},
        {"speaker": "Adam Del Carlo", "text": "Yes, we have a standard BAA. I'll send it over today. And we're SOC 2 Type II certified — I'll include that report as well.", "start_seconds": 135},
        {"speaker": "David Chen", "text": "SOC 2 scope matters here. Is it the full platform or just the API layer?", "start_seconds": 160},
        {"speaker": "Adam Del Carlo", "text": "Full platform scope — infrastructure, application layer, and data handling. The report covers all of it. Happy to schedule a call with our security team if you need a deeper dive.", "start_seconds": 180},
        {"speaker": "Rachel Morrison", "text": "That sounds good. If you can get us the BAA and SOC 2 report this week, I think we can get legal to sign off and close this out before end of quarter.", "start_seconds": 220},
    ],
    "gong-call-003": [
        {"speaker": "Adam Del Carlo", "text": "Marcus, wanted to make sure we're set for Thursday. Who's joining from the plant side?", "start_seconds": 8},
        {"speaker": "Marcus Webb", "text": "Plant managers from Kankakee and Joliet, plus Sarah from Procurement. She'll want to understand total cost of ownership.", "start_seconds": 20},
        {"speaker": "Adam Del Carlo", "text": "Got it. I'll make sure to cover the ERP integration and have a rough TCO comparison ready. LegacyCorp came up in our last call — should I address that head-on?", "start_seconds": 45},
        {"speaker": "Marcus Webb", "text": "Probably yes. They came in lower but their implementation took 9 months at a competitor. Our timeline is tighter.", "start_seconds": 65},
        {"speaker": "Adam Del Carlo", "text": "Perfect — I'll pull a customer story where we deployed in under 6 weeks and show the integration depth advantage.", "start_seconds": 85},
    ],
    "gong-call-004": [
        {"speaker": "Adam Del Carlo", "text": "Thanks everyone for joining. Let me start with the real-time ERP sync that Marcus asked about.", "start_seconds": 5},
        {"speaker": "Marcus Webb", "text": "Yes, that's the big one for us.", "start_seconds": 18},
        {"speaker": "Adam Del Carlo", "text": "Here you can see live data flowing from your SAP instance into the dashboard — zero latency on line changeovers.", "start_seconds": 30},
        {"speaker": "Sarah Patel", "text": "Impressive. What's the pricing for a 3-year agreement versus year-to-year?", "start_seconds": 90},
        {"speaker": "Adam Del Carlo", "text": "Great question. For a 3-year commitment we can offer a meaningful discount — I'll work up the numbers and get you a revised proposal.", "start_seconds": 105},
        {"speaker": "Marcus Webb", "text": "LegacyCorp came back 20% lower. I want to give you a chance to compete.", "start_seconds": 130},
        {"speaker": "Adam Del Carlo", "text": "I appreciate that. Let me pull together a full ROI analysis — we typically show 18-month payback for manufacturers your size. The integration depth is really the differentiator.", "start_seconds": 150},
        {"speaker": "Sarah Patel", "text": "CFO will want to see documented ROI before we approve. Case studies from similar manufacturers would help too.", "start_seconds": 185},
        {"speaker": "Adam Del Carlo", "text": "Absolutely — I'll send over two case studies from discrete manufacturing customers with comparable plant counts.", "start_seconds": 205},
    ],
}

# ---------------------------------------------------------------------------
# Google Calendar meetings
# ---------------------------------------------------------------------------

MOCK_CALENDAR_MEETINGS = {
    "rachel.morrison@meridianhealth.com": {
        "past": [
            {
                "id": "evt-001",
                "summary": "Meridian Health — MSA Review Call",
                "start": _date(-5),
                "end": _date(-5),
                "attendees": [
                    {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
                    {"email": "rachel.morrison@meridianhealth.com", "name": "Rachel Morrison", "response": "accepted"},
                    {"email": "david.chen@meridianhealth.com", "name": "David Chen", "response": "accepted"},
                ],
                "organizer": "adam.delcarlo@company.com",
                "location": "Zoom",
                "description": "Review MSA terms and data residency requirements",
                "status": "confirmed",
            },
            {
                "id": "evt-005",
                "summary": "Meridian Health — Compliance Intro",
                "start": _date(-1),
                "end": _date(-1),
                "attendees": [
                    {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
                    {"email": "david.chen@meridianhealth.com", "name": "David Chen", "response": "accepted"},
                    {"email": "compliance@meridianhealth.com", "name": "Compliance Officer", "response": "tentative"},
                ],
                "organizer": "david.chen@meridianhealth.com",
                "location": "Zoom",
                "description": "Intro call with compliance team re: data residency and HIPAA BAA",
                "status": "confirmed",
            },
        ],
        "upcoming": [
            {
                "id": "evt-010",
                "summary": "Meridian Health — Legal Sign-Off Discussion",
                "start": _date(3),
                "end": _date(3),
                "attendees": [
                    {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
                    {"email": "rachel.morrison@meridianhealth.com", "name": "Rachel Morrison", "response": "tentative"},
                ],
                "organizer": "adam.delcarlo@company.com",
                "location": "Google Meet",
                "description": "Discuss any outstanding legal items before EOQ close",
                "status": "confirmed",
            },
        ],
    },
    "marcus.webb@apexmfg.com": {
        "past": [
            {
                "id": "evt-002",
                "summary": "Apex Mfg — Pre-Demo Alignment",
                "start": _date(-4),
                "end": _date(-4),
                "attendees": [
                    {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
                    {"email": "marcus.webb@apexmfg.com", "name": "Marcus Webb", "response": "accepted"},
                ],
                "organizer": "adam.delcarlo@company.com",
                "location": "Google Meet",
                "description": "Align on demo scope and attendees for Thursday",
                "status": "confirmed",
            },
            {
                "id": "evt-006",
                "summary": "Apex Mfg — Full Platform Demo",
                "start": _date(-1),
                "end": _date(-1),
                "attendees": [
                    {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
                    {"email": "marcus.webb@apexmfg.com", "name": "Marcus Webb", "response": "accepted"},
                    {"email": "sarah.patel@apexmfg.com", "name": "Sarah Patel", "response": "accepted"},
                ],
                "organizer": "adam.delcarlo@company.com",
                "location": "Zoom",
                "description": "Demo for plant managers and procurement",
                "status": "confirmed",
            },
        ],
        "upcoming": [],
    },
}

# ---------------------------------------------------------------------------
# Glean results
# ---------------------------------------------------------------------------

_GLEAN_DOCS = [
    {
        "title": "SOC 2 Type II Certification — Full Platform Scope",
        "url": "https://drive.google.com/soc2-report",
        "snippet": "Annual SOC 2 Type II audit covering infrastructure, application layer, and data handling. "
                   "Scope includes all production regions including US-East, US-West, and EU-West. "
                   "Available to customers under NDA upon request.",
        "source": "Google Drive",
        "author": "Security Team",
        "updated": _date(-30),
        "tags": ["soc2", "compliance", "security", "hipaa", "data residency", "meridian"],
    },
    {
        "title": "BAA Standard Template — HIPAA Business Associate Agreement",
        "url": "https://drive.google.com/baa-template",
        "snippet": "Standard BAA template for healthcare customers. Covers PHI handling, "
                   "breach notification, subcontractor obligations, and termination clauses. "
                   "Pre-approved by legal — no redlines required for standard use.",
        "source": "Google Drive",
        "author": "Legal Team",
        "updated": _date(-45),
        "tags": ["baa", "hipaa", "compliance", "legal", "healthcare", "meridian"],
    },
    {
        "title": "US-East Data Residency — Region Pinning Configuration Guide",
        "url": "https://confluence.company.com/data-residency",
        "snippet": "Our platform supports strict region pinning for US-East with no cross-region replication "
                   "even in failover scenarios. Failover uses hot standby in the same region. "
                   "HIPAA-compliant configuration available at no extra cost.",
        "source": "Confluence",
        "author": "Solutions Engineering",
        "updated": _date(-20),
        "tags": ["data residency", "region", "failover", "hipaa", "compliance", "us-east"],
    },
    {
        "title": "Apex Manufacturing ROI Case Study — Dixon Industries",
        "url": "https://drive.google.com/apex-roi-casestudy",
        "snippet": "Dixon Industries (248 vehicles, 3 plants) achieved 14-month payback after deployment. "
                   "Key metrics: 23% reduction in unplanned downtime, 18% improvement in line OEE, "
                   "full SAP integration deployed in 5.5 weeks.",
        "source": "Google Drive",
        "author": "Product Marketing",
        "updated": _date(-60),
        "tags": ["roi", "case study", "manufacturing", "apex", "legacycorp", "payback"],
    },
    {
        "title": "Competitive Battle Card — vs LegacyCorp",
        "url": "https://drive.google.com/legacycorp-battlecard",
        "snippet": "Key wins vs LegacyCorp: 40% faster deployment (avg 5.8 weeks vs 9.2 weeks), "
                   "native ERP integration (LegacyCorp requires middleware), dedicated CSM included. "
                   "On pricing: 3-year deals qualify for 15% discount off list. TCO over 3 years "
                   "typically 12–18% lower despite higher Year 1 cost due to implementation savings.",
        "source": "Google Drive",
        "author": "Product Marketing",
        "updated": _date(-15),
        "tags": ["competitive", "legacycorp", "pricing", "discount", "battle card", "apex"],
    },
    {
        "title": "Meridian Health — Account Plan Q1",
        "url": "https://drive.google.com/meridian-accountplan",
        "snippet": "Strategic account plan: expansion from 12 clinics to full network of 34 locations. "
                   "Champion: Rachel Morrison (VP Ops). Economic buyer: CFO sign-off required >$150K. "
                   "Key risk: data residency requirements for patient data under HIPAA.",
        "source": "Google Drive",
        "author": "Adam Del Carlo",
        "updated": _date(-10),
        "tags": ["account plan", "meridian", "healthcare", "hipaa", "expansion"],
    },
    {
        "title": "Manufacturing Pilot Pricing — Multi-Plant Programs",
        "url": "https://drive.google.com/manufacturing-pricing",
        "snippet": "Pilot program pricing: 2-plant pilot at $36K/year. Expansion to 8 plants: $72K/year "
                   "(10% volume discount). Enterprise 16+ plants: custom pricing with dedicated SE. "
                   "3-year commitment: 15% discount applied to annual rate.",
        "source": "Google Drive",
        "author": "Sales Ops",
        "updated": _date(-25),
        "tags": ["pricing", "manufacturing", "pilot", "apex", "multi-plant", "discount"],
    },
]


def mock_glean_search(query: str, max_results: int = 5) -> list[dict]:
    """Return mock Glean results scored by simple keyword matching."""
    query_lower = query.lower()
    scored = []
    for doc in _GLEAN_DOCS:
        score = 0
        text = (doc["title"] + " " + doc["snippet"] + " " + " ".join(doc["tags"])).lower()
        for word in query_lower.split():
            if len(word) > 3 and word in text:
                score += 1
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:max_results]]


# ---------------------------------------------------------------------------
# Slack messages
# ---------------------------------------------------------------------------

MOCK_SLACK_MESSAGES = {
    "deal-meridian-health": [
        {
            "user": "U001",
            "text": "Legal just pinged — they want the BAA sent before they'll review the MSA redlines. "
                    "Adam can you send the standard template?",
            "ts": str(float(NOW.timestamp()) - 86400),
        },
        {
            "user": "U002",
            "text": "FYI: spoke with our SE team — confirmed US-East pinning is fully supported. "
                    "No cross-region replication in any failover scenario.",
            "ts": str(float(NOW.timestamp()) - 172800),
        },
        {
            "user": "U001",
            "text": "Rachel's CISO is asking for the SOC 2 report. Sending it under NDA?",
            "ts": str(float(NOW.timestamp()) - 259200),
        },
        {
            "user": "U003",
            "text": "This deal needs to close by quarter end. Finance is tracking it as Q1 commit. "
                    "Rachel said EOQ is realistic if legal gets answers this week.",
            "ts": str(float(NOW.timestamp()) - 345600),
        },
    ],
    "deal-apex-manufacturing": [
        {
            "user": "U001",
            "text": "Demo went really well — plant managers loved the ERP sync. "
                    "Marcus is definitely the champion. Sarah in procurement will be the gatekeeper.",
            "ts": str(float(NOW.timestamp()) - 86400),
        },
        {
            "user": "U002",
            "text": "LegacyCorp is competitive on Year 1 price but our 3-year TCO story is strong. "
                    "Pull the Dixon Industries case study — same plant profile.",
            "ts": str(float(NOW.timestamp()) - 172800),
        },
        {
            "user": "U001",
            "text": "For 3-year: 15% off list gets us to $61K/year. Still higher than LegacyCorp "
                    "but with the implementation time savings we're cheaper over 3 years.",
            "ts": str(float(NOW.timestamp()) - 259200),
        },
    ],
}
