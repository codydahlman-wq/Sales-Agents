import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


class SlackClient:
    """Creates and populates Slack canvases for AE prep briefings."""

    def __init__(self):
        self.client = WebClient(token=os.environ["SLACK_BOT_TOKEN"])

    def create_canvas(self, channel_id: str, title: str, markdown_content: str) -> dict:
        """Create a Slack canvas in the given channel with markdown content.

        Uses the canvases.create API to produce a rich, collaborative document.
        """
        try:
            response = self.client.canvases_create(
                title=title,
                document_content={
                    "type": "markdown",
                    "markdown": markdown_content,
                },
            )
            canvas_id = response["canvas_id"]

            # Share the canvas to the channel
            self.client.conversations_canvases_create(
                channel_id=channel_id,
                canvas_id=canvas_id,
            )

            return {
                "canvas_id": canvas_id,
                "channel_id": channel_id,
                "title": title,
                "ok": True,
            }
        except SlackApiError as e:
            return {"ok": False, "error": str(e.response["error"])}

    def post_message(self, channel_id: str, text: str, blocks: list | None = None) -> dict:
        """Post a message to a Slack channel (fallback or notification)."""
        try:
            response = self.client.chat_postMessage(
                channel=channel_id,
                text=text,
                blocks=blocks,
            )
            return {"ok": True, "ts": response["ts"]}
        except SlackApiError as e:
            return {"ok": False, "error": str(e.response["error"])}

    def get_channel_messages(self, channel_id: str, limit: int = 50) -> list[dict]:
        """Read recent messages from a Slack channel for context."""
        try:
            response = self.client.conversations_history(
                channel=channel_id, limit=limit
            )
            return [
                {
                    "user": msg.get("user", ""),
                    "text": msg.get("text", ""),
                    "ts": msg.get("ts", ""),
                }
                for msg in response.get("messages", [])
            ]
        except SlackApiError:
            return []

    def find_channel_by_name(self, name: str) -> str | None:
        """Look up a channel ID by name."""
        try:
            cursor = None
            while True:
                response = self.client.conversations_list(
                    types="public_channel,private_channel",
                    limit=200,
                    cursor=cursor,
                )
                for ch in response["channels"]:
                    if ch["name"] == name:
                        return ch["id"]
                cursor = response.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break
        except SlackApiError:
            pass
        return None
