"""Demo mode for the Email Response Agent — runs against mock data without credentials.

Usage:
    python run_email_demo.py           # Draft replies for all mock emails
    python run_email_demo.py --index 0 # Draft reply for the first mock email only
"""

import argparse
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("email_agent.demo")

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def main() -> None:
    parser = argparse.ArgumentParser(description="Email Response Agent — Demo Mode")
    parser.add_argument(
        "--index",
        type=int,
        default=None,
        metavar="N",
        help="Zero-based index of the mock email to process (default: all)",
    )
    parser.add_argument(
        "--rep-name",
        default=os.environ.get("REP_NAME", "Adam Del Carlo"),
        help="Sales rep display name",
    )
    parser.add_argument(
        "--rep-email",
        default=os.environ.get("REP_EMAIL", "adam.delcarlo@company.com"),
        help="Sales rep email address",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Print drafts to stdout only, do not save to output/",
    )
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "Error: ANTHROPIC_API_KEY environment variable is not set.\n"
            "Set it in your .env file or export it before running."
        )

    from email_agent import EmailResponseAgent

    agent = EmailResponseAgent(
        rep_name=args.rep_name,
        rep_email=args.rep_email,
        use_mock=True,
    )

    emails = agent.get_unread_emails()
    if args.index is not None:
        if args.index >= len(emails):
            sys.exit(f"Error: index {args.index} out of range (only {len(emails)} mock emails)")
        emails = [emails[args.index]]

    print(f"\nEmail Response Agent — Demo Mode")
    print(f"Rep: {args.rep_name} <{args.rep_email}>")
    print(f"Processing {len(emails)} mock email(s)...\n")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for i, email in enumerate(emails, 1):
        subject = email.get("subject", "(no subject)")
        sender = email.get("from", "")
        thread_id = email.get("thread_id", "")

        print(f"[{i}/{len(emails)}] Processing email:")
        print(f"  Subject : {subject}")
        print(f"  From    : {sender}")
        print(f"  Thread  : {thread_id}")
        print()

        try:
            result = agent.draft_reply(email)

            header = (
                f"DRAFT REPLY — {subject}\n"
                f"Generated: {result['generated_at']}\n"
                f"Agent turns: {result['iterations']}\n"
                f"To: {result['to']}\n"
                f"Subject: {result['subject']}\n"
                f"{'=' * 70}\n\n"
            )
            output = header + result["draft"]

            print("=" * 70)
            print(f"DRAFT ({result['iterations']} agent turns)")
            print("-" * 70)
            print(result["draft"])
            print("=" * 70)
            print()

            if not args.no_save:
                safe_subject = "".join(
                    c if c.isalnum() or c in " -_" else "_"
                    for c in subject
                )[:60].strip()
                filename = f"draft_{i:02d}_{safe_subject}.md"
                filepath = os.path.join(OUTPUT_DIR, filename)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(output)
                print(f"  Saved to: {filepath}\n")

        except Exception as exc:
            logger.error("Failed on email %d (%s): %s", i, subject, exc)
            print(f"  Error: {exc}\n")

    print("Demo complete.")


if __name__ == "__main__":
    main()
