"""player.py - العضو 3: كلاسات اللاعبين (Player / HumanPlayer / ComputerPlayer)."""
from abc import ABC, abstractmethod


class Player(ABC):
    def __init__(self, name, symbol):
        self.name = name
        self.symbol = symbol

    @property
    @abstractmethod
    def is_human(self):
        ...

    @abstractmethod
    def get_move(self, board, opponent_symbol):
        """ترجع رقم الخانة، أو None لو الحركة جاية من برّه (الـ GUI)."""

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name!r}, symbol={self.symbol!r})"


class HumanPlayer(Player):
    """اللاعب البشري: حركته بتيجي من ضغطة الزرار في الـ GUI."""

    @property
    def is_human(self):
        return True

    def get_move(self, board, opponent_symbol):
        return None


class ComputerPlayer(Player):
    """لاعب الكمبيوتر: بيسأل الـ AI عن الحركة."""

    def __init__(self, name, symbol, ai):
        super().__init__(name, symbol)
        self.ai = ai

    @property
    def is_human(self):
        return False

    def get_move(self, board, opponent_symbol):
        return self.ai.choose_move(board, self.symbol, opponent_symbol)
