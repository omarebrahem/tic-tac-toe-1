"""gui.py - العضو 1: النافذة الرئيسية (App) وربط الواجهة بالمنطق."""
import tkinter as tk
from datetime import datetime

from ai import create_ai
from game import Game
from player import ComputerPlayer, HumanPlayer
from screens import (COLOR_GRAY, GameScreen, MenuScreen, ResultScreen,
                     SettingsScreen, StatsScreen)
from statistics import GameHistory, Scoreboard
from storage import Settings, Storage


class App(tk.Tk):
    def __init__(self, storage=None):
        super().__init__()
        self.title("Tic Tac Toe")
        self.resizable(False, False)
        self.configure(background=COLOR_GRAY)

        # بيانات اللعبة (العضو 5)
        self.storage = storage or Storage()
        self.settings = Settings(self.storage)
        self.scoreboard = Scoreboard(self.storage)
        self.history = GameHistory(self.storage)

        self.game = None
        self.last_outcome = None

        container = tk.Frame(self, bg=COLOR_GRAY)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.screens = {}
        for name, cls in (("menu", MenuScreen), ("game", GameScreen), ("result", ResultScreen),
                          ("stats", StatsScreen), ("settings", SettingsScreen)):
            screen = cls(container, self)
            screen.grid(row=0, column=0, sticky="nsew")
            self.screens[name] = screen

        self.show("menu")
        self._center()

    def show(self, name):
        if name != "game":
            self.screens["game"].cancel_pending()
        screen = self.screens[name]
        screen.on_show()
        screen.tkraise()

    def new_game(self):
        """بتبدأ جولة جديدة بالإعدادات الحالية."""
        s = self.settings
        human = HumanPlayer(s.player_name, s.player_symbol)
        computer_symbol = "O" if human.symbol == "X" else "X"
        computer = ComputerPlayer("Computer", computer_symbol, create_ai(s.difficulty))
        self.game = Game(human, computer)
        self.screens["game"].start(self.game)
        self.screens["game"].tkraise()

    def record_result(self):
        """بتسجل نتيجة الجولة في الـ Scoreboard والـ History وترجع النتيجة."""
        outcome = self.game.result_for_human()
        self.last_outcome = outcome
        self.scoreboard.record(self.settings.difficulty, outcome)
        self.history.add({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "player": self.settings.player_name,
            "difficulty": self.settings.difficulty,
            "symbol": self.settings.player_symbol,
            "result": outcome,
            "moves": self.game.board.move_count(),
        })
        return outcome

    def show_result(self):
        self.show("result")

    def reset_statistics(self):
        self.scoreboard.reset()
        self.history.clear()
        self.screens["stats"].on_show()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
