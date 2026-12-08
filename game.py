"""game.py - العضو 2: منطق إدارة اللعبة (الأدوار، الفوز، التعادل، إعادة التشغيل)."""
from dataclasses import dataclass
from typing import Optional, Tuple

from board import Board


class InvalidMoveError(ValueError):
    """بتتعمل لما تحصل حركة غلط (خانة مشغولة، مش دورك، اللعبة خلصت)."""


@dataclass
class MoveResult:
    position: int
    symbol: str
    winner: Optional[str] = None
    winning_line: Optional[Tuple[int, int, int]] = None
    draw: bool = False

    @property
    def over(self):
        return self.winner is not None or self.draw


class Game:
    """بتدير جولة بين لاعب بشري وكمبيوتر. X دايماً بيبدأ."""

    def __init__(self, human, computer):
        self.human = human
        self.computer = computer
        self.board = Board()
        self.restart()

    # ---------- الحالة ----------
    def restart(self):
        self.board.reset()
        self.current_symbol = "X"
        self.over = False
        self.winner = None
        self.winning_line = None
        self.draw = False

    @property
    def current_player(self):
        return self.human if self.human.symbol == self.current_symbol else self.computer

    def is_computer_turn(self):
        return not self.over and not self.current_player.is_human

    # ---------- الحركات ----------
    def human_move(self, position):
        if self.over:
            raise InvalidMoveError("Game is over")
        if self.current_player is not self.human:
            raise InvalidMoveError("Not your turn")
        return self._play(position)

    def computer_move(self):
        if not self.is_computer_turn():
            raise InvalidMoveError("Not computer's turn")
        position = self.computer.get_move(self.board, self.human.symbol)
        return self._play(position)

    def _play(self, position):
        symbol = self.current_symbol
        if not self.board.make_move(position, symbol):
            raise InvalidMoveError(f"Invalid move: {position}")
        self._check_state()
        if not self.over:
            self.current_symbol = "O" if symbol == "X" else "X"
        return MoveResult(position, symbol, self.winner, self.winning_line, self.draw)

    def _check_state(self):
        """فحص الفوز والتعادل."""
        line = self.board.get_winning_line()
        if line:
            self.over = True
            self.winning_line = line
            self.winner = self.board.get_cell(line[0])
        elif self.board.is_full():
            self.over = True
            self.draw = True

    # ---------- النتيجة ----------
    def result_for_human(self):
        """"win" / "loss" / "draw" أو None لو اللعبة لسه شغالة."""
        if not self.over:
            return None
        if self.draw:
            return "draw"
        return "win" if self.winner == self.human.symbol else "loss"
