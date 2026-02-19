"""Mock data for the Regional Director Prep Agent demo — 3 AEs, 1 team."""

from datetime import datetime, timedelta

NOW = datetime.utcnow()


def _date(days_offset: int) -> str:
    return (NOW + timedelta(days=days_offset)).strftime("%Y-%m-%dT%H:%M:%SZ")


MANAGER = {
    "id": "mgr-001",
    "email": "jordan.hayes@company.com",
    "firstName": "Jordan",
    "lastName": "Hayes",
    "teams": [{"id": "team-west", "name": "West Region", "primary": True}],
}

AE_TEAM = [
    {
        "id": "ae-001",
        "email": "adam.delcarlo@company.com",
        "firstName": "Adam",
        "lastName": "Del Carlo",
        "teams": [{"id": "team-west", "name": "West Region", "primary": True}],
    },
    {
        "id": "ae-002",
        "email": "priya.sharma@company.com",
        "firstName": "Priya",
        "lastName": "Sharma",
        "teams": [{"id": "team-west", "name": "West Region", "primary": True}],
    },
    {
        "id": "ae-003",
        "email": "marcus.johnson@company.com",
        "firstName": "Marcus",
        "lastName": "Johnson",
        "teams": [{"id": "team-west", "name": "West Region", "primary": True}],
    },
]

PIPELINE_STAGES = {
    "appointmentscheduled": {"label": "Appointment Scheduled", "display_order": 0, "probability": "20"},
    "qualifiedtobuy":       {"label": "Qualified to Buy",        "display_order": 1, "probability": "40"},
    "presentationscheduled":{"label": "Presentation Scheduled",  "display_order": 2, "probability": "60"},
    "decisionmakerboughtin":{"label": "Decision Maker Bought-In","display_order": 3, "probability": "80"},
    "contractsent":         {"label": "Contract Sent",           "display_order": 4, "probability": "90"},
}

# ---------- Adam Del Carlo ----------

ADAM_OPEN_DEALS = [
    {
        "id": "deal-001", "name": "Meridian Health Systems — Enterprise Platform",
        "stage": "decisionmakerboughtin", "amount": "185000", "close_date": _date(18),
        "pipeline": "default", "created": _date(-45), "next_step": "Legal review of MSA",
        "description": "Full platform deployment across 12 clinics. VP Ops is champion.",
        "stage_probability": "80", "last_modified": _date(-1),
    },
    {
        "id": "deal-002", "name": "Apex Manufacturing — Pilot Program",
        "stage": "presentationscheduled", "amount": "72000", "close_date": _date(30),
        "pipeline": "default", "created": _date(-21), "next_step": "Demo with plant managers Thursday",
        "description": "Pilot for 2 plants, expand to 8 if successful. Competing with LegacyCorp.",
        "stage_probability": "60", "last_modified": _date(-2),
    },
    {
        "id": "deal-005", "name": "NovaTech Solutions — API Integration",
        "stage": "contractsent", "amount": "96000", "close_date": _date(7),
        "pipeline": "default", "created": _date(-60), "next_step": "Awaiting signed contract",
        "description": "API integration package. Contract with legal.",
        "stage_probability": "90", "last_modified": _date(-1),
    },
]

ADAM_NEW_DEALS = [
    {
        "id": "deal-004", "name": "Brightline Education — Classroom Tools",
        "stage": "appointmentscheduled", "amount": "38000", "close_date": _date(60),
        "pipeline": "default", "created": _date(-5), "next_step": "Discovery call Wednesday",
        "description": "K-12 district, 450 teachers.", "stage_probability": "20", "last_modified": _date(-1),
    },
]

ADAM_CONTACTS = {
    "deal-001": [
        {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "title": "VP of Operations", "company": "Meridian Health"},
        {"name": "David Chen",      "email": "david.chen@meridianhealth.com",      "title": "IT Director",      "company": "Meridian Health"},
    ],
    "deal-002": [
        {"name": "Marcus Webb",  "email": "marcus.webb@apexmfg.com",  "title": "Dir. Plant Ops",   "company": "Apex Manufacturing"},
        {"name": "Sarah Patel",  "email": "sarah.patel@apexmfg.com",  "title": "Procurement Mgr",  "company": "Apex Manufacturing"},
    ],
    "deal-005": [
        {"name": "Kevin Okafor", "email": "kevin.okafor@novatech.io", "title": "Head of Partnerships", "company": "NovaTech"},
        {"name": "Amy Liu",      "email": "amy.liu@novatech.io",      "title": "General Counsel",      "company": "NovaTech"},
    ],
    "deal-004": [
        {"name": "Linda Vasquez", "email": "linda.vasquez@brightlineedu.org", "title": "Dir. of Technology", "company": "Brightline Education"},
    ],
}

ADAM_NOTES = {
    "deal-001": [
        {"body": "Rachel confirmed board approved budget. Legal reviewing MSA — redlines expected EOW. Data residency concern raised.", "created": _date(-2)},
    ],
    "deal-002": [
        {"body": "Marcus flagged LegacyCorp gave lower quote. Need to emphasize integration advantage in demo.", "created": _date(-3)},
    ],
    "deal-005": [
        {"body": "Contract sent to Amy. Kevin pushing for signature by EOW.", "created": _date(-4)},
    ],
    "deal-004": [],
}

ADAM_GONG_CALLS = {
    "deal-001": [
        {"id": "call-001", "title": "Meridian — MSA Negotiation", "started": _date(-5), "duration_seconds": 2700,
         "direction": "OUTBOUND", "parties": [{"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"}, {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "affiliation": "External"}], "url": "https://app.gong.io/call/call-001"},
    ],
    "deal-002": [
        {"id": "call-002", "title": "Apex — Demo Prep", "started": _date(-4), "duration_seconds": 1800,
         "direction": "OUTBOUND", "parties": [{"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"}, {"name": "Marcus Webb", "email": "marcus.webb@apexmfg.com", "affiliation": "External"}], "url": "https://app.gong.io/call/call-002"},
    ],
    "deal-005": [],
    "deal-004": [],
}

ADAM_GMAIL_THREADS = {
    "deal-001": [
        {"id": "t-a01", "subject": "Re: MSA — Data Residency Addendum", "from": "rachel.morrison@meridianhealth.com", "to": "adam.delcarlo@company.com", "date": _date(-2).replace("T", " ").replace("Z", ""), "message_count": 4, "snippet": "Legal added two redlines around section 7 and the data processing addendum."},
    ],
    "deal-002": [
        {"id": "t-a02", "subject": "Thursday Demo Attendees", "from": "sarah.patel@apexmfg.com", "to": "adam.delcarlo@company.com", "date": _date(-3).replace("T", " ").replace("Z", ""), "message_count": 2, "snippet": "Marcus and three plant managers will join. Please send a calendar invite."},
    ],
    "deal-005": [
        {"id": "t-a03", "subject": "Contract — Signature Timeline", "from": "kevin.okafor@novatech.io", "to": "adam.delcarlo@company.com", "date": _date(-1).replace("T", " ").replace("Z", ""), "message_count": 3, "snippet": "Amy targets EOW for signature. CFO sign-off expected tomorrow."},
    ],
    "deal-004": [],
}

ADAM_GLEAN = {
    "deal-001": [
        {"title": "Meridian Health — Account Plan Q1", "url": "https://docs.google.com/document/d/meridian-plan", "snippet": "Expansion path from 12 to 34 clinics. Data residency constraint documented.", "source": "Google Drive", "author": "Adam Del Carlo", "updated": _date(-10)},
    ],
    "deal-002": [
        {"title": "Apex — Competitive Analysis vs LegacyCorp", "url": "https://docs.google.com/document/d/apex-compete", "snippet": "Key differentiators: ERP integration, 40% faster deployment, dedicated CSM.", "source": "Google Drive", "author": "Product Marketing", "updated": _date(-15)},
    ],
    "deal-005": [],
    "deal-004": [],
}

# ---------- Priya Sharma ----------

PRIYA_OPEN_DEALS = [
    {
        "id": "deal-101", "name": "CloudCore Inc — Security Suite",
        "stage": "qualifiedtobuy", "amount": "128000", "close_date": _date(35),
        "pipeline": "default", "created": _date(-20), "next_step": "Technical deep-dive with CISO",
        "description": "Full security suite for 500-seat SaaS company. Budget confirmed Q2.",
        "stage_probability": "40", "last_modified": _date(-3),
    },
    {
        "id": "deal-102", "name": "Delta Retail Group — Loyalty Platform",
        "stage": "presentationscheduled", "amount": "95000", "close_date": _date(25),
        "pipeline": "default", "created": _date(-30), "next_step": "Present loyalty ROI case study",
        "description": "Loyalty platform for 200-store chain. CTO and CMO both engaged.",
        "stage_probability": "60", "last_modified": _date(-1),
    },
    {
        "id": "deal-103", "name": "Sunrise Pharma — Compliance Module",
        "stage": "appointmentscheduled", "amount": "45000", "close_date": _date(50),
        "pipeline": "default", "created": _date(-8), "next_step": "Discovery call booked",
        "description": "FDA compliance module for clinical trials team.",
        "stage_probability": "20", "last_modified": _date(-2),
    },
]

PRIYA_NEW_DEALS = [
    {
        "id": "deal-103", "name": "Sunrise Pharma — Compliance Module",
        "stage": "appointmentscheduled", "amount": "45000", "close_date": _date(50),
        "pipeline": "default", "created": _date(-8), "next_step": "Discovery call booked",
        "description": "FDA compliance module.", "stage_probability": "20", "last_modified": _date(-2),
    },
]

PRIYA_CONTACTS = {
    "deal-101": [
        {"name": "Anita Rhodes",   "email": "anita.rhodes@cloudcore.io",    "title": "CISO",              "company": "CloudCore Inc"},
        {"name": "Tyler Grant",    "email": "tyler.grant@cloudcore.io",     "title": "VP Engineering",    "company": "CloudCore Inc"},
    ],
    "deal-102": [
        {"name": "Sandra Kim",     "email": "sandra.kim@deltaretail.com",   "title": "CTO",               "company": "Delta Retail Group"},
        {"name": "Brad Nguyen",    "email": "brad.nguyen@deltaretail.com",  "title": "CMO",               "company": "Delta Retail Group"},
    ],
    "deal-103": [
        {"name": "Dr. Fiona Walsh","email": "f.walsh@sunrisepharma.com",    "title": "Head of Compliance", "company": "Sunrise Pharma"},
    ],
}

PRIYA_NOTES = {
    "deal-101": [
        {"body": "Anita confirmed they have $130K approved for security tooling. Tyler wants a POC before board sign-off.", "created": _date(-4)},
    ],
    "deal-102": [
        {"body": "Sandra said previous vendor failed to deliver real-time analytics. That's our wedge. Brad pushing for Q1 launch.", "created": _date(-2)},
    ],
    "deal-103": [],
}

PRIYA_GONG_CALLS = {
    "deal-101": [
        {"id": "call-p01", "title": "CloudCore — CISO Discovery", "started": _date(-6), "duration_seconds": 3000,
         "direction": "OUTBOUND", "parties": [{"name": "Priya Sharma", "email": "priya.sharma@company.com", "affiliation": "Internal"}, {"name": "Anita Rhodes", "email": "anita.rhodes@cloudcore.io", "affiliation": "External"}], "url": "https://app.gong.io/call/call-p01"},
    ],
    "deal-102": [],
    "deal-103": [],
}

PRIYA_GMAIL_THREADS = {
    "deal-101": [
        {"id": "t-p01", "subject": "Re: Security Suite POC Scope", "from": "tyler.grant@cloudcore.io", "to": "priya.sharma@company.com", "date": _date(-3).replace("T", " ").replace("Z", ""), "message_count": 5, "snippet": "POC should cover identity management and SIEM integration. Can we target a 2-week timeline?"},
    ],
    "deal-102": [
        {"id": "t-p02", "subject": "Loyalty Platform — Reference Customer Request", "from": "brad.nguyen@deltaretail.com", "to": "priya.sharma@company.com", "date": _date(-1).replace("T", " ").replace("Z", ""), "message_count": 2, "snippet": "Can you connect us with a retail customer already using the platform? Sandra wants to hear a peer reference."},
    ],
    "deal-103": [],
}

PRIYA_GLEAN = {
    "deal-101": [
        {"title": "CloudCore — Security Requirements Worksheet", "url": "https://confluence.company.com/cloudcore-sec", "snippet": "Identity management, SIEM integration, and SOC 2 audit trail are must-haves.", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-7)},
    ],
    "deal-102": [],
    "deal-103": [],
}

# ---------- Marcus Johnson ----------

MARCUS_OPEN_DEALS = [
    {
        "id": "deal-201", "name": "Pinnacle Insurance — Claims Automation",
        "stage": "contractsent", "amount": "210000", "close_date": _date(5),
        "pipeline": "default", "created": _date(-90), "next_step": "Awaiting CEO signature",
        "description": "Claims automation platform for 1,200 adjusters. Legal cleared.",
        "stage_probability": "90", "last_modified": _date(-1),
    },
    {
        "id": "deal-202", "name": "UrbanFlow Logistics — Route Optimization",
        "stage": "qualifiedtobuy", "amount": "66000", "close_date": _date(40),
        "pipeline": "default", "created": _date(-25), "next_step": "Get buy-in from COO",
        "description": "Route optimization for 150-vehicle fleet. COO engagement needed.",
        "stage_probability": "40", "last_modified": _date(-5),
    },
    {
        "id": "deal-203", "name": "Greenfield Media — Content Platform",
        "stage": "appointmentscheduled", "amount": "32000", "close_date": _date(65),
        "pipeline": "default", "created": _date(-3), "next_step": "Intro call Friday",
        "description": "Content management for digital media team. Inbound from webinar.",
        "stage_probability": "20", "last_modified": _date(0),
    },
]

MARCUS_NEW_DEALS = [
    {
        "id": "deal-203", "name": "Greenfield Media — Content Platform",
        "stage": "appointmentscheduled", "amount": "32000", "close_date": _date(65),
        "pipeline": "default", "created": _date(-3), "next_step": "Intro call Friday",
        "description": "Content management platform.", "stage_probability": "20", "last_modified": _date(0),
    },
]

MARCUS_CONTACTS = {
    "deal-201": [
        {"name": "Patricia Lane",  "email": "p.lane@pinnacleins.com",   "title": "CEO",            "company": "Pinnacle Insurance"},
        {"name": "Omar Farooq",    "email": "o.farooq@pinnacleins.com", "title": "VP Claims",      "company": "Pinnacle Insurance"},
    ],
    "deal-202": [
        {"name": "Jose Reyes",     "email": "jose.reyes@urbanflow.com", "title": "COO",            "company": "UrbanFlow Logistics"},
        {"name": "Tara Singh",     "email": "tara.singh@urbanflow.com", "title": "Fleet Director", "company": "UrbanFlow Logistics"},
    ],
    "deal-203": [
        {"name": "Chris Ford",     "email": "c.ford@greenfieldmedia.com","title": "Head of Content","company": "Greenfield Media"},
    ],
}

MARCUS_NOTES = {
    "deal-201": [
        {"body": "Patricia's EA confirmed she's signing Thursday. Omar wants onboarding call scheduled for Week 1 post-signature.", "created": _date(-1)},
    ],
    "deal-202": [],
    "deal-203": [],
}

MARCUS_GONG_CALLS = {
    "deal-201": [
        {"id": "call-m01", "title": "Pinnacle — Pre-Close Executive Call", "started": _date(-2), "duration_seconds": 1200,
         "direction": "OUTBOUND", "parties": [{"name": "Marcus Johnson", "email": "marcus.johnson@company.com", "affiliation": "Internal"}, {"name": "Patricia Lane", "email": "p.lane@pinnacleins.com", "affiliation": "External"}], "url": "https://app.gong.io/call/call-m01"},
    ],
    "deal-202": [],
    "deal-203": [],
}

MARCUS_GMAIL_THREADS = {
    "deal-201": [
        {"id": "t-m01", "subject": "Signature Process — Thursday Plan", "from": "p.lane@pinnacleins.com", "to": "marcus.johnson@company.com", "date": _date(-1).replace("T", " ").replace("Z", ""), "message_count": 2, "snippet": "My EA will coordinate the DocuSign envelope. Please resend to legal@pinnacleins.com as well."},
    ],
    "deal-202": [],
    "deal-203": [],
}

MARCUS_GLEAN = {
    "deal-201": [
        {"title": "Pinnacle Insurance — Implementation Plan", "url": "https://confluence.company.com/pinnacle-impl", "snippet": "Phase 1 rollout: 300 adjusters in Southeast region. Go-live target Day 30.", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-14)},
    ],
    "deal-202": [
        {"title": "UrbanFlow — Discovery Call Notes", "url": "https://docs.google.com/document/d/urbanflow-disco", "snippet": "COO is the blocker — Jose needs to secure budget transfer from the IT cost center.", "source": "Google Drive", "author": "Marcus Johnson", "updated": _date(-20)},
    ],
    "deal-203": [],
}

# ---------- Shared calendar (manager's view) ----------

ALL_MEETINGS = [
    {
        "id": "evt-m01", "summary": "Meridian Health — MSA Review",
        "start": _date(-5), "end": _date(-5),
        "attendees": [
            {"email": "adam.delcarlo@company.com",     "name": "Adam Del Carlo",  "response": "accepted"},
            {"email": "rachel.morrison@meridianhealth.com", "name": "Rachel Morrison","response": "accepted"},
            {"email": "jordan.hayes@company.com",      "name": "Jordan Hayes",    "response": "accepted"},
        ],
        "organizer": "adam.delcarlo@company.com", "location": "Zoom",
        "description": "Review MSA terms", "status": "confirmed",
    },
    {
        "id": "evt-m02", "summary": "1:1 — Adam Del Carlo",
        "start": _date(-4), "end": _date(-4),
        "attendees": [
            {"email": "jordan.hayes@company.com",  "name": "Jordan Hayes",  "response": "accepted"},
            {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo","response": "accepted"},
        ],
        "organizer": "jordan.hayes@company.com", "location": "Zoom",
        "description": "Weekly 1:1", "status": "confirmed",
    },
    {
        "id": "evt-m03", "summary": "CloudCore — CISO Discovery",
        "start": _date(-6), "end": _date(-6),
        "attendees": [
            {"email": "priya.sharma@company.com",  "name": "Priya Sharma", "response": "accepted"},
            {"email": "anita.rhodes@cloudcore.io", "name": "Anita Rhodes", "response": "accepted"},
        ],
        "organizer": "priya.sharma@company.com", "location": "Google Meet",
        "description": "Discovery call", "status": "confirmed",
    },
    {
        "id": "evt-m04", "summary": "1:1 — Priya Sharma",
        "start": _date(-3), "end": _date(-3),
        "attendees": [
            {"email": "jordan.hayes@company.com", "name": "Jordan Hayes", "response": "accepted"},
            {"email": "priya.sharma@company.com", "name": "Priya Sharma", "response": "accepted"},
        ],
        "organizer": "jordan.hayes@company.com", "location": "Zoom",
        "description": "Weekly 1:1", "status": "confirmed",
    },
    {
        "id": "evt-m05", "summary": "Pinnacle Insurance — Pre-Close Call",
        "start": _date(-2), "end": _date(-2),
        "attendees": [
            {"email": "marcus.johnson@company.com", "name": "Marcus Johnson",  "response": "accepted"},
            {"email": "p.lane@pinnacleins.com",     "name": "Patricia Lane",   "response": "accepted"},
        ],
        "organizer": "marcus.johnson@company.com", "location": "Phone",
        "description": "Pre-close executive call", "status": "confirmed",
    },
    {
        "id": "evt-m06", "summary": "1:1 — Marcus Johnson",
        "start": _date(-1), "end": _date(-1),
        "attendees": [
            {"email": "jordan.hayes@company.com",  "name": "Jordan Hayes",   "response": "accepted"},
            {"email": "marcus.johnson@company.com","name": "Marcus Johnson", "response": "accepted"},
        ],
        "organizer": "jordan.hayes@company.com", "location": "Zoom",
        "description": "Weekly 1:1", "status": "confirmed",
    },
    {
        "id": "evt-m07", "summary": "West Region Team Sync",
        "start": _date(-2), "end": _date(-2),
        "attendees": [
            {"email": "jordan.hayes@company.com",  "name": "Jordan Hayes",   "response": "accepted"},
            {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
            {"email": "priya.sharma@company.com",  "name": "Priya Sharma",   "response": "accepted"},
            {"email": "marcus.johnson@company.com","name": "Marcus Johnson", "response": "accepted"},
        ],
        "organizer": "jordan.hayes@company.com", "location": "Zoom",
        "description": "West region weekly sync", "status": "confirmed",
    },
]
