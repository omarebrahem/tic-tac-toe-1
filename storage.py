"""storage.py - العضو 5: حفظ وقراءة JSON + كلاس الإعدادات (Settings)."""
import json
import os

from ai import DIFFICULTIES

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "game_data.json")


class Storage:
    """بتحفظ كل بيانات اللعبة في ملف JSON واحد مقسّم لأقسام (sections)."""

    def __init__(self, path=None):
        self.path = path or DEFAULT_PATH

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return {}   # ملف مفقود أو بايظ: نبدأ من الصفر

    def save(self, data):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_section(self, name, default):
        return self.load().get(name, default)

    def set_section(self, name, value):
        data = self.load()
        data[name] = value
        self.save(data)


class Settings:
    DEFAULTS = {"player_name": "Player", "difficulty": "Medium", "player_symbol": "X"}

    def __init__(self, storage):
        self.storage = storage
        saved = storage.get_section("settings", {})
        self.values = dict(self.DEFAULTS)
        if isinstance(saved, dict):
            self.update(save=False, **saved)

    def update(self, save=True, **kwargs):
        for key, value in kwargs.items():
            if key not in self.DEFAULTS:
                continue
            if key == "difficulty" and value not in DIFFICULTIES:
                continue
            if key == "player_symbol" and value not in ("X", "O"):
                continue
            if key == "player_name":
                value = str(value).strip()[:15] or self.DEFAULTS["player_name"]
            self.values[key] = value
        if save:
            self.save()

    def save(self):
        self.storage.set_section("settings", self.values)

    @property
    def player_name(self):
        return self.values["player_name"]

    @property
    def difficulty(self):
        return self.values["difficulty"]

    @property
    def player_symbol(self):
        return self.values["player_symbol"]
