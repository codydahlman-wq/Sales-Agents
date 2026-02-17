#!/usr/bin/env python3
"""Entry point for the Weekly AE Prep Agent.

Usage:
    python main.py                          # uses defaults from .env
    python main.py --ae-name "Adam Del Carlo" --owner-id 12345 --channel C0123ABC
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
    parser.add_argument("--channel", default=os.getenv("SLACK_CHANNEL_ID"))
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    if not args.owner_id:
        sys.exit("Error: --owner-id or AE_HUBSPOT_OWNER_ID env var is required")
    if not args.channel:
        sys.exit("Error: --channel or SLACK_CHANNEL_ID env var is required")

    agent = WeeklyAEPrepAgent(
        ae_name=args.ae_name,
        hubspot_owner_id=args.owner_id,
        slack_channel_id=args.channel,
    )
    result = agent.run()

    print("\n--- Weekly AE Prep Complete ---")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
