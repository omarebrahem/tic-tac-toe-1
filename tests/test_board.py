import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from board import Board
from player import ComputerPlayer, HumanPlayer
from ai import EasyAI


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.b = Board()

    def test_empty_board(self):
        self.assertEqual(self.b.get_empty_cells(), list(range(9)))
        self.assertFalse(self.b.is_full())
        self.assertIsNone(self.b.get_winner())

    def test_make_move(self):
        self.assertTrue(self.b.make_move(4, "X"))
        self.assertEqual(self.b.get_cell(4), "X")

    def test_occupied_and_out_of_range(self):
        self.b.make_move(0, "X")
        self.assertFalse(self.b.make_move(0, "O"))
        self.assertFalse(self.b.make_move(9, "O"))
        self.assertFalse(self.b.make_move(-1, "O"))
        self.assertFalse(self.b.make_move("a", "O"))

    def test_undo_and_copy(self):
        self.b.make_move(1, "X")
        c = self.b.copy()
        c.make_move(2, "O")
        self.assertEqual(self.b.get_cell(2), "")
        self.b.undo_move(1)
        self.assertEqual(self.b.get_cell(1), "")

    def test_all_win_lines(self):
        for line in Board.WIN_LINES:
            b = Board()
            for p in line:
                b.make_move(p, "O")
            self.assertEqual(b.get_winner(), "O")
            self.assertEqual(b.get_winning_line(), line)

    def test_full_board_no_winner(self):
        for p, s in zip(range(9), "XOXXOOOXX"):
            self.b.make_move(p, s)
        self.assertTrue(self.b.is_full())
        self.assertIsNone(self.b.get_winner())

    def test_reset(self):
        self.b.make_move(0, "X")
        self.b.reset()
        self.assertEqual(self.b.move_count(), 0)


class TestPlayers(unittest.TestCase):
    def test_human(self):
        p = HumanPlayer("Ali", "X")
        self.assertTrue(p.is_human)
        self.assertIsNone(p.get_move(Board(), "O"))

    def test_computer(self):
        p = ComputerPlayer("CPU", "O", EasyAI())
        self.assertFalse(p.is_human)
        self.assertIn(p.get_move(Board(), "X"), range(9))


if __name__ == "__main__":
    unittest.main()
