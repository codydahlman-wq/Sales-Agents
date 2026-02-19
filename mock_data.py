"""Mock data for demo mode — realistic sample data for Adam Del Carlo's pipeline."""

from datetime import datetime, timedelta

NOW = datetime.utcnow()
WEEK_AGO = NOW - timedelta(days=7)


def _date(days_offset: int) -> str:
    return (NOW + timedelta(days=days_offset)).strftime("%Y-%m-%dT%H:%M:%SZ")


PIPELINE_STAGES = {
    "appointmentscheduled": {"label": "Appointment Scheduled", "display_order": 0, "probability": "20"},
    "qualifiedtobuy": {"label": "Qualified to Buy", "display_order": 1, "probability": "40"},
    "presentationscheduled": {"label": "Presentation Scheduled", "display_order": 2, "probability": "60"},
    "decisionmakerboughtin": {"label": "Decision Maker Bought-In", "display_order": 3, "probability": "80"},
    "contractsent": {"label": "Contract Sent", "display_order": 4, "probability": "90"},
}

OPEN_DEALS = [
    {
        "id": "deal-001",
        "name": "Meridian Health Systems — Enterprise Platform",
        "stage": "decisionmakerboughtin",
        "amount": "185000",
        "close_date": _date(18),
        "pipeline": "default",
        "created": _date(-45),
        "next_step": "Legal review of MSA",
        "description": "Full platform deployment across 12 regional clinics. VP of Ops is champion.",
        "stage_probability": "80",
        "last_modified": _date(-1),
    },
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
    },
    {
        "id": "deal-003",
        "name": "TerraFin Capital — Analytics Suite",
        "stage": "qualifiedtobuy",
        "amount": "54000",
        "close_date": _date(45),
        "pipeline": "default",
        "created": _date(-14),
        "next_step": "Schedule technical deep-dive with CTO",
        "description": "Analytics suite for their portfolio reporting. Budget confirmed, timeline Q2.",
        "stage_probability": "40",
        "last_modified": _date(-3),
    },
    {
        "id": "deal-004",
        "name": "Brightline Education — Classroom Tools",
        "stage": "appointmentscheduled",
        "amount": "38000",
        "close_date": _date(60),
        "pipeline": "default",
        "created": _date(-5),
        "next_step": "Discovery call scheduled for Wednesday",
        "description": "K-12 district looking for classroom collaboration tools. 450 teachers.",
        "stage_probability": "20",
        "last_modified": _date(-1),
    },
    {
        "id": "deal-005",
        "name": "NovaTech Solutions — API Integration",
        "stage": "contractsent",
        "amount": "96000",
        "close_date": _date(7),
        "pipeline": "default",
        "created": _date(-60),
        "next_step": "Awaiting signed contract",
        "description": "API integration package for their developer platform. Contract with legal.",
        "stage_probability": "90",
        "last_modified": _date(-1),
    },
]

NEW_DEALS = [
    {
        "id": "deal-004",
        "name": "Brightline Education — Classroom Tools",
        "stage": "appointmentscheduled",
        "amount": "38000",
        "close_date": _date(60),
        "pipeline": "default",
        "created": _date(-5),
        "next_step": "Discovery call scheduled for Wednesday",
        "description": "K-12 district looking for classroom collaboration tools. 450 teachers.",
        "stage_probability": "20",
        "last_modified": _date(-1),
    },
    {
        "id": "deal-006",
        "name": "Redwood Logistics — Fleet Tracking",
        "stage": "appointmentscheduled",
        "amount": "29000",
        "close_date": _date(75),
        "pipeline": "default",
        "created": _date(-2),
        "next_step": "Intro call booked for Friday",
        "description": "Fleet tracking solution for 200 vehicles. Inbound from webinar.",
        "stage_probability": "20",
        "last_modified": _date(0),
    },
]

DEAL_CONTACTS = {
    "deal-001": [
        {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "title": "VP of Operations", "company": "Meridian Health Systems"},
        {"name": "David Chen", "email": "david.chen@meridianhealth.com", "title": "IT Director", "company": "Meridian Health Systems"},
    ],
    "deal-002": [
        {"name": "Marcus Webb", "email": "marcus.webb@apexmfg.com", "title": "Director of Plant Operations", "company": "Apex Manufacturing"},
        {"name": "Sarah Patel", "email": "sarah.patel@apexmfg.com", "title": "Procurement Manager", "company": "Apex Manufacturing"},
    ],
    "deal-003": [
        {"name": "James Thornton", "email": "james.thornton@terrafincap.com", "title": "CTO", "company": "TerraFin Capital"},
    ],
    "deal-004": [
        {"name": "Linda Vasquez", "email": "linda.vasquez@brightlineedu.org", "title": "Director of Technology", "company": "Brightline Education"},
    ],
    "deal-005": [
        {"name": "Kevin Okafor", "email": "kevin.okafor@novatech.io", "title": "Head of Partnerships", "company": "NovaTech Solutions"},
        {"name": "Amy Liu", "email": "amy.liu@novatech.io", "title": "General Counsel", "company": "NovaTech Solutions"},
    ],
    "deal-006": [
        {"name": "Tom Briggs", "email": "tom.briggs@redwoodlogistics.com", "title": "Fleet Manager", "company": "Redwood Logistics"},
    ],
}

DEAL_NOTES = {
    "deal-001": [
        {"body": "Rachel confirmed board approved the budget. Legal is reviewing our MSA — she expects redlines back by EOW. She flagged data residency requirements for patient data.", "created": _date(-2)},
        {"body": "Call with David Chen (IT). He's aligned on the technical architecture. Wants a migration plan before signing. Offered to connect us with their compliance officer.", "created": _date(-5)},
    ],
    "deal-002": [
        {"body": "Marcus mentioned LegacyCorp gave them a lower quote. Need to emphasize our integration advantage and ROI timeline in the demo.", "created": _date(-3)},
    ],
    "deal-003": [],
    "deal-004": [],
    "deal-005": [
        {"body": "Contract sent to Amy Liu on Monday. Kevin said he's pushing for signature by end of week. No legal concerns flagged so far.", "created": _date(-4)},
    ],
}

MEETINGS_PAST_WEEK = [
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
        "description": "Review MSA terms and discuss migration timeline",
        "status": "confirmed",
    },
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
        "description": "Align on demo scope and attendees for Thursday presentation",
        "status": "confirmed",
    },
    {
        "id": "evt-003",
        "summary": "NovaTech — Contract Follow-up",
        "start": _date(-3),
        "end": _date(-3),
        "attendees": [
            {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
            {"email": "kevin.okafor@novatech.io", "name": "Kevin Okafor", "response": "accepted"},
        ],
        "organizer": "kevin.okafor@novatech.io",
        "location": "Phone",
        "description": "Quick check-in on contract status",
        "status": "confirmed",
    },
    {
        "id": "evt-004",
        "summary": "Weekly Team Standup",
        "start": _date(-2),
        "end": _date(-2),
        "attendees": [
            {"email": "adam.delcarlo@company.com", "name": "Adam Del Carlo", "response": "accepted"},
            {"email": "manager@company.com", "name": "Sales Manager", "response": "accepted"},
        ],
        "organizer": "manager@company.com",
        "location": "Zoom",
        "description": "Weekly sales team standup",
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
        "description": "Intro call with compliance team re: data residency",
        "status": "confirmed",
    },
]

GONG_CALLS = {
    "deal-001": [
        {"id": "call-001", "title": "Meridian Health — MSA Negotiation", "started": _date(-5), "duration_seconds": 2700, "direction": "OUTBOUND", "parties": [{"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"}, {"name": "Rachel Morrison", "email": "rachel.morrison@meridianhealth.com", "affiliation": "External"}], "url": "https://app.gong.io/call/call-001"},
    ],
    "deal-002": [
        {"id": "call-002", "title": "Apex Mfg — Demo Prep", "started": _date(-4), "duration_seconds": 1800, "direction": "OUTBOUND", "parties": [{"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"}, {"name": "Marcus Webb", "email": "marcus.webb@apexmfg.com", "affiliation": "External"}], "url": "https://app.gong.io/call/call-002"},
    ],
    "deal-003": [],
    "deal-004": [],
    "deal-005": [
        {"id": "call-003", "title": "NovaTech — Contract Check-in", "started": _date(-3), "duration_seconds": 900, "direction": "INBOUND", "parties": [{"name": "Adam Del Carlo", "email": "adam.delcarlo@company.com", "affiliation": "Internal"}, {"name": "Kevin Okafor", "email": "kevin.okafor@novatech.io", "affiliation": "External"}], "url": "https://app.gong.io/call/call-003"},
    ],
    "deal-006": [],
}

GMAIL_THREADS = {
    "deal-001": [
        {"id": "thread-001", "subject": "Re: MSA — Data Residency Addendum", "from": "rachel.morrison@meridianhealth.com", "to": "adam.delcarlo@company.com", "date": _date(-2).replace("T", " ").replace("Z", ""), "message_count": 4, "snippet": "Our legal team added two redlines around section 7 and the data processing addendum. Can you review by Thursday?"},
    ],
    "deal-002": [
        {"id": "thread-002", "subject": "Thursday Demo Attendees Confirmed", "from": "sarah.patel@apexmfg.com", "to": "adam.delcarlo@company.com", "date": _date(-3).replace("T", " ").replace("Z", ""), "message_count": 2, "snippet": "Marcus and the three plant managers will all be on the call. Please send a calendar invite to sarah.patel@apexmfg.com."},
    ],
    "deal-003": [],
    "deal-004": [],
    "deal-005": [
        {"id": "thread-003", "subject": "Contract — Expected Signature Date", "from": "kevin.okafor@novatech.io", "to": "adam.delcarlo@company.com", "date": _date(-1).replace("T", " ").replace("Z", ""), "message_count": 3, "snippet": "Amy is targeting EOW for signature. No issues found — just awaiting final sign-off from the CFO."},
    ],
    "deal-006": [],
}

GLEAN_RESULTS = {
    "deal-001": [
        {"title": "Meridian Health — Account Plan Q1", "url": "https://docs.google.com/document/d/meridian-plan", "snippet": "Strategic account plan outlining expansion path from 12 clinics to full network of 34 locations...", "source": "Google Drive", "author": "Adam Del Carlo", "updated": _date(-10)},
        {"title": "Meridian Health — Data Residency Requirements", "url": "https://confluence.company.com/meridian-compliance", "snippet": "Patient data must remain in US-East region per HIPAA requirements. Our platform supports region-pinning...", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-8)},
    ],
    "deal-002": [
        {"title": "Apex Manufacturing — Competitive Analysis vs LegacyCorp", "url": "https://docs.google.com/document/d/apex-compete", "snippet": "Key differentiators: real-time integration with ERP systems, 40% faster deployment, dedicated CSM...", "source": "Google Drive", "author": "Product Marketing", "updated": _date(-15)},
    ],
    "deal-003": [
        {"title": "TerraFin Capital — Discovery Call Notes", "url": "https://docs.google.com/document/d/terrafin-disco", "snippet": "CTO wants to consolidate 3 reporting tools into one. Current spend ~$80K/year across tools...", "source": "Google Drive", "author": "Adam Del Carlo", "updated": _date(-12)},
    ],
    "deal-004": [],
    "deal-005": [
        {"title": "NovaTech API Integration — Technical Spec", "url": "https://confluence.company.com/novatech-spec", "snippet": "REST API integration covering 12 endpoints. Estimated 6-week implementation with dedicated SE support...", "source": "Confluence", "author": "Solutions Engineering", "updated": _date(-20)},
    ],
    "deal-006": [],
}
