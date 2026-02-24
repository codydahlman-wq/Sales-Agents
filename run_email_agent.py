"""Production entry point for the Email Response Agent.

Usage:
    python run_email_agent.py                  # Draft replies to all unread emails
    python run_email_agent.py --list           # List unread emails without drafting
    python run_email_agent.py --thread THREAD  # Draft reply for a specific thread ID
    python run_email_agent.py --save-drafts    # Save drafted replies to Gmail Drafts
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
logger = logging.getLogger("email_agent.runner")


def main() -> None:
    parser = argparse.ArgumentParser(description="Email Response Agent")
    parser.add_argument("--list", action="store_true", help="List unread emails and exit")
    parser.add_argument("--thread", metavar="THREAD_ID", help="Draft reply for a specific thread ID")
    parser.add_argument("--save-drafts", action="store_true", help="Save drafted replies to Gmail Drafts")
    parser.add_argument("--rep-name", default=os.environ.get("REP_NAME", ""), help="Sales rep display name")
    parser.add_argument("--rep-email", default=os.environ.get("REP_EMAIL", ""), help="Sales rep email address")
    parser.add_argument(
        "--slack-channel",
        default=os.environ.get("SLACK_DEALS_CHANNEL_ID", ""),
        help="Default Slack deals channel ID",
    )
    args = parser.parse_args()

    if not args.rep_name or not args.rep_email:
        sys.exit("Error: --rep-name and --rep-email are required (or set REP_NAME/REP_EMAIL env vars)")

    from email_agent import EmailResponseAgent

    agent = EmailResponseAgent(
        rep_name=args.rep_name,
        rep_email=args.rep_email,
        slack_deals_channel_id=args.slack_channel,
        use_mock=False,
    )

    # Fetch emails
    if args.thread:
        emails = [agent.gmail.get_email(args.thread)]
    else:
        emails = agent.get_unread_emails()

    if not emails:
        print("No unread emails found.")
        return

    if args.list:
        print(f"\nUnread emails ({len(emails)}):\n")
        for i, email in enumerate(emails, 1):
            print(f"  {i}. [{email.get('thread_id', '')}] {email.get('subject', '(no subject)')}")
            print(f"     From: {email.get('from', '')}")
            print(f"     Date: {email.get('date', '')}")
            print()
        return

    print(f"\nDrafting replies for {len(emails)} email(s)...\n")
    results = []

    for i, email in enumerate(emails, 1):
        print(f"[{i}/{len(emails)}] Processing: {email.get('subject', '(no subject)')}")
        print(f"         From: {email.get('from', '')}\n")

        try:
            result = agent.draft_reply(email)
            results.append(result)

            print("=" * 70)
            print(f"DRAFT REPLY  ({result['iterations']} agent turns)")
            print(f"To: {result['to']}")
            print(f"Subject: {result['subject']}")
            print("-" * 70)
            print(result["draft"])
            print("=" * 70)
            print()

            if args.save_drafts:
                save_result = agent.save_draft(result)
                if save_result.get("ok"):
                    print(f"  ✓ Draft saved: {save_result.get('draft_id')}\n")
                else:
                    print(f"  ✗ Draft save failed\n")

        except Exception as exc:
            logger.error("Failed to draft reply for thread %s: %s", email.get("thread_id"), exc)
            print(f"  ✗ Error drafting reply: {exc}\n")

    print(f"Done. Processed {len(results)}/{len(emails)} emails.")


if __name__ == "__main__":
    main()
