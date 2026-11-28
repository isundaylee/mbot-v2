import abc

from mbot.bot.action_kit import BaseActionKit


class BaseFeature(abc.ABC):
    @abc.abstractmethod
    def process(self, message: str, action_kit: BaseActionKit) -> bool:
        pass
