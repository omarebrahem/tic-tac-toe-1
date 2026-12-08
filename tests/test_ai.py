import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai import EasyAI, MediumAI, HardAI, create_ai
from board import Board


def board_from(cells):
    b = Board()
    for i, c in enumerate(cells):
        if c != ".":
            b.make_move(i, c)
    return b


class TestAI(unittest.TestCase):
    def test_easy_returns_empty_cell(self):
        b = board_from("XO.......")
        for _ in range(30):
            self.assertIn(EasyAI().choose_move(b, "O", "X"), b.get_empty_cells())

    def test_medium_wins_when_possible(self):
        b = board_from("OO.XX....")
        self.assertEqual(MediumAI().choose_move(b, "O", "X"), 2)

    def test_medium_blocks(self):
        b = board_from("XX..O....")
        self.assertEqual(MediumAI().choose_move(b, "O", "X"), 2)

    def test_hard_wins_when_possible(self):
        b = board_from("OO.XX....")
        self.assertEqual(HardAI().choose_move(b, "O", "X"), 2)

    def test_hard_blocks(self):
        b = board_from("XX..O....")
        self.assertEqual(HardAI().choose_move(b, "O", "X"), 2)

    def test_ai_does_not_modify_board(self):
        b = board_from("X...O....")
        before = str(b)
        HardAI().choose_move(b, "X", "O")
        self.assertEqual(before, str(b))

    def test_hard_vs_hard_is_draw(self):
        for _ in range(5):
            b, turn, ais = Board(), "X", {"X": HardAI(), "O": HardAI()}
            while not b.is_full() and not b.get_winner():
                opp = "O" if turn == "X" else "X"
                b.make_move(ais[turn].choose_move(b, turn, opp), turn)
                turn = opp
            self.assertIsNone(b.get_winner())

    def _hard_never_loses(self, hard, other, b, turn):
        """يجرب كل حركات الخصم الممكنة، والـ Hard لازم ميخسرش في أي فرع."""
        if b.get_winner():
            self.assertEqual(b.get_winner(), hard)
            return
        if b.is_full():
            return
        if turn == hard:
            c = b.copy()
            c.make_move(HardAI().choose_move(c, hard, other), hard)
            self._hard_never_loses(hard, other, c, other)
        else:
            for pos in b.get_empty_cells():
                c = b.copy()
                c.make_move(pos, other)
                self._hard_never_loses(hard, other, c, hard)

    def test_hard_never_loses_as_O(self):
        self._hard_never_loses("O", "X", Board(), "X")

    def test_hard_never_loses_as_X(self):
        self._hard_never_loses("X", "O", Board(), "X")

    def test_factory(self):
        self.assertIsInstance(create_ai("Easy"), EasyAI)
        self.assertIsInstance(create_ai("Medium"), MediumAI)
        self.assertIsInstance(create_ai("Hard"), HardAI)
        with self.assertRaises(ValueError):
            create_ai("Impossible")


if __name__ == "__main__":
    unittest.main()
