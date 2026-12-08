"""statistics.py - العضو 5: لوحة النتايج (Scoreboard) وسجل الألعاب (GameHistory).

ملحوظة: الاسم statistics.py بيتطابق مع مكتبة بايثون الجاهزة، بس مفيش مشكلة
طالما بتشغلوا المشروع من فولدره (الملف المحلي له الأولوية).
"""
from ai import DIFFICULTIES

RESULTS = ("win", "loss", "draw")


class Scoreboard:
    def __init__(self, storage):
        self.storage = storage
        saved = storage.get_section("scoreboard", {})
        self.scores = {d: {r: 0 for r in RESULTS} for d in DIFFICULTIES}
        if isinstance(saved, dict):
            for d in self.scores:
                for r in RESULTS:
                    value = saved.get(d, {}).get(r, 0) if isinstance(saved.get(d), dict) else 0
                    self.scores[d][r] = value if isinstance(value, int) else 0

    def record(self, difficulty, result):
        if difficulty not in self.scores or result not in RESULTS:
            raise ValueError("Invalid difficulty or result")
        self.scores[difficulty][result] += 1
        self.storage.set_section("scoreboard", self.scores)

    def get(self, difficulty):
        return dict(self.scores[difficulty])

    def totals(self):
        return {r: sum(self.scores[d][r] for d in self.scores) for r in RESULTS}

    def games_played(self, difficulty=None):
        counts = self.get(difficulty) if difficulty else self.totals()
        return sum(counts.values())

    def win_rate(self, difficulty=None):
        played = self.games_played(difficulty)
        if played == 0:
            return 0.0
        counts = self.get(difficulty) if difficulty else self.totals()
        return counts["win"] / played * 100

    def reset(self):
        self.scores = {d: {r: 0 for r in RESULTS} for d in DIFFICULTIES}
        self.storage.set_section("scoreboard", self.scores)


class GameHistory:
    MAX_RECORDS = 50

    def __init__(self, storage):
        self.storage = storage
        saved = storage.get_section("history", [])
        self.records = saved if isinstance(saved, list) else []

    def add(self, record):
        self.records.append(record)
        self.records = self.records[-self.MAX_RECORDS:]
        self.storage.set_section("history", self.records)

    def recent(self, count=10):
        return list(reversed(self.records[-count:]))   # الأحدث الأول

    def clear(self):
        self.records = []
        self.storage.set_section("history", self.records)
