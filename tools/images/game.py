"""The game pictures that the image scripts use. `pnpm images:unpack` writes them into GAME_DIR,
which git ignores: they are Bohemia's files, and the repo is public."""
import os

GAME_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'game')

# Paths inside the game's .pak archives.
NEEDED = ['UI/Textures/FieldManual/Gameplay/Movement/Images/line-formation_UI.edds']

def picture(name):
    """The path of the unpacked game picture `name`, for example 'line-formation_UI.png'."""
    path = os.path.join(GAME_DIR, name)
    if not os.path.exists(path):
        raise SystemExit(f'{name} is missing: the game pictures are not unpacked. '
                         'Run: pnpm images:unpack "<game folder>", for example '
                         '"/mnt/d/Games/steamapps/common/Arma Reforger"')
    return path
