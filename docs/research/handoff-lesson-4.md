# Handoff: Lanka Lesson 4 page (Line)

## Goal of the next session

Lesson 4 teaches the **Line (Лінія)** in `~/www/lanka-community-website`. It is the last Drill Lesson in the roadmap issue #8 (Lessons 1–4).

There is **no issue for Lesson 4 yet**. Do the same as for Lesson 3:

1. Grill the owner on the open questions below (use the `mattpocock-skills:grilling` skill). **Ask ONE question at a time**: the owner asked for this in the Lesson 3 session. Give the facts from the talk and from Bellum with each question (for the owner only: the manual names no sources), the options with pros and cons, and your recommendation ending with "Why this is the best choice:".
2. Write issue "Lesson 4: Line" in the same shape as #26 (and #21): What to build, Sources, Decisions, Page parts, Writing rule, Also in this PR, Acceptance criteria, Out of scope. Read it with `gh issue view 26 --json title,body`.
3. Then build the page, the images and the PR, the same way as Lesson 3 (PR #27).

## State

- **The manual has a new structure (PR #39, merged).** Each lesson has two pages: a lesson page in `src/content/docs/uroky/` for players, and a training page in `src/content/docs/trenuvannia/` for the instructor. The steps that every training shares are in `trenuvannia/yak-provodyty.md`. The manual names and links no sources: no Bellum quotes, links or chapter numbers on any page.
- **PR #27 (Lesson 3: Bounding) is open and not merged.** It uses the new structure: `uroky/urok-3-baunsing.md`, `trenuvannia/trenuvannia-3-baunsing.md`, the «Червона зона» column, and no Bellum quotes. Lesson 4 changes the same files (the threat zone table, the changelog, the «Що далі» lines). First check `gh pr view 27 --json state`. If it is merged: make `feat/uroky-lesson-4` from `main`. If it is not merged: ask the owner whether to wait or to branch from `feat/navchannia-lesson-3`.
- Lessons 1, 2 and 3 end their «Що далі» line with the placeholder `` `[ПОСИЛАННЯ НА УРОК 4]` ``. Lesson 4 replaces it with a link in all three pages.
- **The threat zone table** (`src/content/docs/osnovy/zony-zahrozy.md`): Lesson 3 filled the whole «Червона зона» column. In the Lesson 3 grilling (Q1) the owner chose: "Lesson 3 fills the whole column now; Lesson 4 changes one or two cells (for example «Стрій», maybe «Інтервали»)". The current cells (from PR #27):
  - Техніка руху: Баунсінг: одна група рухається, друга прикриває
  - Стрій: Дві групи поруч, кожна клином: Alpha ліворуч, Bravo праворуч
  - Інтервали: 10 м у групі, 20–30 м між групами. Переміщення — до наступного укриття, до 50 м, і група, що прикриває, весь час бачить групу, що рухається
  - Швидкість: Біг гри. Спринт — лише через відкриту місцевість без укриттів
  - Сектори: Уся зброя вперед. Останній гравець групи дивиться у свій бік: Alpha ліворуч, Bravo праворуч
  - Зупинка: «Стоп»
  - Радіо: FTL кажуть «Готові» і «Рухаємось» одне одному. На «Стоп» кожен FTL доповідає SL
  - Зброя: Піднята. Група, що прикриває, — за укриттям, на коліні або лежачи
- The tools work: `pnpm test:tools` passes 17 (on the Lesson 3 branch). The game pictures are in `tools/images/game/` (git ignores them).
- The talk transcript is at `/mnt/d/Games Video/2026-11-28 13-09-23.txt`. Read a time range with:
  `awk -F'[][]' '$2>="00:08:00" && $2<="00:08:24"' "/mnt/d/Games Video/2026-11-28 13-09-23.txt"`
  The Whisper fixes are in `docs/agents/transcripts.md` («файл» = Колона, «стандартна / універсальна ходьба» = Клин).
- Open issue #25 "Pair in front of the squad" is not part of Lesson 4 unless the owner says so.

## Sources checked

### The owner's talk of 2026-11-28 (the Line parts)

- **00:06:16–00:06:30:** "як ми йшли лінією [у джунглях], то був теж нормальний" — "Хто в одну лінію". The owner calls the Line one of the two basic techniques "які треба вчити".
- **00:08:00–00:08:21: when to use the Line.** The forest is not dense, visibility is good, so "ми би мали би йти лінією". "Ти від мене по праву руку метрів десь 50 ... ти можеш мене бачити, і ми можемо тримати дистанцію." This is an example with 2 players, 50 m apart.
- **00:22:24–00:23:53:** "Чим хороша ця лінія" — when the enemy is in front, the players who are not hit can fire at once; in the Column the last three cannot. Issue #21 used this part for the Wedge mistake (the Column in contact). **Check the context before you use it**: the word «лінія» here may mean the Line, not the Wedge. At 00:23:59 the owner says "Є оця лінія, а є ще стандартна ходьба" (the Wedge), so the talk treats the Line and the Wedge as two different formations.
- **00:26:41–00:27:04:** in one situation "треба було би піти лінією і по краю тут" (along the edge of the forest), not through the bushes.
- The talk has no Line mistake, no Line Commands, and no gap for a full squad.

### Bellum Field Manual, v0.21 2026-11-30

For the grilling and the issue only. The pages do not quote, name or link it.

Download the page with `curl -sL -A 'Mozilla/5.0' https://playbellum.com/guide/field-manual -o /tmp/bellum/fm.html`, remove the tags in Python (`html.unescape` + `re.sub`), and search for the section number. The web-fetch agent gives only summaries, so do not use it for quotes.

- **Anchor:** `https://playbellum.com/guide/field-manual#squad-line`.
- **12-4 Squad Line, exact text:** "The squad line consists of two fireteams side by side with the SL in a slight trail in the middle of the formation. Typically used when anticipating contact to the front or when actively engaged, as it provides the most firepower to the front."
- 12-4 gives **no gap**. 12-1 (Wedge) gives "~10 meters" and "The wedge expands and contracts depending on the terrain and visibility."
- 12-3 says the Column of Wedges is "Typically the default squad formation whenever possible".

## Open questions for the owner

Ask about each one, one at a time. Do not decide them yourself. The order below follows the design tree: later questions depend on earlier ones.

1. **Threat zone and when to use the Line.** Bellum 12-4: "anticipating contact to the front or when actively engaged" = «Червона зона». The talk (00:08:00) uses the Line in a not dense forest with good visibility, which sounds like «Жовта зона». Which zone? And how does the squad choose between Bounding (Lesson 3) and the Line in the same zone? Example options: the Line on open ground and in light forest when the enemy is in front; Bounding when the squad must cross open ground under the eyes of the enemy.
2. **The Line and Bounding together?** Can the two teams bound in a Line (each team in a Line instead of a Wedge)? Or is the Line only for the whole squad walking together?
3. **Layout.** Bellum: Alpha and Bravo side by side, the SL "in a slight trail in the middle". Keep Alpha left and Bravo right (as in Lesson 3)? The order of places inside a team: where are the FTL and the MG?
4. **Gaps.** The talk: about 50 m between 2 players (00:08:17). Bellum gives none. 10 m as the Wedge, with «Ширше» = 20 m? Or bigger? The full squad at 10 m is about 80 m wide.
5. **One fireteam** (3–4 players: Alpha only): all in one Line, the SL behind the middle?
6. **Commands.** Lesson 2 pattern: «Лінією» (stop and form) and «Рух лінією» (form on the move)? Do «Ширше» and «Тісніше» also work in the Line? The switch from the Wedge and from Bounding to the Line, and back.
7. **Sectors and weapon.** Everybody to the front? The two end players to the outer sides? At «Стоп»: who reports?
8. **Speed.** As in the Wedge (jog, no sprint)?
9. **Threat zone table cells.** Which cells of `zony-zahrozy.md` does Lesson 4 change or add? This depends on Q1 and Q2.
10. **Check numbers** the Instructor can measure from the Game Master camera: seconds to form the Line, gaps, times a player is in front of or behind the Line, reports at «Стоп».
11. **Mistake.** The talk has none. Ask for a real one. If there is none, offer a typical one (for example: the Line bends, and the players at the ends stand in the line of fire of the middle players). It is replaced after the first Drill, as for Lessons 2 and 3.
12. **Drill plan.** The roadmap #8 says the Drills open to the whole Community after Lesson 3. So the Lesson 4 Drill may be the first open Drill. Does that change the plan (new players who do not know Lessons 1–3, a longer warm-up)?

## How Lesson 3 was built (copy this)

- **The pages:** `src/content/docs/uroky/urok-2-klyn.md` and `src/content/docs/trenuvannia/trenuvannia-2-klyn.md` are the models on `main`. Lesson 3 (`urok-3-baunsing.md`, `trenuvannia-3-baunsing.md`) on the branch `feat/navchannia-lesson-3` is the newest model.
  - Lesson page `uroky/urok-4-liniia.md`, `sidebar.order: 4`. Parts in order: Зона загрози line, Мета, Чому це працює, Як це виглядає (images), Команди (each in a `:::caution[Правило]` box), an Advice table, Помилка, Тренування (one link to the training page), Що далі.
  - Training page `trenuvannia/trenuvannia-4-liniia.md`, `sidebar.order: 5` (`yak-provodyty.md` = 1, training N = N + 1). Parts: a first line with links to the lesson and to `yak-provodyty.md`, План тренування (map, who, timetable, exercises), Перевірка, Питання для AAR. Do not repeat the Commands or the common steps (Game Master, video, "two trainings in a row"): link to them.
- **Writing rule from #21 and #26:** every sentence holds a number, a Command, an action, a reason, or a mistake with its fix.
- **Words** follow `GLOSSARY.md`. «Лінія» (Line) is already in it. Never «файл» (`tests/retired-terms.test.ts` fails on it). The glossary lists no Commands, so new Command words do not go into it.
- **Images:** read `docs/agents/images.md`. Make `tools/images/lesson4.py` from `lesson3.py`. Useful parts of `lesson3.py`: `team()` (a team at its places, with sectors or none; labels and label offsets can be shorter lists than places), `ghosts()`, `bound()` (arrows from the pale old place to the new place), `right_of()` (the x of the right team, `TEAM_GAP` from the left team), `PLACES`, `PAIR`. The enemy diamond is `symbols.enemy()`. Travel is up. 10 m = 170 px, so wide formations need wide images (the Lesson 3 squad images are 1460 px wide).
- **Look at every image** with the Read tool before you save it to `src/assets/`. In Lesson 3 the first run had: missing players (a `zip` stopped at the short label list), leader labels on top of sector lines (fix: put the label below the point player, `(0, 70)`), a label on an arrow, and sector lines out of the image.
- **Pixel tests:** add `test_lesson4` to `tools/tests/test_images.py`, like `test_lesson3`.
- **Also in the PR:** rows in the v1.1 table in `src/content/docs/dovidka/zminy.md` (and the «Коротко» line: it lists the Lessons), both pages in the tree in `README.md`, `lesson4.py` in the table in `docs/agents/images.md`, the threat zone cells and the «Що далі» line in `osnovy/zony-zahrozy.md`, and the «Що далі» links in Lessons 1, 2 and 3. Images stay in `src/assets/navchannia/`.
- **Run `pnpm fmt`** before `pnpm run check`: the formatter aligns the Markdown tables.
- **Commits:** read `docs/agents/commits.md` and `~/www/home/docs/agents/commits.md`. One type per commit. Use 4 commits, as Lesson 3 did: `build(tools)` for the script, tests and PNG images; `feat(uroky)` for the lesson page, the training page, `zony-zahrozy.md` and `zminy.md`; `fix(uroky)` for the «Що далі» links in older Lessons; `docs` for `README.md` and `images.md` (with `Closes #<issue>`). The others have `Refs #<issue>`.
- **Before the PR:** `pnpm run check`, `pnpm test`, `pnpm test:tools`, `pnpm run build`. PR body: `~/www/home/docs/agents/pr.md` and the `mattpocock-skills:pr` skill; PR #27 is the model. Show the images with `https://github.com/lanka-community/website/blob/<branch>/src/assets/navchannia/<file>.png?raw=true` after the push. List each decision that you made yourself, so the owner can review it.
- **Pages are in Ukrainian.** Write to the owner in plain English (B1, short sentences).
