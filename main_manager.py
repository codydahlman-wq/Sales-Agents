#!/usr/bin/env python3
"""Entry point for the Regional Director 1:1 Prep Agent.

The agent auto-discovers your AE team from HubSpot's owner/team hierarchy
using your manager email, then creates one Slack canvas per AE.

Usage:
    python main_manager.py                              # uses defaults from .env
    python main_manager.py --manager-email mgr@co.com --channel C0123ABC
    python main_manager.py --ae-owner-ids 111 222 333  # override team discovery
"""

import argparse
import json
import logging
import os
import sys

from dotenv import load_dotenv

from manager_agent import RegionalDirectorPrepAgent


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Regional Director 1:1 Prep Agent")
    parser.add_argument(
        "--manager-email",
        default=os.getenv("MANAGER_EMAIL"),
        help="Manager's email address (used to discover AE team from HubSpot)",
    )
    parser.add_argument(
        "--channel",
        default=os.getenv("MANAGER_SLACK_CHANNEL_ID"),
        help="Slack channel ID where canvases will be posted",
    )
    parser.add_argument(
        "--ae-owner-ids",
        nargs="+",
        default=None,
        help="Override team discovery with explicit HubSpot AE owner IDs",
    )
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    if not args.manager_email:
        sys.exit("Error: --manager-email or MANAGER_EMAIL env var is required")
    if not args.channel:
        sys.exit("Error: --channel or MANAGER_SLACK_CHANNEL_ID env var is required")

    agent = RegionalDirectorPrepAgent(
        manager_email=args.manager_email,
        slack_channel_id=args.channel,
        ae_owner_ids=args.ae_owner_ids,
    )
    result = agent.run()

    print("\n--- Regional Director Prep Complete ---")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
