import abc
from mbot.utils.messenger import MessengerClient
import slack_sdk
from slack_sdk.errors import SlackApiError


class BaseActionKit(abc.ABC):
    @abc.abstractmethod
    def send_message_to_owner(self, message: str) -> None:
        pass

    @abc.abstractmethod
    def react_in_progress(self) -> None:
        """React to the triggering message to show work has started."""
        pass

    @abc.abstractmethod
    def react_success(self) -> None:
        """React to the triggering message to show work succeeded."""
        pass

    @abc.abstractmethod
    def react_failure(self) -> None:
        """React to the triggering message to show work failed.

        Any error detail is sent separately via send_message_to_owner.
        """
        pass


class MessengerActionKit(BaseActionKit):
    def __init__(self, messenger_client: MessengerClient, owner_id: str):
        self.messenger_client = messenger_client
        self.owner_id = owner_id

    def send_message_to_owner(self, message: str) -> None:
        self.messenger_client.send_message(self.owner_id, message)

    # Messenger has no per-message reactions, so reply with the emoji instead.
    def react_in_progress(self) -> None:
        self.send_message_to_owner("👀")

    def react_success(self) -> None:
        self.send_message_to_owner("✅")

    def react_failure(self) -> None:
        self.send_message_to_owner("❌")


class SlackActionKit(BaseActionKit):
    _IN_PROGRESS = "eyes"
    _SUCCESS = "white_check_mark"
    _FAILURE = "x"

    def __init__(
        self, slack_client: slack_sdk.WebClient, channel_id: str, message_ts: str
    ):
        self._slack_client = slack_client
        self._channel_id = channel_id
        self._message_ts = message_ts

    def send_message_to_owner(self, message: str) -> None:
        self._slack_client.chat_postMessage(
            channel=self._channel_id, thread_ts=self._message_ts, text=message
        )

    def react_in_progress(self) -> None:
        self._add_reaction(self._IN_PROGRESS)

    def react_success(self) -> None:
        self._remove_reaction(self._IN_PROGRESS)
        self._add_reaction(self._SUCCESS)

    def react_failure(self) -> None:
        self._remove_reaction(self._IN_PROGRESS)
        self._add_reaction(self._FAILURE)

    def _add_reaction(self, name: str) -> None:
        self._slack_client.reactions_add(
            channel=self._channel_id, name=name, timestamp=self._message_ts
        )

    def _remove_reaction(self, name: str) -> None:
        try:
            self._slack_client.reactions_remove(
                channel=self._channel_id, name=name, timestamp=self._message_ts
            )
        except SlackApiError as e:
            # "no_reaction" just means the reaction wasn't there to remove (e.g. a
            # validation error short-circuits before react_in_progress runs). Any
            # other error (missing_scope, message_not_found, ...) is real; re-raise.
            if e.response.get("error") != "no_reaction":
                raise
