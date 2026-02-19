#!/usr/bin/env python3
"""Entry point for the Weekly AE Prep Agent.

Usage:
    python main.py --owner-id 12345 --channel C0123ABC
    python main.py --owner-id 12345 --email-recipient manager@company.com
    python main.py --owner-id 12345 --channel C0123ABC --email-recipient mgr@co.com
"""

import argparse
import logging
import os
import sys
import json

from dotenv import load_dotenv

from agent import WeeklyAEPrepAgent


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Weekly AE Prep Agent")
    parser.add_argument("--ae-name", default=os.getenv("AE_NAME", "Adam Del Carlo"))
    parser.add_argument("--owner-id", default=os.getenv("AE_HUBSPOT_OWNER_ID"))
    parser.add_argument("--channel", default=os.getenv("SLACK_CHANNEL_ID"),
                        help="Slack channel ID for canvas delivery")
    parser.add_argument("--email-recipient", default=os.getenv("EMAIL_RECIPIENT"),
                        help="Send the briefing as an HTML email to this address")
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    if not args.owner_id:
        sys.exit("Error: --owner-id or AE_HUBSPOT_OWNER_ID env var is required")
    if not args.channel and not args.email_recipient:
        sys.exit("Error: at least one of --channel or --email-recipient is required")

    agent = WeeklyAEPrepAgent(
        ae_name=args.ae_name,
        hubspot_owner_id=args.owner_id,
        slack_channel_id=args.channel,
        email_recipient=args.email_recipient,
    )
    result = agent.run()

    print("\n--- Weekly AE Prep Complete ---")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
