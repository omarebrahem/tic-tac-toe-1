# Omar Ilhosaini 7
from dataclasses import dataclass
from typing import Optional, Tuple

from board import Board


class InvalidMoveError(ValueError):
   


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
    

    def __init__(self, human, computer):
        self.human = human
        self.computer = computer
        self.board = Board()
        self.restart()

   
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
        #
        symbol = self.current_symbol
        if not self.board.make_move(position, symbol):
            raise InvalidMoveError(f"Invalid move: {position}")
        self._check_state()
        if not self.over:
            self.current_symbol = "O" if symbol == "X" else "X"
        return MoveResult(position, symbol, self.winner, self.winning_line, self.draw)

    def _check_state(self):
        #if there is a similar line then there is winner and the game is over
        line = self.board.get_winning_line()
        if line:
            self.over = True
            self.winning_line = line
            self.winner = self.board.get_cell(line[0])
        #if the board is full 
        elif self.board.is_full():
            self.over = True
            self.draw = True


    def result_for_human(self):
        #if the game isnt done return none
        if not self.over:
            return None
        #if draw return draw
        if self.draw:
            return "draw"
        #return the winnener if win
        return "win" if self.winner == self.human.symbol else "loss"
