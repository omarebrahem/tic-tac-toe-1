![Game](game.png)
# Tic Tac Toe - لاعب ضد الكمبيوتر (Python + Tkinter + OOP)

## التشغيل
```bash
python main.py
```
مفيش مكتبات خارجية (Tkinter جاية مع بايثون). على لينكس ممكن تحتاجوا: `sudo apt install python3-tk`

## تشغيل الاختبارات
```bash
python -m unittest discover -s tests -v
```

## المميزات
- قائمة رئيسية، شاشة لعب 3×3، شاشة نتيجة، شاشة إحصائيات، شاشة إعدادات
- 3 مستويات: Easy (عشوائي) / Medium (يكسب ويمنع) / Hard (Minimax + Alpha-Beta، مبيخسرش)
- اختيار الرمز X أو O (X بيبدأ دايماً، لو اخترت O الكمبيوتر بيبدأ)
- Scoreboard لكل مستوى + سجل آخر الألعاب + إعدادات، كلها محفوظة في `data/game_data.json`

## هيكل المشروع وتقسيم الفريق
| العضو | الدور | الملفات | الكلاسات |
|---|---|---|---|
| 1 | GUI | `gui.py`, `screens.py` | `App`, `MenuScreen`, `GameScreen`, `ResultScreen`, `StatsScreen`, `SettingsScreen`, `ChoiceBar` |
| 2 | Game Logic | `game.py` | `Game`, `MoveResult`, `InvalidMoveError` |
| 3 | Board & Player | `board.py`, `player.py` | `Board`, `Player`, `HumanPlayer`, `ComputerPlayer` |
| 4 | AI | `ai.py` | `AI`, `EasyAI`, `MediumAI`, `HardAI`, `create_ai()` |
| 5 | Statistics & Storage | `statistics.py`, `storage.py` | `Scoreboard`, `GameHistory`, `Storage`, `Settings` |
| 6 | Testing & Integration | `tests/`, `README.md`, `main.py` | اختبارات unittest (35 اختبار) |

## مفاهيم OOP المستخدمة
- **Abstraction + Inheritance:** `Player` و `AI` كلاسات abstract، وبيرث منهم `HumanPlayer/ComputerPlayer` و `EasyAI/MediumAI/HardAI`
- **Polymorphism:** `ComputerPlayer` بيتعامل مع أي `AI` بنفس الدالة `choose_move`
- **Encapsulation:** حالة اللوحة `_cells` خاصة، والتعامل معاها بدوال فقط
- **Composition:** `Game` فيها `Board` و`Player`ين، و`ComputerPlayer` فيه `AI`، و`App` فيه الشاشات والـ Storage
- **Factory:** `create_ai(difficulty)`

## تدفق البيانات
```
main.py -> App (gui.py) -> Screens (screens.py)
                |-> Game (game.py) -> Board (board.py), Players (player.py) -> AI (ai.py)
                |-> Settings / Scoreboard / GameHistory -> Storage (JSON)
```
المنطق (board, game, ai, player, statistics, storage) مفيهوش أي كود Tkinter، عشان كده بيتختبر لوحده.
