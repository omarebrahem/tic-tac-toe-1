"""screens.py - العضو 1: شاشات الواجهة (Menu, Game, Result, Statistics, Settings)."""
import tkinter as tk
from tkinter import messagebox

from ai import DIFFICULTIES
from game import InvalidMoveError
from statistics import RESULTS

# ---------- الألوان والخطوط ----------
COLOR_BLUE = "#4584b6"
COLOR_YELLOW = "#ffde57"
COLOR_GRAY = "#343434"
COLOR_LIGHT_GRAY = "#646464"
COLOR_RED = "#e26a6a"
COLOR_GREEN = "#6ac28a"
COLOR_WHITE = "white"
FONT = "Consolas"

COMPUTER_DELAY_MS = 500     # تأخير بسيط عشان حركة الكمبيوتر تبان طبيعية
RESULT_DELAY_MS = 1300      # وقت عرض الخانات الفايزة قبل شاشة النتيجة


def make_button(parent, text, command, size=18, width=16, bg=COLOR_GRAY, fg=COLOR_WHITE):
    return tk.Button(parent, text=text, command=command, font=(FONT, size), width=width,
                     background=bg, foreground=fg, activebackground=COLOR_LIGHT_GRAY,
                     activeforeground=COLOR_WHITE, relief="flat", cursor="hand2", pady=4)


def make_label(parent, text="", size=16, fg=COLOR_WHITE, bold=False):
    return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                    background=COLOR_GRAY, foreground=fg)


class ChoiceBar(tk.Frame):
    """صف أزرار اختيار واحد منهم (Radio buttons بشكل أزرار)."""

    def __init__(self, parent, options, variable):
        super().__init__(parent, bg=COLOR_GRAY)
        for option in options:
            tk.Radiobutton(self, text=option, value=option, variable=variable,
                           indicatoron=False, font=(FONT, 14), width=9, pady=4,
                           background=COLOR_GRAY, foreground=COLOR_WHITE,
                           selectcolor=COLOR_BLUE, activebackground=COLOR_LIGHT_GRAY,
                           activeforeground=COLOR_WHITE, relief="flat").pack(side="left", padx=3)


class BaseScreen(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLOR_GRAY)
        self.app = app

    def on_show(self):
        """بتتنادى كل مرة الشاشة بتظهر."""


# =====================================================
class MenuScreen(BaseScreen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        make_label(self, "Tic Tac Toe", 40, COLOR_YELLOW, True).pack(pady=(50, 5))
        make_label(self, "You vs Computer", 16, COLOR_BLUE).pack()
        self.info = make_label(self, "", 12, COLOR_LIGHT_GRAY)
        self.info.pack(pady=(25, 25))
        make_button(self, "Play", app.new_game, 22, bg=COLOR_BLUE).pack(pady=6)
        make_button(self, "Statistics", lambda: app.show("stats")).pack(pady=6)
        make_button(self, "Settings", lambda: app.show("settings")).pack(pady=6)
        make_button(self, "Quit", app.destroy).pack(pady=6)

    def on_show(self):
        s = self.app.settings
        self.info.config(text=f"{s.player_name}  |  {s.difficulty}  |  You play {s.player_symbol}")


# =====================================================
class GameScreen(BaseScreen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.game = None
        self.locked = True
        self._after_ids = []

        self.info = make_label(self, "", 12, COLOR_BLUE)
        self.info.pack(pady=(15, 0))
        self.score = make_label(self, "", 12, COLOR_LIGHT_GRAY)
        self.score.pack()
        self.status = make_label(self, "", 20)
        self.status.pack(pady=10)

        grid = tk.Frame(self, bg=COLOR_GRAY)
        grid.pack(padx=20)
        self.buttons = []
        for i in range(9):
            btn = tk.Button(grid, text="", font=(FONT, 50, "bold"), width=4, height=1,
                            background=COLOR_GRAY, foreground=COLOR_BLUE,
                            activebackground=COLOR_LIGHT_GRAY, disabledforeground=COLOR_BLUE,
                            command=lambda p=i: self._on_click(p))
            btn.grid(row=i // 3, column=i % 3)
            self.buttons.append(btn)

        bottom = tk.Frame(self, bg=COLOR_GRAY)
        bottom.pack(pady=15)
        make_button(bottom, "Restart", app.new_game, 16, 10).pack(side="left", padx=5)
        make_button(bottom, "Menu", self._go_menu, 16, 10).pack(side="left", padx=5)

    # ---------- بداية الجولة ----------
    def start(self, game):
        self.cancel_pending()
        self.game = game
        for btn in self.buttons:
            btn.config(text="", foreground=COLOR_BLUE, background=COLOR_GRAY)
        s = self.app.settings
        self.info.config(text=f"{game.human.name} ({game.human.symbol}) vs "
                              f"Computer ({game.computer.symbol}) - {s.difficulty}")
        self._update_score()
        if game.is_computer_turn():
            self._schedule_computer()
        else:
            self._unlock("Your turn")

    def _update_score(self):
        c = self.app.scoreboard.get(self.app.settings.difficulty)
        self.score.config(text=f"Wins {c['win']}  |  Draws {c['draw']}  |  Losses {c['loss']}")

    # ---------- حركات ----------
    def _on_click(self, position):
        if self.locked or self.game is None or self.game.over:
            return
        try:
            result = self.game.human_move(position)
        except InvalidMoveError:
            return
        self._show_move(result)
        if result.over:
            self._finish()
        else:
            self._schedule_computer()

    def _schedule_computer(self):
        self.locked = True
        self.status.config(text="Computer is thinking...", foreground=COLOR_WHITE)
        self._after_ids.append(self.after(COMPUTER_DELAY_MS, self._computer_turn))

    def _computer_turn(self):
        if self.game is None or self.game.over:
            return
        result = self.game.computer_move()
        self._show_move(result)
        if result.over:
            self._finish()
        else:
            self._unlock("Your turn")

    def _unlock(self, text):
        self.locked = False
        self.status.config(text=text, foreground=COLOR_WHITE)

    def _show_move(self, result):
        color = COLOR_BLUE if result.symbol == self.game.human.symbol else COLOR_RED
        self.buttons[result.position].config(text=result.symbol, foreground=color)

    # ---------- نهاية الجولة ----------
    def _finish(self):
        self.locked = True
        outcome = self.app.record_result()
        if outcome == "win":
            self.status.config(text="You win!", foreground=COLOR_YELLOW)
        elif outcome == "loss":
            self.status.config(text="Computer wins!", foreground=COLOR_YELLOW)
        else:
            self.status.config(text="Tie!", foreground=COLOR_YELLOW)
        if self.game.winning_line:
            for pos in self.game.winning_line:
                self.buttons[pos].config(foreground=COLOR_YELLOW, background=COLOR_LIGHT_GRAY)
        self._update_score()
        self._after_ids.append(self.after(RESULT_DELAY_MS, self.app.show_result))

    def cancel_pending(self):
        for after_id in self._after_ids:
            self.after_cancel(after_id)
        self._after_ids = []

    def _go_menu(self):
        self.cancel_pending()
        self.app.show("menu")


# =====================================================
class ResultScreen(BaseScreen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.title = make_label(self, "", 36, COLOR_YELLOW, True)
        self.title.pack(pady=(80, 10))
        self.detail = make_label(self, "", 16)
        self.detail.pack(pady=5)
        self.score = make_label(self, "", 14, COLOR_BLUE)
        self.score.pack(pady=(20, 40))
        make_button(self, "Play Again", app.new_game, 20, bg=COLOR_BLUE).pack(pady=6)
        make_button(self, "Statistics", lambda: app.show("stats")).pack(pady=6)
        make_button(self, "Main Menu", lambda: app.show("menu")).pack(pady=6)

    def on_show(self):
        outcome = self.app.last_outcome
        titles = {"win": ("You Win!", COLOR_GREEN, "Great game!"),
                  "loss": ("You Lose", COLOR_RED, "The computer got you this time."),
                  "draw": ("It's a Tie", COLOR_YELLOW, "Nobody wins.")}
        title, color, detail = titles.get(outcome, ("", COLOR_WHITE, ""))
        self.title.config(text=title, foreground=color)
        self.detail.config(text=detail)
        d = self.app.settings.difficulty
        c = self.app.scoreboard.get(d)
        self.score.config(text=f"{d}:  Wins {c['win']}  |  Draws {c['draw']}  |  Losses {c['loss']}")


# =====================================================
class StatsScreen(BaseScreen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        make_label(self, "Statistics", 30, COLOR_YELLOW, True).pack(pady=(30, 15))
        self.table = make_label(self, "", 14)
        self.table.config(justify="left")
        self.table.pack(pady=5)
        make_label(self, "Recent games", 14, COLOR_BLUE).pack(pady=(20, 5))
        self.history = tk.Listbox(self, font=(FONT, 11), width=44, height=10,
                                  background=COLOR_GRAY, foreground=COLOR_WHITE,
                                  highlightthickness=0, borderwidth=0, selectbackground=COLOR_GRAY)
        self.history.pack(pady=5)
        make_button(self, "Back", lambda: app.show("menu"), 16, 12).pack(pady=15)

    def on_show(self):
        board = self.app.scoreboard
        lines = [f"{'Level':<8}{'Win':>5}{'Draw':>6}{'Loss':>6}{'Win%':>7}"]
        for d in DIFFICULTIES:
            c = board.get(d)
            lines.append(f"{d:<8}{c['win']:>5}{c['draw']:>6}{c['loss']:>6}{board.win_rate(d):>6.0f}%")
        t = board.totals()
        lines.append(f"{'Total':<8}{t['win']:>5}{t['draw']:>6}{t['loss']:>6}{board.win_rate():>6.0f}%")
        self.table.config(text="\n".join(lines))

        self.history.delete(0, "end")
        records = self.app.history.recent(10)
        if not records:
            self.history.insert("end", "  No games played yet")
        for r in records:
            self.history.insert("end", f"  {r['date']}  {r['difficulty']:<7}{r['result'].upper()}")


# =====================================================
class SettingsScreen(BaseScreen):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.name_var = tk.StringVar()
        self.diff_var = tk.StringVar()
        self.symbol_var = tk.StringVar()

        make_label(self, "Settings", 30, COLOR_YELLOW, True).pack(pady=(30, 20))
        make_label(self, "Your name", 14, COLOR_BLUE).pack()
        tk.Entry(self, textvariable=self.name_var, font=(FONT, 16), width=16, justify="center",
                 background=COLOR_LIGHT_GRAY, foreground=COLOR_WHITE,
                 insertbackground=COLOR_WHITE, relief="flat").pack(pady=(5, 20))
        make_label(self, "Difficulty", 14, COLOR_BLUE).pack()
        ChoiceBar(self, list(DIFFICULTIES), self.diff_var).pack(pady=(5, 20))
        make_label(self, "Your symbol (X plays first)", 14, COLOR_BLUE).pack()
        ChoiceBar(self, ["X", "O"], self.symbol_var).pack(pady=(5, 25))
        make_button(self, "Save", self._save, 18, bg=COLOR_BLUE).pack(pady=5)
        make_button(self, "Reset Statistics", self._reset, 14).pack(pady=5)
        make_button(self, "Back", lambda: app.show("menu"), 14).pack(pady=5)

    def on_show(self):
        s = self.app.settings
        self.name_var.set(s.player_name)
        self.diff_var.set(s.difficulty)
        self.symbol_var.set(s.player_symbol)

    def _save(self):
        self.app.settings.update(player_name=self.name_var.get(),
                                 difficulty=self.diff_var.get(),
                                 player_symbol=self.symbol_var.get())
        self.app.show("menu")

    def _reset(self):
        if messagebox.askyesno("Reset", "Delete all statistics and history?"):
            self.app.reset_statistics()
