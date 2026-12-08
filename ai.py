"""ai.py - العضو 4: مستويات ذكاء الكمبيوتر.

كل مستوى كلاس بيرث من AI وعنده دالة choose_move(board, my_symbol, opp_symbol)
بترجع رقم الخانة (0-8).
"""
import random
from abc import ABC, abstractmethod


class AI(ABC):
    name = "AI"

    @abstractmethod
    def choose_move(self, board, my_symbol, opp_symbol):
        """ترجع رقم الخانة اللي الكمبيوتر هيلعب فيها."""


class EasyAI(AI):
    """سهل: حركة عشوائية."""
    name = "Easy"

    def choose_move(self, board, my_symbol, opp_symbol):
        return random.choice(board.get_empty_cells())


class MediumAI(AI):
    """متوسط: يكسب لو يقدر، يمنع خسارته، وإلا يلعب عشوائي."""
    name = "Medium"

    @staticmethod
    def _winning_move(board, symbol):
        for pos in board.get_empty_cells():
            board.make_move(pos, symbol)
            won = board.get_winner() == symbol
            board.undo_move(pos)
            if won:
                return pos
        return None

    def choose_move(self, board, my_symbol, opp_symbol):
        work = board.copy()
        move = self._winning_move(work, my_symbol)
        if move is None:
            move = self._winning_move(work, opp_symbol)
        if move is None:
            move = random.choice(work.get_empty_cells())
        return move


class HardAI(AI):
    """صعب: Minimax مع Alpha-Beta Pruning. مبيخسرش أبداً."""
    name = "Hard"

    def choose_move(self, board, my_symbol, opp_symbol):
        work = board.copy()
        best_score = float("-inf")
        best_moves = []
        for pos in work.get_empty_cells():
            work.make_move(pos, my_symbol)
            score = self._minimax(work, False, my_symbol, opp_symbol, 1,
                                  float("-inf"), float("inf"))
            work.undo_move(pos)
            if score > best_score:
                best_score, best_moves = score, [pos]
            elif score == best_score:
                best_moves.append(pos)
        return random.choice(best_moves)   # عشان اللعب ميبقاش ممل ومتكرر

    def _minimax(self, board, is_maximizing, me, opp, depth, alpha, beta):
        winner = board.get_winner()
        if winner == me:
            return 10 - depth          # الفوز الأسرع أحسن
        if winner == opp:
            return depth - 10          # الخسارة الأبطأ أحسن
        if board.is_full():
            return 0

        symbol = me if is_maximizing else opp
        best = float("-inf") if is_maximizing else float("inf")
        for pos in board.get_empty_cells():
            board.make_move(pos, symbol)
            score = self._minimax(board, not is_maximizing, me, opp, depth + 1, alpha, beta)
            board.undo_move(pos)
            if is_maximizing:
                best = max(best, score)
                alpha = max(alpha, best)
            else:
                best = min(best, score)
                beta = min(beta, best)
            if beta <= alpha:
                break
        return best


DIFFICULTIES = {"Easy": EasyAI, "Medium": MediumAI, "Hard": HardAI}


def create_ai(difficulty):
    """Factory: تعمل AI من اسم المستوى."""
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"Unknown difficulty: {difficulty}")
    return DIFFICULTIES[difficulty]()
