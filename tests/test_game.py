import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai import EasyAI, HardAI
from game import Game, InvalidMoveError
from player import ComputerPlayer, HumanPlayer


def make_game(human_symbol="X", ai=None):
    other = "O" if human_symbol == "X" else "X"
    return Game(HumanPlayer("Me", human_symbol), ComputerPlayer("CPU", other, ai or EasyAI()))


class TestGame(unittest.TestCase):
    def test_x_starts(self):
        self.assertFalse(make_game("X").is_computer_turn())
        self.assertTrue(make_game("O").is_computer_turn())

    def test_turn_alternates(self):
        g = make_game("X")
        g.human_move(0)
        self.assertTrue(g.is_computer_turn())
        g.computer_move()
        self.assertFalse(g.is_computer_turn())

    def test_invalid_moves(self):
        g = make_game("X")
        g.human_move(0)
        with self.assertRaises(InvalidMoveError):
            g.human_move(1)            # مش دوره
        g.computer_move()
        with self.assertRaises(InvalidMoveError):
            g.human_move(0)            # خانة مشغولة (أو مش دوره)

    def test_cannot_play_computer_on_human_turn(self):
        with self.assertRaises(InvalidMoveError):
            make_game("X").computer_move()

    def test_human_win(self):
        g = make_game("X")
        g.board.make_move(1, "X"); g.board.make_move(4, "O")
        g.board.make_move(2, "X"); g.board.make_move(5, "O")
        r = g.human_move(0)
        self.assertTrue(r.over)
        self.assertEqual(r.winner, "X")
        self.assertEqual(r.winning_line, (0, 1, 2))
        self.assertEqual(g.result_for_human(), "win")
        with self.assertRaises(InvalidMoveError):
            g.human_move(8)

    def test_draw(self):
        g = make_game("X")
        for p, s in zip([0, 1, 2, 3, 4, 5, 7, 6], "XOXXOOXO"):
            g.board.make_move(p, s)
        g.current_symbol = "X"
        r = g.human_move(8)
        self.assertTrue(r.draw)
        self.assertEqual(g.result_for_human(), "draw")

    def test_restart(self):
        g = make_game("X")
        g.human_move(0)
        g.restart()
        self.assertEqual(g.board.move_count(), 0)
        self.assertFalse(g.over)
        self.assertIsNone(g.result_for_human())

    def test_full_random_games_always_finish(self):
        for sym in ("X", "O"):
            for _ in range(50):
                g = make_game(sym)
                while not g.over:
                    if g.is_computer_turn():
                        g.computer_move()
                    else:
                        g.human_move(g.board.get_empty_cells()[0])
                self.assertIn(g.result_for_human(), ("win", "loss", "draw"))

    def test_hard_ai_never_loses_to_human(self):
        for sym in ("X", "O"):
            for _ in range(30):
                g = make_game(sym, HardAI())
                import random
                while not g.over:
                    if g.is_computer_turn():
                        g.computer_move()
                    else:
                        g.human_move(random.choice(g.board.get_empty_cells()))
                self.assertNotEqual(g.result_for_human(), "win")


if __name__ == "__main__":
    unittest.main()
