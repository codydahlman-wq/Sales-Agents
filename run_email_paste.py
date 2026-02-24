"""Paste-mode runner — no Gmail OAuth needed.

Paste (or pipe) an email into this script and get a drafted reply back.
Only ANTHROPIC_API_KEY is required. All other integrations are optional
and activated automatically when their credentials are present in .env.

Usage:
    # Interactive — paste email, then press Ctrl+D (Mac/Linux) or Ctrl+Z (Windows)
    python run_email_paste.py

    # Pipe from a file
    python run_email_paste.py < email.txt

    # Provide from/subject/body as flags
    python run_email_paste.py \\
        --from "Rachel Morrison <rachel@meridianhealth.com>" \\
        --subject "Re: MSA Data Residency" \\
        --body "Hi Adam, following up on our call..."

    # Save draft to Gmail after generating (requires Gmail OAuth)
    python run_email_paste.py --save-draft
"""

import argparse
import logging
import os
import re
import sys

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("email_agent.paste")


def parse_email_headers(text: str) -> tuple[str, str, str]:
    """Try to extract From/Subject from pasted email text; return (from, subject, body)."""
    lines = text.strip().splitlines()
    sender = ""
    subject = ""
    body_start = 0

    for i, line in enumerate(lines):
        low = line.lower()
        if low.startswith("from:"):
            sender = line[5:].strip()
        elif low.startswith("subject:"):
            subject = line[8:].strip()
        elif line.strip() == "" and (sender or subject):
            # Blank line after headers = body starts here
            body_start = i + 1
            break

    body = "\n".join(lines[body_start:]).strip() if body_start else text.strip()
    return sender, subject, body


def extract_email_address(header: str) -> str:
    """Pull bare email address from 'Name <email>' format."""
    match = re.search(r"<([^>]+)>", header)
    return match.group(1) if match else header.strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Paste an email and get a drafted reply. No Gmail OAuth needed.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--from", dest="sender", default="", help="Sender (e.g. 'Name <email@co.com>')")
    parser.add_argument("--subject", default="", help="Email subject line")
    parser.add_argument("--body", default="", help="Email body text")
    parser.add_argument("--rep-name", default=os.environ.get("REP_NAME", ""), help="Your name for signing the reply")
    parser.add_argument("--rep-email", default=os.environ.get("REP_EMAIL", ""), help="Your email address")
    parser.add_argument("--save-draft", action="store_true", help="Save reply to Gmail Drafts (requires Gmail OAuth)")
    parser.add_argument("--no-mock", action="store_true", help="Use live integrations instead of mock data (default for paste mode)")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "Error: ANTHROPIC_API_KEY is not set.\n"
            "Add it to a .env file or: export ANTHROPIC_API_KEY=sk-ant-..."
        )

    rep_name = args.rep_name or "Sales Rep"
    rep_email = args.rep_email or ""

    # Build email dict from flags or stdin
    if args.body:
        email = {
            "from": args.sender,
            "subject": args.subject,
            "body": args.body,
        }
    else:
        if sys.stdin.isatty():
            print("Paste the email below, then press Ctrl+D (Mac/Linux) or Ctrl+Z+Enter (Windows):\n")
        raw = sys.stdin.read()
        if not raw.strip():
            sys.exit("No email content provided.")

        parsed_from, parsed_subject, body = parse_email_headers(raw)
        email = {
            "from": args.sender or parsed_from,
            "subject": args.subject or parsed_subject,
            "body": body,
        }

    if not email["from"]:
        email["from"] = input("Sender email/name: ").strip()
    if not email["subject"]:
        email["subject"] = input("Subject: ").strip()

    print(f"\n{'='*60}")
    print(f"Email Response Agent — Paste Mode")
    print(f"Rep: {rep_name}")
    print(f"From: {email['from']}")
    print(f"Subject: {email['subject']}")
    print(f"{'='*60}\n")

    from email_agent import EmailResponseAgent

    agent = EmailResponseAgent(
        rep_name=rep_name,
        rep_email=rep_email,
        use_mock=False,  # Live mode — uses whatever env vars are set
    )

    # Show which services loaded
    configured = []
    for name, client in [
        ("HubSpot", agent.hubspot),
        ("Gong", agent.gong),
        ("Gmail", agent.gmail),
        ("Calendar", agent.calendar),
        ("Glean", agent.glean),
        ("Slack", agent.slack),
    ]:
        if client is not None:
            configured.append(name)
    print(f"Context sources active: {', '.join(configured) if configured else 'none (drafting from email text only)'}\n")

    print("Gathering context and drafting reply...\n")

    try:
        result = agent.draft_reply(email)
    except Exception as exc:
        sys.exit(f"Error: {exc}")

    print("=" * 60)
    print(f"DRAFT REPLY  ({result['iterations']} agent turns)")
    print(f"To: {result['to']}")
    print(f"Subject: {result['subject']}")
    print("-" * 60)
    print(result["draft"])
    print("=" * 60)

    if args.save_draft:
        if agent.gmail is None:
            print("\nNote: Gmail not configured — cannot save draft. Reply is shown above.")
        else:
            save_result = agent.save_draft(result)
            if save_result.get("ok"):
                print(f"\nDraft saved to Gmail: {save_result.get('draft_id')}")
            else:
                print("\nFailed to save draft to Gmail.")

    # Optionally write to output/
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(output_dir, exist_ok=True)
    safe_subj = "".join(c if c.isalnum() or c in " -_" else "_" for c in email["subject"])[:50].strip()
    out_path = os.path.join(output_dir, f"draft_{safe_subj}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# {result['subject']}\n\n")
        f.write(f"**To:** {result['to']}  \n")
        f.write(f"**Generated:** {result['generated_at']}  \n")
        f.write(f"**Agent turns:** {result['iterations']}  \n\n")
        f.write("---\n\n")
        f.write(result["draft"])
    print(f"\nSaved to: {out_path}")


if __name__ == "__main__":
    main()
