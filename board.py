"""board.py - العضو 3: كلاس اللوحة (Board).

اللوحة بتخزن 9 خانات مرقمة من 0 لـ 8:
    0 | 1 | 2
    3 | 4 | 5
    6 | 7 | 8
الكلاس ده منطق بس: مفيهوش print ولا input ولا Tkinter.
"""


class Board:
    EMPTY = ""
    SIZE = 9
    WIN_LINES = (
        (0, 1, 2), (3, 4, 5), (6, 7, 8),   # صفوف
        (0, 3, 6), (1, 4, 7), (2, 5, 8),   # أعمدة
        (0, 4, 8), (2, 4, 6),              # أقطار
    )

    def __init__(self):
        self._cells = [self.EMPTY] * self.SIZE

    # ---------- قراءة الحالة ----------
    def get_cell(self, position):
        return self._cells[position]

    def is_valid_move(self, position):
        """True لو الرقم من 0 لـ 8 والخانة فاضية."""
        return (isinstance(position, int)
                and 0 <= position < self.SIZE
                and self._cells[position] == self.EMPTY)

    def get_empty_cells(self):
        return [i for i, c in enumerate(self._cells) if c == self.EMPTY]

    def move_count(self):
        return self.SIZE - len(self.get_empty_cells())

    def is_full(self):
        return self.EMPTY not in self._cells

    def get_winning_line(self):
        """ترجع الخانات الفايزة مثل (0, 1, 2) أو None."""
        for a, b, c in self.WIN_LINES:
            if self._cells[a] != self.EMPTY and self._cells[a] == self._cells[b] == self._cells[c]:
                return (a, b, c)
        return None

    def get_winner(self):
        """ترجع "X" أو "O" أو None."""
        line = self.get_winning_line()
        return self._cells[line[0]] if line else None

    # ---------- التعديل ----------
    def make_move(self, position, symbol):
        """تحط الرمز في الخانة. ترجع True لو نجحت و False لو الحركة غلط."""
        if not self.is_valid_move(position):
            return False
        self._cells[position] = symbol
        return True

    def undo_move(self, position):
        """تمسح الخانة (مهمة للـ Minimax)."""
        self._cells[position] = self.EMPTY

    def reset(self):
        self._cells = [self.EMPTY] * self.SIZE

    def copy(self):
        new_board = Board()
        new_board._cells = self._cells[:]
        return new_board

    def __str__(self):
        rows = []
        for r in range(3):
            row = [self._cells[r * 3 + c] or str(r * 3 + c + 1) for c in range(3)]
            rows.append(" | ".join(row))
        return "\n---------\n".join(rows)
