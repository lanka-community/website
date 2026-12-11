# Images

The guide's images are drawn by Python scripts in `tools/images/` from the game's own Field Manual art. The soldier figure, the line width and the map symbol colours come from the game, so the guide looks like the game.

## Setup, once per computer

1. Install `uv` (`brew install uv`). The pnpm scripts call it: it makes `tools/.venv` with Python 3.13 and the libraries in `tools/pyproject.toml`.
2. Unpack the game pictures: `pnpm images:unpack "/mnt/d/Games/steamapps/common/Arma Reforger"` (the game folder on the owner's computer). It writes PNG files into `tools/images/game/`.

`tools/images/game/` stays out of git: the pictures are Bohemia's files, and the repo is public. Only our own images go into `src/assets/`.

## Make an image

`pnpm py tools/images/<script>.py <out> node_modules`. The last argument is the site's `node_modules`: labels use the site's fonts.

| Script       | Makes                                           |
| ------------ | ----------------------------------------------- |
| `lesson1.py` | `src/assets/navchannia/urok-1-*.png` (a folder) |
| `lesson2.py` | `src/assets/navchannia/urok-2-*.png` (a folder) |
| `lesson3.py` | `src/assets/navchannia/urok-3-*.png` (a folder) |
| `zony.py`    | `src/assets/zony-zahrozy.png`                   |
| `squad.py`   | `src/assets/struktura/viddilennia.png`          |

A new lesson gets its own script, `lesson<N>.py`, built from the same parts:

- `sprite.soldier()`: the top-down soldier, cut from the game's line formation picture.
- `team.py`: SL yellow, Alpha red, Bravo blue, and the leader labels «SL», «FTL A», «FTL B». Every image uses these colours.
- `symbols.py`: the game's map symbols for an enemy (the yellow "unknown" and the red enemy).
- `fonts.py`: `text()` draws a label in the site fonts and picks the font file per letter (Cyrillic and Latin letters are in different files).

A game picture that a new script needs goes into `NEEDED` in `game.py`; the script opens it with `game.picture(name)`. Then run `pnpm images:unpack` again.

## Screenshots

A screenshot from our own games shows a real case, such as a mistake. It goes into the lesson's folder in `src/assets/` with a name like the drawings, as WebP: `urok-<N>-<what>.webp`, at most 1920 px wide. No script makes it, so it has no test. Before you add one, check that it shows no player or server names.

## Check

`pnpm test:tools`: every script must make the same pixels as its image in `src/assets/`. When you change an image on purpose, run the script into `src/assets/` and commit the new image with the script change.
