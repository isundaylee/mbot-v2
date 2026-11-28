import html
import logging
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from mbot.bot.action_kit import BaseActionKit
from mbot.bot.features.base import BaseFeature

logger = logging.getLogger(__name__)


class ThingsFeature(BaseFeature):
    def process(self, message: str, action_kit: BaseActionKit) -> bool:
        parts = html.unescape(message).split(maxsplit=1)
        if not parts or parts[0].lower() != "things":
            return False

        if len(parts) == 1:
            action_kit.react_failure()
            action_kit.send_message_to_owner("Add a to-do after `things`.")
            return True

        sender = os.environ.get("MBOT_THINGS_EMAIL_FROM", "").strip()
        recipient = os.environ.get("MBOT_THINGS_EMAIL_TO", "").strip()
        if not sender or not recipient:
            action_kit.react_failure()
            action_kit.send_message_to_owner(
                "Mail to Things needs a sender and recipient configured."
            )
            return True

        title, *note_lines = parts[1].rstrip().splitlines()
        action_kit.react_in_progress()
        try:
            boto3.client("ses").send_email(
                Source=sender,
                Destination={"ToAddresses": [recipient]},
                Message={
                    "Subject": {"Data": title.rstrip(), "Charset": "UTF-8"},
                    "Body": {
                        "Text": {"Data": "\n".join(note_lines), "Charset": "UTF-8"}
                    },
                },
            )
        except (BotoCoreError, ClientError) as error:
            error_code = (
                error.response["Error"]["Code"]
                if isinstance(error, ClientError)
                else type(error).__name__
            )
            logger.warning("Mail to Things send failed (%s)", error_code)
            action_kit.react_failure()
            action_kit.send_message_to_owner("Couldn't email the to-do to Things.")
            return True

        try:
            action_kit.react_success()
        except Exception:
            # Retrying after SES accepted the email could create another to-do.
            logger.warning("Could not update Slack after emailing Things", exc_info=True)
        return True
