import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from statistics import GameHistory, Scoreboard
from storage import Settings, Storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "sub", "data.json")
        self.storage = Storage(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file_gives_empty(self):
        self.assertEqual(self.storage.load(), {})

    def test_corrupt_file_gives_empty(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f:
            f.write("{not json")
        self.assertEqual(self.storage.load(), {})

    def test_sections_roundtrip(self):
        self.storage.set_section("a", {"x": 1})
        self.storage.set_section("b", [1, 2])
        self.assertEqual(self.storage.get_section("a", None), {"x": 1})
        self.assertEqual(self.storage.get_section("b", None), [1, 2])

    def test_settings_defaults_and_persist(self):
        s = Settings(self.storage)
        self.assertEqual(s.difficulty, "Medium")
        s.update(player_name="  Omar  ", difficulty="Hard", player_symbol="O")
        s2 = Settings(self.storage)
        self.assertEqual((s2.player_name, s2.difficulty, s2.player_symbol), ("Omar", "Hard", "O"))

    def test_settings_reject_invalid(self):
        s = Settings(self.storage)
        s.update(difficulty="Insane", player_symbol="Z", player_name="   ")
        self.assertEqual((s.player_name, s.difficulty, s.player_symbol), ("Player", "Medium", "X"))

    def test_scoreboard(self):
        sb = Scoreboard(self.storage)
        sb.record("Easy", "win")
        sb.record("Easy", "loss")
        sb.record("Hard", "draw")
        self.assertEqual(sb.get("Easy"), {"win": 1, "loss": 1, "draw": 0})
        self.assertEqual(sb.totals(), {"win": 1, "loss": 1, "draw": 1})
        self.assertAlmostEqual(sb.win_rate("Easy"), 50.0)
        self.assertEqual(sb.win_rate("Medium"), 0.0)
        self.assertEqual(Scoreboard(self.storage).get("Easy")["win"], 1)   # اتحفظ
        with self.assertRaises(ValueError):
            sb.record("Easy", "bad")
        sb.reset()
        self.assertEqual(sb.games_played(), 0)

    def test_history_limit_and_order(self):
        h = GameHistory(self.storage)
        for i in range(60):
            h.add({"n": i})
        self.assertEqual(len(h.records), GameHistory.MAX_RECORDS)
        self.assertEqual(h.recent(1)[0]["n"], 59)
        self.assertEqual(len(GameHistory(self.storage).records), 50)
        h.clear()
        self.assertEqual(h.recent(), [])


if __name__ == "__main__":
    unittest.main()
